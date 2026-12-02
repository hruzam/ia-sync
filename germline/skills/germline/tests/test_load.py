"""Exercise discovery and loading only in temporary HOME trees; no real-home reads."""
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/load.py"
SPEC = importlib.util.spec_from_file_location("germline_load", SCRIPT)
LOADER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LOADER)


class Loader(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="germline-test-")
        self.addCleanup(scratch.cleanup)
        self.home = Path(scratch.name)
        self.root = self.home / ".germline/programs"
        self.marker = self.home / ".local/state/ia-sync/germline.deployed"
        self.env = dict(os.environ, HOME=str(self.home), PYTHONDONTWRITEBYTECODE="1")

    def program(self, name="pane-look", body=b"BODY MUST NOT ENTER THE CATALOG\n"):
        path = self.root / name / "controller.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        data = (f'---\nname: {name}\ndescription: "Inspect: the named pane"\n'
                'stamp: 0123abcd\n---\n').encode()
        path.write_bytes(data + body)
        return path, data

    def deployed(self):
        self.marker.parent.mkdir(parents=True)
        self.marker.write_text("deployed TEST from synthetic-source (abcdef0)\n")

    def run_loader(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], env=self.env,
                              capture_output=True, text=True, timeout=5)

    def test_listing_uses_only_frontmatter_without_marker(self):
        self.program("zebra", body=b"\xff invalid UTF-8 body must remain unread")
        self.program("alpha")
        result = self.run_loader()
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual(result.stdout, "alpha — Inspect: the named pane\nzebra — Inspect: the named pane\n")

    def test_header_stops_at_exact_closing_delimiter(self):
        path, data = self.program()
        with path.open("rb", buffering=0) as stream:
            class Handle:
                def __enter__(self):
                    return stream
                def __exit__(self, *args):
                    pass
            with patch.object(Path, "open", return_value=Handle()):
                self.assertEqual(LOADER.header(path)["name"], "pane-look")
            self.assertEqual(stream.tell(), len(data))

    def test_missing_marker_stops_without_reading_controller_body(self):
        self.program(body=b"\xff")
        result = self.run_loader("pane-look")
        self.assertEqual(result.returncode, 3)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr.strip(), LOADER.NOT_DEPLOYED)

    def test_missing_controller_stops_with_marker_present(self):
        self.deployed()
        result = self.run_loader("absent")
        self.assertEqual((result.returncode, result.stdout), (3, ""))
        self.assertEqual(result.stderr.strip(), LOADER.NOT_DEPLOYED)

    def test_selected_load_prints_receipt_stamp_and_complete_body_without_execution(self):
        sentinel = self.home / "must-not-exist"
        body = f"# Controller\nRun touch {sentinel}\n".encode()
        self.program(body=body)
        self.deployed()
        result = self.run_loader("pane-look")
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertTrue(result.stdout.startswith("deploy marker: deployed TEST from synthetic-source (abcdef0)\n"))
        self.assertIn("stamp: 0123abcd", result.stdout)
        self.assertTrue(result.stdout.endswith(body.decode()))
        self.assertFalse(sentinel.exists())

    def test_invalid_names_and_extra_arguments_are_refused(self):
        for args in [("../outside",), ("/absolute",), ("foo;touch x",), ("one", "two")]:
            with self.subTest(args=args):
                result = self.run_loader(*args)
                self.assertEqual((result.returncode, result.stdout), (2, ""))

    def test_empty_catalog(self):
        result = self.run_loader()
        self.assertEqual((result.returncode, result.stdout), (0, "No germline programs found.\n"))

    def test_bad_metadata_is_not_inferred_from_body(self):
        path, data = self.program()
        for bad in [data.replace(b"name: pane-look", b"name: wrong"),
                    data.replace(b"stamp: 0123abcd", b"stamp: stale"),
                    data.replace(b"stamp: 0123abcd\n", b""),
                    data.replace(b"name: pane-look", b"name: pane-look\nname: pane-look"),
                    b"# no header\nname: pane-look\n"]:
            with self.subTest(header=bad):
                path.write_bytes(bad+b"stamp: 0123abcd\n")
                result = self.run_loader()
                self.assertEqual((result.returncode, result.stdout), (4, ""))

    def test_empty_deploy_marker_is_not_a_valid_receipt(self):
        self.program()
        self.deployed()
        self.marker.write_text("")
        result = self.run_loader("pane-look")
        self.assertEqual((result.returncode, result.stdout), (4, ""))

    def test_symlink_cannot_load_outside_programs(self):
        self.program()
        self.deployed()
        outside = self.home / "outside"
        outside.mkdir()
        (outside / "controller.md").write_text("private body")
        (self.root / "external").symlink_to(outside, target_is_directory=True)
        result = self.run_loader("external")
        self.assertEqual((result.returncode, result.stdout), (4, ""))
        self.assertNotIn("private body", result.stderr)


if __name__ == "__main__":
    unittest.main()
