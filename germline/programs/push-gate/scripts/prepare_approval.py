#!/usr/bin/env python3
"""Print a proposal for human review, never an approval or policy write."""
import json
import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(['/usr/bin/git', *args], stderr=subprocess.DEVNULL).decode().strip()


if __name__ == '__main__':
    try:
        if len(sys.argv) != 4:
            raise ValueError('arguments')
        repo, branch, tip = sys.argv[1:]
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,63}', repo):
            raise ValueError('repo')
        git('check-ref-format', 'refs/heads/' + branch)
        if not re.fullmatch(r'(?:[0-9a-f]{40}|[0-9a-f]{64})', tip):
            raise ValueError('tip')
        if git('rev-parse', '--verify', '--end-of-options', tip + '^{commit}') != tip:
            raise ValueError('commit')
        base = git('rev-parse', '--verify', 'refs/remotes/origin/' + branch + '^{commit}')
        commits = git('rev-list', '--reverse', '--topo-order', base + '..' + tip).splitlines()
        print(json.dumps(dict(schema=1, repo=repo, ref='refs/heads/' + branch,
                              base=base, tip=tip, commits=commits), indent=2))
    except (ValueError, OSError, subprocess.CalledProcessError):
        print('push-gate: cannot prepare receipt — fetch the approved branch and use full commit IDs', file=sys.stderr)
        sys.exit(23)
