#!/usr/bin/env python3
"""Compile declared membership and the single project-root map. Prints a candidate, never installs it."""
import json
from pathlib import Path
import sys


def compile_policy(projects, membership):
    if membership['schema'] != 1:
        raise ValueError('unsupported membership schema')
    result = {key: membership[key] for key in ('schema', 'approvals', 'scanner', 'scanner_config')}
    result['repos'] = {}
    for key, entry in membership['repos'].items():
        root = Path(projects['projects'][key])
        if (not root.is_absolute() or not isinstance(entry['branches'], list)
                or not entry['branches'] or not all(isinstance(b, str) and b for b in entry['branches'])
                or not isinstance(entry['remote'], str) or not entry['remote']):
            raise ValueError('invalid root/destination')
        result['repos'][key] = dict(entry, common_dir=str(root / '.git'))
    return result


if __name__ == '__main__':
    try:
        if len(sys.argv) != 3:
            raise ValueError('usage: compile_policy.py PROJECTS_JSON PUSH_GATE_JSON')
        print(json.dumps(compile_policy(json.loads(Path(sys.argv[1]).read_text()),
                                        json.loads(Path(sys.argv[2]).read_text())), indent=2))
    except (OSError, ValueError, KeyError, TypeError):
        print('push-gate: invalid source registry — inspect project and membership entries', file=sys.stderr)
        sys.exit(11)
