"""Offline tests for private-copy: one engine, a registry per project, operator-only rows.

Synthetic data only: two temporary account homes, a temporary Git project in each, and a fake runner that plays
the far end (`--probe`, `--receive`) through the engine's own `main`, in process. Identity (`_native_endpoint`) is
replaced by a stub or a tripwire. Never SSH, tmux or tailscale, never the real private folders, never another host.

Run:
    PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s ~/ia-sync/_staging/private-copy/tests
"""
import contextlib
import hashlib
import io
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL))
import private_copy as pc  # noqa: E402

ENGINE = Path(os.path.abspath(pc.__file__))
ENGINE_REL = "tools/private-copy/private_copy.py"   # what the sender would derive; tests pass it explicitly
REG_NAME = "private-copy.json"                      # the registry's path inside each synthetic project
APPROVED = "majkee · test decision block 0 · 2026-12-02"
CANARY = b"canary-7f3a: private bytes that must never be printed\n"
CANARY_HEX = hashlib.sha256(CANARY).hexdigest()
OTHER = b"other private bytes\n"
MTIME = 1_764_000_000
RUN_A = "20261201T000000Z-0a1b2c3d"
RUN_B = "20261201T010000Z-1a2b3c4d"
RUN_OPEN = "20261201T020000Z-2a3b4c5d"
CHILDREN = {"pattern": "^[0-9]{8}T[0-9]{6}Z-[0-9a-f]{8}$", "requires": "summary.json"}
SANDBOX_LINKS = ["/home/hruzam/relaytest-bin/codex", "/home/hruzam/relaytest-codex-vendor/bin/codex"]
MACHINES = {"machines": {
    "hruzam": {"logical": "home", "tailscale_id": "nTESTHOME"},
    "hruzam-120922": {"logical": "office", "tailscale_id": "nTESTOFFICE"},
}}
GIT_ENV = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
NO_HOME = "/nonexistent-private-copy-test-home"     # CLI subprocesses: an identity check would fail at once (HOST)


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=GIT_ENV)


def mkdirs(path):
    """Create every missing folder as 0700 (mkdir(parents=True) would give the umask's 0755 to parents)."""
    missing = []
    while not path.exists():
        missing.append(path)
        path = path.parent
    for folder in reversed(missing):
        folder.mkdir()
        os.chmod(folder, 0o700)


def put(path, data=CANARY, mode=0o600, mtime=MTIME):
    mkdirs(path.parent)
    path.write_bytes(data)
    os.chmod(path, mode)
    os.utime(path, (mtime, mtime))
    return path


def snapshot(root):
    """Everything that a write could change under root: names, kinds, modes, sizes, times, bytes, link targets."""
    found = []
    for path in sorted(root.rglob("*")):
        info = os.lstat(path)
        if path.is_symlink():
            body = ("link", os.readlink(path))
        elif path.is_file():
            body = ("file", path.read_bytes())
        else:
            body = ("dir", None)
        found.append((str(path.relative_to(root)), info.st_mode, info.st_size, info.st_mtime_ns, body))
    return found


def registry(*entries, hosts=None):
    return {
        "version": 1,
        "machines_file": "ia-sync/machines.json",
        "hosts": hosts if hosts is not None else {
            "home": {"ssh": "hruzam@hruzam", "project": "proj"},
            "office": {"ssh": "office", "project": "proj"},
        },
        "entries": list(entries),
    }


def row(entry_id="cargo", base="home", path="cargo", approved_by=APPROVED, **extra):
    entry = {"id": entry_id, "base": base, "path": path, "approved_by": approved_by}
    entry.update(extra)
    return entry


def vault_row(entry_id="vault", path=".majkee", **extra):
    return row(entry_id, base="project", path=path, operator_only=True, **extra)


def digest(reg):
    return hashlib.sha256(json.dumps(reg, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def mode_of(argv):
    """The far-end mode in an ssh argv: python3 <engine_rel> <mode> --project ... --registry ..."""
    return shlex.split(argv[-1])[2]


class FakeStdin:
    def __init__(self, data=b"", tty=False, line=""):
        self.buffer, self._tty, self._line = io.BytesIO(data), tty, io.StringIO(line)

    def isatty(self):
        return self._tty

    def readline(self, size=-1):
        return self._line.readline(size)


def run_main(args, *, home=None, endpoint=None, stdin=b"", tty=False, line="", extra=()):
    """`pc.main` in process. Identity is the given endpoint, or a tripwire that fails the test if it is reached."""
    out = io.StringIO()
    native = mock.Mock(return_value=endpoint) if endpoint else mock.Mock(side_effect=AssertionError("identity I/O"))
    with contextlib.ExitStack() as stack:
        stack.enter_context(contextlib.redirect_stdout(out))
        stack.enter_context(mock.patch.object(pc.sys, "stdin", FakeStdin(stdin or b"", tty, line)))
        stack.enter_context(mock.patch.object(pc, "_native_endpoint", native))
        if home is not None:
            stack.enter_context(mock.patch.object(pc, "_account_home", return_value=Path(home)))
        for patch in extra:
            stack.enter_context(patch)
        code = pc.main([str(a) for a in args])
    return code, json.loads(out.getvalue()), native


class World:
    """A source host 'home' and a target host 'office', each an account home with ia-sync and a Git project."""

    def __init__(self, root):
        self.src = pc.Endpoint("home", root / "src-home", root / "src-home" / "proj")
        self.dst = pc.Endpoint("office", root / "dst-home", root / "dst-home" / "proj")
        for end in (self.src, self.dst):
            mkdirs(end.home / "ia-sync")
            (end.home / "ia-sync" / "machines.json").write_text(json.dumps(MACHINES))
            mkdirs(end.project)
            git(end.project, "init", "-q")
            (end.project / ".gitignore").write_text("private/\n.majkee/\n")
            git(end.project, "add", ".gitignore")


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.world = World(Path(self._tmp.name))
        self.src, self.dst = self.world.src, self.world.dst

    def assertRefused(self, code, fn, *args, **kwargs):
        with self.assertRaises(pc.Refused) as caught:
            fn(*args, **kwargs)
        self.assertEqual(caught.exception.code, code)
        self.assertEqual(str(caught.exception), code, "a refusal carries its code only")
        return caught.exception

    def assertNoContents(self, *outputs):
        text = json.dumps(outputs, default=str)
        self.assertNotIn(CANARY.decode().strip(), text)
        self.assertNotIn(CANARY_HEX, text)

    def publish(self, reg, *ends, name=REG_NAME):
        """Write the registry into each end's project (both ends by default)."""
        for end in ends or (self.src, self.dst):
            (end.project / name).write_text(json.dumps(reg))
        return self.src.project / name

    def plan(self, reg, entry_id="cargo", **kwargs):
        return pc.build_plan(reg, entry_id, self.src, "office", **kwargs)

    def send(self, reg, entry_id="cargo", apply=False, target_registry=None, **kwargs):
        packet = pc.encode_transfer(self.plan(reg, entry_id, **kwargs), apply=apply)
        return pc.receive_transfer(packet, target_registry or reg, self.dst)

    def far_end(self, argv, *, input=None, capture_output, timeout, probe=None):
        """Plays `ssh <host> python3 <engine_rel> --probe|--receive --project P --registry R` at the target."""
        command = shlex.split(argv[-1])
        self.assertEqual(command[:2], ["python3", ENGINE_REL])
        self.calls.append(command[2])
        if probe is not None and command[2] == "--probe":
            return subprocess.CompletedProcess(argv, 0, json.dumps(probe).encode(), b"")
        code, out, _ = run_main(command[2:], home=self.dst.home, endpoint=self.dst, stdin=input)
        return subprocess.CompletedProcess(argv, code, json.dumps(out, sort_keys=True).encode(), b"")


# --- ported base tests (57) ---------------------------------------------------------------------------------------

class RegistryAndApproval(Base):
    def setUp(self):
        super().setUp()
        put(self.src.home / "cargo" / "a.txt")

    def test_an_approved_row_plans(self):
        self.assertIsInstance(self.plan(registry(row())), dict)

    def test_unapproved_row_refuses(self):
        self.assertRefused("UNAPPROVED", self.plan, registry(row(approved_by=None)))

    def test_row_without_a_path_refuses_even_when_marked_approved(self):
        self.assertRefused("REGISTRY", self.plan, registry(row(path=None)))

    def test_unknown_entry_refuses(self):
        self.assertRefused("REGISTRY", self.plan, registry(row()), "no-such-row")

    def test_schema_is_strict(self):
        cases = {
            "version 2": dict(registry(row()), version=2),
            "unknown top-level key": dict(registry(row()), extra=True),
            "unknown entry key": registry(row(note="x")),
            "unknown host key": registry(row(), hosts={"home": {"ssh": "h", "project": "proj"},
                                                       "office": {"ssh": "o", "project": "proj", "ip": "1"}}),
            "duplicate entry id": registry(row(), row()),
            "operator_only not a bool": registry(row(operator_only="yes")),
        }
        for name, reg in cases.items():
            with self.subTest(name):
                self.assertRefused("REGISTRY", self.plan, reg)

    def test_paths_are_plain_relative_names(self):
        for bad in ("/tmp/cargo", "../cargo", "cargo/../cargo", "", ".", "cargo/*", "~/cargo"):
            with self.subTest(path=bad):
                self.assertRefused("REGISTRY", self.plan, registry(row(path=bad)))


class Hosts(Base):
    def setUp(self):
        super().setUp()
        put(self.src.home / "cargo" / "a.txt")

    def test_unknown_target_refuses(self):
        self.assertRefused("HOST", pc.build_plan, registry(row()), "cargo", self.src, "monitor")

    def test_target_equal_to_source_refuses(self):
        self.assertRefused("HOST", pc.build_plan, registry(row()), "cargo", self.src, "home")

    def test_a_third_host_refuses_a_packet_meant_for_office(self):
        hosts = {name: {"ssh": name, "project": "proj"} for name in ("home", "office", "monitor")}
        reg = registry(row(), hosts=hosts)
        packet = pc.encode_transfer(self.plan(reg), apply=True)
        monitor = pc.Endpoint("monitor", self.dst.home, self.dst.project)
        self.assertRefused("HOST", pc.receive_transfer, packet, reg, monitor)
        self.assertFalse((self.dst.home / "cargo").exists())

    def test_receiver_refuses_a_packet_meant_for_another_host(self):
        packet = pc.encode_transfer(self.plan(registry(row())))
        wrong = pc.Endpoint("home", self.dst.home, self.dst.project)
        self.assertRefused("HOST", pc.receive_transfer, packet, registry(row()), wrong)


class HardDeny(Base):
    """The code refuses these whatever the registry says."""

    def test_real_cli_state_and_the_sandbox_login_are_refused(self):
        for path in (".claude", ".claude/projects", ".codex", ".codex/sessions",
                     ".local/share/nablarva/sandbox-home", ".local/share/nablarva/sandbox-home/.codex"):
            with self.subTest(path=path):
                put(self.src.home / path / "f")
                self.assertRefused("DENIED", self.plan, registry(row(path=path)))

    def test_vault_components_in_a_row_path_are_refused_by_the_registry(self):
        # Base: DENIED at plan time. Now the registry itself refuses (.hlm always; .majkee without operator_only).
        for path in (".majkee", ".majkee/x", "notes/.hlm", "a/.hlm/b"):
            with self.subTest(path=path):
                put(self.src.home / path / "f")
                self.assertRefused("REGISTRY", self.plan, registry(row(path=path)))

    def test_a_login_file_inside_cargo_refuses_the_whole_row(self):
        for index, name in enumerate(("auth.json", ".credentials.json")):
            with self.subTest(name=name):
                folder = f"cargo{index}"
                put(self.src.home / folder / "ok.txt")
                put(self.src.home / folder / "deep" / name, b"{}")
                self.assertRefused("DENIED", self.plan, registry(row(path=folder)))

    def test_a_parent_row_cannot_carry_the_sandbox_login_inside_it(self):
        put(self.src.home / ".local/share/nablarva/relaytest/runs" / RUN_A / "summary.json")
        put(self.src.home / ".local/share/nablarva/sandbox-home/.claude.json", b"{}")
        self.assertRefused("DENIED", self.plan, registry(row(path=".local/share/nablarva")))

    def test_evidence_folders_named_like_cli_homes_are_not_the_account_home(self):
        put(self.src.home / "runs" / RUN_A / "summary.json", b"{}")
        put(self.src.home / "runs" / RUN_A / "home" / ".codex" / "sessions" / "rollout-1.jsonl")
        put(self.src.home / "runs" / RUN_A / "home" / ".claude" / "x.json", b"{}")
        self.send(registry(row(path="runs", children=CHILDREN)), apply=True)
        self.assertTrue((self.dst.home / "runs" / RUN_A / "home" / ".codex" / "sessions" / "rollout-1.jsonl").is_file())


class RunEvidenceSelection(Base):
    def setUp(self):
        super().setUp()
        runs = self.src.home / "runs"
        for run in (RUN_A, RUN_B):
            put(runs / run / "summary.json", b"{}")
            put(runs / run / "screen.txt")
        put(runs / RUN_OPEN / "screen.txt")                     # no summary.json: not finished
        put(runs / "live-runs.ledger", b"2026-12-01 1\n")        # the per-host cap ledger
        put(runs / (RUN_A + ".lock"), b"")
        put(runs / "notes" / "summary.json", b"{}")              # summary present, name does not match
        self.reg = registry(row("run-evidence", path="runs", children=CHILDREN))

    def test_only_finished_run_folders_travel(self):
        self.send(self.reg, "run-evidence", apply=True)
        target = self.dst.home / "runs"
        self.assertEqual(sorted(p.name for p in target.iterdir()), [RUN_A, RUN_B])
        self.assertTrue((target / RUN_A / "screen.txt").is_file())

    def test_the_cap_ledger_and_locks_never_travel_even_to_a_fresh_host(self):
        self.send(self.reg, "run-evidence", apply=True)
        target = self.dst.home / "runs"
        self.assertFalse((target / "live-runs.ledger").exists())
        self.assertFalse((target / (RUN_A + ".lock")).exists())
        self.assertFalse((target / RUN_OPEN).exists())


class Links(Base):
    def test_a_symlinked_root_or_ancestor_refuses(self):
        real = self.src.home / "real"
        put(real / "cargo" / "a.txt")
        os.symlink(real / "cargo", self.src.home / "cargo")
        self.assertRefused("LINK", self.plan, registry(row(path="cargo")))
        os.symlink(real, self.src.home / "up")
        self.assertRefused("LINK", self.plan, registry(row(path="up/cargo")))

    def test_listed_link_targets_travel_as_links_and_are_never_followed(self):
        run = self.src.home / "runs" / RUN_A
        put(run / "summary.json", b"{}")
        mkdirs(run / "home" / "bin")
        for index, target in enumerate(SANDBOX_LINKS):
            os.symlink(target, run / "home" / "bin" / f"codex{index}")
        self.send(registry(row(path="runs", children=CHILDREN, link_targets=SANDBOX_LINKS)), apply=True)
        for index, target in enumerate(SANDBOX_LINKS):
            copied = self.dst.home / "runs" / RUN_A / "home" / "bin" / f"codex{index}"
            self.assertTrue(copied.is_symlink())
            self.assertEqual(os.readlink(copied), target)

    def test_an_unlisted_link_refuses(self):
        put(self.src.home / "cargo" / "a.txt")
        os.symlink("/etc/passwd", self.src.home / "cargo" / "b")
        self.assertRefused("LINK", self.plan, registry(row(link_targets=SANDBOX_LINKS)))

    def test_a_link_into_a_login_file_refuses_without_being_followed(self):
        put(self.src.home / "cargo" / "a.txt")
        secret = put(self.src.home / ".codex" / "auth.json", b"{}")
        os.symlink(str(secret), self.src.home / "cargo" / "auth-link")
        self.assertRefused("DENIED", self.plan, registry(row(link_targets=[str(secret)])))

    def test_a_hardlinked_file_refuses(self):
        put(self.src.home / "cargo" / "a.txt")
        os.link(self.src.home / "cargo" / "a.txt", self.src.home / "elsewhere")
        self.assertRefused("MODE", self.plan, registry(row()))


class Modes(Base):
    def test_open_modes_refuse(self):
        cases = {"file 0644": (0o644, None), "file 0640": (0o640, None), "dir 0755": (None, 0o755)}
        for name, (file_mode, dir_mode) in cases.items():
            with self.subTest(name):
                folder = "cargo-" + name.replace(" ", "")
                put(self.src.home / folder / "a.txt", mode=file_mode or 0o600)
                if dir_mode:
                    os.chmod(self.src.home / folder, dir_mode)
                self.assertRefused("MODE", self.plan, registry(row(path=folder)))

    def test_modes_and_times_are_kept_on_the_target(self):
        put(self.src.home / "cargo" / "data.txt", mode=0o600, mtime=MTIME)
        put(self.src.home / "cargo" / "sub" / "run.sh", b"#!/bin/sh\n", mode=0o700, mtime=MTIME - 60)
        self.send(registry(row()), apply=True)
        target = self.dst.home / "cargo"
        self.assertEqual(os.stat(target / "data.txt").st_mode & 0o7777, 0o600)
        self.assertEqual(os.stat(target / "sub" / "run.sh").st_mode & 0o7777, 0o700)
        self.assertEqual(os.stat(target / "sub").st_mode & 0o7777, 0o700)
        self.assertEqual(int(os.stat(target / "data.txt").st_mtime), MTIME)
        self.assertEqual(int(os.stat(target / "sub" / "run.sh").st_mtime), MTIME - 60)
        self.assertEqual((target / "data.txt").read_bytes(), CANARY)


class ProjectCargo(Base):
    def reg(self, path="private/notes"):
        return registry(row(base="project", path=path))

    def test_ignored_untracked_project_cargo_travels(self):
        put(self.src.project / "private" / "notes" / "a.md")
        self.send(self.reg(), apply=True)
        self.assertTrue((self.dst.project / "private" / "notes" / "a.md").is_file())

    def test_tracked_cargo_refuses(self):
        put(self.src.project / "private" / "notes" / "a.md")
        git(self.src.project, "add", "-f", "private/notes/a.md")
        self.assertRefused("TRACKED", self.plan, self.reg())

    def test_untracked_but_not_ignored_cargo_refuses(self):
        put(self.src.project / "open" / "a.md")
        self.assertRefused("NOT_IGNORED", self.plan, self.reg("open"))

    def test_the_target_must_ignore_it_too(self):
        put(self.src.project / "private" / "notes" / "a.md")
        (self.dst.project / ".gitignore").write_text("")
        packet = pc.encode_transfer(self.plan(self.reg()), apply=True)
        before = snapshot(self.dst.home)
        self.assertRefused("NOT_IGNORED", pc.receive_transfer, packet, self.reg(), self.dst)
        self.assertEqual(snapshot(self.dst.home), before)


class DryRunAndApply(Base):
    def setUp(self):
        super().setUp()
        put(self.src.home / "cargo" / "a.txt")
        put(self.src.home / "cargo" / "b" / "c.txt", OTHER)
        self.reg = registry(row())

    def test_dry_run_is_the_default_and_writes_nothing(self):
        before = snapshot(self.dst.home)
        result = self.send(self.reg)
        self.assertEqual(snapshot(self.dst.home), before)
        self.assertNoContents(result)

    def test_only_the_apply_packet_carries_private_bytes(self):
        plan = self.plan(self.reg)
        dry = pc.encode_transfer(plan)
        self.assertNotIn(CANARY, dry)
        self.assertNotIn(OTHER, dry)
        wet = pc.encode_transfer(plan, apply=True)
        self.assertIn(CANARY, wet)
        self.assertIn(OTHER, wet)

    def test_a_file_that_appears_during_publication_is_never_overwritten(self):
        real_publish = pc._publish_file
        racer = self.dst.home / "cargo" / "a.txt"

        def race(parent, name, node, content):
            if name == "a.txt" and not racer.exists():
                put(racer, b"written by someone else meanwhile\n")
            return real_publish(parent, name, node, content)

        with mock.patch.object(pc, "_publish_file", side_effect=race):
            self.assertRefused("CONFLICT", self.send, self.reg, apply=True)
        self.assertEqual(racer.read_bytes(), b"written by someone else meanwhile\n")

    def test_apply_creates_missing_files(self):
        result = self.send(self.reg, apply=True)
        self.assertEqual((self.dst.home / "cargo" / "a.txt").read_bytes(), CANARY)
        self.assertEqual((self.dst.home / "cargo" / "b" / "c.txt").read_bytes(), OTHER)
        self.assertNoContents(result)

    def test_a_second_apply_skips_identical_files(self):
        self.send(self.reg, apply=True)
        before = snapshot(self.dst.home)
        result = self.send(self.reg, apply=True)
        self.assertEqual(snapshot(self.dst.home), before)
        self.assertNoContents(result)

    def test_a_differing_file_stops_everything_whatever_its_age(self):
        for name, mtime in (("older", MTIME - 3600), ("newer", MTIME + 3600), ("same time", MTIME)):
            with self.subTest(name):
                put(self.dst.home / "cargo" / "b" / "c.txt", b"the target's own bytes\n", mtime=mtime)
                for leftover in (self.dst.home / "cargo" / "a.txt",):
                    if leftover.exists():
                        leftover.unlink()
                before = snapshot(self.dst.home)
                self.assertRefused("CONFLICT", self.send, self.reg, apply=True)
                self.assertEqual(snapshot(self.dst.home), before, "validation is complete before any write")

    def test_same_size_and_time_but_other_bytes_is_a_conflict(self):
        twin = bytes(b ^ 1 for b in OTHER)                       # same length, every byte differs
        put(self.dst.home / "cargo" / "b" / "c.txt", twin, mtime=MTIME)
        before = snapshot(self.dst.home)
        self.assertRefused("CONFLICT", self.send, self.reg, apply=True)
        self.assertEqual(snapshot(self.dst.home), before)

    def test_the_plan_is_a_snapshot_taken_when_it_was_built(self):
        plan = self.plan(self.reg)
        put(self.src.home / "cargo" / "a.txt", b"changed after the plan\n", mtime=MTIME + 5)
        pc.receive_transfer(pc.encode_transfer(plan, apply=True), self.reg, self.dst)
        self.assertEqual((self.dst.home / "cargo" / "a.txt").read_bytes(), CANARY)
        self.assertEqual(int(os.stat(self.dst.home / "cargo" / "a.txt").st_mtime), MTIME)


class Protocol(Base):
    def setUp(self):
        super().setUp()
        put(self.src.home / "cargo" / "a.txt")
        self.reg = registry(row())
        self.packet = pc.encode_transfer(self.plan(self.reg), apply=True)

    def test_a_damaged_packet_writes_nothing(self):
        cases = {
            "empty": b"",
            "truncated": self.packet[: len(self.packet) // 2],
            "one byte short": self.packet[:-1],
            "garbage": b"\x00" * 64,
            "trailing bytes": self.packet + b"x",
        }
        for name, packet in cases.items():
            with self.subTest(name):
                before = snapshot(self.dst.home)
                self.assertRefused("PROTOCOL", pc.receive_transfer, packet, self.reg, self.dst)
                self.assertEqual(snapshot(self.dst.home), before)

    def test_a_receiver_with_another_registry_refuses(self):
        other = registry(row(), row("second", path="other"))
        self.assertRefused("PROTOCOL", pc.receive_transfer, self.packet, other, self.dst)
        self.assertFalse((self.dst.home / "cargo").exists())

    def test_refusals_carry_no_bytes_and_no_hash(self):
        damaged = self.packet[:-1]
        try:
            pc.receive_transfer(damaged, self.reg, self.dst)
        except pc.Refused as refused:
            self.assertNoContents(str(refused), repr(refused), refused.args)
        else:
            self.fail("a damaged packet must refuse")


class Output(Base):
    def test_plan_and_result_carry_names_sizes_and_counts_only(self):
        put(self.src.home / "cargo" / "a.txt")
        reg = registry(row())
        result = self.send(reg, apply=True)
        self.assertNoContents(result)
        self.assertIn("a.txt", json.dumps(result, default=str))


class Limits(Base):
    def test_too_many_nodes_refuse(self):
        for index in range(4):
            put(self.src.home / "cargo" / f"f{index}.txt")
        with mock.patch.object(pc, "MAX_NODES", 3):
            self.assertRefused("LIMIT", self.plan, registry(row()))

    def test_the_node_count_is_counted_across_folders(self):
        for index in range(3):
            put(self.src.home / "cargo" / f"d{index}" / "f.txt")   # no folder holds more than 3 entries
        with mock.patch.object(pc, "MAX_NODES", 4):
            self.assertRefused("LIMIT", self.plan, registry(row()))

    def test_too_many_bytes_refuse(self):
        put(self.src.home / "cargo" / "a.txt", b"x" * 64)
        put(self.src.home / "cargo" / "b.txt", b"y" * 64)
        with mock.patch.object(pc, "MAX_BYTES", 100):
            self.assertRefused("LIMIT", self.plan, registry(row()))

    def test_a_manifest_over_its_limit_refuses(self):
        for index in range(20):
            put(self.src.home / "cargo" / f"file-with-a-long-name-{index:02d}.txt")
        plan = self.plan(registry(row()))
        with mock.patch.object(pc, "MAX_MANIFEST", 512):
            self.assertRefused("LIMIT", pc.encode_transfer, plan)


class SshArgv(Base):
    def test_batch_mode_strict_host_keys_and_no_payload_path(self):
        reg = registry(row(path="cargo-name-that-must-not-appear"))
        argv = pc.ssh_argv(reg, "office", REG_NAME, ENGINE_REL)
        self.assertEqual(argv[0], "ssh")
        joined = " ".join(argv)
        self.assertIn("BatchMode=yes", argv)
        self.assertIn("StrictHostKeyChecking=yes", argv)
        self.assertEqual(argv[argv.index("--") + 1], "office")
        self.assertEqual(argv[-1], f"python3 {ENGINE_REL} --receive --project proj --registry {REG_NAME}")
        self.assertNotIn("cargo-name-that-must-not-appear", joined)

    def test_unknown_host_refuses(self):
        self.assertRefused("HOST", pc.ssh_argv, registry(row()), "monitor", REG_NAME, ENGINE_REL)


class Transfer(Base):
    """`transfer` through a fake runner that plays the far end with the engine's own `main` (`--probe`, `--receive`)."""

    def setUp(self):
        super().setUp()
        put(self.src.home / "cargo" / "a.txt")
        self.reg = registry(row())
        self.publish(self.reg)
        self.calls = []

    def identity(self, host="office", reg=None):
        return {"host": host, "registry": digest(reg or self.reg), "engine": hashlib.sha256(ENGINE.read_bytes()).hexdigest()}

    def transfer(self, apply=False, runner=None):
        return pc.transfer(self.plan(self.reg), self.reg, REG_NAME, ENGINE_REL, apply=apply, runner=runner or self.far_end)

    def test_the_default_is_a_dry_run(self):
        before = snapshot(self.dst.home)
        report = self.transfer()
        self.assertEqual(snapshot(self.dst.home), before)
        self.assertEqual(report["counts"]["created"], 0)
        self.assertEqual(self.calls, ["--probe", "--receive"])
        self.assertNoContents(report)

    def test_apply_creates_through_the_runner(self):
        report = self.transfer(apply=True)
        self.assertEqual((self.dst.home / "cargo" / "a.txt").read_bytes(), CANARY)
        self.assertGreater(report["counts"]["created"], 0)
        self.assertNoContents(report)

    def test_a_far_end_that_is_not_the_named_host_or_build_gets_nothing(self):
        cases = {
            "another host": self.identity(host="monitor"),
            "another registry": self.identity(reg=registry(row(), row("second", path="other"))),
            "another engine": dict(self.identity(), engine="0" * 64),
        }
        for name, answer in cases.items():
            with self.subTest(name):
                self.calls.clear()
                before = snapshot(self.dst.home)

                def runner(argv, **kwargs):
                    return self.far_end(argv, probe=answer, **kwargs)

                self.assertRefused("HOST", self.transfer, apply=True, runner=runner)
                self.assertEqual(self.calls, ["--probe"], "nothing is sent after a wrong probe")
                self.assertEqual(snapshot(self.dst.home), before)

    def test_a_refusal_at_the_far_end_comes_back_as_its_code(self):
        put(self.dst.home / "cargo" / "a.txt", b"the target's own bytes\n")
        self.assertRefused("CONFLICT", self.transfer, apply=True)

    def test_transport_failures_carry_no_raw_output(self):
        leak = CANARY.decode().strip()

        def after_probe(respond):
            def runner(argv, **kwargs):
                if mode_of(argv) == "--probe":
                    return self.far_end(argv, **kwargs)
                return respond(argv)
            return runner

        def raises(argv):
            raise OSError(leak)

        def noisy(argv):
            return subprocess.CompletedProcess(argv, 255, b"", ("ssh: " + leak).encode())

        def garbage(argv):
            return subprocess.CompletedProcess(argv, 0, leak.encode(), b"")

        def wrong_names(argv):
            report = {"names": [{"name": "other", "size": 1}],
                      "counts": {"nodes": 1, "bytes": 1, "existing": 0, "created": 0}}
            return subprocess.CompletedProcess(argv, 0, json.dumps(report).encode(), b"")

        def probe_fails(argv, **kwargs):
            raise OSError(leak)

        runners = {name: after_probe(fn) for name, fn in
                   (("raises", raises), ("noisy", noisy), ("garbage", garbage), ("wrong names", wrong_names))}
        runners["probe fails"] = probe_fails
        for name, runner in runners.items():
            with self.subTest(name):
                refused = self.assertRefused("TRANSPORT", self.transfer, runner=runner)
                self.assertNoContents(str(refused), repr(refused))


class Cli(Base):
    """The real CLI as a subprocess, only where it touches nothing: no identity check, no cargo, no SSH.
    stdin is never a terminal and HOME is bogus, so a stray identity check would fail at once."""

    def cli(self, *args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", HOME=NO_HOME)
        done = subprocess.run([sys.executable, str(ENGINE), *map(str, args)], stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=30, env=env)
        return done.returncode, json.loads(done.stdout)

    def setUp(self):
        super().setUp()
        self.reg = registry(row(), row("pending", approved_by=None), vault_row(approved_by=None))
        self.path = self.publish(self.reg, self.src)

    def test_list_shows_rows_their_approval_and_operator_only(self):
        code, out = self.cli("--list", "--registry", self.path)
        self.assertEqual(code, 0)
        self.assertEqual(out["names"], [{"name": "cargo", "approved": True, "operator_only": False},
                                        {"name": "pending", "approved": False, "operator_only": False},
                                        {"name": "vault", "approved": False, "operator_only": True}])

    def test_an_unapproved_row_refuses_before_identity_or_cargo(self):
        for entry in ("pending", "vault"):
            with self.subTest(entry=entry):
                self.assertEqual(self.cli("--registry", self.path, "--to", "office", "--entry", entry),
                                 (1, {"error": "UNAPPROVED"}))

    def test_mixed_modes_refuse(self):
        r = ("--registry", self.path)
        self.assertEqual(self.cli("--list", *r, "--to", "office"), (1, {"error": "REGISTRY"}))
        self.assertEqual(self.cli("--receive", *r, "--to", "office"), (1, {"error": "PROTOCOL"}))
        self.assertEqual(self.cli("--probe", *r, "--to", "office"), (1, {"error": "PROTOCOL"}))
        self.assertEqual(self.cli("--list", *r, "--probe"), (1, {"error": "REGISTRY"}))
        self.assertEqual(self.cli("--list", *r, "--project", "proj"), (1, {"error": "REGISTRY"}))
        self.assertEqual(self.cli(*r, "--project", "proj", "--to", "office", "--entry", "cargo"), (1, {"error": "REGISTRY"}))
        self.assertEqual(self.cli("--probe", "--receive", "--project", "proj", *r), (1, {"error": "PROTOCOL"}))


class Static(unittest.TestCase):
    """Replace base StaticEntries (nablarva's skill entries and shipped registry.json have no subject here)."""

    def test_the_engine_holds_no_project_layout(self):
        text = ENGINE.read_text(encoding="utf-8")
        self.assertNotIn("registry.json", text)
        self.assertNotIn("toolbox/private-copy", text)
        self.assertNotIn("with_name(", text)

    def test_the_readme_codes_table_matches_the_engine(self):
        text = (TOOL / "README.md").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r"^\| `([A-Z_]+)` \|", text, re.M)), pc.CODES)

    def test_every_readme_sender_command_names_a_registry(self):
        lines = [line for line in (TOOL / "README.md").read_text(encoding="utf-8").splitlines()
                 if line.startswith("python3 ") and "private_copy.py" in line]
        self.assertTrue(lines)
        for line in lines:
            self.assertIn("--registry ", line)


# --- C1: a registry per project -----------------------------------------------------------------------------------

class RegistryFile(Base):
    def setUp(self):
        super().setUp()
        put(self.src.home / "cargo" / "a.txt")
        self.reg = registry(row())

    def test_registry_is_required(self):
        for args in (["--list"], ["--to", "office", "--entry", "cargo"], ["--to", "office", "--entry", "cargo", "--apply"]):
            with self.subTest(args=args):
                code, out, native = run_main(args)
                self.assertEqual((code, out), (1, {"error": "REGISTRY"}))
                native.assert_not_called()

    def test_the_file_is_read_safely(self):
        path = self.publish(self.reg, self.src)
        self.assertEqual(pc.load_registry(path), self.reg)
        self.assertRefused("REGISTRY", pc.load_registry, self.src.project / "missing.json")
        self.assertRefused("REGISTRY", pc.load_registry, self.src.project)
        os.symlink(path, self.src.project / "link.json")
        self.assertRefused("LINK", pc.load_registry, self.src.project / "link.json")
        os.symlink(self.src.project, self.src.home / "proj-link")
        self.assertRefused("LINK", pc.load_registry, self.src.home / "proj-link" / REG_NAME)
        self.assertRefused("PATH", pc.load_registry, self.src.project / ".." / "proj" / REG_NAME)
        with mock.patch.object(pc, "MAX_MANIFEST", 16):
            self.assertRefused("LIMIT", pc.load_registry, path)
        (self.src.project / "bad.json").write_text(json.dumps(dict(self.reg, version=2)))
        self.assertRefused("REGISTRY", pc.load_registry, self.src.project / "bad.json")

    def test_registry_rel_is_relative_to_the_native_project(self):
        self.assertEqual(pc.registry_rel(self.src.project / REG_NAME, self.src), REG_NAME)
        self.assertEqual(pc.registry_rel(self.src.project / "a" / "b.json", self.src), "a/b.json")

    def test_a_registry_outside_the_native_project_refuses(self):
        for path in (self.src.home / REG_NAME, self.dst.project / REG_NAME, self.src.project,
                     Path(self._tmp.name) / REG_NAME):
            with self.subTest(path=str(path)):
                self.assertRefused("REGISTRY", pc.registry_rel, path, self.src)

    def test_the_cli_refuses_an_outside_registry_after_identity_and_before_cargo(self):
        outside = self.src.home / REG_NAME
        outside.write_text(json.dumps(self.reg))
        with mock.patch.object(pc, "build_plan", side_effect=AssertionError("cargo I/O")) as plan:
            code, out, native = run_main(["--registry", outside, "--to", "office", "--entry", "cargo"], endpoint=self.src)
        self.assertEqual((code, out), (1, {"error": "REGISTRY"}))
        native.assert_called_once()
        plan.assert_not_called()

    def test_remote_relative_paths_refuse_dotdot_absolute_and_glob(self):
        for bad in ("../r.json", "/r.json", "r*.json", "a/../r.json", "~/r.json", "r?.json", ""):
            with self.subTest(registry_rel=bad):
                self.assertRefused("PATH", pc.ssh_argv, self.reg, "office", bad, ENGINE_REL)
        for bad in ("../proj", "/abs/proj", "pr*j", "proj/..", "~"):
            with self.subTest(project=bad):
                hosts = {"home": {"ssh": "h", "project": "proj"}, "office": {"ssh": "o", "project": bad}}
                self.assertRefused("REGISTRY", pc.ssh_argv, registry(row(), hosts=hosts), "office", REG_NAME, ENGINE_REL)

    def test_the_receiver_refuses_bad_project_or_registry_paths_before_identity(self):
        self.publish(self.reg)
        cases = [("../proj", REG_NAME), ("/abs/proj", REG_NAME), ("pr*j", REG_NAME), ("proj/..", REG_NAME),
                 ("proj", "../r.json"), ("proj", "/r.json"), ("proj", "r*.json"), ("proj", "a/./r.json")]
        for mode in ("--probe", "--receive"):
            for project, reg in cases:
                with self.subTest(mode=mode, project=project, registry=reg):
                    code, out, native = run_main([mode, "--project", project, "--registry", reg], home=self.dst.home)
                    self.assertEqual((code, out), (1, {"error": "PATH"}))
                    native.assert_not_called()
        code, out, native = run_main(["--probe", "--project", ".claude", "--registry", REG_NAME], home=self.dst.home)
        self.assertEqual((code, out), (1, {"error": "DENIED"}))
        native.assert_not_called()

    def test_the_receiver_loads_project_rel_plus_registry_rel(self):
        mkdirs(self.dst.project / "sub")
        (self.dst.project / "sub" / "reg.json").write_text(json.dumps(self.reg))
        code, out, _ = run_main(["--probe", "--project", "proj", "--registry", "sub/reg.json"],
                                home=self.dst.home, endpoint=self.dst)
        self.assertEqual(code, 0)
        self.assertEqual(out, {"host": "office", "registry": digest(self.reg),
                               "engine": hashlib.sha256(ENGINE.read_bytes()).hexdigest()})
        code, out, native = run_main(["--probe", "--project", "proj", "--registry", REG_NAME], home=self.dst.home)
        self.assertEqual((code, out), (1, {"error": "REGISTRY"}), "no file at project_rel/registry_rel")
        native.assert_not_called()

    def test_the_receiver_refuses_when_its_native_project_is_not_project_rel(self):
        self.publish(self.reg)
        elsewhere = pc.Endpoint("office", self.dst.home, self.dst.home / "other")
        code, out, _ = run_main(["--probe", "--project", "proj", "--registry", REG_NAME],
                                home=self.dst.home, endpoint=elsewhere)
        self.assertEqual((code, out), (1, {"error": "HOST"}))

    def test_the_receiver_refuses_on_a_registry_digest_mismatch(self):
        self.publish(self.reg, self.src)
        self.publish(registry(row(), row("second", path="other")), self.dst)
        self.calls = []
        before = snapshot(self.dst.home)
        plan = self.plan(self.reg)
        self.assertRefused("HOST", pc.transfer, plan, self.reg, REG_NAME, ENGINE_REL, apply=True, runner=self.far_end)
        self.assertEqual(self.calls, ["--probe"])
        packet = pc.encode_transfer(plan, apply=True)
        code, out, _ = run_main(["--receive", "--project", "proj", "--registry", REG_NAME],
                                home=self.dst.home, endpoint=self.dst, stdin=packet)
        self.assertEqual((code, out), (1, {"error": "PROTOCOL"}))
        self.assertEqual(snapshot(self.dst.home), before)


# --- C2: the receiver's engine path is derived ----------------------------------------------------------------------

class EngineRel(Base):
    def test_engine_rel_is_this_file_relative_to_the_account_home(self):
        self.assertEqual(pc.engine_rel(ENGINE.parent.parent), f"{ENGINE.parent.name}/{ENGINE.name}")
        self.assertEqual(pc.engine_rel(ENGINE.parent), ENGINE.name)

    def test_an_engine_outside_the_home_refuses(self):
        for home in (self.src.home, ENGINE, Path("relative/home")):
            with self.subTest(home=str(home)):
                self.assertRefused("PATH", pc.engine_rel, home)

    def test_the_cli_refuses_an_engine_outside_home_before_cargo(self):
        path = self.publish(registry(row()), self.src)
        with mock.patch.object(pc, "build_plan", side_effect=AssertionError("cargo I/O")) as plan:
            code, out, _ = run_main(["--registry", path, "--to", "office", "--entry", "cargo"], endpoint=self.src)
        self.assertEqual((code, out), (1, {"error": "PATH"}))
        plan.assert_not_called()

    def test_the_argv_runs_the_derived_engine_and_carries_no_payload_path(self):
        derived = pc.engine_rel(ENGINE.parent.parent)
        reg = registry(row(path="cargo-name-that-must-not-appear"))
        for mode, argv in (("--receive", pc.ssh_argv(reg, "office", REG_NAME, derived)),
                           ("--probe", pc._ssh(reg, "office", "--probe", REG_NAME, derived))):
            with self.subTest(mode=mode):
                self.assertEqual(shlex.split(argv[-1]),
                                 ["python3", derived, mode, "--project", "proj", "--registry", REG_NAME])
                self.assertNotIn("cargo-name-that-must-not-appear", " ".join(argv))

    def test_an_engine_or_registry_path_inside_a_denied_tree_refuses(self):
        reg = registry(row())
        for engine in (".codex/private_copy.py", "x/.git/private_copy.py", ".majkee/private_copy.py"):
            with self.subTest(engine=engine):
                self.assertRefused("DENIED", pc.ssh_argv, reg, "office", REG_NAME, engine)
        self.assertRefused("DENIED", pc.ssh_argv, reg, "office", ".hlm/r.json", ENGINE_REL)


# --- C3: operator-only rows and the .majkee lift ---------------------------------------------------------------------

class OperatorRegistry(Base):
    def test_hlm_or_git_in_a_row_path_is_a_registry_error_even_for_operator_rows(self):
        for path in (".hlm", "a/.hlm", ".git", "a/.git/b", ".majkee/.hlm", ".majkee/.git"):
            for operator in (False, True):
                with self.subTest(path=path, operator_only=operator):
                    self.assertRefused("REGISTRY", self.plan, registry(row(path=path, operator_only=operator)),
                                       operator_confirmed=True)

    def test_a_majkee_row_needs_operator_only(self):
        for extra in ({}, {"operator_only": False}):
            for path in (".majkee", "notes/.majkee/x"):
                with self.subTest(path=path, extra=extra):
                    self.assertRefused("REGISTRY", self.plan, registry(row(base="project", path=path, **extra)),
                                       operator_confirmed=True)


class OperatorGate(Base):
    def setUp(self):
        super().setUp()
        self.reg = registry(vault_row())   # approved, operator-only; its root does not even exist yet

    def test_build_plan_refuses_without_confirmation_before_any_io(self):
        with mock.patch.object(pc, "_stat", side_effect=AssertionError("cargo I/O")), \
                mock.patch.object(pc, "_ignored", side_effect=AssertionError("git I/O")):
            self.assertRefused("OPERATOR", self.plan, self.reg, "vault")
            self.assertRefused("OPERATOR", self.plan, self.reg, "vault", operator_confirmed="yes")
        self.assertRefused("PATH", self.plan, self.reg, "vault", operator_confirmed=True)   # confirmed: root missing

    def test_an_unapproved_operator_row_is_unapproved_first(self):
        self.assertRefused("UNAPPROVED", self.plan, registry(vault_row(approved_by=None)), "vault")

    def test_the_cli_refuses_without_a_terminal_before_identity_or_cargo(self):
        path = self.publish(self.reg, self.src)
        confirm = mock.Mock(return_value=True)
        for apply in ([], ["--apply"]):
            with self.subTest(apply=apply), mock.patch.object(pc, "confirm_operator", confirm), \
                    mock.patch.object(pc, "build_plan", side_effect=AssertionError("cargo I/O")):
                code, out, native = run_main(["--registry", path, "--to", "office", "--entry", "vault", *apply], tty=False)
                self.assertEqual((code, out), (1, {"error": "OPERATOR"}))
                native.assert_not_called()
        confirm.assert_not_called()

    def test_the_cli_refuses_a_wrong_answer_before_identity_or_cargo(self):
        path = self.publish(self.reg, self.src)
        self.assertIs(pc.confirm_operator, pc._ask_operator, "the default asks on the terminal")
        for answer in ("", "vaul", "vault ", " vault", "VAULT", "yes"):
            with self.subTest(answer=answer):
                patches = [mock.patch.object(pc, "build_plan", side_effect=AssertionError("cargo I/O")),
                           mock.patch.object(pc.sys, "stderr", io.StringIO())]
                code, out, native = run_main(["--registry", path, "--to", "office", "--entry", "vault"],
                                             tty=True, line=answer + "\n", extra=patches)
                self.assertEqual((code, out), (1, {"error": "OPERATOR"}))
                native.assert_not_called()

    def test_the_default_confirmation_prompts_on_stderr_and_wants_the_exact_id(self):
        for line, expected in (("vault\n", True), ("vault", True), ("vault\n\n", True), ("vaultx\n", False),
                               (" vault\n", False), ("vault\r\n", False), ("", False)):
            with self.subTest(line=line):
                err = io.StringIO()
                with mock.patch.object(pc.sys, "stdin", FakeStdin(tty=True, line=line)), \
                        mock.patch.object(pc.sys, "stderr", err), contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertIs(pc._ask_operator("vault"), expected)
                self.assertEqual(err.getvalue(), "operator-only row 'vault': type the row id to continue: ")
                self.assertEqual(out.getvalue(), "", "the prompt never goes to stdout")

    def test_the_real_cli_with_non_tty_stdin_refuses_with_operator(self):
        path = self.publish(self.reg, self.src)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", HOME=NO_HOME)   # identity would say HOST, not OPERATOR
        for name, stdin in (("devnull", subprocess.DEVNULL), ("pipe", subprocess.PIPE)):
            with self.subTest(stdin=name):
                done = subprocess.run([sys.executable, str(ENGINE), "--registry", str(path), "--to", "office",
                                       "--entry", "vault"], stdin=stdin,
                                      capture_output=True, text=True, timeout=30, env=env)
                self.assertEqual((done.returncode, json.loads(done.stdout)), (1, {"error": "OPERATOR"}))
                self.assertNotIn("type the row id", done.stderr, "no prompt without a terminal")


class MajkeeVault(Base):
    """A synthetic, Git-ignored, untracked `.majkee` tree in the synthetic projects. Never the real vault."""

    def setUp(self):
        super().setUp()
        self.vault = self.src.project / ".majkee"
        put(self.vault / "notes" / "a.md")
        put(self.vault / "helpers" / "tmux-session-window-pane" / "HELP.md", OTHER)
        self.reg = registry(vault_row())
        self.calls = []

    def test_confirmed_plan_and_fake_transfer_carry_the_tree(self):
        self.publish(self.reg)
        plan = self.plan(self.reg, "vault", operator_confirmed=True)
        before = snapshot(self.dst.home)
        dry = pc.transfer(plan, self.reg, REG_NAME, ENGINE_REL, runner=self.far_end)
        self.assertEqual(snapshot(self.dst.home), before)
        self.assertEqual(self.calls, ["--probe", "--receive"])
        wet = pc.transfer(plan, self.reg, REG_NAME, ENGINE_REL, apply=True, runner=self.far_end)
        target = self.dst.project / ".majkee"
        self.assertEqual((target / "notes" / "a.md").read_bytes(), CANARY)
        self.assertEqual((target / "helpers" / "tmux-session-window-pane" / "HELP.md").read_bytes(), OTHER)
        self.assertEqual(os.stat(target).st_mode & 0o7777, 0o700)
        self.assertNoContents(dry, wet)

    def test_the_cli_runs_a_confirmed_row_end_to_end(self):
        path = self.publish(self.reg)
        real_transfer = pc.transfer

        def through_fake_ssh(plan, reg, relative, engine, *, apply=False):
            return real_transfer(plan, reg, relative, engine, apply=apply, runner=self.far_end)

        patches = [mock.patch.object(pc, "confirm_operator", mock.Mock(return_value=True)),
                   mock.patch.object(pc, "engine_rel", mock.Mock(return_value=ENGINE_REL)),
                   mock.patch.object(pc, "transfer", side_effect=through_fake_ssh)]
        code, out, native = run_main(["--registry", path, "--to", "office", "--entry", "vault", "--apply"],
                                     endpoint=self.src, tty=True, extra=patches)
        self.assertEqual(code, 0)
        self.assertEqual(out["counts"]["created"], len(out["names"]))
        self.assertTrue((self.dst.project / ".majkee" / "notes" / "a.md").is_file())
        self.assertEqual(self.calls, ["--probe", "--receive"])
        self.assertNoContents(out)

    def test_a_non_operator_row_whose_tree_holds_a_majkee_folder_is_denied(self):
        put(self.src.project / "private" / "notes" / ".majkee" / "x.md")
        put(self.src.project / "private" / "notes" / "ok.md")
        self.assertRefused("DENIED", self.plan, registry(row(base="project", path="private/notes")))
        put(self.src.home / "cargo" / ".majkee" / "x.md")
        self.assertRefused("DENIED", self.plan, registry(row()))

    def test_hlm_inside_the_lifted_tree_is_denied(self):
        put(self.vault / "notes" / ".hlm" / "x.md")
        self.assertRefused("DENIED", self.plan, self.reg, "vault", operator_confirmed=True)

    def test_git_or_a_second_majkee_below_the_lifted_root_is_denied(self):
        for inner in (".git", ".majkee"):
            with self.subTest(inner=inner):
                put(self.vault / "deep" / inner / "x.md")
                self.assertRefused("DENIED", self.plan, self.reg, "vault", operator_confirmed=True)
                (self.vault / "deep" / inner / "x.md").unlink()
                (self.vault / "deep" / inner).rmdir()

    def test_credential_like_names_inside_the_vault_are_denied(self):
        for name in ("auth.json", ".credentials.json", "id_ed25519", "deploy.pem", "oauth-cache.txt"):
            with self.subTest(name=name):
                secret = put(self.vault / "keys" / name, b"{}")
                self.assertRefused("DENIED", self.plan, self.reg, "vault", operator_confirmed=True)
                secret.unlink()

    def test_a_tracked_vault_is_refused(self):
        git(self.src.project, "add", "-f", ".majkee/notes/a.md")
        self.assertRefused("TRACKED", self.plan, self.reg, "vault", operator_confirmed=True)

    def test_the_target_must_ignore_the_vault_too(self):
        (self.dst.project / ".gitignore").write_text("private/\n")
        packet = pc.encode_transfer(self.plan(self.reg, "vault", operator_confirmed=True), apply=True)
        before = snapshot(self.dst.home)
        self.assertRefused("NOT_IGNORED", pc.receive_transfer, packet, self.reg, self.dst)
        self.assertEqual(snapshot(self.dst.home), before)

    def test_a_link_whose_target_is_inside_a_vault_is_denied(self):
        target = str(self.vault / "notes" / "a.md")
        os.symlink(target, self.vault / "notes" / "alias")
        self.assertRefused("DENIED", self.plan, registry(vault_row(link_targets=[target])), "vault",
                           operator_confirmed=True)
        os.unlink(self.vault / "notes" / "alias")
        put(self.src.home / "cargo" / "a.txt")
        os.symlink(target, self.src.home / "cargo" / "alias")
        self.assertRefused("DENIED", self.plan, registry(row(link_targets=[target])))

    def test_the_receiver_applies_the_same_lift_and_rechecks_every_node(self):
        plan = self.plan(self.reg, "vault", operator_confirmed=True)
        before = snapshot(self.dst.home)
        for name in (".hlm", ".git", ".majkee", "auth.json"):
            with self.subTest(name=name):
                forged = dict(plan, nodes=plan["nodes"] + [{"path": "notes/" + name, "kind": "dir", "size": 0,
                                                            "mode": 0o700, "mtime_ns": MTIME * 10**9}])
                self.assertRefused("DENIED", pc.receive_transfer, pc.encode_transfer(forged), self.reg, self.dst)
        self.assertEqual(snapshot(self.dst.home), before)
        report = pc.receive_transfer(pc.encode_transfer(plan, apply=True), self.reg, self.dst)
        self.assertEqual(report["counts"]["created"], len(plan["nodes"]))

    def test_a_vault_row_under_home_base_lifts_only_its_own_components(self):
        put(self.src.home / "box" / ".majkee" / "a.md")
        reg = registry(row("home-vault", path="box/.majkee", operator_only=True))
        self.assertEqual(self.send(reg, "home-vault", apply=True, operator_confirmed=True)["counts"]["nodes"], 2)
        self.assertTrue((self.dst.home / "box" / ".majkee" / "a.md").is_file())

    def test_protected_home_folders_stay_denied_for_an_operator_row(self):
        for parent in (".claude", ".codex", ".ssh", ".local/share/nablarva/sandbox-home"):
            with self.subTest(parent=parent):
                put(self.src.home / parent / ".majkee" / "a.md")
                reg = registry(row("guarded", path=parent + "/.majkee", operator_only=True))
                self.assertRefused("DENIED", self.plan, reg, "guarded", operator_confirmed=True)


# --- F1 (RETURN 102): a double-root link target `//…` must not slip past the deny list ------------------------------

def no_validation():
    """Simulate a registry check that let a bad target through, to prove each end's own deny check still holds."""
    return mock.patch.object(pc, "_validate", side_effect=lambda reg: reg)


class DoubleRoot(Base):
    def setUp(self):
        super().setUp()
        put(self.src.home / "cargo" / "note.txt")
        self.protected = self.src.home / ".codex"
        mkdirs(self.protected)
        self.double = "/" + str(self.protected)  # `//…`: on Linux the same folder as `/…`

    def test_link_targets_must_be_spelled_canonically(self):
        for target in (self.double, "/opt//tool", "/opt/./tool", "/opt/tool/"):
            with self.subTest(target=target):
                self.assertRefused("REGISTRY", pc._validate, registry(row(link_targets=[target])))
        self.assertIs(type(pc._validate(registry(row(link_targets=["/opt/tool"])))), dict)

    def test_a_double_root_link_to_a_protected_folder_is_refused_at_plan(self):
        os.symlink(self.double, self.src.home / "cargo" / "pointer")
        self.assertRefused("REGISTRY", self.plan, registry(row(link_targets=[self.double])))
        self.assertRefused("LINK", self.plan, registry(row(link_targets=[str(self.protected)])))
        self.assertFalse((self.dst.home / "cargo").exists())

    def test_the_deny_check_reads_a_double_root_as_the_root_at_both_ends(self):
        for end in (self.src, self.dst):
            for folder in (".claude", ".codex", ".ssh", ".local/share/nablarva/sandbox-home"):
                with self.subTest(end=end.logical, folder=folder):
                    self.assertRefused("DENIED", pc._deny, Path("/" + str(end.home / folder)), end)
                    self.assertRefused("DENIED", pc._deny, Path("/" + str(end.home / folder / "x")), end)

    def test_with_the_registry_check_bypassed_the_sender_still_denies(self):
        os.symlink(self.double, self.src.home / "cargo" / "pointer")
        with no_validation():
            self.assertRefused("DENIED", self.plan, registry(row(link_targets=[self.double])))

    def test_with_the_registry_check_bypassed_the_receiver_still_denies_and_writes_nothing(self):
        allowed = SANDBOX_LINKS[0]
        os.symlink(allowed, self.src.home / "cargo" / "pointer")
        plan = self.plan(registry(row(link_targets=[allowed])))
        hostile = "/" + str(self.dst.home / ".codex")
        mkdirs(self.dst.home / ".codex")
        bad = registry(row(link_targets=[hostile]))
        for node in plan["nodes"]:
            if node["kind"] == "symlink":
                node["target"] = hostile
        plan["registry"] = pc._digest(pc._canonical(bad))
        packet = pc.encode_transfer(plan, apply=True)
        before = snapshot(self.dst.home)
        self.assertRefused("REGISTRY", pc.receive_transfer, packet, bad, self.dst)
        with no_validation():
            self.assertRefused("DENIED", pc.receive_transfer, packet, bad, self.dst)
        self.assertEqual(snapshot(self.dst.home), before)
        self.assertFalse((self.dst.home / "cargo").exists())


if __name__ == "__main__":
    unittest.main()
