#!/usr/bin/env python3
"""Read-only instruction ownership/line-budget warning for deploy previews.

This inspects a bounded file set, not actual runtime context or arbitrary imports.
It neither reads runtime config/history nor changes files. See instruction-check.md.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

INSTRUCTION_NAMES = {"AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "CLAUDE.local.md"}


def exists(path: Path) -> bool:
    return path.exists() or path.is_symlink()


def ancestors(path: Path) -> list[Path]:
    return list(reversed([path, *path.parents]))


def first_nonempty(paths: list[Path]) -> Path | None:
    for path in paths:
        if exists(path):
            try:
                if path.stat().st_size == 0 and path.is_file():
                    continue
            except OSError:
                pass  # Keep the path so the count reports an incomplete read.
            return path
    return None


def codex_paths(cwd: Path) -> list[Path]:
    """Default .git boundary; when absent, only cwd (Codex 0.172.0)."""
    chain = [cwd, *cwd.parents]
    root = next((p for p in chain if exists(p / ".git")), cwd)
    selected = []
    for directory in reversed(chain[:chain.index(root) + 1]):
        candidate = first_nonempty([directory / name for name in
                                    ("AGENTS.override.md", "AGENTS.md")])
        if candidate is not None:
            selected.append(candidate)
    return selected


def claude_paths(cwd: Path, home: Path) -> list[Path]:
    """Default CLAUDE-or-AGENTS discovery, excluding user global from selection."""
    chain = ancestors(cwd)
    native = [p / n for p in chain
              for n in ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md")
              if p / n != home / ".claude/CLAUDE.md" and exists(p / n)]
    if native:
        return native
    return [p / n for p in chain for n in ("AGENTS.md", ".claude/AGENTS.md")
            if exists(p / n)]


def count_files(paths: list[Path], imports: bool) -> tuple[list[tuple[Path, int]], list[str]]:
    """Count physical lines, deduplicate resolved paths; bounded instruction imports."""
    counts, notes, seen = [], [], set()

    def visit(path: Path, depth: int) -> None:
        try:
            resolved = path.resolve(strict=True)
            if resolved in seen:
                return
            seen.add(resolved)
            if not resolved.is_file():
                raise OSError("not a regular file")
            if resolved.stat().st_size > 1024 * 1024:
                raise OSError("instruction exceeds 1 MiB inspection bound")
            lines = resolved.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError, RuntimeError) as error:
            notes.append(f"cannot count {path}: {type(error).__name__}")
            return
        counts.append((path, len(lines)))
        if not imports:
            return
        fenced = False
        for line in lines:
            stripped = line.strip()
            if stripped.startswith(("```", "~~~")):
                fenced = not fenced
            if fenced or not stripped.startswith("@"):
                continue
            token = stripped.split()[0][1:]
            if "@" in token or not any(char in token for char in ("/", ".", "~")):
                continue  # A seat mention such as @Houston is not a file import.
            match = re.fullmatch(r"@([^\s]+)", stripped)
            if not match:
                notes.append(f"unexpanded import syntax in {path}")
                continue
            value = match.group(1)
            target = Path(value).expanduser()
            if not target.is_absolute():
                target = path.parent / target
            if target.name not in INSTRUCTION_NAMES or depth >= 4:
                notes.append(f"unexpanded import in {path}: {value}")
                continue
            visit(target, depth + 1)

    for path in paths:
        visit(path, 0)
    return counts, notes


def inspect(repo: Path, home: Path, projects: list[Path], limit: int) -> list[str]:
    output = ["Instruction check (read-only; physical lines, default discovery estimate)"]
    # These are the only global instruction files owned by deploy.sh today.
    routes = {home / ".codex/AGENTS.md": repo / "codex/AGENTS.md",
              home / ".claude/CLAUDE.md": repo / "claude/CLAUDE.md"}
    owned = {target for target, source in routes.items() if source.is_file()}
    watch = {home / n for n in INSTRUCTION_NAMES} | routes.keys()
    watch |= {home / ".codex/AGENTS.override.md", home / ".claude/AGENTS.md",
              home / ".claude/CLAUDE.local.md", home / ".agents/AGENTS.md"}
    for project in projects:
        for parent in project.parents:
            if any(exists(p / ".git") for p in (parent, *parent.parents)):
                continue  # Repository-owned ancestors are project scope, not stray globals.
            watch |= {parent / n for n in INSTRUCTION_NAMES}
            watch |= {parent / ".claude" / n for n in ("CLAUDE.md", "AGENTS.md")}
    for path in sorted(watch - owned):
        if exists(path):
            output.append(f"WARN unmanaged entry: {path} — no ia-sync deploy route; review owner")
    for project in projects:
        if not project.is_dir():
            output.append(f"NOTE project missing: {project}; not checked")
            continue
        for seat in ("codex", "claude"):
            if seat == "codex":
                global_path = first_nonempty([home / ".codex/AGENTS.override.md",
                                              home / ".codex/AGENTS.md"])
                global_path = global_path or home / ".codex/AGENTS.md"
                local = codex_paths(project)
                source = repo / "codex/AGENTS.md"
            else:
                global_path = home / ".claude/CLAUDE.md"
                local = claude_paths(project, home)
                source = repo / "claude/CLAUDE.md"
            variants = [("live", global_path)]
            try:
                if source.read_bytes() != global_path.read_bytes():
                    variants.append(("source-global preview", source))
            except OSError:
                variants.append(("source-global preview", source))
            for label, global_file in variants:
                counts, notes = count_files([global_file, *local], imports=seat == "claude")
                total = sum(size for _, size in counts)
                state = "WARN over budget" if total > limit else "COUNT"
                detail = " + ".join(f"{path}={size}" for path, size in counts) or "none readable"
                output.append(f"{state}: {seat} [{label}] {project}: {total}/{limit} lines; {detail}")
                output.extend(f"WARN incomplete {seat} [{label}]: {note}" for note in notes)
    output.append("Limits: no config/custom-mode, rule/agent/skill, inline-import or live-context proof; "
                  "non-instruction imports are flagged, not read. No automatic repair.")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--project", type=Path, action="append")
    parser.add_argument("--limit", type=int, default=200)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    home, repo = args.home.expanduser().resolve(), args.repo.expanduser().resolve()
    projects = args.project or [repo, home / "reposoma", home / "unikuklatrix/nablarva"]
    projects = list(dict.fromkeys(p.expanduser().resolve() for p in projects))
    for line in inspect(repo, home, projects, args.limit):
        print(line)
    return 0  # Warnings are advisory; no new deployment gate.


if __name__ == "__main__":
    sys.exit(main())
