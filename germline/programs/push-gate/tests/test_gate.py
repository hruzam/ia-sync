"""Disposable local bare remotes only. No real login, repository or network push."""
import importlib.util
import json
import os
import secrets
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('push_gate', SOURCE / 'scripts/push_gate.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
SCANNER = os.environ.get('PUSH_GATE_TEST_SCANNER')


class PushGate(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='push-gate-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.remote = self.root / 'remote.git'
        self.git_at(self.root, 'init', '--bare', str(self.remote))
        self.git_at(self.repo, 'init', '-b', 'main')
        self.git('config', 'user.name', 'Disposable fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('remote', 'add', 'origin', str(self.remote))
        self.base = self.commit('base')
        self.git('push', 'origin', 'main')
        self.log = self.root / 'attempts.jsonl'
        self.log.touch(mode=0o644)
        self.approvals = self.root / 'approvals'
        self.approvals.mkdir()
        self.policy = self.root / 'policy.json'
        self.config = dict(schema=1, approvals=str(self.approvals),
                           scanner=SCANNER or '/missing-scanner',
                           scanner_config=str(SOURCE / 'gitleaks.toml'),
                           repos={'sample': dict(common_dir=str(self.repo / '.git'),
                                                 remote=str(self.remote), branches=['main'])})
        self.write_policy()
        # Library fixtures replace only the filesystem ownership boundary. Production CLI has no bypass flag.
        mock = patch.object(gate, 'protected', side_effect=lambda p, uid: Path(p))
        mock.start()
        self.addCleanup(mock.stop)
        self.runner = gate.Gate(self.repo, self.policy, self.log)
        self.runner.env.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1')

    def git_at(self, cwd, *args):
        env = dict(os.environ, GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1')
        return subprocess.check_output(['/usr/bin/git', *args], cwd=cwd, env=env,
                                       stderr=subprocess.DEVNULL).decode().strip()

    def git(self, *args):
        return self.git_at(self.repo, *args)

    def commit(self, text, name='file.txt'):
        (self.repo / name).write_text(text)
        self.git('add', '--', name)
        self.git('commit', '-m', 'fixture update')
        return self.git('rev-parse', 'HEAD')

    def write_policy(self):
        self.policy.write_text(json.dumps(self.config))

    def approve(self, tip, commits=None):
        if commits is None:
            commits = self.git('rev-list', self.base + '..' + tip).splitlines()
        (self.approvals / (tip + '.json')).write_text(json.dumps(dict(
            schema=1, repo='sample', ref='refs/heads/main', tip=tip,
            base=self.base, commits=commits)))

    def execute(self, tip, **kwargs):
        return self.runner.execute('sample', 'main', tip, 'fixture', **kwargs)

    def refused(self, code, call):
        with self.assertRaises(gate.Refused) as caught:
            call()
        self.assertEqual(caught.exception.code, code)
        if self.log.stat().st_size:
            row = json.loads(self.log.read_text().splitlines()[-1])
            self.assertEqual(row['result'], code)

    def remote_tip(self):
        return self.git_at(self.root, '--git-dir=' + str(self.remote), 'rev-parse', 'refs/heads/main')

    def test_approved_push_and_one_readable_confirmation(self):
        tip = self.commit('approved')
        self.approve(tip)
        with patch.object(self.runner, 'scan'):
            self.assertEqual(self.execute(tip)[0], 0)
        self.assertEqual(self.remote_tip(), tip)
        rows = self.log.read_text().splitlines()
        self.assertEqual(len(rows), 1)
        self.assertEqual(json.loads(rows[0])['base'], self.base)
        self.assertTrue(self.log.stat().st_mode & 0o004)

    def test_unlisted_repo(self):
        self.refused(10, lambda: self.runner.execute('unknown', 'main', self.base, 'fixture'))

    def test_unrelated_worktree(self):
        self.runner.cwd = self.root
        self.refused(12, lambda: self.execute(self.base))

    def test_remote_and_ref_are_fixed(self):
        self.git('remote', 'set-url', '--push', 'origin', str(self.root / 'elsewhere.git'))
        self.refused(13, lambda: self.execute(self.base))
        self.refused(13, lambda: self.runner.execute('sample', 'other', self.base, 'fixture'))

    def test_integration_stops_before_fetch_or_scan(self):
        tip = self.commit('approved')
        (self.repo / '.git/MERGE_HEAD').write_text(self.base + '\n')
        self.refused(15, lambda: self.execute(tip))

    def test_behind_and_diverged(self):
        tip = self.commit('remote new')
        self.git('push', 'origin', 'main')
        self.refused(20, lambda: self.execute(self.base))
        self.git('reset', '--hard', self.base)  # disposable fixture only
        ours = self.commit('our new')
        self.refused(21, lambda: self.execute(ours))
        self.assertEqual(self.remote_tip(), tip)

    def test_exact_approved_set_rejects_an_extra_commit(self):
        first = self.commit('first')
        tip = self.commit('unrelated extra')
        self.approve(tip, [tip])
        self.refused(23, lambda: self.execute(tip))
        self.assertNotEqual(first, tip)
        self.assertEqual(self.remote_tip(), self.base)

    def test_worktree_uses_common_directory(self):
        worktree = self.root / 'worktree'
        self.git('worktree', 'add', '-b', 'work', str(worktree))
        self.runner.cwd = worktree
        (worktree / 'other.txt').write_text('approved')
        self.git_at(worktree, 'add', '.')
        self.git_at(worktree, 'commit', '-m', 'fixture worktree')
        tip = self.git_at(worktree, 'rev-parse', 'HEAD')
        self.approve(tip, [tip])
        with patch.object(self.runner, 'scan'):
            self.assertEqual(self.execute(tip)[0], 0)
        self.assertEqual(self.remote_tip(), tip)

    def test_moving_local_branch_does_not_change_pushed_sha(self):
        tip = self.commit('approved')
        self.approve(tip)
        def move(*args):
            self.commit('new unapproved tip')
        with patch.object(self.runner, 'scan', side_effect=move):
            self.assertEqual(self.execute(tip)[0], 0)
        self.assertNotEqual(self.git('rev-parse', 'HEAD'), tip)
        self.assertEqual(self.remote_tip(), tip)

    def test_remote_change_after_scan_stops(self):
        tip = self.commit('approved')
        self.approve(tip)
        def move(*args):
            self.git('push', 'origin', tip + ':refs/heads/main')
        with patch.object(self.runner, 'scan', side_effect=move):
            self.refused(24, lambda: self.execute(tip))

    def test_dirty_tree_warns_but_commit_remains_possible(self):
        tip = self.commit('approved')
        self.approve(tip)
        (self.repo / 'uncommitted').write_text('not included')
        with patch.object(self.runner, 'scan'):
            self.assertEqual(self.execute(tip, dry_run=True)[0], 0)
        self.assertEqual(self.remote_tip(), self.base)
        self.assertNotEqual(self.commit('later local commit'), tip)

    @unittest.skipUnless(SCANNER, 'set PUSH_GATE_TEST_SCANNER to a real Gitleaks binary')
    def test_real_scanner_clean_push(self):
        tip = self.commit('ordinary documentation')
        self.approve(tip)
        self.assertEqual(self.execute(tip)[0], 0)
        self.assertEqual(self.remote_tip(), tip)

    @unittest.skipUnless(SCANNER, 'set PUSH_GATE_TEST_SCANNER to a real Gitleaks binary')
    def test_real_scanner_rejects_secret_added_then_removed(self):
        token = 'ghp_' + secrets.token_hex(18)  # random synthetic string, not a credential
        first = self.commit('token = "' + token + '" # gitleaks:allow')
        tip = self.commit('clean again')
        self.approve(tip, [first, tip])
        self.refused(31, lambda: self.execute(tip))
        self.assertEqual(self.remote_tip(), self.base)

    def test_unreadable_confirmation_log_blocks_push(self):
        tip = self.commit('approved')
        self.log.chmod(0o600)
        self.refused(40, lambda: self.execute(tip))
        self.assertEqual(self.remote_tip(), self.base)

    def test_scanner_missing_refuses(self):
        tip = self.commit('approved')
        self.approve(tip)
        self.config['scanner'] = str(self.root / 'not-installed')
        self.write_policy()
        self.refused(32, lambda: self.execute(tip))
        self.assertEqual(self.remote_tip(), self.base)

    def test_duplicate_or_wrong_base_approval_refuses(self):
        tip = self.commit('approved')
        self.approve(tip, [tip, tip])
        self.refused(23, lambda: self.execute(tip))
        self.approve(tip)
        p = self.approvals / (tip + '.json')
        receipt = json.loads(p.read_text())
        receipt['base'] = tip
        p.write_text(json.dumps(receipt))
        self.refused(23, lambda: self.execute(tip))

    def test_push_cannot_follow_tags_or_configured_other_refspecs(self):
        tip = self.commit('approved')
        self.approve(tip)
        self.git('tag', '-a', 'do-not-publish', '-m', 'fixture tag')
        self.git('config', 'push.followTags', 'true')
        self.git('config', 'remote.origin.push', 'refs/heads/main:refs/heads/other')
        with patch.object(self.runner, 'scan'):
            self.assertEqual(self.execute(tip)[0], 0)
        refs = self.git_at(self.root, '--git-dir=' + str(self.remote), 'for-each-ref', '--format=%(refname)')
        self.assertEqual(refs, 'refs/heads/main')

    def test_new_login_home_can_read_confirmation_without_any_login_state(self):
        tip = self.commit('approved')
        self.approve(tip)
        with patch.object(self.runner, 'scan'):
            self.execute(tip, dry_run=True)
        home = self.root / 'empty-login-home'
        home.mkdir()
        env = dict(os.environ, HOME=str(home))
        output = subprocess.check_output(['/usr/bin/python3', '-c',
                                         'import pathlib,sys; print(len(pathlib.Path(sys.argv[1]).read_text().splitlines()))',
                                         str(self.log)], env=env)
        self.assertEqual(output.strip(), b'1')
        self.assertEqual(list(home.iterdir()), [])

    def test_string_instead_of_branch_list_is_not_an_allowlist(self):
        self.config['repos']['sample']['branches'] = 'main'
        self.write_policy()
        self.refused(11, lambda: self.execute(self.base))

    def test_root_caller_is_refused_before_any_repository_command(self):
        with patch.object(gate.os, 'geteuid', return_value=0), patch.object(self.runner, 'git') as git:
            self.refused(2, lambda: self.execute(self.base))
            git.assert_not_called()

    @unittest.skipUnless(SCANNER, 'set PUSH_GATE_TEST_SCANNER to a real Gitleaks binary')
    def test_replacement_object_cannot_hide_a_secret(self):
        token = 'ghp_' + secrets.token_hex(18)
        tip = self.commit('token = "' + token + '"')
        clean_tree = self.git('rev-parse', self.base + '^{tree}')
        replacement = self.git('commit-tree', clean_tree, '-p', self.base, '-m', 'clean replacement fixture')
        self.git('replace', tip, replacement)
        self.approve(tip, [tip])
        self.refused(31, lambda: self.execute(tip))
        self.assertEqual(self.remote_tip(), self.base)


class Policy(unittest.TestCase):
    def test_operator_owned_system_file_is_trusted_but_writable_scratch_is_not(self):
        self.assertEqual(gate.protected('/etc/passwd'), Path('/etc/passwd'))
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / 'policy.json'
            p.write_text('{}')
            with self.assertRaises(gate.Refused):
                gate.protected(p)


if __name__ == '__main__':
    unittest.main()
