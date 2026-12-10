#!/usr/bin/python3 -I
"""Registry/receipt-controlled, non-force Git publication. Runs as the caller, never sudo."""
import argparse
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

POLICY = Path('/etc/push-gate/policy.json')
LOG = Path('/var/log/push-gate/attempts.jsonl')
SYSTEM_UID = Path('/etc').stat().st_uid  # root's mapped uid also works in a user namespace
TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,63}\Z')
OID = re.compile(r'(?:[0-9a-f]{40}|[0-9a-f]{64})\Z')


class Refused(Exception):
    def __init__(self, code, message):
        self.code, self.message = code, message


def fail(code, message):
    raise Refused(code, message)


def protected(path, uid=SYSTEM_UID):
    """Reject symlinks and caller-writable policy paths, including their parents."""
    path = Path(path).absolute()
    for item in (path, *path.parents):
        st = item.lstat()
        if stat.S_ISLNK(st.st_mode) or st.st_uid != uid or st.st_mode & 0o022:
            fail(11, 'untrusted policy path — ask Majkee to reinstall protected policy')
    if not path.is_file():
        fail(11, 'policy is not a regular file — ask Majkee to repair installation')
    return path


def read_json(path, uid):
    protected(path, uid)
    if path.stat().st_size > 1024 * 1024:
        fail(11, 'oversized policy — ask Majkee to review it')
    with path.open() as stream:
        def pairs(items):
            result = {}
            for key, value in items:
                if key in result:
                    raise ValueError('duplicate key')
                result[key] = value
            return result
        return json.load(stream, object_pairs_hook=pairs)


class Gate:
    def __init__(self, cwd, policy=POLICY, log=LOG, policy_uid=SYSTEM_UID):
        self.cwd, self.policy, self.log = Path(cwd), Path(policy), Path(log)
        self.policy_uid = policy_uid
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(('GIT_', 'GITLEAKS_'))}
        self.env.update(PATH='/usr/bin:/bin', GIT_TERMINAL_PROMPT='0',
                        GIT_NO_REPLACE_OBJECTS='1', LC_ALL='C')
        self.base = None

    def run(self, args, data=None, timeout=120, failure_code=32, input_stream=None):
        try:
            return subprocess.run(args, cwd=self.cwd, env=self.env, input=data,
                                  stdin=input_stream,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  timeout=timeout)
        except (OSError, subprocess.TimeoutExpired):
            fail(failure_code, 'command unavailable or timed out — inspect dependencies before retry')

    def git(self, *args, code=12):
        result = self.run(['/usr/bin/git', *args], failure_code=code)
        if result.returncode:
            fail(code, 'Git check failed — inspect repository locally; no integration was attempted')
        return result.stdout.strip()

    def scan(self, config, outgoing, tip):
        try:
            scanner = str(protected(Path(config['scanner']), self.policy_uid))
            scanner_config = str(protected(Path(config['scanner_config']), self.policy_uid))
        except OSError:
            fail(32, 'scanner installation missing — ask Majkee to install the pinned scanner')
        flags = ['--config', scanner_config, '--gitleaks-ignore-path', '/dev/null',
                 '--ignore-gitleaks-allow', '--redact=100', '--no-banner', '--exit-code', '31']
        result = self.run([scanner, 'git', *flags,
                           '--log-opts=--text --no-color --no-ext-diff --no-textconv --diff-merges=separate '
                           + self.base + '..' + tip, str(self.cwd)], timeout=600)
        if result.returncode:
            fail(31 if result.returncode == 31 else 32,
                 'secret scan refused — review every outgoing commit; do not print findings')
        # A neutral stdin stream bypasses filename allowlists without altering the
        # upstream detector rules. Read immutable objects, never worktree files or
        # symlink targets; cache blob IDs across the entire outgoing set.
        seen = set()
        with tempfile.TemporaryFile() as stream:
            for commit in outgoing:
                self.append_object(stream, 'commit', commit)  # headers and message
                raw = self.git('diff-tree', '--root', '-m', '--no-commit-id',
                               '--raw', '--no-abbrev', '--no-renames', '-r', '-z', commit)
                entries = raw.split(b'\0')
                if entries[-1] == b'':
                    entries.pop()
                if len(entries) % 2:
                    fail(32, 'cannot parse outgoing objects — inspect scanner inputs')
                for index in range(0, len(entries), 2):
                    fields = entries[index].split()
                    if len(fields) != 5 or not fields[0].startswith(b':'):
                        fail(32, 'cannot parse outgoing objects — inspect scanner inputs')
                    mode, oid = fields[1], fields[3].decode('ascii')
                    stream.write(b'\npath ' + entries[index + 1] + b'\n')
                    if mode == b'000000' or mode == b'160000' or oid in seen:
                        continue  # deletion or gitlink: no blob payload is published
                    if mode not in (b'100644', b'100755', b'120000') or not OID.fullmatch(oid):
                        fail(32, 'unrecognized outgoing object — inspect before publication')
                    seen.add(oid)
                    self.append_object(stream, 'blob', oid)
            stream.seek(0)
            result = self.run([scanner, 'stdin', *flags], input_stream=stream, timeout=600)
            if result.returncode:
                fail(31 if result.returncode == 31 else 32,
                     'secret scan refused — review outgoing objects privately')
            # A long newline-free span can split a match at Gitleaks' input
            # chunk boundary. Re-read identical bytes at a different offset.
            with tempfile.TemporaryFile() as shifted:
                shifted.write(b'\n' * 50021)
                stream.seek(0)
                shutil.copyfileobj(stream, shifted)
                shifted.seek(0)
                result = self.run([scanner, 'stdin', *flags], input_stream=shifted, timeout=600)
                if result.returncode:
                    fail(31 if result.returncode == 31 else 32,
                         'secret scan refused — review outgoing objects privately')

    def append_object(self, stream, kind, oid):
        stream.write(b'\n' + kind.encode('ascii') + b' ' + oid.encode('ascii') + b'\n')
        stream.flush()
        try:
            result = subprocess.run(['/usr/bin/git', 'cat-file', kind, oid],
                                    cwd=self.cwd, env=self.env, stdout=stream,
                                    stderr=subprocess.PIPE, timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            fail(32, 'cannot read immutable scan object — inspect repository')
        if result.returncode:
            fail(32, 'cannot read immutable scan object — inspect repository')
        stream.write(b'\n')

    def validate(self, repo, branch, tip):
        config = read_json(self.policy, self.policy_uid)
        if config.get('schema') != 1 or not isinstance(config.get('repos'), dict):
            fail(11, 'invalid policy — ask Majkee to repair policy')
        entry = config['repos'].get(repo)
        if not isinstance(entry, dict):
            fail(10, 'repo is not listed — ask Majkee to add its registry entry')
        if (not isinstance(entry.get('common_dir'), str)
                or not Path(entry['common_dir']).is_absolute()
                or not isinstance(entry.get('remote'), str)
                or not isinstance(entry.get('branches'), list) or not entry['branches']
                or not all(isinstance(x, str) for x in entry['branches'])):
            fail(11, 'invalid repo policy — ask Majkee to repair its entry')
        common = Path(os.fsdecode(self.git('rev-parse', '--path-format=absolute', '--git-common-dir'))).resolve()
        if common != Path(entry['common_dir']).resolve():
            fail(12, 'worktree is not the registered repo — cd to a registered worktree')
        if branch not in entry['branches'] or self.run(
                ['/usr/bin/git', 'check-ref-format', 'refs/heads/' + branch]).returncode:
            fail(13, 'destination ref is not approved — use a registered branch')
        if not OID.fullmatch(tip):
            fail(14, 'tip must be a full commit ID — run git rev-parse HEAD')
        if os.fsdecode(self.git('rev-parse', '--verify', '--end-of-options', tip + '^{commit}', code=14)) != tip:
            fail(14, 'tip is not that commit — re-approve a full commit ID')
        urls = [os.fsdecode(self.git('remote', 'get-url', *kind, '--all', 'origin', code=13)).splitlines()
                for kind in ((), ('--push',))]
        if any(value != [entry['remote']] for value in urls):
            fail(13, 'remote does not match approved destination — restore approved origin')
        mirror = self.run(['/usr/bin/git', 'config', '--bool', '--get', 'remote.origin.mirror'])
        if mirror.returncode not in (0, 1) or mirror.stdout.strip() == b'true':
            fail(13, 'mirror publication is forbidden — remove origin mirror mode')
        for name in ('MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'rebase-merge', 'rebase-apply'):
            if Path(os.fsdecode(self.git('rev-parse', '--path-format=absolute', '--git-path', name))).exists():
                fail(15, 'integration in progress — finish or abort it, then re-approve')
        if self.git('ls-files', '-u', '-z'):
            fail(15, 'unmerged index — resolve conflicts, then re-approve')
        grafts = Path(os.fsdecode(self.git('rev-parse', '--path-format=absolute', '--git-path', 'info/grafts')))
        if grafts.exists() or self.git('rev-parse', '--is-shallow-repository') != b'false':
            fail(15, 'incomplete or grafted history — restore a complete graph, then re-approve')
        ref = 'refs/heads/' + branch
        track = 'refs/remotes/origin/' + branch
        self.git('fetch', '--no-tags', '--no-recurse-submodules', '--no-write-fetch-head',
                 'origin', '+' + ref + ':' + track, code=16)
        self.base = os.fsdecode(self.git('rev-parse', '--verify', track + '^{commit}', code=16))
        ahead, behind = map(int, self.git('rev-list', '--left-right', '--count', tip + '...' + self.base).split())
        if behind:
            fail(21 if ahead else 20,
                 f'{"diverged" if ahead else "behind"} by {behind} — integrate outside the gate, then re-approve')
        outgoing = os.fsdecode(self.git('rev-list', '--reverse', '--topo-order', self.base + '..' + tip)).splitlines()
        if not outgoing:
            fail(22, 'nothing outgoing — no push needed')
        approval = read_json(Path(config['approvals']) / (tip + '.json'), self.policy_uid)
        expected = approval.get('commits')
        if (approval.get('schema') != 1 or approval.get('repo') != repo
                or approval.get('ref') != ref or approval.get('tip') != tip
                or approval.get('base') != self.base or not isinstance(expected, list)
                or not all(isinstance(x, str) and OID.fullmatch(x) for x in expected)
                or len(expected) != len(set(expected)) or set(expected) != set(outgoing)):
            fail(23, 'outgoing set is not exactly approved — ask Majkee to approve the exact set')
        self.scan(config, outgoing, tip)
        return ref, len(outgoing)

    def execute(self, repo, branch, tip, caller, dry_run=False):
        if os.geteuid() == 0:
            fail(2, 'do not run the gate as root — use the ordinary repository owner')
        if not all(TOKEN.fullmatch(x) for x in (repo, caller)):
            fail(2, 'invalid repo/caller label — use 1–64 safe ASCII characters')
        fd = os.open(self.log, os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW | os.O_CLOEXEC)
        with os.fdopen(fd, 'a', encoding='utf-8') as log:
            fcntl.flock(log, fcntl.LOCK_EX)
            mode = os.fstat(log.fileno()).st_mode
            if not stat.S_ISREG(mode) or mode & 0o004 == 0:
                fail(40, 'confirmation log is not world-readable — ask Majkee to repair log permissions')
            # Check appendability before any remote mutation. This cannot promise storage survives a later write.
            os.fsync(log.fileno())
            result, reason = 99, 'interrupted — inspect remote before retry'
            try:
                ref, count = self.validate(repo, branch, tip)
                if self.git('status', '--porcelain'):
                    print('push-gate: uncommitted work is not included in this push', file=sys.stderr)
                if self.git('ls-remote', '--refs', 'origin', ref, code=16).split() != [self.base.encode(), ref.encode()]:
                    fail(24, 'remote moved during verification — fetch and re-approve')
                if dry_run:
                    result, reason = 0, f'dry-run verified {count} commits — approve/use the same immutable tip'
                else:
                    push = self.run(['/usr/bin/git', '-c', 'push.followTags=false',
                                     '-c', 'push.recurseSubmodules=no', 'push', '--porcelain',
                                     'origin', tip + ':' + ref], failure_code=30)
                    if push.returncode:
                        fail(30, 'push refused or uncertain — inspect remote before any retry')
                    result, reason = 0, f'pushed {count} approved commits — verify origin/{branch}'
                return result, reason
            except Refused as error:
                result, reason = error.code, error.message
                raise
            except (OSError, ValueError, KeyError, TypeError):
                result, reason = 11, 'missing or malformed protected policy/approval — ask Majkee to repair it'
                fail(result, reason)
            finally:
                event = dict(utc=datetime.now(timezone.utc).isoformat(), caller=caller, repo=repo,
                             ref='refs/heads/' + branch, base=self.base, sha=tip,
                             result=result, dry_run=dry_run)
                log.write(json.dumps(event, ensure_ascii=True) + '\n')
                log.flush()
                os.fsync(log.fileno())


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, 'push-gate: invalid arguments — use push-gate --help\n')


def main(argv=None):
    parser = Parser(description=__doc__)
    parser.add_argument('repo')
    parser.add_argument('branch')
    parser.add_argument('sha')
    parser.add_argument('caller', help='audit label, not a trusted role grant')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    try:
        code, message = Gate(Path.cwd()).execute(args.repo, args.branch, args.sha, args.caller, args.dry_run)
    except Refused as error:
        code, message = error.code, error.message
    except KeyboardInterrupt:
        code, message = 99, 'interrupted — inspect remote and confirmation before retry'
    except (OSError, ValueError, KeyError, TypeError):
        code, message = 40, 'confirmation log unavailable — ask Majkee to repair installation; inspect remote if a push ran'
    print(f'push-gate: {message}')
    return code


if __name__ == '__main__':
    sys.exit(main())
