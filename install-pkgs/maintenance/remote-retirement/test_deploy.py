import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location('remote_retirement', Path(__file__).with_name('deploy.py'))
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)
REPO = Path(__file__).resolve().parents[3]
POLICY = json.loads(Path(__file__).with_name('plan.json').read_text())


class RetirementTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        # A current installation avoids dependence on historical Git commits.
        for row in POLICY['copies']:
            self.write(row['target'], (REPO / row['source']).read_bytes())
        self.settings = {'model': 'keep-live-model', 'permissions': {'allow': ['keep'],
                         'additionalDirectories': [str(self.home / '.remote'), '/keep']}}
        self.write('.claude/settings.json', m.encode(self.settings))
        for row in POLICY['retired_skills']:
            self.write('.claude/skills/' + row['slug'] + '/SKILL.md', (REPO / row['archive']).read_bytes())
        self.write('.remote/task.md', b'preserve this data')

    def write(self, name, data):
        p = self.home / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        return p

    def test_preview_apply_backup_and_second_run(self):
        before = {str(p.relative_to(self.home)): p.read_bytes() for p in self.home.rglob('*') if p.is_file()}
        plan = m.plan_changes(REPO, self.home, 'home')
        self.assertEqual(len(plan), 3)
        self.assertEqual(before, {str(p.relative_to(self.home)): p.read_bytes() for p in self.home.rglob('*') if p.is_file()})
        backup = m.apply_changes(plan, self.home)
        self.assertEqual(backup.stat().st_mode & 0o777, 0o700)
        for target, old, _, _ in plan:
            saved = backup / target.relative_to(self.home)
            self.assertEqual(saved.read_bytes(), old)
            self.assertEqual(saved.stat().st_mode & 0o777, 0o600)
        settings = json.loads((self.home / '.claude/settings.json').read_text())
        self.assertEqual(settings['model'], self.settings['model'])
        self.assertEqual(settings['permissions']['additionalDirectories'], ['/keep'])
        self.assertEqual((self.home / '.remote/task.md').read_bytes(), b'preserve this data')
        self.assertFalse((self.home / '.claude/skills/remote-read').exists())
        self.assertEqual(m.plan_changes(REPO, self.home, 'home'), [])

    def test_unknown_skill_prevents_all_changes(self):
        self.write('.claude/skills/remote-read/SKILL.md', b'locally changed')
        with self.assertRaisesRegex(ValueError, 'unreviewed retired skill'):
            m.plan_changes(REPO, self.home, 'home')
        self.assertFalse((self.home / '.local').exists())
        self.assertEqual(json.loads((self.home / '.claude/settings.json').read_text()), self.settings)

    def test_extra_skill_data_refused(self):
        self.write('.claude/skills/remote-read/notes.txt', b'keep')
        with self.assertRaisesRegex(ValueError, 'extra files'):
            m.plan_changes(REPO, self.home, 'home')

    def test_symlink_parent_refused(self):
        (self.home / '.codex').symlink_to(self.home / '.remote', target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'symlink'):
            m.plan_changes(REPO, self.home, 'home')

    def test_hook_selection_preserves_superset(self):
        legacy = 'test .remote/task.md'
        superset = {'type': 'command', 'command': 'superset-notify'}
        data = {'description': 'keep', 'hooks': {'SessionStart': [{'hooks': [
            {'type': 'command', 'command': legacy}, superset]}], 'Stop': [{'hooks': [superset]}]}}
        self.write('.codex/hooks.json', m.encode(data))
        # Test the hash predicate using a synthetic command; no hook executes.
        actual_digest = m.digest
        def fake_digest(value):
            return POLICY['legacy_hook_command_sha256'] if value == legacy.encode() else actual_digest(value)
        with patch.object(m, 'digest', side_effect=fake_digest):
            plan = m.plan_changes(REPO, self.home, 'home')
            result = next(json.loads(after) for target, _, after, _ in plan if target.name == 'hooks.json')
            self.assertEqual(result['hooks']['SessionStart'][0]['hooks'], [superset])
            self.assertEqual(result['hooks']['Stop'], data['hooks']['Stop'])
            with self.assertRaisesRegex(ValueError, 'unreviewed remote hook'):
                m.plan_changes(REPO, self.home, 'office')

    def test_unrelated_hook_byte_preservation(self):
        data = b'{"hooks":{"Stop":[{"hooks":[{"type":"command","command":"superset"}]}]}}'
        self.write('.codex/hooks.json', data)
        plan = m.plan_changes(REPO, self.home, 'office')
        self.assertFalse(any(p.name == 'hooks.json' for p, *_ in plan))

    def test_race_refused_before_any_backup(self):
        plan = m.plan_changes(REPO, self.home, 'home')
        self.write('.claude/settings.json', b'{}')
        with self.assertRaisesRegex(ValueError, 'changed after preview'):
            m.apply_changes(plan, self.home)
        self.assertFalse((self.home / '.local').exists())


if __name__ == '__main__':
    unittest.main()
