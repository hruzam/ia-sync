#!/usr/bin/env python3
"""Allowlisted private copies over SSH; dry run unless --apply is explicit.

One engine for any project: each project keeps its own registry, named with
--registry. Public code/registry, private bytes only in memory and anonymous
destination files. This is not a credential classifier or a backup of live
session state. Both endpoints must have the same reviewed engine/registry.
"""
import argparse
import ctypes
from dataclasses import dataclass
import fnmatch
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import pwd
import re
import shlex
import socket
import stat
import struct
import subprocess
import sys

MAX_BYTES = 64 * 1024 * 1024
MAX_MANIFEST = 1024 * 1024
MAX_NODES = 10000
MAGIC = b"PRIVATE-COPY\x01"
CODES = set("REGISTRY UNAPPROVED OPERATOR HOST PATH DENIED LINK MODE TRACKED NOT_IGNORED CONFLICT CHANGED PROTOCOL TRANSPORT LIMIT ATOMIC".split())
VAULTS = (".git", ".majkee", ".hlm")
ACCOUNT = Path("/private-copy-account")  # a stand-in home for lexical checks of paths on the other host


class Refused(Exception):
    def __init__(self, code):
        self.code = code if code in CODES else "PROTOCOL"
        super().__init__(self.code)


@dataclass(frozen=True)
class Endpoint:
    logical: str
    home: Path
    project: Path


def _need(condition, code):
    if not condition:
        raise Refused(code)


def _json(data, code):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            _need(key not in result, code)
            result[key] = value
        return result
    try:
        return json.loads(data, object_pairs_hook=unique)
    except (ValueError, UnicodeError, TypeError, RecursionError):
        raise Refused(code) from None


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def _relative(value, code="PATH"):
    _need(isinstance(value, str) and 0 < len(value) <= 4096, code)
    _need(value.isprintable() and not any(c in value for c in "*?[]\\"), code)
    path = PurePosixPath(value)
    _need(not path.is_absolute() and all(p not in ("", ".", "..", "~") for p in value.split("/")), code)
    return path


def _validate(registry):
    _need(isinstance(registry, dict) and set(registry) == {"version", "machines_file", "hosts", "entries"}, "REGISTRY")
    _need(type(registry["version"]) is int and registry["version"] == 1, "REGISTRY")
    _relative(registry["machines_file"], "REGISTRY")
    hosts = registry["hosts"]
    _need(isinstance(hosts, dict) and hosts, "REGISTRY")
    for name, row in hosts.items():
        _need(isinstance(name, str) and re.fullmatch(r"[a-z][a-z0-9-]*", name), "REGISTRY")
        _need(isinstance(row, dict) and set(row) == {"ssh", "project"}, "REGISTRY")
        _need(isinstance(row["ssh"], str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.@-]*", row["ssh"]), "REGISTRY")
        _relative(row["project"], "REGISTRY")
    _need(isinstance(registry["entries"], list), "REGISTRY")
    ids = set()
    for row in registry["entries"]:
        _need(isinstance(row, dict), "REGISTRY")
        _need({"id", "base", "path", "approved_by"} <= set(row) <= {"id", "base", "path", "approved_by", "children", "link_targets", "operator_only"}, "REGISTRY")
        _need(isinstance(row["id"], str) and re.fullmatch(r"[a-z][a-z0-9-]*", row["id"]) and row["id"] not in ids, "REGISTRY")
        ids.add(row["id"])
        _need(row["base"] in ("home", "project"), "REGISTRY")
        _need(type(row.get("operator_only", False)) is bool, "REGISTRY")
        approval = row["approved_by"]
        _need(approval is None or (isinstance(approval, str) and approval.isprintable() and len(approval.split(" · ")) >= 3 and approval.split(" · ")[0] == "majkee" and all(approval.split(" · "))), "REGISTRY")
        if row["path"] is not None:
            parts = _relative(row["path"], "REGISTRY").parts
            _need(".git" not in parts and ".hlm" not in parts, "REGISTRY")
            # A .majkee row exists only as an operator-only row (README: OPERATOR).
            _need(".majkee" not in parts or row.get("operator_only") is True, "REGISTRY")
        _need(row["path"] is not None or approval is None, "REGISTRY")
        if "children" in row:
            children = row["children"]
            _need(isinstance(children, dict) and set(children) == {"pattern", "requires"}, "REGISTRY")
            _need(isinstance(children["pattern"], str) and len(children["pattern"]) <= 256, "REGISTRY")
            try:
                re.compile(children["pattern"])
            except re.error:
                raise Refused("REGISTRY") from None
            _need(len(_relative(children["requires"], "REGISTRY").parts) == 1, "REGISTRY")
        links = row.get("link_targets", [])
        _need(isinstance(links, list) and all(_plain_absolute(p) and p.isprintable() and len(p) <= 4096 and ".." not in PurePosixPath(p).parts for p in links), "REGISTRY")
    return registry


def _plain_absolute(value):
    """An absolute path in its one canonical spelling. `//x` is refused: POSIX allows it as a second root, Linux
    reads it as `/x`, and lexical checks would see another path (RETURN 102, F1). `/a//b`, `/a/./b` and `/a/b/` too."""
    return isinstance(value, str) and value.startswith("/") and not value.startswith("//") and os.path.normpath(value) == value


def _entry(registry, identifier):
    _validate(registry)
    rows = [r for r in registry["entries"] if r["id"] == identifier]
    _need(len(rows) == 1, "REGISTRY")
    _need(rows[0]["approved_by"] is not None, "UNAPPROVED")
    return rows[0]


def _endpoint(registry, endpoint):
    _need(endpoint.logical in registry["hosts"], "HOST")
    home, project = Path(endpoint.home), Path(endpoint.project)
    _need(home.is_absolute() and project.is_absolute(), "PATH")
    _need(".." not in home.parts and project == home / registry["hosts"][endpoint.logical]["project"], "HOST")


def _inside(path, parent):
    return path == parent or parent in path.parents


def _lift(row, endpoint):
    """The only lift: an operator_only row whose own path names .majkee. Returns (base, root) or None."""
    if row.get("operator_only") is True and ".majkee" in PurePosixPath(row["path"]).parts:
        return Path(getattr(endpoint, row["base"])), _root(row, endpoint)
    return None


def _deny(path, endpoint, lift=None):
    """Lexical check only: never resolve or read a forbidden login/vault.

    `lift` (from `_lift`) exempts only the `.majkee` components of that row's own path, and only for paths inside
    its root. A `.majkee` below the root, `.git`, `.hlm`, protected folders and credential names stay denied.
    Link targets are always checked without a lift.
    """
    path = os.path.normpath(str(path))
    if path.startswith("//"):  # normpath keeps exactly two leading slashes; on Linux that is `/` (RETURN 102, F1)
        path = "/" + path.lstrip("/")
    path = Path(path)
    lifted = range(0)
    if lift is not None:
        base, root = (Path(os.path.normpath(str(p))) for p in lift)
        if _inside(path, root) and _inside(root, base):
            lifted = range(len(base.parts), len(root.parts))
    _need(not any(part in VAULTS and not (part == ".majkee" and index in lifted)
                  for index, part in enumerate(path.parts)), "DENIED")
    protected = (".claude", ".codex", ".ssh", ".aws", ".azure", ".kube", ".gnupg", ".docker",
                 ".config/gcloud", ".config/gh", ".config/rclone", ".local/share/keyrings",
                 ".local/share/nablarva/sandbox-home")  # POINT 60 Nablarva-specific mandatory deny.
    _need(not any(_inside(path, Path(endpoint.home) / p) for p in protected), "DENIED")
    patterns = ("auth", "auth.json", "auth.*", ".auth*", "authentication*", "*credentials*", "credential*", "*login*.json",
                "*oauth*", "token", "tokens", "*token*.json", ".netrc", ".npmrc", ".pypirc", ".pgpass", ".htpasswd",
                "kubeconfig", ".git-credentials", ".gitcookies", "*.pem", "*.key", "id_rsa*", "id_ed25519*")
    _need(not any(fnmatch.fnmatchcase(part.lower(), pattern) for part in path.parts for pattern in patterns), "DENIED")


def _parent(path, create=False):
    """Return a held parent fd; refuse symlinks at every ancestor."""
    path = Path(path)
    _need(path.is_absolute() and ".." not in path.parts, "PATH")
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parent.parts[1:]:
            try:
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            except FileNotFoundError:
                if not create:
                    os.close(fd)
                    return None
                try:
                    os.mkdir(part, 0o700, dir_fd=fd)
                except FileExistsError:
                    pass
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            except OSError:
                raise Refused("LINK") from None
            os.close(fd)
            fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


def _stat(path):
    fd = _parent(path)
    if fd is None:
        return None
    try:
        try:
            return os.stat(Path(path).name, dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            return None
    finally:
        os.close(fd)


def _same(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_mode, info.st_nlink


def _read_file(path, info):
    parent = _parent(path)
    _need(parent is not None, "CHANGED")
    try:
        fd = os.open(Path(path).name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
    except OSError:
        raise Refused("CHANGED") from None
    finally:
        os.close(parent)
    try:
        _need(_same(os.fstat(fd)) == _same(info), "CHANGED")
        _need(info.st_size <= MAX_BYTES, "LIMIT")
        chunks, size = [], 0
        while chunk := os.read(fd, min(131072, MAX_BYTES + 1 - size)):
            chunks.append(chunk)
            size += len(chunk)
            _need(size <= MAX_BYTES, "LIMIT")
        _need(_same(os.fstat(fd)) == _same(info) and size == info.st_size, "CHANGED")
        return b"".join(chunks)
    finally:
        os.close(fd)


def _ignored(path, endpoint, directory=False):
    if not _inside(path, Path(endpoint.project)):
        return
    relative = str(path.relative_to(endpoint.project)) + ("/" if directory else "")
    common = ["git", "-C", str(endpoint.project)]
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    tracked = subprocess.run(["git", "--literal-pathspecs", "-C", str(endpoint.project), "ls-files", "--error-unmatch", "--", relative], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _need(tracked.returncode != 0, "TRACKED")
    ignored = subprocess.run(common + ["check-ignore", "--no-index", "-q", "--", relative], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _need(ignored.returncode == 0, "NOT_IGNORED")


def _root(row, endpoint):
    return Path(getattr(endpoint, row["base"])) / str(_relative(row["path"]))


def _link(path, endpoint, row):
    fd = _parent(path)
    _need(fd is not None, "CHANGED")
    try:
        value = os.readlink(Path(path).name, dir_fd=fd)
    finally:
        os.close(fd)
    _need(value in row.get("link_targets", []), "LINK")
    _deny(Path(value) if value.startswith("/") else path.parent / value, endpoint)
    return value


def build_plan(registry, entry_id, source, target, *, operator_confirmed=False):
    row = _entry(registry, entry_id)
    _need(row.get("operator_only") is not True or operator_confirmed is True, "OPERATOR")
    _endpoint(registry, source)
    _need(target in registry["hosts"] and target != source.logical, "HOST")
    root, lift = _root(row, source), _lift(row, source)
    nodes, data = [], {}

    def walk(path, relative):
        _need(len(nodes) < MAX_NODES, "LIMIT")
        _deny(path, source, lift)
        info = _stat(path)
        _need(info is not None, "PATH")
        _need(info.st_uid == os.getuid(), "MODE")
        mode = stat.S_IMODE(info.st_mode)
        item = {"path": relative, "mode": mode, "mtime_ns": info.st_mtime_ns}
        if stat.S_ISDIR(info.st_mode):
            _need(mode == 0o700, "MODE")
            _ignored(path, source, True)
            item.update(kind="dir", size=0)
            nodes.append(item)
            parent = _parent(path)
            _need(parent is not None, "CHANGED")
            try:
                fd = os.open(path.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            finally:
                os.close(parent)
            try:
                _need(_same(os.fstat(fd)) == _same(info), "CHANGED")
                children = os.listdir(fd)
                _need(_same(os.fstat(fd)) == _same(info), "CHANGED")
            finally:
                os.close(fd)
            _need(len(children) <= MAX_NODES, "LIMIT")
            for name in sorted(children):
                _relative(name)
                if relative == "." and "children" in row:
                    rule = row["children"]
                    if not re.fullmatch(rule["pattern"], name):
                        continue
                    child = _stat(path / name)
                    if child is None or not stat.S_ISDIR(child.st_mode):
                        continue
                    marker = _stat(path / name / rule["requires"])
                    if marker is None or not stat.S_ISREG(marker.st_mode):
                        continue
                walk(path / name, name if relative == "." else relative + "/" + name)
        elif stat.S_ISREG(info.st_mode):
            _need(mode in (0o600, 0o700) and info.st_nlink == 1, "MODE")
            _ignored(path, source)
            content = _read_file(path, info)
            _need(sum(map(len, data.values())) + len(content) <= MAX_BYTES, "LIMIT")
            item.update(kind="file", size=len(content), sha256=_digest(content))
            data[relative] = content
            nodes.append(item)
        elif stat.S_ISLNK(info.st_mode):
            _need(relative != ".", "LINK")
            _ignored(path, source)
            item.update(kind="symlink", size=0, target=_link(path, source, row))
            nodes.append(item)
        else:
            raise Refused("PATH")

    walk(root, ".")
    _need("children" not in row or nodes[0]["kind"] == "dir", "REGISTRY")
    return {"version": 1, "registry": _digest(_canonical(registry)), "engine": _digest(Path(__file__).read_bytes()),
            "source": source.logical, "target": target, "entry": entry_id, "nodes": nodes, "_data": data}


def encode_transfer(plan, *, apply=False):
    _need(type(apply) is bool, "PROTOCOL")
    manifest = {k: v for k, v in plan.items() if k != "_data"}
    manifest["apply"] = apply
    header = _canonical(manifest)
    _need(len(header) <= MAX_MANIFEST, "LIMIT")
    payload = b"".join(plan["_data"][n["path"]] for n in plan["nodes"] if n["kind"] == "file") if apply else b""
    _need(len(payload) <= MAX_BYTES, "LIMIT")
    return MAGIC + struct.pack("!I", len(header)) + header + payload


def _decode(packet, registry, target):
    _need(isinstance(packet, bytes) and len(packet) <= len(MAGIC) + 4 + MAX_MANIFEST + MAX_BYTES, "LIMIT")
    _need(packet.startswith(MAGIC) and len(packet) >= len(MAGIC) + 4, "PROTOCOL")
    length = struct.unpack("!I", packet[len(MAGIC):len(MAGIC) + 4])[0]
    _need(length <= MAX_MANIFEST, "LIMIT")
    offset = len(MAGIC) + 4 + length
    _need(offset <= len(packet), "PROTOCOL")
    manifest = _json(packet[len(MAGIC) + 4:offset], "PROTOCOL")
    _need(isinstance(manifest, dict) and set(manifest) == {"version", "registry", "engine", "source", "target", "entry", "nodes", "apply"}, "PROTOCOL")
    _need(type(manifest["version"]) is int and manifest["version"] == 1 and type(manifest["apply"]) is bool, "PROTOCOL")
    _need(manifest["registry"] == _digest(_canonical(registry)) and manifest["engine"] == _digest(Path(__file__).read_bytes()), "PROTOCOL")
    _endpoint(registry, target)
    _need(isinstance(manifest["source"], str) and manifest["target"] == target.logical and manifest["source"] in registry["hosts"] and manifest["source"] != target.logical, "HOST")
    row = _entry(registry, manifest["entry"])
    nodes = manifest["nodes"]
    _need(isinstance(nodes, list) and 0 < len(nodes) <= MAX_NODES, "LIMIT")
    # The receiver never prompts: same registry and engine digests mean the sender ran the operator gate.
    root, lift, seen, contents = _root(row, target), _lift(row, target), {}, {}
    for index, node in enumerate(nodes):
        _need(isinstance(node, dict) and {"path", "kind", "size", "mode", "mtime_ns"} <= set(node), "PROTOCOL")
        relative = node["path"]
        _need(isinstance(relative, str) and relative not in seen, "PROTOCOL")
        if index == 0:
            _need(relative == ".", "PROTOCOL")
        else:
            _relative(relative)
            parent = str(PurePosixPath(relative).parent)
            _need(parent in seen and seen[parent]["kind"] == "dir", "PROTOCOL")
        _deny(root if relative == "." else root / relative, target, lift)
        _need(type(node["size"]) is int and 0 <= node["size"] <= MAX_BYTES and type(node["mtime_ns"]) is int and 0 <= node["mtime_ns"] <= 2**63 - 1 and type(node["mode"]) is int, "PROTOCOL")
        kind = node["kind"]
        fields = {"path", "kind", "size", "mode", "mtime_ns"}
        if kind == "file":
            _need(set(node) == fields | {"sha256"} and node["mode"] in (0o600, 0o700), "MODE")
            _need(isinstance(node["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", node["sha256"]), "PROTOCOL")
            if manifest["apply"]:
                end = offset + node["size"]
                _need(end <= len(packet), "PROTOCOL")
                content = packet[offset:end]
                _need(_digest(content) == node["sha256"], "PROTOCOL")
                contents[relative] = content
                offset = end
        elif kind == "dir":
            _need(set(node) == fields and node["size"] == 0 and node["mode"] == 0o700, "MODE")
        elif kind == "symlink":
            _need(set(node) == fields | {"target"} and node["size"] == 0 and relative != "." and node["mode"] == 0o777, "PROTOCOL")
            _need(isinstance(node["target"], str) and node["target"] in row.get("link_targets", []), "LINK")
            _deny(Path(node["target"]), target)
        else:
            raise Refused("PROTOCOL")
        seen[relative] = node
    _need(offset == len(packet), "PROTOCOL")
    _need(sum(n["size"] for n in nodes) <= MAX_BYTES, "LIMIT")
    if "children" in row:
        _need(nodes[0]["kind"] == "dir", "PROTOCOL")
        rule = row["children"]
        for relative in list(seen)[1:]:
            first = PurePosixPath(relative).parts[0]
            _need(re.fullmatch(rule["pattern"], first) is not None, "PROTOCOL")
            marker = seen.get(first + "/" + rule["requires"], {})
            _need(seen.get(first, {}).get("kind") == "dir" and marker.get("kind") == "file", "PROTOCOL")
    return manifest, root, contents


def _existing(path, node, content):
    info = _stat(path)
    if info is None:
        return False
    _need(info.st_uid == os.getuid(), "MODE")
    kind = node["kind"]
    if kind == "dir":
        _need(stat.S_ISDIR(info.st_mode), "CONFLICT")
        _need(stat.S_IMODE(info.st_mode) == 0o700, "MODE")
    elif kind == "file":
        _need(stat.S_ISREG(info.st_mode), "CONFLICT")
        _need(info.st_nlink == 1 and stat.S_IMODE(info.st_mode) == node["mode"], "MODE")
        _need(info.st_size == node["size"] and _digest(_read_file(path, info)) == node["sha256"], "CONFLICT")
    else:
        _need(stat.S_ISLNK(info.st_mode), "CONFLICT")
        fd = _parent(path)
        try:
            _need(os.readlink(path.name, dir_fd=fd) == node["target"], "CONFLICT")
        finally:
            os.close(fd)
    return True


def _publish_file(parent, name, node, content):
    try:
        fd = os.open(".", os.O_TMPFILE | os.O_RDWR, node["mode"], dir_fd=parent)
    except (OSError, AttributeError):
        raise Refused("ATOMIC") from None
    try:
        os.fchmod(fd, node["mode"])
        view = memoryview(content)
        while view:
            written = os.write(fd, view)
            _need(written > 0, "ATOMIC")
            view = view[written:]
        os.utime(fd, ns=(node["mtime_ns"], node["mtime_ns"]))
        os.fsync(fd)
        libc = ctypes.CDLL(None, use_errno=True)
        linkat = libc.linkat
        linkat.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
        linkat.restype = ctypes.c_int
        result = linkat(-100, f"/proc/self/fd/{fd}".encode(), parent, os.fsencode(name), 0x400)
        if result:
            import errno
            raise Refused("CONFLICT" if ctypes.get_errno() == errno.EEXIST else "ATOMIC")
        os.fsync(parent)
    finally:
        os.close(fd)


def receive_transfer(packet, registry, target):
    _validate(registry)
    manifest, root, contents = _decode(packet, registry, target)
    nodes = manifest["nodes"]
    paths = [(root if n["path"] == "." else root / n["path"], n) for n in nodes]
    existing = {}
    for path, node in paths:
        _ignored(path, target, node["kind"] == "dir")
        existing[node["path"]] = _existing(path, node, contents.get(node["path"]))
    created = []
    if manifest["apply"]:
        for path, node in paths:
            if _existing(path, node, contents.get(node["path"])):
                continue
            parent = _parent(path, create=True)
            try:
                if node["kind"] == "dir":
                    try:
                        os.mkdir(path.name, 0o700, dir_fd=parent)
                    except FileExistsError:
                        raise Refused("CONFLICT") from None
                elif node["kind"] == "symlink":
                    try:
                        os.symlink(node["target"], path.name, dir_fd=parent)
                    except FileExistsError:
                        raise Refused("CONFLICT") from None
                else:
                    _publish_file(parent, path.name, node, contents[node["path"]])
                created.append((path, node))
            finally:
                os.close(parent)
        for path, node in reversed(created):
            if node["kind"] in ("dir", "symlink"):
                parent = _parent(path)
                try:
                    os.utime(path.name, ns=(node["mtime_ns"], node["mtime_ns"]), dir_fd=parent, follow_symlinks=False)
                finally:
                    os.close(parent)
    return {"names": [{"name": n["path"], "size": n["size"]} for n in nodes],
            "counts": {"nodes": len(nodes), "bytes": sum(n["size"] for n in nodes),
                       "existing": sum(existing.values()), "created": len(created)}}


def _remote(value, code="PATH"):
    """A path relative to the other host's account home: plain relative, and lexically outside every deny."""
    _relative(value, code)
    _deny(ACCOUNT / value, Endpoint("remote", ACCOUNT, ACCOUNT))
    return value


def engine_rel(home):
    """This engine's own path relative to the account home; the receiver runs the same path on the other host."""
    home, engine = Path(home), Path(os.path.abspath(__file__))
    _need(home.is_absolute() and home in engine.parents, "PATH")
    return _remote(str(engine.relative_to(home)))


def registry_rel(path, endpoint):
    """The registry's path relative to the native project; a registry outside that project is refused."""
    path, project = Path(path), Path(endpoint.project)
    _need(path.is_absolute() and path != project and _inside(path, project), "REGISTRY")
    value = str(path.relative_to(project))
    _relative(value, "REGISTRY")
    _deny(path, endpoint)
    return value


def load_registry(path):
    """Read one registry safely: no symlinked ancestor or leaf, a regular file, at most MAX_MANIFEST bytes."""
    path = Path(path)
    info = _stat(path)
    _need(info is not None, "REGISTRY")
    _need(not stat.S_ISLNK(info.st_mode), "LINK")
    _need(stat.S_ISREG(info.st_mode), "REGISTRY")
    _need(info.st_size <= MAX_MANIFEST, "LIMIT")
    return _validate(_json(_read_file(path, info), "REGISTRY"))


def _ssh(registry, target, mode, registry_path, engine):
    _validate(registry)
    _need(target in registry["hosts"], "HOST")
    row = registry["hosts"][target]
    # Refuse a registry attempting to run a receiver or read a registry inside a credential/vault tree.
    project = _remote(row["project"])
    _remote(str(PurePosixPath(project) / _relative(registry_path)))
    _remote(engine)
    # All relative to the SSH account's home; no payload path is interpolated.
    return ["ssh", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=10",
            "--", row["ssh"], shlex.join(["python3", engine, mode, "--project", project, "--registry", registry_path])]


def ssh_argv(registry, target, registry_path, engine):
    return _ssh(registry, target, "--receive", registry_path, engine)


def transfer(plan, registry, registry_path, engine, *, apply=False, runner=subprocess.run):
    argv = ssh_argv(registry, plan["target"], registry_path, engine)
    try:
        probe = runner(_ssh(registry, plan["target"], "--probe", registry_path, engine), capture_output=True, timeout=30)
        _need(probe.returncode == 0 and len(probe.stdout) <= MAX_MANIFEST, "TRANSPORT")
        identity = _json(probe.stdout, "TRANSPORT")
        _need(identity == {"host": plan["target"], "registry": plan["registry"], "engine": plan["engine"]}, "HOST")
        result = runner(argv, input=encode_transfer(plan, apply=apply), capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        raise Refused("TRANSPORT") from None
    _need(len(result.stdout) <= MAX_MANIFEST, "TRANSPORT")
    if result.returncode:
        message = _json(result.stdout, "TRANSPORT")
        raise Refused(message.get("error") if isinstance(message, dict) and message.get("error") in CODES else "TRANSPORT")
    report = _json(result.stdout, "TRANSPORT")
    _need(isinstance(report, dict) and set(report) == {"names", "counts"}, "TRANSPORT")
    expected_names = [{"name": n["path"], "size": n["size"]} for n in plan["nodes"]]
    _need(report["names"] == expected_names, "TRANSPORT")
    _need(isinstance(report["counts"], dict) and set(report["counts"]) == {"nodes", "bytes", "existing", "created"}, "TRANSPORT")
    _need(all(type(v) is int and v >= 0 for v in report["counts"].values()), "TRANSPORT")
    return report


def _pw_home():
    return Path(pwd.getpwuid(os.getuid()).pw_dir)


def _account_home():
    home = _pw_home()
    _need(Path(os.environ.get("HOME", str(home))) == home, "HOST")
    return home


def _native_endpoint(registry):
    home = _account_home()
    path = home / registry["machines_file"]
    _deny(path, Endpoint("identity", home, home))
    info = _stat(path)
    _need(info is not None and stat.S_ISREG(info.st_mode), "HOST")
    machines = _json(_read_file(path, info), "HOST")
    hostname = socket.gethostname().split(".")[0]
    _need(isinstance(machines, dict) and isinstance(machines.get("machines"), dict), "HOST")
    row = machines["machines"].get(hostname)
    _need(isinstance(row, dict) and row.get("logical") in registry["hosts"] and isinstance(row.get("tailscale_id"), str) and row["tailscale_id"], "HOST")
    try:
        result = subprocess.run(["tailscale", "status", "--json"], capture_output=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        raise Refused("HOST") from None
    _need(result.returncode == 0, "HOST")
    status = _json(result.stdout, "HOST")
    _need(isinstance(status, dict) and isinstance(status.get("Self"), dict) and status["Self"].get("ID") == row["tailscale_id"], "HOST")
    logical = row["logical"]
    return Endpoint(logical, home, home / registry["hosts"][logical]["project"])


def _ask_operator(entry_id):
    """Default confirmation: the operator types the row id. A friction gate, not a security boundary."""
    sys.stderr.write(f"operator-only row '{entry_id}': type the row id to continue: ")
    sys.stderr.flush()
    try:
        line = sys.stdin.readline(4096)
    except (OSError, ValueError, EOFError, KeyboardInterrupt):
        return False
    return line.removesuffix("\n") == entry_id


confirm_operator = _ask_operator  # injectable for tests; main checks for a terminal before calling it


def _stdin_is_tty():
    try:
        return sys.stdin is not None and sys.stdin.isatty()
    except (OSError, ValueError):
        return False


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", help="this project's registry file (sender); relative to --project (receiver)")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--to")
    parser.add_argument("--entry")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--receive", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--probe", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--project", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    try:
        if args.list:
            _need(not (args.to or args.entry or args.apply or args.receive or args.probe or args.project), "REGISTRY")
        if args.probe or args.receive:
            _need(not (args.to or args.entry or args.apply or (args.probe and args.receive)), "PROTOCOL")
            _need(args.project is not None and args.registry is not None, "PROTOCOL")
            home = _account_home()
            project = _remote(args.project)
            _relative(args.registry)
            _remote(project + "/" + args.registry)
            path = home / project / args.registry
            _deny(path, Endpoint("receiver", home, home / project))
            registry = load_registry(path)
            endpoint = _native_endpoint(registry)
            _need(endpoint.home == home and endpoint.project == home / project, "HOST")
            if args.probe:
                print(json.dumps({"host": endpoint.logical, "registry": _digest(_canonical(registry)), "engine": _digest(Path(__file__).read_bytes())}))
                return 0
            packet = sys.stdin.buffer.read(len(MAGIC) + 4 + MAX_MANIFEST + MAX_BYTES + 1)
            report = receive_transfer(packet, registry, endpoint)
            print(json.dumps(report, sort_keys=True))
            return 0
        _need(args.registry is not None and args.project is None, "REGISTRY")
        path = Path(args.registry)
        path = path if path.is_absolute() else Path(os.getcwd()) / path
        _deny(path, Endpoint("registry", _pw_home(), _pw_home()))  # lexical: never open a vault or login as a registry
        registry = load_registry(path)
        if args.list:
            print(json.dumps({"names": [{"name": r["id"], "approved": r["approved_by"] is not None,
                                         "operator_only": r.get("operator_only") is True} for r in registry["entries"]]}))
            return 0
        _need(args.to is not None and args.entry is not None, "REGISTRY")
        row = _entry(registry, args.entry)  # Pending cargo is refused before identity/cargo I/O.
        confirmed = False
        if row.get("operator_only") is True:  # Before identity/cargo I/O, dry run included.
            _need(_stdin_is_tty(), "OPERATOR")
            _need(confirm_operator(row["id"]) is True, "OPERATOR")
            confirmed = True
        source = _native_endpoint(registry)
        relative, engine = registry_rel(path, source), engine_rel(source.home)
        plan = build_plan(registry, args.entry, source, args.to, operator_confirmed=confirmed)
        report = transfer(plan, registry, relative, engine, apply=args.apply)
        print(json.dumps(report, sort_keys=True))
        return 0
    except Refused as error:
        print(json.dumps({"error": error.code}))
        return 1
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
        # Never echo exception strings: they may contain protocol data, stderr or private bytes.
        print(json.dumps({"error": "PROTOCOL"}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
