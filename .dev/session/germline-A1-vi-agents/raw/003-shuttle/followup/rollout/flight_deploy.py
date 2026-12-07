#!/usr/bin/env python3
"""Host-local preflight and bounded deploy for the seven-file Flight update.

Run only after the controller has published the clean source commit on the host.
The tool has no transport, Git mutation, model, or full-deploy path.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import socket
import stat
import subprocess
import sys
import tarfile


BASE = "fd0c91ece1d4d182266a843d2b696301eb1879ce"
CHANGED = {
    "germline/agents/flight/identity.md",
    "germline/agents/flight/binding.claude.md",
    "germline/agents/flight/binding.codex.md",
    "germline/agents/flight/cards/work.md",
    "claude/agents/flight.md",
    "codex/skills/octopus/SKILL.md",
    "codex/skills/medusa/SKILL.md",
}
SELECTED_HASHES = {
    "germline/agents/flight/identity.md": "8d98a40538d988d9c2423b97f49f9ac00f38ba70d3270ad94ac67ecd29dccb24",
    "germline/agents/flight/binding.claude.md": "efbe612f343e6a5c04a186fa29b62968cae9c617f27f4de22b2a77d29a2edf95",
    "germline/agents/flight/binding.codex.md": "ede711198db28ec99c518a45daa69263f2b788b01b8eb71130d6931b19d0062a",
    "germline/agents/flight/cards/work.md": "b3859a14f0964a2a2938a35e46804d2907ec09a58eb3f7abb21580d51e3c1eba",
    "claude/agents/flight.md": "409f4846934a711ef363b0d0eefce0075ef780baeb086acf821fac8e0c2e596f",
    "codex/skills/octopus/SKILL.md": "38711a035304d49bb549a456801b6a5360cd66c60f23456403c9518163e45a0b",
    "codex/skills/medusa/SKILL.md": "b46a66b08a71e35824ee4d6478ee49d97f87820b81307b6fa5801f040f099595",
}

# The prior rollout's 14 target mapping remains the before/after drift boundary.
# Only CHANGED is expected to differ between BASE and --source-commit.
TARGETS = {
    "germline/agents/flight/binding.codex.md": ".germline/agents/flight/binding.codex.md",
    "germline/agents/flight/identity.md": ".germline/agents/flight/identity.md",
    "germline/agents/flight/binding.claude.md": ".germline/agents/flight/binding.claude.md",
    "germline/agents/flight/cards/plan.md": ".germline/agents/flight/cards/plan.md",
    "germline/agents/flight/cards/work.md": ".germline/agents/flight/cards/work.md",
    "claude/agents/flight.md": ".claude/agents/flight.md",
    "claude/skills/medusa/SKILL.md": ".claude/skills/medusa/SKILL.md",
    "codex/skills/octopus/SKILL.md": ".agents/skills/octopus/SKILL.md",
    "codex/skills/medusa/SKILL.md": ".agents/skills/medusa/SKILL.md",
    "codex/AGENTS.md": ".codex/AGENTS.md",
    "codex/skills/codex-harness/references/cross-runtime-roles.md": ".agents/skills/codex-harness/references/cross-runtime-roles.md",
    "claude/skills/octopus/SKILL.md": ".claude/skills/octopus/SKILL.md",
    "claude/skills/track-run/SKILL.md": ".claude/skills/track-run/SKILL.md",
    "zsh/session/help/ovitmugen/HELP.md": ".config/zsh/session/help/ovitmugen/HELP.md",
}
PROTECTED = (".claude/settings.json", ".codex/config.toml")
CODEX_PROFILES = {
    "codex/profiles/houston.config.toml": ".codex/houston.config.toml",
    "codex/profiles/oraculum.config.toml": ".codex/oraculum.config.toml",
}
BACKUP_PATHS = (
    ".germline",
    ".codex/agents",
    ".agents/skills",
    ".codex/AGENTS.md",
    ".codex/houston.config.toml",
    ".codex/oraculum.config.toml",
    ".claude/agents/flight.md",
    ".local/state/ia-sync/germline.deployed",
)
BED_ROOT = ".dev/session/germline-A1-vi-agents"
ACTION_FIRST = "home.ACTION-FIRST.flight-head-readers.2026-12-07.md"


class Refuse(RuntimeError):
    pass


def utc() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def run(args: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)


def git_show_bytes(source: Path, commit: str, relative: str) -> bytes:
    result = subprocess.run(["git", "show", f"{commit}:{relative}"], cwd=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    if result.returncode:
        raise Refuse(f"cannot read {commit}:{relative}: {result.stdout.decode(errors='replace').strip()}")
    return result.stdout


def git_text(source: Path, *args: str) -> str:
    result = run(["git", *args], cwd=source)
    if result.returncode:
        raise Refuse(f"git {' '.join(args)} failed: {result.stdout.strip()}")
    return result.stdout.strip()


def require_regular(path: Path, label: str) -> None:
    if path.is_symlink():
        raise Refuse(f"{label} is a symlink: {path}")
    if not path.is_file():
        raise Refuse(f"{label} is not a regular file: {path}")


def file_record(path: Path) -> dict[str, object]:
    require_regular(path, "live target")
    return {"sha256": sha_file(path), "mode": oct(stat.S_IMODE(path.stat().st_mode))}


def no_symlinks(path: Path, label: str) -> None:
    if path.is_symlink():
        raise Refuse(f"{label} is a symlink: {path}")
    if path.exists() and path.is_dir():
        link = next((item for item in path.rglob("*") if item.is_symlink()), None)
        if link is not None:
            raise Refuse(f"{label} contains a symlink: {link}")


def source_checks(source: Path, source_commit: str, base: str) -> dict[str, str]:
    if not source.is_dir():
        raise Refuse(f"source directory absent: {source}")
    if git_text(source, "rev-parse", "HEAD") != source_commit:
        raise Refuse("source HEAD does not equal --source-commit")
    if git_text(source, "status", "--porcelain"):
        raise Refuse("source worktree/index is not clean")
    changed = set(filter(None, git_text(source, "diff", "--name-only", f"{base}..{source_commit}").splitlines()))
    allowed_records = {
        f"{BED_ROOT}/RUNBOOK.md", f"{BED_ROOT}/STATUS.md", f"{BED_ROOT}/CACHE.md",
        "journal.host-cleanup.md", ".germline/head.md",
        f"_mail/monitor/inbox/{ACTION_FIRST}", f"_mail/monitor/archive/{ACTION_FIRST}",
        f"_mail/office/inbox/{ACTION_FIRST}", f"_mail/office/archive/{ACTION_FIRST}",
    }
    unknown = {
        relative for relative in changed
        if relative not in CHANGED
        and relative not in allowed_records
        and not relative.startswith(f"{BED_ROOT}/raw/003-shuttle/")
    }
    if unknown or not CHANGED <= changed:
        raise Refuse(f"source delta has an unapproved runtime/path change: {sorted(unknown or (CHANGED - changed))}")
    hashes = {}
    for relative in TARGETS:
        current = git_show_bytes(source, source_commit, relative)
        disk = source / relative
        require_regular(disk, f"source target {relative}")
        if disk.read_bytes() != current:
            raise Refuse(f"source worktree bytes disagree with committed {relative}")
        if relative in SELECTED_HASHES and sha_bytes(current) != SELECTED_HASHES[relative]:
            raise Refuse(f"committed source does not equal selected Flight bytes: {relative}")
        git_show_bytes(source, base, relative)
        hashes[relative] = sha_bytes(current)
    return hashes


def host_identity(source: Path) -> dict[str, str]:
    hostname = socket.gethostname().split(".", 1)[0]
    machines = json.loads((source / "machines.json").read_text())["machines"]
    row = machines.get(hostname)
    if not row:
        raise Refuse(f"hostname absent from machines.json: {hostname}")
    result = run(["tailscale", "status", "--json"])
    if result.returncode:
        raise Refuse(f"tailscale identity unavailable: {result.stdout.strip()}")
    actual = json.loads(result.stdout).get("Self", {}).get("ID")
    if actual != row.get("tailscale_id"):
        raise Refuse(f"tailscale Self.ID mismatch for {hostname}: {actual!r}")
    return {"hostname": hostname, "logical": row["logical"], "tailscale_id": actual}


def baseline(source: Path, base: str, source_commit: str, home: Path) -> dict[str, object]:
    records: dict[str, object] = {}
    for relative, target_relative in TARGETS.items():
        target = home / target_relative
        live = file_record(target)
        base_hash = sha_bytes(git_show_bytes(source, base, relative))
        current_hash = sha_bytes(git_show_bytes(source, source_commit, relative))
        if live["sha256"] != base_hash:
            raise Refuse(f"unknown live drift before write: {target_relative}")
        records[relative] = {"target": target_relative, "base": base_hash, "current": current_hash, "live": live}
    protected = {relative: file_record(home / relative) for relative in PROTECTED}
    profiles = {}
    for relative, target_relative in CODEX_PROFILES.items():
        live = file_record(home / target_relative)
        expected = sha_bytes(git_show_bytes(source, source_commit, relative))
        if live["sha256"] != expected:
            raise Refuse(f"unknown live profile drift before write: {target_relative}")
        profiles[relative] = {"target": target_relative, "source": expected, "live": live}
    preexisting_backups = {}
    date = dt.date.today().isoformat()
    for name in ("AGENTS.md", "houston.config.toml", "oraculum.config.toml"):
        target = home / f".codex/{name}.bak-{date}"
        preexisting_backups[str(target.relative_to(home))] = file_record(target) if target.exists() else {"state": "ABSENT"}
    old_runbook = home / ".claude/skills/runbook"
    if old_runbook.exists() or old_runbook.is_symlink():
        raise Refuse(f"retired Runbook is active again: {old_runbook}")
    for relative in (".germline", ".codex/agents", ".agents/skills"):
        no_symlinks(home / relative, relative)
    if stat.S_IMODE((home / ".codex/oraculum.config.toml").stat().st_mode) != 0o600:
        raise Refuse("Oraculum profile mode is not 0600 before deploy")
    return {"targets": records, "profiles": profiles, "protected": protected, "preexisting_backups": preexisting_backups, "old_runbook_absent": True}


def rsync_rows(output: str) -> list[tuple[str, str]]:
    rows = []
    for line in output.splitlines():
        if line.startswith("*deleting"):
            raise Refuse(f"dry-run proposes deletion: {line}")
        parts = line.split(maxsplit=1)
        if len(parts) == 2 and len(parts[0]) == 11 and parts[0][1:2] in {"f", "d", "L"}:
            rows.append((parts[0], parts[1]))
    return rows


def mtime_only(code: str) -> bool:
    return code[1] in {"f", "d"} and "t" in code[2:] and set(code[2:]) <= {".", "t"}


def codex_tree_paths(source: Path, home: Path, relative: str) -> tuple[Path, Path]:
    options = []
    for source_root, live_root in ((source / "codex/agents", home / ".codex/agents"), (source / "codex/skills", home / ".agents/skills")):
        candidate = source_root / relative
        if candidate.exists():
            options.append((candidate, live_root / relative))
    if len(options) != 1:
        raise Refuse(f"cannot unambiguously resolve Codex rsync row: {relative}")
    return options[0]


def allow_mtime_only(scope: str, code: str, relative: str, source: Path, home: Path) -> dict[str, object]:
    if not mtime_only(code):
        raise Refuse(f"dry-run has non-time-only unexpected rsync row: {code} {relative}")
    if scope == "germline":
        source_path, live_path = source / "germline" / relative, home / ".germline" / relative
    elif code[1] == "d":
        roots = ((source / "codex/agents" / relative, home / ".codex/agents" / relative), (source / "codex/skills" / relative, home / ".agents/skills" / relative))
        real_roots = [(source_path, live_path) for source_path, live_path in roots if source_path.is_dir() and live_path.is_dir() and not source_path.is_symlink() and not live_path.is_symlink()]
        if not real_roots:
            raise Refuse(f"unexpected Codex directory rsync row: {relative}")
        return {"row": f"{code} {relative}", "kind": "directory-mtime"}
    else:
        source_path, live_path = codex_tree_paths(source, home, relative)
    if code[1] == "d":
        if source_path.is_symlink() or live_path.is_symlink() or not source_path.is_dir() or not live_path.is_dir():
            raise Refuse(f"unexpected directory rsync row does not resolve to real directories: {relative}")
        return {"row": f"{code} {relative}", "kind": "directory-mtime"}
    require_regular(source_path, "mtime-only source")
    require_regular(live_path, "mtime-only live")
    source_record = file_record(source_path)
    live_record = file_record(live_path)
    if source_record != live_record:
        raise Refuse(f"mtime-only row has content or mode drift: {relative}")
    return {"row": f"{code} {relative}", "kind": "file-mtime", "sha256": source_record["sha256"], "mode": source_record["mode"]}


def scoped_dry_run(source: Path, state: Path) -> dict[str, dict[str, object]]:
    env = dict(os.environ)
    env.pop("MACHINE_NAME", None)
    commands = {
        "germline": ["bash", "deploy.sh", "--germline-only", "--dry-run"],
        "codex": ["bash", "deploy.sh", "--codex-only", "--dry-run"],
    }
    expected = {
        "germline": {"agents/flight/identity.md", "agents/flight/binding.claude.md", "agents/flight/binding.codex.md", "agents/flight/cards/work.md"},
        "codex": {"octopus/SKILL.md", "medusa/SKILL.md"},
    }
    result: dict[str, dict[str, object]] = {}
    for name, command in commands.items():
        completed = run(command, cwd=source, env=env)
        (state / f"dry-run.{name}.log").write_text(completed.stdout)
        if completed.returncode or "HOLD" in completed.stdout or "REFUSE" in completed.stdout:
            raise Refuse(f"{name} dry-run returned a hold/refusal/nonzero result")
        rows = rsync_rows(completed.stdout)
        found = {relative for _, relative in rows if relative in expected[name]}
        if found != expected[name]:
            raise Refuse(f"{name} dry-run did not account for expected targets: {sorted(expected[name] - found)}")
        accounted = []
        for code, relative in rows:
            if relative in expected[name]:
                if "+" in code or code[1] != "f":
                    raise Refuse(f"expected target is not an existing regular-file update: {code} {relative}")
                continue
            accounted.append(allow_mtime_only(name, code, relative, source, Path.home()))
        copy_changes = [line for line in completed.stdout.splitlines() if "[dry] UPDATE" in line or "[dry] CREATE" in line]
        if copy_changes:
            raise Refuse(f"{name} dry-run has unexpected copy_file changes: {copy_changes}")
        result[name] = {"command": command, "exit": completed.returncode, "sha256": sha_bytes(completed.stdout.encode()), "accounted_mtime_rows": accounted}
    return result


def write_json(path: Path, value: object) -> None:
    temporary = path.with_suffix(path.suffix + ".new")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temporary.replace(path)


def preflight(args: argparse.Namespace) -> dict[str, object]:
    source = Path(args.source_dir).resolve()
    state = Path(args.state_dir).resolve()
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    if stat.S_IMODE(state.stat().st_mode) != 0o700:
        os.chmod(state, 0o700)
    source_hashes = source_checks(source, args.source_commit, args.base_commit)
    identity = host_identity(source)
    before = baseline(source, args.base_commit, args.source_commit, Path.home())
    dry = scoped_dry_run(source, state)
    receipt = {
        "stage": "preflight", "utc": utc(), "identity": identity,
        "source_dir": str(source), "source_commit": args.source_commit, "base_commit": args.base_commit,
        "source_hashes": source_hashes, "before": before, "dry_runs": dry,
    }
    write_json(state / "preflight.json", receipt)
    return receipt


def backup(home: Path, state: Path) -> dict[str, object]:
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    tar_path = state / f"flight-before-{stamp}.tar"
    date = dt.date.today().isoformat()
    candidates = [home / relative for relative in BACKUP_PATHS]
    candidates += [home / f".codex/{name}.bak-{date}" for name in ("AGENTS.md", "houston.config.toml", "oraculum.config.toml")]
    manifest: list[dict[str, str]] = []
    old_umask = os.umask(0o077)
    try:
        with tarfile.open(tar_path, "w") as archive:
            for path in candidates:
                relative = str(path.relative_to(home))
                if path.is_symlink():
                    raise Refuse(f"backup source is a symlink: {path}")
                if not path.exists():
                    manifest.append({"path": relative, "state": "ABSENT"})
                    continue
                archive.add(path, arcname=relative, recursive=True)
                manifest.append({"path": relative, "state": "BACKED_UP"})
    finally:
        os.umask(old_umask)
    os.chmod(tar_path, 0o600)
    return {"tar": str(tar_path), "sha256": sha_file(tar_path), "mode": oct(stat.S_IMODE(tar_path.stat().st_mode)), "entries": manifest}


def apply(args: argparse.Namespace) -> dict[str, object]:
    source = Path(args.source_dir).resolve()
    state = Path(args.state_dir).resolve()
    saved = json.loads((state / "preflight.json").read_text())
    if saved.get("source_commit") != args.source_commit or saved.get("base_commit") != args.base_commit:
        raise Refuse("preflight commit pins do not match apply arguments")
    source_hashes = source_checks(source, args.source_commit, args.base_commit)
    if source_hashes != saved.get("source_hashes"):
        raise Refuse("source bytes changed after preflight")
    identity = host_identity(source)
    before = baseline(source, args.base_commit, args.source_commit, Path.home())
    if before != saved.get("before"):
        raise Refuse("live baseline changed after preflight")
    backup_manifest = backup(Path.home(), state)
    receipt = {"stage": "in_flight", "utc": utc(), "identity": identity, "source_commit": args.source_commit, "backup": backup_manifest}
    write_json(state / "receipt.json", receipt)
    # Backup can be slow: refuse any intervening source/live drift before effects.
    if source_checks(source, args.source_commit, args.base_commit) != source_hashes:
        raise Refuse("source changed while backing up; no deployment started")
    if baseline(source, args.base_commit, args.source_commit, Path.home()) != before:
        raise Refuse("live baseline changed while backing up; no deployment started")
    env = dict(os.environ)
    env.pop("MACHINE_NAME", None)
    logs = {}
    for name, command in (("germline", ["bash", "deploy.sh", "--germline-only"]), ("codex", ["bash", "deploy.sh", "--codex-only"])):
        completed = run(command, cwd=source, env=env)
        (state / f"deploy.{name}.log").write_text(completed.stdout)
        logs[name] = {"command": command, "exit": completed.returncode, "sha256": sha_bytes(completed.stdout.encode())}
        if completed.returncode or "HOLD" in completed.stdout or "REFUSE" in completed.stdout:
            raise Refuse(f"{name} deploy failed, held, or refused; stop rollout")
    oraculum = Path.home() / ".codex/oraculum.config.toml"
    mode_restored = False
    if stat.S_IMODE(oraculum.stat().st_mode) != 0o600:
        os.chmod(oraculum, 0o600)
        mode_restored = True
    claude_source = source / "claude/agents/flight.md"
    claude_target = Path.home() / ".claude/agents/flight.md"
    require_regular(claude_source, "Claude source")
    require_regular(claude_target, "Claude target")
    completed = run(["install", "-m", "0644", str(claude_source), str(claude_target)])
    (state / "deploy.claude-flight.log").write_text(completed.stdout)
    if completed.returncode:
        raise Refuse("manual Claude flight copy failed; stop rollout")
    after = verify_after(source, args.source_commit, Path.home(), before["protected"], before["preexisting_backups"])
    receipt.update({"stage": "verified", "finished_utc": utc(), "logs": logs, "oraculum_mode_restored": mode_restored, "after": after})
    write_json(state / "receipt.json", receipt)
    return receipt


def verify_after(source: Path, source_commit: str, home: Path, protected_before: dict[str, object], backups_before: dict[str, object]) -> dict[str, object]:
    targets = {}
    for relative, target_relative in TARGETS.items():
        live = file_record(home / target_relative)
        expected = sha_bytes(git_show_bytes(source, source_commit, relative))
        if live["sha256"] != expected:
            raise Refuse(f"post-deploy mismatch: {target_relative}")
        targets[relative] = live
    protected_after = {relative: file_record(home / relative) for relative in PROTECTED}
    if protected_after != protected_before:
        raise Refuse("protected settings/config changed during deploy")
    backups_after = {}
    for relative, before in backups_before.items():
        target = home / relative
        backups_after[relative] = file_record(target) if target.exists() else {"state": "ABSENT"}
        if before.get("state") != "ABSENT" and backups_after[relative] != before:
            raise Refuse(f"pre-existing copy_file backup changed: {relative}")
    profiles = {}
    for relative, target_relative in CODEX_PROFILES.items():
        live = file_record(home / target_relative)
        expected = sha_bytes(git_show_bytes(source, source_commit, relative))
        if live["sha256"] != expected:
            raise Refuse(f"post-deploy profile mismatch: {target_relative}")
        profiles[relative] = live
    if stat.S_IMODE((home / ".codex/oraculum.config.toml").stat().st_mode) != 0o600:
        raise Refuse("Oraculum profile mode changed from 0600")
    if (home / ".claude/skills/runbook").exists() or (home / ".claude/skills/runbook").is_symlink():
        raise Refuse("retired Runbook became present during deploy")
    return {"targets": targets, "profiles": profiles, "protected": protected_after, "preexisting_backups": backups_after, "old_runbook_absent": True, "oraculum_mode": "0600"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("preflight", "apply"))
    parser.add_argument("--source-dir", required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--state-dir", required=True)
    parser.add_argument("--base-commit", default=BASE)
    args = parser.parse_args()
    try:
        receipt = preflight(args) if args.phase == "preflight" else apply(args)
    except Refuse as error:
        print(f"REFUSE: {error}", file=sys.stderr)
        return 3
    print(json.dumps({"stage": receipt["stage"], "state_dir": args.state_dir}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
