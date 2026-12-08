#!/usr/bin/env python3
"""seatrec_write: the seat record's one serialized writer, and its Claude glue.

Dependencies: Python 3.8 or later, standard library only; the `tmux` binary on PATH (the glue and bind use it).
Self-contained: imports nothing from the toolbox, so it works copied alone to any directory.

Glue entry points, for a Claude seat's settings. Both are silent and always exit 0. Each tmux call is bounded
(0.5 s) and so is the lock wait (0.2 s). On any failure they write nothing and print nothing.

    seatrec_write.py statusline --refresh <seconds> [--verbose]    < Claude's status-line JSON
    seatrec_write.py hook <working|idle|waiting> [--verbose]       < Claude's hook JSON

Run them in the foreground, beside the existing status-line script and in the hook command. The writer accepts
only a publisher that still has the bound pane process among its ancestors: a backgrounded call is accepted while
its parent chain to the CLI lives, and rejected once orphaned (re-parented away from the CLI).

The record is kept in ~/.local/state/nablarva/seats/ (or $SEATREC_STATE_DIR): <seat>.runtime, <seat>.owned and
<seat>.lock. Files are mode 0600 and the directory 0700. The toolbox CLI (seatrec.py) does bind, state-set and read
through the functions below. Contract: .dev/session/session-window-X2-first-version/raw/contract.seat-record.*.md.
"""
import fcntl
import json
import os
import re
import select
import signal
import subprocess
import sys
import time

FORMAT = 1
NAME_RE = re.compile(r"[a-z0-9][a-z0-9.-]{0,63}\Z")
PANE_RE = re.compile(r"%[0-9]{1,9}\Z")
NATIVE_ID_RE = re.compile(r"[0-9A-Za-z._:-]{1,128}\Z")
CLIS = ("claude", "codex")
RUNTIME_CLIS = ("claude",)  # CLIs with a runtime producer in this version; a Codex seat is an owned part only (§8)
STATES = ("working", "idle", "waiting")

GLUE_LOCK_WAIT = 0.2      # seconds; then the glue gives up silently
GLUE_TMUX_TIMEOUT = 0.5   # seconds per tmux call in the glue
GLUE_STDIN_WAIT = 0.5     # seconds to read the CLI's JSON
CLI_LOCK_WAIT = 5.0       # the toolbox CLI waits longer, never forever
CLI_TMUX_TIMEOUT = 3.0
ANCESTRY_DEPTH = 64
TEXT_MAX = 512

# Owned fields that belong to the incarnation: bind clears them. Assignment fields (caption.*, task, msg_state,
# wake_mode, timer_*, deferral) are kept with their original times.
OWNED_CLEARED_ON_BIND = ("carrier.", "binding.native_id", "binding.checked_at")


class Refused(Exception):
    """A write or a check that did not happen. The text is for a human and for --verbose."""


class Unreadable(Refused):
    """A part file exists but is not a seat record (truncated, not an object, not UTF-8, wrong shape)."""


class Rebound(Refused):
    """The caller named a generation that is no longer the record's current one."""


# ---------------------------------------------------------------- places

def state_dir():
    d = os.environ.get("SEATREC_STATE_DIR")
    return os.path.abspath(d) if d else os.path.expanduser("~/.local/state/nablarva/seats")


def part_path(seat, part):
    if not NAME_RE.match(seat or ""):
        raise Refused("bad seat name %r (a-z 0-9 . -, starting with a letter or digit, at most 64)" % (seat,))
    return os.path.join(state_dir(), "%s.%s" % (seat, part))


def ensure_dir():
    d = state_dir()
    os.makedirs(d, mode=0o700, exist_ok=True)
    os.chmod(d, 0o700)
    return d


# ---------------------------------------------------------------- lock, read, atomic write

class SeatLock:
    """flock on <seat>.lock with a bounded wait. create=False (the glue, the reader) never makes the file."""

    def __init__(self, seat, wait, create=False, shared=False):
        self.path = part_path(seat, "lock")
        self.wait, self.create, self.shared = wait, create, shared
        self.fd = None

    def __enter__(self):
        flags = (os.O_RDONLY if self.shared else os.O_RDWR) | os.O_CLOEXEC | os.O_NOFOLLOW
        if self.create:
            flags |= os.O_CREAT
        try:
            fd = os.open(self.path, flags, 0o600)
        except FileNotFoundError:
            raise Refused("no lock file (seat not bound)")
        op = (fcntl.LOCK_SH if self.shared else fcntl.LOCK_EX) | fcntl.LOCK_NB
        deadline = time.monotonic() + self.wait
        while True:
            try:
                fcntl.flock(fd, op)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    os.close(fd)
                    raise Refused("lock busy for %.1f s" % self.wait)
                time.sleep(0.003)
        self.fd = fd
        return self

    def __exit__(self, *exc):
        if self.fd is not None:
            os.close(self.fd)  # closing releases the flock
            self.fd = None
        return False


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def read_part(path):
    """The part as a dict, or None when it does not exist. Replaced atomically, so never torn by this writer.
    A file that is not a seat record raises Unreadable naming the file and the reason; callers fail closed."""
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except FileNotFoundError:
        return None
    try:
        data = json.loads(raw.decode("utf-8"))
    except UnicodeDecodeError:
        raise Unreadable("unreadable part %s: not UTF-8" % path)
    except ValueError as e:
        raise Unreadable("unreadable part %s: not JSON (%s)" % (path, e))
    if not isinstance(data, dict):
        raise Unreadable("unreadable part %s: not a JSON object" % path)
    fields = data.setdefault("fields", {})
    gen = data.get("generation")
    if gen is not None and (not isinstance(gen, int) or isinstance(gen, bool)):
        raise Unreadable("unreadable part %s: generation is not an integer" % path)
    if not isinstance(fields, dict) or not all(isinstance(f, dict) and _is_num(f.get("at")) for f in fields.values()):
        raise Unreadable("unreadable part %s: fields are not {value, at, source} entries" % path)
    producers = data.get("producers")
    if producers is not None and not (isinstance(producers, dict) and
                                      all(isinstance(p, dict) and _is_num(p.get("at")) for p in producers.values())):
        raise Unreadable("unreadable part %s: producers are malformed" % path)
    return data


def write_part(path, data):
    """Temp file in the same directory, fsync, os.replace, fsync the directory. Mode 0600."""
    d = os.path.dirname(path)
    tmp = "%s.%d.tmp" % (path, os.getpid())
    blob = (json.dumps(data, indent=2, sort_keys=True) + "\n").encode("utf-8")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    try:
        os.fchmod(fd, 0o600)
        view = memoryview(blob)
        while view:
            n = os.write(fd, view)
            view = view[n:]
        os.fsync(fd)
    finally:
        os.close(fd)
    try:
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    fsync_dir(d)


def fsync_dir(d):
    dfd = os.open(d, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)


def stamp(value, now, source):
    return {"value": value, "at": round(now, 3), "source": source}


def clean_text(value, limit=TEXT_MAX):
    """Printable text only: control characters are dropped, the length is capped."""
    s = "".join(ch for ch in str(value) if ch.isprintable())
    return s[:limit]


# ---------------------------------------------------------------- tmux, bounded

def tmux(socket_path, args, timeout):
    """(ok, stdout, text). The client runs in its own process group, killed whole on timeout."""
    try:
        p = subprocess.Popen(["tmux", "-S", socket_path] + list(args), stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    except OSError as e:
        return False, "", "cannot run tmux: %s" % e.strerror
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            p.communicate(timeout=0.2)
        except (subprocess.TimeoutExpired, OSError):
            pass
        return False, "", "no answer within %.1f s" % timeout
    out = out.decode("utf-8", "replace")
    err = err.decode("utf-8", "replace").strip()
    if p.returncode != 0:
        return False, out, err or "exit %d" % p.returncode
    return True, out, err


def tmux_env():
    """(socket, pane) from $TMUX (first comma field) and $TMUX_PANE, or (None, None) outside tmux."""
    t = os.environ.get("TMUX", "")
    pane = os.environ.get("TMUX_PANE", "")
    sock = t.split(",", 1)[0]
    if not sock or not PANE_RE.match(pane):
        return None, None
    return sock, pane


def pane_seat(socket_path, pane, timeout):
    """(name, generation) from the pane's own options; name '' when the pane carries none. A dead pane (kept by
    remain-on-exit) is refused: nothing should publish from it, so fail closed."""
    ok, out, text = tmux(socket_path, ["display-message", "-p", "-t", pane,
                                       "#{pane_id}\t#{pane_dead}\t#{@seat_name}\t#{@seat_generation}"], timeout)
    if not ok:
        raise Refused("tmux display-message failed: %s" % text)
    parts = out.rstrip("\n").split("\t")
    if len(parts) != 4 or parts[0] != pane:  # tmux answers for another pane when the target is gone
        raise Refused("tmux did not resolve pane %s" % pane)
    if parts[1] != "0":
        raise Refused("pane dead: %s" % pane)
    name, gen = parts[2], parts[3]
    if not name:
        return "", None
    if not NAME_RE.match(name):
        raise Refused("pane %s carries a bad @seat_name" % pane)
    try:
        return name, int(gen)
    except ValueError:
        raise Refused("pane %s carries a bad @seat_generation %r" % (pane, gen))


# ---------------------------------------------------------------- ancestry

def ancestors(pid, depth=ANCESTRY_DEPTH):
    """The pid itself and its parents up to depth, from /proc/<pid>/stat."""
    seen = []
    while pid > 0 and len(seen) < depth:
        seen.append(pid)
        try:
            with open("/proc/%d/stat" % pid, "rb") as f:
                stat = f.read().decode("utf-8", "replace")
        except OSError:
            break
        try:
            pid = int(stat[stat.rindex(")") + 2:].split()[1])
        except (ValueError, IndexError):
            break
    return seen


def argv0_name(pid):
    """The basename of argv[0] from /proc/<pid>/cmdline: the name tmux shows as pane_current_command."""
    try:
        with open("/proc/%d/cmdline" % pid, "rb") as f:
            raw = f.read()
    except OSError:
        return None
    return os.path.basename(raw.split(b"\0", 1)[0].decode("utf-8", "replace"))


def nested_cli(chain, bound_pid, cli):
    """The pid of a process named cli that sits between the publisher and the bound pane process, or None.
    The first ancestor named cli is the publishing CLI; when it is not the pane's own process (pane_pid), the
    publication comes from a nested CLI (e.g. `claude -p` run from the seat's Bash tool) and is not the seat's."""
    for p in chain:
        if p == bound_pid:
            return None
        if argv0_name(p) == cli:
            return p
    return None


# ---------------------------------------------------------------- the three writes

def new_part(kind, seat):
    return {"format": FORMAT, "part": kind, "seat": seat, "fields": {}}


def bind_parts(seat, binding, now=None):
    """The maintainer's act; call it holding SeatLock(seat, create=True). Starts generation previous + 1.
    binding = {host, socket, pane, pane_pid, cli}. Returns the new generation.
    A CLI with a runtime producer (Claude) gets both parts. Any other CLI (Codex) gets the owned part only: a runtime
    part left from an earlier generation is retired by removing it, so nothing of it can look current."""
    now = time.time() if now is None else now
    rt_path, ow_path = part_path(seat, "runtime"), part_path(seat, "owned")
    rt, ow = read_part(rt_path), read_part(ow_path)
    prev = max([p.get("generation", 0) for p in (rt, ow) if p] or [0])
    gen = prev + 1
    header = {"generation": gen, "bound_at": round(now, 3),
              "prev_generation": prev or None, "retired_at": round(now, 3) if prev else None}

    ow = ow or new_part("owned", seat)
    kept = {k: v for k, v in ow.get("fields", {}).items()
            if not k.startswith("binding.") and not any(k == c or k.startswith(c) for c in OWNED_CLEARED_ON_BIND)}
    for k in ("host", "socket", "pane", "pane_pid", "cli"):
        kept["binding." + k] = stamp(binding[k], now, "bind")
    ow.update(header)
    ow["fields"] = kept
    ow["seat"] = seat

    write_part(ow_path, ow)
    if binding["cli"] not in RUNTIME_CLIS:
        try:
            os.unlink(rt_path)
        except FileNotFoundError:
            return gen
        fsync_dir(os.path.dirname(rt_path))
        return gen

    rt = new_part("runtime", seat)  # nothing of the retired generation survives
    rt.update(header)
    rt["pane_pid"] = binding["pane_pid"]
    rt["cli"] = binding["cli"]
    rt["producers"] = {}
    rt["identity_conflict"] = None
    write_part(rt_path, rt)
    return gen


def owned_set(seat, values, source="state-set", lock_wait=CLI_LOCK_WAIT, now=None, expect_gen=None):
    """Merge already-checked key=value pairs into the owned part. Refuses when no owned part exists, and (Rebound)
    when expect_gen is given and is not the owned part's current generation, checked under the seat lock."""
    with SeatLock(seat, lock_wait):
        now = time.time() if now is None else now
        path = part_path(seat, "owned")
        ow = read_part(path)
        if ow is None:
            raise Refused("no owned part for %s: bind first" % seat)
        if expect_gen is not None and ow.get("generation") != expect_gen:
            raise Rebound("expected generation %s, the owned part is at %s" % (expect_gen, ow.get("generation")))
        for k, v in values.items():
            ow["fields"][k] = stamp(v, now, source)
        write_part(path, ow)
        return ow


def publish(seat, generation, producer, refresh, source, observed, native_id,
            lock_wait=GLUE_LOCK_WAIT, pid=None, now=None):
    """One runtime publication, accepted whole or rejected whole. observed = {field: value} of what this
    publication saw; nothing else is touched or re-timed. Raises Refused with the reason."""
    if not native_id or not NATIVE_ID_RE.match(native_id):
        raise Refused("publication carries no usable session id")
    with SeatLock(seat, lock_wait):
        now = time.time() if now is None else now
        path = part_path(seat, "runtime")
        rt = read_part(path)
        if rt is None:
            raise Refused("no runtime part (seat not bound)")
        if rt.get("generation") != generation:
            raise Refused("generation %s is not the current %s" % (generation, rt.get("generation")))
        ow = read_part(part_path(seat, "owned"))
        cli = (((ow or {}).get("fields") or {}).get("binding.cli") or {}).get("value", rt.get("cli"))
        if cli not in RUNTIME_CLIS or rt.get("cli") not in RUNTIME_CLIS:
            raise Refused("seat %s is bound to %s, which has no runtime part in this version" % (seat, cli))
        bound_pid = rt.get("pane_pid")
        chain = ancestors(os.getpid() if pid is None else pid)
        if not isinstance(bound_pid, int) or bound_pid not in chain:
            raise Refused("publisher is not a descendant of the bound pane process %s" % bound_pid)
        nested = nested_cli(chain, bound_pid, rt.get("cli"))
        if nested is not None:  # quietly: no change, no latch; a nested CLI is not a new incarnation of the seat
            raise Refused("nested CLI %d, not the pane's" % nested)
        pinned = rt["fields"].get("native_id")
        if pinned is not None and pinned.get("value") != native_id:
            if not rt.get("identity_conflict"):
                rt["identity_conflict"] = stamp(native_id, now, source)  # latched until the next bind
                write_part(path, rt)
            raise Refused("session id differs from the one pinned in generation %s" % generation)
        fields = dict(observed)
        fields["native_id"] = native_id
        for k, v in fields.items():
            rt["fields"][k] = stamp(v, now, source)
        rt.setdefault("producers", {})[producer] = {"refresh": refresh, "at": round(now, 3), "source": source}
        write_part(path, rt)
        return rt


# ---------------------------------------------------------------- glue

def read_stdin(wait=GLUE_STDIN_WAIT, limit=1 << 20):
    """The CLI's JSON, read with a deadline; a terminal on stdin gives nothing."""
    fd = 0
    try:
        if os.isatty(fd):
            return b""
    except OSError:
        return b""
    end = time.monotonic() + wait
    chunks, size = [], 0
    while size <= limit:
        left = end - time.monotonic()
        if left <= 0:
            raise Refused("stdin not closed within %.1f s" % wait)
        r, _, _ = select.select([fd], [], [], left)
        if not r:
            continue
        b = os.read(fd, 65536)
        if not b:
            break
        chunks.append(b)
        size += len(b)
    return b"".join(chunks)


def _number(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def statusline_fields(data, socket_path, pane):
    """The runtime fields one status-line JSON carries (field list: model, effort, working directory, context
    used / full window, session id). A key absent from the JSON yields no field."""
    out = {"host": clean_text(os.uname().nodename), "socket": socket_path, "pane": pane}
    ws = data.get("workspace") if isinstance(data.get("workspace"), dict) else {}
    cwd = ws.get("current_dir") or data.get("cwd")
    if isinstance(cwd, str) and cwd:
        out["cwd"] = clean_text(cwd, 4096)
    model = data.get("model") if isinstance(data.get("model"), dict) else {}
    if isinstance(model.get("display_name"), str) and model["display_name"]:
        out["model"] = clean_text(model["display_name"])
    if isinstance(model.get("id"), str) and model["id"]:
        out["model_id"] = clean_text(model["id"])
    effort = data.get("effort") if isinstance(data.get("effort"), dict) else {}
    if isinstance(effort.get("level"), str) and effort["level"]:  # never the settings fallback
        out["effort"] = clean_text(effort["level"], 32)
    cw = data.get("context_window") if isinstance(data.get("context_window"), dict) else {}
    used = _number(cw.get("used_percentage"))
    if used is not None:
        out["ctx_used"] = used
    total, size = _number(cw.get("total_input_tokens")), _number(cw.get("context_window_size"))
    if total is not None and size:
        out["ctx_full"] = round(total * 100.0 / size, 1)
    return out


def _glue(argv):
    if not argv:
        raise Refused("usage: statusline --refresh <s> | hook <working|idle|waiting>")
    kind, rest = argv[0], [a for a in argv[1:] if a != "--verbose"]
    if kind == "statusline":
        if len(rest) != 2 or rest[0] != "--refresh":
            raise Refused("usage: statusline --refresh <seconds>")
        refresh = float(rest[1])
        if not refresh > 0 or refresh != refresh or refresh == float("inf"):
            raise Refused("--refresh must be a positive number of seconds")
        refresh = int(refresh) if refresh == int(refresh) else refresh
    elif kind == "hook":
        if len(rest) != 1 or rest[0] not in STATES:
            raise Refused("usage: hook <working|idle|waiting>")
    else:
        raise Refused("unknown entry point %r" % kind)

    raw = read_stdin()
    sock, pane = tmux_env()
    if sock is None:
        raise Refused("not in tmux")
    seat, gen = pane_seat(sock, pane, GLUE_TMUX_TIMEOUT)
    if not seat:
        raise Refused("pane %s carries no @seat_name" % pane)
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise Refused("input is not a JSON object")
    if kind == "hook" and data.get("agent_id") not in (None, ""):
        # A subagent's tool event (in-process, forks included): it has no CLI process of its own, and its session
        # id is undocumented. It is not the seat's: no change, no pin, no latch.
        raise Refused("subagent event, not the seat's")
    sid = data.get("session_id")
    sid = sid if isinstance(sid, str) else ""

    if kind == "statusline":
        publish(seat, gen, "statusline", refresh, "statusline", statusline_fields(data, sock, pane), sid)
    else:
        event = data.get("hook_event_name")
        event = re.sub(r"[^A-Za-z0-9_-]", "", event)[:40] if isinstance(event, str) else ""
        source = "hook:" + (event or rest[0])
        publish(seat, gen, "hook", "event", source, {"state": rest[0]}, sid)


def glue_main(argv):
    """Silent, always 0. --verbose puts the reason for a write that did not happen on stderr."""
    verbose = "--verbose" in argv
    try:
        _glue(argv)
    except BaseException as e:  # noqa: BLE001 - the glue must never fail its CLI
        if verbose:
            try:
                sys.stderr.write("seatrec glue: %s\n" % (e if isinstance(e, Refused) else
                                                         "%s: %s" % (type(e).__name__, e)))
            except Exception:
                pass
    return 0


if __name__ == "__main__":
    try:
        code = glue_main(sys.argv[1:])
    finally:
        try:
            sys.stdout.flush()
        except Exception:
            pass
    os._exit(0)
