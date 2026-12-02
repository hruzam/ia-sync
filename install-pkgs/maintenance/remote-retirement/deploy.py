#!/usr/bin/env python3
"""POINT 80 only: preview/apply a bounded, backup-first retirement. No Git/network."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked_file(path, boundary):
    """Never follow links, including an ancestor, into another live surface."""
    if path != boundary and boundary not in path.parents:
        raise ValueError(f'path outside boundary: {path}')
    for item in [path, *path.parents]:
        if item.is_symlink():
            raise ValueError(f'symlink: {item}')
        if item == boundary:
            break
    if path.exists() and not path.is_file():
        raise ValueError(f'not a regular file: {path}')
    return path.read_bytes() if path.exists() else None


def encode(data):
    return (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode()


def plan_changes(repo, home, host):
    policy = json.loads((Path(__file__).parent / 'plan.json').read_text())
    changes = []

    def add(target, before, after, reason):
        if before != after:
            changes.append((target, before, after, reason))

    for row in policy['copies']:
        src = repo / row['source']
        desired = checked_file(src, repo)
        if desired is None:
            raise ValueError(f'missing source: {src}')
        target = home / row['target']
        before = checked_file(target, home)
        if before is not None and before != desired and digest(before) != row['previous_sha256']:
            raise ValueError(f'unreviewed live drift: {target}')
        add(target, before, desired, 'copy source')

    # Settings remain host-local where they differ. Remove only the retired grant;
    # do not change unrelated model/preferences to make an entire file compare equal.
    source_settings = json.loads((repo / 'claude/settings.json').read_text())
    if str(home / '.remote') in source_settings.get('permissions', {}).get('additionalDirectories', []):
        raise ValueError('source still grants remote-task directory')
    target = home / '.claude/settings.json'
    before = checked_file(target, home)
    if before is not None:
        data = json.loads(before)
        original = copy.deepcopy(data)
        dirs = data.get('permissions', {}).get('additionalDirectories', [])
        if not isinstance(dirs, list):
            raise ValueError('additionalDirectories must be a list')
        kept = [d for d in dirs if d not in (str(home / '.remote'), '~/.remote')]
        if kept != dirs:
            if kept:
                data['permissions']['additionalDirectories'] = kept
            else:
                del data['permissions']['additionalDirectories']
        if data != original:
            add(target, before, encode(data), 'remove remote directory grant only')

    # Only the reviewed home hook is eligible. Office Superset is unrelated.
    target = home / '.codex/hooks.json'
    before = checked_file(target, home)
    if before is not None:
        data = json.loads(before)
        original = copy.deepcopy(data)
        for event, groups in list(data.get('hooks', {}).items()):
            kept_groups = []
            for group in groups:
                kept_handlers = []
                for handler in group.get('hooks', []):
                    command = handler.get('command', '')
                    if '.remote/' in command or '/remote-read' in command:
                        if (host != 'home' or event != 'SessionStart' or handler.get('type') != 'command'
                                or digest(command.encode()) != policy['legacy_hook_command_sha256']):
                            raise ValueError(f'unreviewed remote hook: {target} / {event}')
                        continue
                    kept_handlers.append(handler)
                if kept_handlers or not group.get('hooks'):
                    group['hooks'] = kept_handlers
                    kept_groups.append(group)
            if kept_groups:
                data['hooks'][event] = kept_groups
            else:
                del data['hooks'][event]
        if data != original:
            add(target, before, encode(data), 'remove exact legacy home SessionStart handler')

    for row in policy['retired_skills']:
        for runtime in ['.claude', '.agents']:
            target = home / runtime / 'skills' / row['slug'] / 'SKILL.md'
            before = checked_file(target, home)
            if before is None:
                continue
            if digest(before) != row['sha256']:
                raise ValueError(f'unreviewed retired skill: {target}')
            if sorted(p.name for p in target.parent.iterdir()) != ['SKILL.md']:
                raise ValueError(f'extra files in retired skill: {target.parent}')
            add(target, before, None, 'archive retired skill outside discovery')
    return changes


def apply_changes(changes, home):
    if not changes:
        return None
    # Preflight the complete plan before creating any backup or modifying any file.
    for target, before, _, _ in changes:
        if checked_file(target, home) != before:
            raise ValueError(f'file changed after preview: {target}')
    root = home / '.local/state/ia-sync/remote-retirement'
    checked_file(root / 'unused-path-check', home)
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    backup = Path(tempfile.mkdtemp(prefix='point80-', dir=root))
    backup.chmod(0o700)
    receipt = []
    for target, before, after, reason in changes:
        rel = target.relative_to(home)
        if before is not None:
            saved = backup / rel
            saved.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            # Intermediate backup directories are private too.
            for parent in saved.parents:
                if parent == backup.parent:
                    break
                parent.chmod(0o700)
            saved.write_bytes(before)
            saved.chmod(0o600)
            if saved.read_bytes() != before:
                raise ValueError(f'backup mismatch: {target}')
        receipt.append({'path': str(rel), 'reason': reason,
                        'before_sha256': digest(before) if before is not None else None,
                        'after_sha256': digest(after) if after is not None else None})
    (backup / 'receipt.json').write_bytes(encode(receipt))
    (backup / 'receipt.json').chmod(0o600)
    print(f'BACKUP {backup}', flush=True)
    for target, before, after, _ in changes:
        if checked_file(target, home) != before:
            raise ValueError(f'file changed during apply; backups retained: {target}')
        if after is None:
            target.unlink()
            target.parent.rmdir()  # empty-only; extra data is never recursively deleted
        else:
            mode = stat.S_IMODE(target.stat().st_mode) if before is not None else 0o644
            target.parent.mkdir(parents=True, exist_ok=True)
            fd, temp = tempfile.mkstemp(prefix='.point80-', dir=target.parent)
            try:
                with os.fdopen(fd, 'wb') as stream:
                    stream.write(after)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.chmod(temp, mode)
                os.replace(temp, target)
            finally:
                if os.path.exists(temp):
                    os.unlink(temp)
        if checked_file(target, home) != after:
            raise ValueError(f'installed bytes differ: {target}')
    return backup


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path)
    parser.add_argument('--home', required=True, type=Path)
    parser.add_argument('--host', required=True, choices=['home', 'office', 'monitor'])
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    try:
        changes = plan_changes(args.repo.absolute(), args.home.absolute(), args.host)
        for path, _, after, why in changes:
            print(f'{"ARCHIVE" if after is None else "UPDATE"} {path}: {why}')
        print(f'{len(changes)} planned changes; remote data repository is untouched')
        if args.apply:
            apply_changes(changes, args.home.absolute())
            print('APPLIED; run preview again to verify idempotence')
        return 0
    except (ValueError, OSError, TypeError, KeyError) as error:
        print(f'HOLD: {error}')
        return 3


if __name__ == '__main__':
    raise SystemExit(main())
