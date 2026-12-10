#!/usr/bin/python3 -I
"""Review/install approvals, list/revoke receipts, and read confirmations; never push."""
import argparse
from collections import deque
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

sys.dont_write_bytecode = True
SOURCE = Path.home() / 'ia-sync/germline/programs/push-gate/scripts'
POLICY = Path('/etc/push-gate/policy.json')
APPROVALS = Path('/etc/push-gate/approvals')
LOG = Path('/var/log/push-gate/attempts.jsonl')
SYSTEM_UID = Path('/etc').stat().st_uid


def protected_directory(path):
    for item in (path, *path.parents):
        mode = item.lstat()
        if (not stat.S_ISDIR(mode.st_mode) or mode.st_uid != SYSTEM_UID
                or mode.st_mode & 0o022):
            raise ValueError('untrusted approval directory; repair the protected installation')


def confirm(message):
    if not sys.stdin.isatty():
        raise ValueError('confirmation requires an interactive terminal')
    try:
        return input(message + ' [y/N] ').strip().lower() in ('y', 'yes')
    except EOFError:
        return False


def privileged(*args, data=None):
    # sudo reads its password from the terminal, never from receipt stdin (-S).
    subprocess.run(['/usr/bin/sudo', *args], input=data, check=True)


class Keyboard:
    def __init__(self, cwd=None, source=SOURCE, policy=POLICY, approvals=APPROVALS, log=LOG):
        self.source, self.policy, self.approvals, self.log = source, policy, approvals, log
        spec = importlib.util.spec_from_file_location('push_gate', source / 'push_gate.py')
        self.gate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.gate)
        self.runner = self.gate.Gate(cwd or Path.cwd())

    def target(self, tip, required=False):
        if not self.gate.OID.fullmatch(tip):
            raise ValueError('use a full lowercase commit ID')
        protected_directory(self.approvals)
        path = self.approvals / (tip + '.json')
        if required or path.exists() or path.is_symlink():
            self.gate.protected(path, SYSTEM_UID)
        return path

    def receipt(self, path):
        value = self.gate.read_json(path, SYSTEM_UID)
        if (not isinstance(value, dict) or value.get('schema') != 1
                or not self.gate.TOKEN.fullmatch(value.get('repo', ''))
                or not isinstance(value.get('ref'), str) or not value['ref'].startswith('refs/heads/')
                or value.get('tip') != path.stem or not self.gate.OID.fullmatch(value.get('base', ''))
                or not isinstance(value.get('commits'), list) or not value['commits']
                or not all(isinstance(x, str) and self.gate.OID.fullmatch(x) for x in value['commits'])
                or len(set(value['commits'])) != len(value['commits'])):
            raise ValueError('malformed receipt; inspect the protected installation')
        return value

    def approve(self, repo, branch, tip):
        path = self.target(tip)
        policy = self.gate.read_json(self.policy, SYSTEM_UID)
        if not isinstance(policy, dict) or policy.get('schema') != 1 or not isinstance(policy.get('repos'), dict):
            raise ValueError('malformed protected policy')
        entry = policy['repos'].get(repo)
        if (not self.gate.TOKEN.fullmatch(repo) or not isinstance(entry, dict)
                or branch not in entry.get('branches', [])
                or Path(policy['approvals']) != self.approvals):
            raise ValueError('repo/ref/approval home is not in the protected policy')
        common = Path(os.fsdecode(self.runner.git('rev-parse', '--path-format=absolute', '--git-common-dir')))
        if common.resolve() != Path(entry['common_dir']).resolve():
            raise ValueError('cd to a registered worktree of that repo')
        for kind in ((), ('--push',)):
            urls = os.fsdecode(self.runner.git('remote', 'get-url', *kind, '--all', 'origin')).splitlines()
            if urls != [entry['remote']]:
                raise ValueError('origin does not match the protected destination')
        # Read-only: uses the current tracking ref, just as prepare_approval.py does.
        # Cancellation therefore writes neither a receipt nor Git tracking state.
        result = self.runner.run(['/usr/bin/python3', '-I', '-B', str(self.source / 'prepare_approval.py'),
                                  repo, branch, tip])
        if result.returncode:
            raise ValueError('cannot prepare receipt; fetch the approved branch and use its full tip ID')
        value = json.loads(result.stdout)
        commits = value['commits']
        if (not commits or value['repo'] != repo or value['ref'] != 'refs/heads/' + branch
                or value['tip'] != tip or len(set(commits)) != len(commits)
                or not all(isinstance(x, str) and self.gate.OID.fullmatch(x) for x in commits)):
            raise ValueError('empty or invalid outgoing set; fetch, integrate outside the gate, then retry')
        self.runner.git('merge-base', '--is-ancestor', value['base'], tip)
        print('Exact outgoing commits (from the current local origin tracking ref):')
        for commit in commits:
            line = os.fsdecode(self.runner.git('show', '-s', '--no-show-signature',
                                              '--format=%H %s', commit, '--'))
            print(json.dumps(line, ensure_ascii=True))
        data = (json.dumps(value, indent=2, ensure_ascii=True) + '\n').encode()
        print(data.decode(), end='')
        if not confirm('Install this exact receipt?'):
            print('Cancelled; no receipt written.')
            return
        self.target(tip)  # recheck protection after the human review interval
        privileged('/usr/bin/install', '-T', '-o', 'root', '-g', 'root', '-m', '0644',
                   '/dev/stdin', str(path), data=data)
        self.gate.protected(path, SYSTEM_UID)
        if path.stat().st_mode & 0o777 != 0o644 or path.read_bytes() != data:
            raise ValueError('installed receipt differs; stop and inspect before pushing')
        print('Installed ' + str(path))

    def list(self):
        protected_directory(self.approvals)
        print('repo\tref\ttip\tcommits')
        for path in sorted(self.approvals.glob('*.json')):
            self.target(path.stem, required=True)
            value = self.receipt(path)
            print('\t'.join(json.dumps(value[k], ensure_ascii=True) for k in ('repo', 'ref', 'tip'))
                  + '\t' + str(len(value['commits'])))

    def revoke(self, tip):
        path = self.target(tip, required=True)
        if not confirm('Remove ' + str(path) + '?'):
            print('Cancelled; receipt retained.')
            return
        self.target(tip, required=True)
        privileged('/usr/bin/rm', '--', str(path))
        print('Revoked ' + tip)

    def show_log(self, count):
        if count < 1:
            raise ValueError('N must be a positive number')
        fd = os.open(self.log, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        with os.fdopen(fd, encoding='utf-8') as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError('confirmation log must be a regular file')
            rows = list(deque(stream, maxlen=count))
        print('UTC\tcaller\trepo\tref\tbase\tapproved tip\tresult\tdry-run')
        for line in rows:
            row = json.loads(line)
            print('\t'.join(json.dumps(row[key], ensure_ascii=True)
                            for key in ('utc', 'caller', 'repo', 'ref', 'base', 'sha', 'result', 'dry_run')))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation', required=True)
    approve = sub.add_parser('approve', help='review and install an exact-set receipt with sudo')
    for name in ('repo', 'branch', 'sha'):
        approve.add_argument(name)
    sub.add_parser('list', help='list installed protected receipts')
    sub.add_parser('revoke', help='confirm and remove one receipt with sudo').add_argument('sha')
    sub.add_parser('log', help='read the last N confirmation lines').add_argument('n', nargs='?', type=int, default=20)
    args = parser.parse_args(argv)
    keyboard = None
    try:
        if os.geteuid() == 0:
            raise ValueError('run the keyboard as the ordinary user; only install/remove use sudo')
        keyboard = Keyboard()
        if args.operation == 'approve':
            keyboard.approve(args.repo, args.branch, args.sha)
        elif args.operation == 'revoke':
            keyboard.revoke(args.sha)
        elif args.operation == 'list':
            keyboard.list()
        else:
            keyboard.show_log(args.n)
        return 0
    except KeyboardInterrupt:
        print('\npush-gate keyboard: interrupted; inspect installed receipts before retry', file=sys.stderr)
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        print('push-gate keyboard: ' + str(error), file=sys.stderr)
    except Exception as error:
        if keyboard is None or not isinstance(error, keyboard.gate.Refused):
            raise
        print('push-gate keyboard: ' + error.message, file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
