import importlib.util
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("check_instructions", Path(__file__).parents[1] / "check-instructions.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class InstructionCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.repo = self.home / "repo"
        self.write(self.repo / ".git", "gitdir: elsewhere\n")
        for path in [self.home / ".codex/AGENTS.md", self.home / ".claude/CLAUDE.md",
                     self.repo / "codex/AGENTS.md", self.repo / "claude/CLAUDE.md"]:
            self.write(path, "global\n" * 20)

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def report(self, projects=None):
        return "\n".join(check.inspect(self.repo, self.home, projects or [self.repo], 120))

    def test_budget_boundary_and_no_mutation(self):
        doc = self.write(self.repo / "AGENTS.md", "rule\n" * 100)
        self.assertNotIn("WARN over budget", self.report())
        doc.write_text(doc.read_text() + "extra\n")
        before = doc.read_bytes()
        report = self.report()
        self.assertIn("121/120", report)
        self.assertIn("WARN over budget: codex", report)
        self.assertIn("WARN over budget: claude", report)
        self.assertEqual(doc.read_bytes(), before)

    def test_home_duplicate_warned_and_claude_counts_it(self):
        extra = self.write(self.home / "AGENTS.md", "ancestor\n" * 33)
        report = self.report()
        self.assertIn(f"WARN unmanaged entry: {extra}", report)
        self.assertNotIn(extra, check.codex_paths(self.repo))
        self.assertIn(extra, check.claude_paths(self.repo, self.home))

    def test_codex_root_and_empty_override(self):
        root = self.write(self.repo / "AGENTS.md", "root\n")
        self.write(self.repo / "AGENTS.override.md", "")
        child = self.repo / "child"
        local = self.write(child / "AGENTS.override.md", "child\n")
        self.write(child / "AGENTS.md", "suppressed\n")
        self.assertEqual(check.codex_paths(child), [root, local])
        self.assertNotIn(f"unmanaged entry: {root}", self.report([child]))
        child_override = self.write(self.home / ".codex/AGENTS.override.md", "")
        self.assertIn("21/120", self.report())
        self.assertIn(f"unmanaged entry: {child_override}", self.report())

    def test_no_git_means_current_directory_only(self):
        self.write(self.home / "AGENTS.md", "ancestor\n")
        cwd = self.home / "plain/child"
        doc = self.write(cwd / "AGENTS.md", "local\n")
        self.assertEqual(check.codex_paths(cwd), [doc])

    def test_claude_import_cycle_deduplicated(self):
        agents = self.write(self.repo / "AGENTS.md", "@CLAUDE.md\nrule\n")
        wrapper = self.write(self.repo / "CLAUDE.md", "@AGENTS.md\n")
        self.assertEqual(check.claude_paths(self.repo, self.home), [wrapper])
        counts, notes = check.count_files([wrapper, agents], True)
        self.assertEqual(sum(n for _, n in counts), 3)
        self.assertFalse(notes)

    def test_unknown_import_not_read_and_fenced_import_ignored(self):
        wrapper = self.write(self.repo / "CLAUDE.md", "@private.md\n```\n@missing/AGENTS.md\n```\n")
        secret = self.write(self.repo / "private.md", "do not read\n" * 500)
        counts, notes = check.count_files([wrapper], True)
        self.assertEqual(counts, [(wrapper, 4)])
        self.assertEqual(len(notes), 1)
        self.assertIn("unexpanded import", notes[0])

    def test_seat_mention_is_not_an_import(self):
        path = self.write(self.repo / "CLAUDE.md", "  @Trajectory/@Delta — keep the gate.\n")
        counts, notes = check.count_files([path], True)
        self.assertEqual(counts, [(path, 1)])
        self.assertFalse(notes)

    def test_missing_global_warns_and_source_preview_counted(self):
        (self.home / ".codex/AGENTS.md").unlink()
        report = self.report()
        self.assertIn("WARN incomplete codex [live]", report)
        self.assertIn("codex [source-global preview]", report)

    def test_unreadable_is_incomplete_not_clean(self):
        with patch.object(Path, "read_text", side_effect=PermissionError):
            counts, notes = check.count_files([self.home / ".codex/AGENTS.md"], False)
        self.assertFalse(counts)
        self.assertIn("PermissionError", notes[0])

    def test_cli_default_is_revised_200_budget(self):
        self.write(self.repo / "AGENTS.md", "rule\n" * 180)
        result = subprocess.run([sys.executable, str(Path(check.__file__)),
                                 "--home", str(self.home), "--repo", str(self.repo),
                                 "--project", str(self.repo)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("200/200", result.stdout)
        self.assertNotIn("WARN over budget", result.stdout)

    def test_global_without_source_route_is_unmanaged(self):
        (self.repo / "codex/AGENTS.md").unlink()
        report = self.report()
        self.assertIn(f"WARN unmanaged entry: {self.home / '.codex/AGENTS.md'}", report)

    def test_broken_symlink_is_warned(self):
        path = self.home / "CLAUDE.md"
        path.symlink_to(self.home / "absent")
        report = self.report()
        self.assertIn(f"WARN unmanaged entry: {path}", report)
        self.assertIn("WARN incomplete claude", report)


if __name__ == "__main__":
    unittest.main()
