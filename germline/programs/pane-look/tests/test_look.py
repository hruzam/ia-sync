"""pane-look: scripts/look.sh against a tmux server of its own, on a private socket (POINT 46).

Run: PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s germline/programs/pane-look/tests

Each test starts its own server (-S, a socket in a fresh temp dir), opens one pane, and kills only that server.
TMUX is unset and TMUX_TMPDIR points into the temp dir. The `tmux` that look.sh finds on its PATH is a shim: it logs
each call and forwards only calls naming this test's socket, so no call of the script can reach the default server.
The pane runs a small raw-mode program that draws a Claude-like input row and records every byte it receives.
"""
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "look.sh"
TMUX = shutil.which("tmux")
TYPING = ("send-keys", "paste-buffer", "set-buffer", "load-buffer")  # the four typing words
ALIASES = ("send", "pasteb", "setb", "loadb")  # tmux's own short names for them
READS = {"display", "capture-pane"}  # the only tmux commands look.sh may run
PANE = r'''
import os, sys, time, tty
record, mode = sys.argv[1], sys.argv[2]
tty.setraw(0)
os.write(1, "a still pane\r\n\r\n\u276f ".encode())
os.set_blocking(0, False)
tick = 0
while True:
    try:
        data = os.read(0, 1024)
    except BlockingIOError:
        data = None
    if data == b"":
        break
    if data:
        with open(record, "ab") as out:
            out.write(data)
    if mode == "tick":
        tick += 1
        os.write(1, f"\x1b7\x1b[1;30Htick {tick}\x1b8".encode())
    time.sleep(0.2)
'''
SHIM = '''#!/bin/sh
printf '%s\\n' "$*" >> {log}
[ "$1" = -S ] && [ "$2" = {socket} ] || {{ echo "shim: refused a call without the test's socket" >&2; exit 97; }}
exec {tmux} "$@"
'''


class Look(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if TMUX is None:
            raise RuntimeError("pane-look tests require tmux on PATH")

    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="pl-")
        self.addCleanup(scratch.cleanup)
        self.base = Path(scratch.name)
        self.socket = self.base / "look.sock"
        if len(os.fsencode(self.socket)) >= 100:
            self.fail("test socket path is too long; set TMPDIR to a shorter writable directory")
        self.record = self.base / "received.bin"
        self.log = self.base / "tmux-calls.log"
        (self.base / "pane.py").write_text(PANE)
        bin_dir = self.base / "bin"
        bin_dir.mkdir()
        shim = bin_dir / "tmux"
        shim.write_text(SHIM.format(log=shlex.quote(str(self.log)), socket=shlex.quote(str(self.socket)),
                                    tmux=shlex.quote(TMUX)))
        shim.chmod(0o755)
        self.env = {"PATH": f"{bin_dir}:{os.environ.get('PATH', os.defpath)}", "HOME": str(self.base), "LANG": "C.UTF-8",
                    "TERM": "xterm-256color", "TMUX_TMPDIR": str(self.base)}  # no TMUX

    def tmux(self, *args, check=True):
        """The test's own calls: straight to tmux, never through the shim, always on the private socket."""
        return subprocess.run([TMUX, "-S", str(self.socket), "-f", "/dev/null", *args], env=self.env,
                              capture_output=True, text=True, timeout=10, check=check)

    def start(self, mode="still"):
        command = shlex.join([sys.executable, str(self.base / "pane.py"), str(self.record), mode])
        pane = self.tmux("new-session", "-d", "-s", "look", "-x", "80", "-y", "24", "-P", "-F", "#{pane_id}",
                         command).stdout.strip()
        self.addCleanup(self.tmux, "kill-server", check=False)  # only this test's server
        self.wait(lambda: "\u276f" in self.screen(pane))
        return pane

    def screen(self, pane, *flags):
        return self.tmux("capture-pane", "-p", *flags, "-t", pane).stdout

    def wait(self, ok, seconds=10):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if ok():
                return
            time.sleep(0.1)
        self.fail("timed out")

    def look(self, pane):
        return subprocess.run(["bash", str(SCRIPT), "-S", str(self.socket), pane], env=self.env,
                              capture_output=True, text=True, timeout=20)

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_reports_the_pane_settled_with_the_caret_after_the_prompt(self):
        pane = self.start()
        result = self.look(pane)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        lines = result.stdout.splitlines()
        self.assertRegex(lines[0], r"^looked \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertIn(f" {pane} ", lines[1])  # the report names the pane
        self.assertIn("dead=0 in_mode=0 x=2 y=2 h=24", lines[1])
        self.assertIn("settled: yes (two reads 1 s apart equal)", lines)
        self.assertIn(">  2| M-bM-^]M-/", lines)  # the input row at cursor_y, its bytes made visible by cat -v
        self.assertIn("--- plain text of the input row: [\u276f]", lines)
        # Every tmux call of the script went to this socket, and each was a read.
        self.assertTrue(self.calls())
        for call in self.calls():
            prefix = f"-S {self.socket} "
            self.assertTrue(call.startswith(prefix), call)
            self.assertIn(call[len(prefix):].split()[0], READS, call)

    def test_a_moving_pane_is_not_settled(self):
        pane = self.start("tick")
        result = self.look(pane)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("settled: NO (screen or caret changed within 1 s)", result.stdout.splitlines())

    def test_a_missing_pane_exits_non_zero_with_one_line(self):
        pane = self.start()
        for name, target in (("no such pane", "%999"), ("no server", pane)):
            with self.subTest(name):
                if name == "no server":
                    self.tmux("kill-server")
                result = self.look(target)
                self.assertEqual(result.returncode, 3)
                self.assertEqual(result.stdout, "")
                [line] = result.stderr.splitlines()
                self.assertIn(f"pane {target} not found on {self.socket}", line)

    def test_only_a_pane_id_and_nothing_after_it(self):
        # A name such as "head" resolves by pattern, and a trailing "-S x" would be ignored: both are refused
        # before any tmux call.
        pane = self.start()
        for argv in (["head"], ["0"], [pane, "-S", str(self.base / "other.sock")], [pane, pane], [], ["-S"]):
            with self.subTest(argv=argv):
                result = subprocess.run(["bash", str(SCRIPT), "-S", str(self.socket), *argv], env=self.env,
                                        capture_output=True, text=True, timeout=20)
                self.assertEqual((result.returncode, result.stdout.strip()), (2, "usage: look.sh [-S socket] %N"))
        self.assertEqual(self.calls(), [])

    def test_a_dead_pane_exits_non_zero_with_one_line(self):
        self.start()
        self.tmux("set-option", "-g", "remain-on-exit", "on")
        dead = self.tmux("new-window", "-d", "-P", "-F", "#{pane_id}", "true").stdout.strip()
        self.wait(lambda: self.tmux("display", "-p", "-t", dead, "#{pane_dead}").stdout.strip() == "1")
        result = self.look(dead)
        self.assertEqual((result.returncode, result.stdout), (4, ""))
        [line] = result.stderr.splitlines()
        self.assertIn(f"pane {dead} is dead", line)

    def test_the_pane_is_unchanged_and_received_nothing(self):
        pane = self.start()
        before = (self.screen(pane, "-e"), self.tmux("display", "-p", "-t", pane, "#{cursor_x} #{cursor_y}").stdout)
        self.assertEqual(self.look(pane).returncode, 0)
        time.sleep(0.5)  # anything typed would have reached the pane program by now
        after = (self.screen(pane, "-e"), self.tmux("display", "-p", "-t", pane, "#{cursor_x} #{cursor_y}").stdout)
        self.assertEqual(after, before)
        self.assertFalse(self.record.exists())  # the pane program received no byte

    def test_the_script_holds_no_typing_word(self):
        text = SCRIPT.read_text()
        for word in TYPING:
            self.assertNotIn(word, text)
        for alias in ALIASES:
            self.assertIsNone(re.search(rf"(?<![\w-]){alias}(?![\w-])", text), alias)
        code = "\n".join(line for line in text.splitlines() if not line.startswith("#"))
        # One wrapper, tm(), carries every tmux call and the socket; it is called with reads only.
        self.assertEqual(re.findall(r"\btmux\b", code), ["tmux"])
        self.assertIn('tm() { tmux "${S[@]}" "$@"; }', code)
        self.assertEqual(set(re.findall(r"\btm (\S+)", code)), READS)


if __name__ == "__main__":
    unittest.main()
