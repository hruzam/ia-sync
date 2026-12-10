"""doc-locate: scripts/locate.sh on synthetic documents in a temp dir. Run: python3 -m unittest -v test_locate"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

LOCATE = Path(__file__).resolve().parents[1] / "scripts/locate.sh"
DOC = """---
nav:
  - {at: "## Tools", read: wake}
---
# Kit

## Tools

- **pane-look** — read one pane · owner A · `before: typing`
  second line of the pane-look row
- **doorbell** — watch files · owner B

```sh
## not a heading inside a code block
- **pane-look** — not a row either
```

## Roster

- **live roster** — tmux listing
"""
DUP = "# D\n\n## A\n\n- **x** — one\n- **x** — two\n\n## A\n\ntext\n"


class Locate(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="doc-locate-"))
        self.doc = self.dir / "kit.md"
        self.doc.write_text(DOC)
        (self.dir / "dup.md").write_text(DUP)

    def run_(self, *args):
        return subprocess.run(["bash", str(LOCATE), *args], capture_output=True, text=True, cwd=self.dir)

    def test_one_string_locator_prints_exactly_the_row(self):
        r = self.run_('kit.md · ## Tools · row "pane-look"')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines(), ["- **pane-look** — read one pane · owner A · `before: typing`",
                                                 "  second line of the pane-look row"])

    def test_argument_form_and_section_only(self):
        r = self.run_("kit.md", "## Roster")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.splitlines()[0], "## Roster")
        self.assertIn("- **live roster** — tmux listing", r.stdout)
        self.assertNotIn("pane-look", r.stdout)

    def test_section_stops_at_next_h2_and_ignores_code_blocks(self):
        r = self.run_("kit.md", "## Tools")
        self.assertIn("## not a heading inside a code block", r.stdout)   # code content stays inside the section
        self.assertNotIn("## Roster", r.stdout)

    def test_row_inside_code_block_does_not_count(self):
        r = self.run_('kit.md · ## Tools · row "pane-look"')
        self.assertEqual(r.returncode, 0, "the fake row in the code block must not make the label ambiguous")

    def test_missing_or_ambiguous_prints_nothing_and_exits_3(self):
        for args in (['kit.md · ## Nope · row "x"'], ['kit.md · ## Tools · row "missing"'],
                     ["dup.md", "## A"], ['dup.md · ## A · row "x"'], ["nofile.md", "## A"]):
            with self.subTest(args=args):
                r = self.run_(*args)
                self.assertEqual((r.returncode, r.stdout), (3, ""), r.stderr)

    def test_h1_introduction_is_a_section(self):
        r = self.run_('kit.md · # Kit')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines()[0], "# Kit")
        self.assertNotIn("## Tools", r.stdout)

    def test_usage_errors_exit_2(self):
        for args in ([], ["kit.md", "Tools"], ["--check"], ["a", "## b", "c", "d"]):
            with self.subTest(args=args):
                self.assertEqual(self.run_(*args).returncode, 2)

    def test_check_reports_duplicates_and_passes_clean_docs(self):
        clean = self.run_("--check", "kit.md")
        self.assertEqual(clean.returncode, 0)
        bad = self.run_("--check", "dup.md")
        self.assertEqual(bad.returncode, 4)
        self.assertIn("duplicate H2: ## A", bad.stdout)
        self.assertIn("duplicate row label in ## A :: x", bad.stdout)

    def test_pointers_checks_every_written_locator(self):
        (self.dir / "brief.md").write_text(
            "# Brief\n\n## Refs\n\n- see `kit.md · ## Tools · row \"doorbell\"`\n"
            "- and `kit.md · ## Gone · row \"x\"`\n- template `<path> · ## <H2>` is skipped\n")
        r = self.run_("--pointers", "brief.md")
        self.assertEqual(r.returncode, 4)
        self.assertIn('ok    kit.md · ## Tools · row "doorbell"', r.stdout)
        self.assertIn('MISS  kit.md · ## Gone · row "x"', r.stdout)
        self.assertIn("pointers: 2 checked, 1 missing", r.stdout)

    def test_map_lists_files_with_their_own_labels(self):
        m = self.dir / "m"; (m / "sub").mkdir(parents=True)
        (m / "a.md").write_text('---\nname: a\ndescription: "Reads one pane, read only."\n---\n# Ignored H1\n')
        (m / "sub" / "b.md").write_text("```sh\n# not a heading\n```\n# Bee guide\n")
        (m / "c.md").write_text("plain text, no heading\n")
        r = self.run_("--map", "m")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines(), ["a.md  Reads one pane, read only.", "c.md  (no label)", "sub/b.md  Bee guide"])
        self.assertIn("map: 3 files, 1 without a label", r.stderr)
        self.assertEqual(self.run_("--map", "m", "1").stdout.count("\n"), 2)   # depth 1 hides sub/
        (m / "late.md").write_text("x\n" * 50 + "# Too late\n")
        self.assertIn("late.md  (no label)", self.run_("--map", "m").stdout)   # label search is bounded to 40 lines
        self.assertIn("depth 2", self.run_("--map", "m").stderr)

    def test_map_stays_in_tree_and_fails_visibly(self):
        m = self.dir / "t"; m.mkdir()
        outside = self.dir / "outside.md"; outside.write_text("# Outside secret\n")
        (m / "link.md").symlink_to(outside)                        # symlink: not followed, not listed
        (m / "folder.md").mkdir()                                  # directory named *.md: not a document
        (m / "tilde.md").write_text("~~~\n# not this\n~~~\n# Real H1\n")
        r = self.run_("--map", "t/")                               # trailing slash keeps paths relative
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines(), ["tilde.md  Real H1"])
        self.assertNotIn("Outside secret", r.stdout)
        bad = self.run_("--map", "t", "99999")                     # out-of-range depth is refused, not a silent 0-file map
        self.assertEqual(bad.returncode, 2)
        (m / "locked.md").write_text("# L\n"); (m / "locked.md").chmod(0)
        locked = self.run_("--map", "t")
        (m / "locked.md").chmod(0o644)
        self.assertEqual(locked.returncode, 5)                     # unreadable file → incomplete scan → nonzero
        self.assertIn("cannot read", locked.stderr)

    def test_tilde_fence_does_not_create_a_heading(self):
        (self.dir / "f.md").write_text("# F\n\n## A\n\n~~~\n## not a heading\n~~~\n")
        self.assertEqual(self.run_("f.md", "## not a heading").returncode, 3)

    def test_mixed_fences_close_only_on_their_own_marker(self):
        doc = "# Real\n\n## Outer\n\n```md\n~~~\n# Example H1\n## Example H2\n~~~\n```\n"
        (self.dir / "mix.md").write_text(doc)
        (self.dir / "mixdir").mkdir(); (self.dir / "mixdir" / "mix.md").write_text("```md\n~~~\n# Example H1\n~~~\n```\n# Real\n")
        self.assertEqual(self.run_("mix.md", "## Example H2").returncode, 3)       # stays inside the outer ``` block
        self.assertEqual(self.run_("--map", "mixdir").stdout.splitlines(), ["mix.md  Real"])
        self.assertEqual(self.run_("--check", "mix.md").returncode, 0)

    def test_geo_global_and_local_trees_same_pattern(self):
        home = self.dir / "home"; g = home / ".germline" / "programs" / "x"; g.mkdir(parents=True)
        (g / "controller.md").write_text('---\nname: x\ndescription: "Does x."\n---\n# X\n')
        root = self.dir / "proj"; lg = root / ".germline" / "agents" / "h"; lg.mkdir(parents=True)
        (root / "AGENTS.md").write_text("# Proj — read first\n")          # not in the map: loaded at startup anyway
        (root / ".germline" / "head.md").write_text("# Local head\n")
        (lg / "proj.md").write_text("# h · proj addendum\n")
        (root / ".germline" / "cfg.json").write_text('{"_meta": {"role": "Local config."}}')
        (root / ".germline" / "bare.json").write_text('{"a": 1}')
        (root / ".germline" / "link.md").symlink_to(root / ".germline" / "head.md")
        env = dict(os.environ, HOME=str(home))
        r = subprocess.run(["bash", str(LOCATE), "--geo", "both", str(root)], capture_output=True, text=True, cwd=self.dir, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = r.stdout
        self.assertIn("## global · ~/.germline", out)
        self.assertIn("- **programs/x/controller.md** — Does x.", out)
        self.assertIn("## local · " + str(root.resolve()) + "/.germline", out)
        for row in ("- **head.md** — Local head", "- **agents/h/proj.md** — h · proj addendum",
                    "- **cfg.json** — Local config.", "- **bare.json** — (no label)"):
            self.assertIn(row, out)
        self.assertNotIn("AGENTS.md", out)
        self.assertNotIn("link.md", out)
        self.assertIn("geo: 5 files, 1 without a label, 0 unreadable", r.stderr)
        none = self.dir / "nolayer"; none.mkdir()
        n = subprocess.run(["bash", str(LOCATE), "--geo", "local", str(none)], capture_output=True, text=True, env=env)
        self.assertEqual(n.returncode, 0); self.assertIn("(no local .germline)", n.stdout)
        self.assertEqual(subprocess.run(["bash", str(LOCATE), "--geo", "everywhere"], capture_output=True, text=True).returncode, 2)

    def test_geo_refuses_linked_scope_and_declares_depth(self):
        real = self.dir / "realgerm" / "a" / "b" / "c" / "d"; real.mkdir(parents=True)
        (self.dir / "realgerm" / "top.md").write_text("# Top\n")
        (real / "deep.md").write_text("# Too deep\n")                      # depth 5 from the scope root
        home = self.dir / "h1"; home.mkdir(); (home / ".germline").symlink_to(self.dir / "realgerm")
        linked = subprocess.run(["bash", str(LOCATE), "--geo", "global"], capture_output=True, text=True,
                                env=dict(os.environ, HOME=str(home)))
        self.assertEqual(linked.returncode, 5); self.assertIn("symlink", linked.stderr)
        home2 = self.dir / "h2"; home2.mkdir(); (self.dir / "realgerm").rename(home2 / ".germline")
        ok = subprocess.run(["bash", str(LOCATE), "--geo", "global"], capture_output=True, text=True,
                            env=dict(os.environ, HOME=str(home2)))
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("- **top.md** — Top", ok.stdout); self.assertNotIn("deep.md", ok.stdout)
        self.assertIn("· depth 4", ok.stderr)                            # the bound is stated; no second scan
        proj = self.dir / "p2"; proj.mkdir(); (proj / ".germline").symlink_to(home2 / ".germline")
        lp = subprocess.run(["bash", str(LOCATE), "--geo", "local", str(proj)], capture_output=True, text=True)
        self.assertEqual(lp.returncode, 5)

    def test_pointers_work_with_a_relative_launcher_path(self):
        (self.dir / "brief2.md").write_text('- see `kit.md · ## Tools · row "doorbell"`\n')
        rel = os.path.relpath(LOCATE, self.dir)                    # launched as e.g. ../../scripts/locate.sh
        r = subprocess.run(["bash", rel, "--pointers", "brief2.md"], capture_output=True, text=True, cwd=self.dir)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("pointers: 1 checked, 0 missing", r.stdout)

    def test_read_only(self):
        before = {p: p.read_bytes() for p in self.dir.iterdir()}
        self.run_('kit.md · ## Tools · row "doorbell"'); self.run_("--check", "dup.md")
        self.assertEqual({p: p.read_bytes() for p in self.dir.iterdir()}, before)


if __name__ == "__main__":
    unittest.main()
