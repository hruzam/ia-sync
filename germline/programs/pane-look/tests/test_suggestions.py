"""Synthetic rows on an explicitly authorized existing tmux test server, never a live CLI."""
import os
import shlex
import subprocess
import sys
import tempfile
import time
import unittest
import uuid
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/look.sh"
SOCKET = os.environ.get("PANE_LOOK_TEST_SOCKET")
DRAW = r'''
import os, sys, time, tty
tty.setraw(0)
text, x = sys.argv[1], int(sys.argv[2])
os.write(1, ("\x1b[2J\x1b[Hstill fixture\r\n\r\n" + text + "\x1b[0m\x1b[3;" + str(x+1) + "H").encode())
time.sleep(60)
'''


@unittest.skipUnless(SOCKET, "set PANE_LOOK_TEST_SOCKET to an authorized existing test server")
class Suggestions(unittest.TestCase):
    def tm(self, *args):
        return subprocess.check_output(["tmux", "-S", SOCKET, *args], text=True)

    def test_row_classification_and_read_only(self):
        # Refuse the default server and a non-test socket. Never kill a server or change global options.
        self.assertEqual(Path(SOCKET).name, "sandbox-server")
        self.tm("list-sessions")
        session = "pane-look-07-" + uuid.uuid4().hex[:12]
        with tempfile.TemporaryDirectory(prefix="pane-look-07-") as temp:
            draw = Path(temp) / "draw.py"
            draw.write_text(DRAW)
            cases = [
                ("empty", "❯ ", 2, "empty after prompt"),
                ("nbsp", "❯\u00a0\x1b[2mproposed", 2, "suggestion only (dim)"),
                ("suggestion", "❯ \x1b[2mproposed question\x1b[22m", 2, "suggestion only (dim)"),
                ("suggestion-zero", "❯ \x1b[2mproposed", 0, "suggestion only (dim)"),
                ("typed", "❯ typed draft", 13, "text present or uncertain"),
                ("draft-at-start", "❯ typed draft", 2, "text present or uncertain"),
                ("dim-after-text", "❯ \x1b[2mtyped draft", 13, "text present or uncertain"),
                ("mixed", "❯ \x1b[2mghost\x1b[22m draft", 2, "text present or uncertain"),
                ("colour-is-not-dim", "❯ \x1b[38;2;2;2;2mcolour", 2, "text present or uncertain"),
                ("dim-colour", "❯ \x1b[2;38;2;2;2;2mghost", 2, "suggestion only (dim)"),
                ("dialog", "❯ 1. Yes", 2, "text present or uncertain"),
                ("dim-dialog", "❯ \x1b[2m1. Yes", 2, "text present or uncertain"),
                ("not-prompt", "  \x1b[2mghost", 2, "text present or uncertain"),
                ("wrap", "❯ \x1b[2m" + "x" * 85, 2, "text present or uncertain"),
            ]
            try:
                for i, (name, row, x, expected) in enumerate(cases):
                    with self.subTest(name=name):
                        command = shlex.join([sys.executable, str(draw), row, str(x)])
                        if i == 0:
                            pane = self.tm("new-session", "-d", "-s", session, "-x", "80", "-y", "24",
                                           "-P", "-F", "#{pane_id}", command).strip()
                        else:
                            self.assertEqual(self.tm("display", "-p", "-t", pane, "#{session_name}").strip(), session)
                            pane = self.tm("new-window", "-d", "-t", session, "-P", "-F", "#{pane_id}", command).strip()
                        deadline = time.monotonic() + 5
                        while "still fixture" not in self.tm("capture-pane", "-p", "-t", pane):
                            self.assertLess(time.monotonic(), deadline)
                            time.sleep(.05)
                        before = self.tm("capture-pane", "-p", "-e", "-t", pane)
                        caret = self.tm("display", "-p", "-t", pane, "#{cursor_x} #{cursor_y}")
                        result = subprocess.run(["bash", str(SCRIPT), "-S", SOCKET, pane],
                                                capture_output=True, text=True, timeout=10)
                        self.assertEqual((result.returncode, result.stderr), (0, ""))
                        self.assertIn("input row: " + expected, result.stdout)
                        self.assertEqual(self.tm("capture-pane", "-p", "-e", "-t", pane), before)
                        self.assertEqual(self.tm("display", "-p", "-t", pane, "#{cursor_x} #{cursor_y}"), caret)
            finally:
                # Only the session we created, on the explicit test server.
                if subprocess.run(["tmux", "-S", SOCKET, "has-session", "-t", "=" + session],
                                  capture_output=True).returncode == 0:
                    self.tm("kill-session", "-t", "=" + session)


if __name__ == "__main__":
    unittest.main()
