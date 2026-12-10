import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location('keyboard', ROOT / 'zsh/push-gate/push_gate_keyboard.py')
keyboard = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(keyboard)


class ApprovalKeyboard(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix='g12-test-')
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.remote = self.root / 'remote.git'
        self.git_at(self.root, 'init', '-q', '--bare', str(self.remote))
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'user.name', 'Keyboard fixture')
        self.git('config', 'user.email', 'keyboard@example.invalid')
        self.git('remote', 'add', 'origin', str(self.remote))
        self.base = self.commit('base')
        self.git('push', '-q', 'origin', 'main')
        self.first = self.commit('first candidate')
        self.tip = self.commit('second candidate')
        self.approvals = self.root / 'approvals'
        self.approvals.mkdir()
        self.policy = self.root / 'policy.json'
        self.log = self.root / 'attempts.jsonl'
        self.config = dict(schema=1, approvals=str(self.approvals), repos={
            'sample': dict(common_dir=str(self.repo / '.git'), remote=str(self.remote), branches=['main'])})
        self.write_policy()
        self.engine = keyboard.Keyboard(cwd=self.repo,
            source=ROOT / 'germline/programs/push-gate/scripts',
            policy=self.policy, approvals=self.approvals, log=self.log)
        # Privileged ownership is not simulated as a successful real root check.
        # These fixtures retain actual regular-file/symlink/mode checks only.
        def fixture_file(path, uid):
            path = Path(path)
            mode = path.lstat().st_mode
            if not stat.S_ISREG(mode) or mode & 0o022:
                raise ValueError('untrusted fixture file')
            return path
        for mock in (patch.object(keyboard, 'protected_directory'),
                     patch.object(self.engine.gate, 'protected', side_effect=fixture_file)):
            mock.start()
            self.addCleanup(mock.stop)
        self.output = io.StringIO()
        redirect = contextlib.redirect_stdout(self.output)
        redirect.__enter__()
        self.addCleanup(redirect.__exit__, None, None, None)

    def git_at(self, cwd, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        env.update(GIT_CONFIG_GLOBAL='/dev/null', GIT_CONFIG_NOSYSTEM='1', GIT_NO_REPLACE_OBJECTS='1')
        return subprocess.check_output(['/usr/bin/git', *args], cwd=cwd, env=env,
                                       stderr=subprocess.DEVNULL).decode().strip()

    def git(self, *args):
        return self.git_at(self.repo, *args)

    def commit(self, message):
        (self.repo / 'file.txt').write_text(message)
        self.git('add', 'file.txt')
        self.git('commit', '-q', '-m', message)
        return self.git('rev-parse', 'HEAD')

    def write_policy(self):
        self.policy.write_text(json.dumps(self.config))

    def destination(self):
        return self.approvals / (self.tip + '.json')

    def install_fixture(self, *args, data=None):
        self.assertEqual(args, ('/usr/bin/install', '-T', '-o', 'root', '-g', 'root', '-m', '0644',
                                '/dev/stdin', str(self.destination())))
        self.destination().write_bytes(data)
        self.destination().chmod(0o644)

    def approve(self):
        self.engine.approve('sample', 'main', self.tip)

    def test_exact_commit_set_reviewed_and_same_bytes_installed(self):
        with patch.object(keyboard, 'confirm', return_value=True), \
                patch.object(keyboard, 'privileged', side_effect=self.install_fixture) as sudo:
            self.approve()
        data = sudo.call_args.kwargs['data']
        self.assertEqual(self.destination().read_bytes(), data)
        self.assertEqual(json.loads(data)['commits'], [self.first, self.tip])
        self.assertEqual(json.loads(data)['base'], self.base)
        self.assertIn('first candidate', self.output.getvalue())
        self.assertIn('second candidate', self.output.getvalue())
        self.assertIn(data.decode(), self.output.getvalue())
        self.assertEqual(self.git_at(self.root, '--git-dir=' + str(self.remote), 'rev-parse', 'main'), self.base)

    def test_cancel_creates_no_receipt_and_does_not_fetch(self):
        before = {p.relative_to(self.repo): p.read_bytes() for p in (self.repo / '.git').rglob('*') if p.is_file()}
        with patch.object(keyboard, 'confirm', return_value=False), patch.object(keyboard, 'privileged') as sudo:
            self.approve()
        self.assertEqual(list(self.approvals.iterdir()), [])
        self.assertEqual(before, {p.relative_to(self.repo): p.read_bytes() for p in (self.repo / '.git').rglob('*') if p.is_file()})
        sudo.assert_not_called()

    def test_symlink_target_is_refused_before_any_confirmation(self):
        victim = self.root / 'victim'; victim.write_text('unchanged')
        self.destination().symlink_to(victim)
        with patch.object(keyboard, 'confirm') as confirm, patch.object(keyboard, 'privileged') as sudo:
            with self.assertRaises(ValueError):
                self.approve()
        self.assertEqual(victim.read_text(), 'unchanged')
        confirm.assert_not_called(); sudo.assert_not_called()

    def test_target_protection_rechecked_after_confirmation(self):
        def replace_target(message):
            self.destination().symlink_to(self.policy)
            return True
        with patch.object(keyboard, 'confirm', side_effect=replace_target), patch.object(keyboard, 'privileged') as sudo:
            with self.assertRaises(ValueError):
                self.approve()
        sudo.assert_not_called()

    def test_wrong_repo_ref_worktree_and_origin_refuse_before_sudo(self):
        with patch.object(keyboard, 'confirm') as confirm, patch.object(keyboard, 'privileged') as sudo:
            for repo, branch in [('unlisted', 'main'), ('sample', 'other')]:
                with self.assertRaises(ValueError):
                    self.engine.approve(repo, branch, self.tip)
            self.config['repos']['sample']['common_dir'] = str(self.root / 'wrong.git')
            self.write_policy()
            with self.assertRaises(ValueError): self.approve()
            self.config['repos']['sample']['common_dir'] = str(self.repo / '.git'); self.write_policy()
            self.git('remote', 'set-url', '--push', 'origin', str(self.root / 'wrong.git'))
            with self.assertRaises(ValueError): self.approve()
        confirm.assert_not_called(); sudo.assert_not_called()

    def test_empty_outgoing_set_refuses(self):
        with patch.object(keyboard, 'privileged') as sudo:
            with self.assertRaises(ValueError):
                self.engine.approve('sample', 'main', self.base)
        sudo.assert_not_called()

    def test_linked_worktree_uses_same_registered_common_directory(self):
        worktree = self.root / 'linked'
        self.git('worktree', 'add', '-q', '--detach', str(worktree), self.tip)
        self.engine.runner.cwd = worktree
        with patch.object(keyboard, 'confirm', return_value=True), \
                patch.object(keyboard, 'privileged', side_effect=self.install_fixture):
            self.approve()
        self.assertEqual(json.loads(self.destination().read_bytes())['tip'], self.tip)

    def test_install_failure_does_not_claim_success(self):
        with patch.object(keyboard, 'confirm', return_value=True), \
                patch.object(keyboard, 'privileged', side_effect=subprocess.CalledProcessError(1, ['sudo'])):
            with self.assertRaises(subprocess.CalledProcessError): self.approve()
        self.assertFalse(self.destination().exists())
        self.assertNotIn('Installed ', self.output.getvalue())

    def test_list_and_revoke_only_named_receipt(self):
        with patch.object(keyboard, 'confirm', return_value=True), \
                patch.object(keyboard, 'privileged', side_effect=self.install_fixture): self.approve()
        self.output.truncate(0); self.output.seek(0)
        self.engine.list()
        self.assertIn('"sample"\t"refs/heads/main"\t"' + self.tip + '"\t2', self.output.getvalue())
        other = self.approvals / ('a' * 40 + '.json'); other.write_text('preserve')
        def remove_fixture(*args, data=None):
            self.assertEqual(args, ('/usr/bin/rm', '--', str(self.destination())))
            self.destination().unlink()
        with patch.object(keyboard, 'confirm', return_value=False), patch.object(keyboard, 'privileged') as sudo:
            self.engine.revoke(self.tip)
            sudo.assert_not_called()
        self.assertTrue(self.destination().exists())
        with patch.object(keyboard, 'confirm', return_value=True), \
                patch.object(keyboard, 'privileged', side_effect=remove_fixture): self.engine.revoke(self.tip)
        self.assertFalse(self.destination().exists()); self.assertTrue(other.exists())

    def test_invalid_sha_and_malformed_receipt_refuse(self):
        for tip in ('../../policy', '-f', 'abc', 'A' * 40):
            with self.assertRaises(ValueError): self.engine.revoke(tip)
        self.destination().write_text('{}')
        with self.assertRaises(ValueError): self.engine.list()

    def test_last_n_log_lines_are_readable_and_terminal_escaped(self):
        rows = [dict(utc=str(i), caller='seat\x1b[2J', repo='sample', ref='refs/heads/main',
                     base=self.base, sha=self.tip, result=0, dry_run=True) for i in range(4)]
        self.log.write_text(''.join(json.dumps(row) + '\n' for row in rows))
        self.engine.show_log(2)
        lines = self.output.getvalue().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[1].startswith('"2"\t'))
        self.assertIn('\\u001b[2J', lines[1]); self.assertNotIn('\x1b', self.output.getvalue())
        with self.assertRaises(ValueError): self.engine.show_log(0)

    def test_symlink_log_refuses(self):
        self.log.symlink_to(self.policy)
        with self.assertRaises(OSError): self.engine.show_log(20)


class RealReadOnlyChecks(unittest.TestCase):
    def test_directory_checks_reject_symlinks_and_writable_parent(self):
        keyboard.protected_directory(Path('/etc'))
        with self.assertRaises(ValueError): keyboard.protected_directory(Path('/tmp'))
        with tempfile.TemporaryDirectory(prefix='g12-dir-') as scratch:
            link = Path(scratch) / 'link'; link.symlink_to('/etc', target_is_directory=True)
            with self.assertRaises(ValueError): keyboard.protected_directory(link)

    def test_confirm_defaults_no_and_rejects_nonterminal(self):
        with patch.object(keyboard.sys.stdin, 'isatty', return_value=True):
            for answer in ('', 'no', 'n', 'sure'):
                with patch('builtins.input', return_value=answer): self.assertFalse(keyboard.confirm('review'))
            with patch('builtins.input', side_effect=EOFError): self.assertFalse(keyboard.confirm('review'))
            with patch('builtins.input', return_value='yes'): self.assertTrue(keyboard.confirm('review'))
        with patch.object(keyboard.sys.stdin, 'isatty', return_value=False):
            with self.assertRaises(ValueError): keyboard.confirm('review')

    def test_root_cli_refuses_before_loading_helpers(self):
        with patch.object(keyboard.os, 'geteuid', return_value=0), patch.object(keyboard, 'Keyboard') as constructor, \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(keyboard.main(['list']), 1)
        constructor.assert_not_called()


if __name__ == '__main__':
    unittest.main()
