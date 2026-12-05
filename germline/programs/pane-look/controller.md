---
name: pane-look
description: "Read one tmux pane by position before an authorized send; report identity, caret and screen stability without typing."
stamp: f1ce0c5b
---

# pane-look — look first, by position, read only

**What.** `scripts/look.sh` reads one tmux pane and prints what is there, by position: the pane's identity, its
tmux mode, the caret, the input row with the rows around it, and whether the screen has settled. It never types.
Source: `~/ia-sync/germline/programs/pane-look/`; deployed home: `~/.germline/programs/pane-look/`.
Promoted from Nablarva's relay-X3-tests pilot by Majkee's decision block 16 / POINT 49 (2026-12-01).
Source availability does not imply deployment or permission to type into a pane.

**Trigger.** Run it right before a seat types one line into another living pane, such as a pointer or a poke. A look
from minutes ago does not count.

**Inputs.**
- The pane id `%N`. It is required. A name such as `head` is refused, because tmux resolves names by pattern.
- `-S <socket>` (optional) names a private tmux server. Without it, the default server is read.

```sh
bash ~/.germline/programs/pane-look/scripts/look.sh [-S <socket>] %N
```

**Authority: read only.** It runs `display` and `capture-pane` on the named server, and nothing else. **It reports;
it never authorizes typing.** The seat decides by the checklist, and owns what it types.

**Stops.**
- Usage error: exit 2, and nothing is read.
- Pane missing, or no server: exit 3, with one line on stderr. tmux 3.7c answers `display -t <missing pane>` with exit 0
  and empty fields, so a pane counts as found only if it reads back its own id.
- Pane dead: exit 4, with one line on stderr.
- Exit 0 means only that the pane was read. It is not a go.

**Return: the printed report, read top-down.**
1. `looked <UTC time>`.
2. The identity line: window name, pane id, program, `dead`, `in_mode`, caret `x`/`y`, height. Check it against the
   roster (checklist rows 1–2): the window and id you mean, the program `claude` or `codex`, and `in_mode=0`.
3. **Settled.** `settled: yes` means two screen reads 1 s apart and their caret/mode/width observations were equal (row 7). `settled: NO` means the screen moved:
   the seat is busy or still drawing, so type nothing.
4. **The input row**, marked `>` at `cursor_y`, with the rows around it. Its bytes are made visible by `cat -v`, where
   `^[[2m` is dim. The input row is the caret's row, never a `❯` or `›` seen elsewhere on screen (rule zero).
   - **Empty** means nothing after the prompt, or only dim text, with the caret right after the prompt (Claude: x=2).
   - **A dialog** shows `❯ 1.` rows. A line typed there answers the dialog.
5. The plain text of that same captured row, then a bounded classification:
   - `input row: empty after prompt — check surrounding rows`;
   - `input row: suggestion only (dim) — treat as empty`: prompt at column zero, caret x=0–2,
     all visible tail text faint (SGR 2), no unknown style, and stable screen/caret outside copy mode;
   - `input row: text present or uncertain — do not treat as empty`: all other cases, including
     non-dim text with the caret moved to the start, mixed styling, numbered dialog-like rows, and a full-width row.
   This classification is only a row observation. Confirm the input layout, wrapped rows and absence
   of a dialog with the checklist before treating a dim row as a suggestion. An identically styled
   draft at the start is indistinguishable; a dim row alone never authorizes sending.

**What it does not judge** (the seat does, by the checklist):
- busy or idle beyond "settled" (row 6);
- a draft styled dim;
- a draft whose caret was moved to the start.

**Related.**
- **The rule:** [checklist.md](checklist.md) (rule zero: positions, not patterns).
- **Related implementation:** Nablarva's `toolbox/panewake/README.md`, "Guards: look first, send once".
  It adds timer delivery and has its own authorization and documented guard limits; it is not deployed with this program.

When a check changes, review the script, checklist and affected callers; record differences explicitly.
panewake remains owned by Nablarva. This program supplies observations, not its delivery mechanism.

**Requirements.** Bash with `mapfile`, tmux on PATH, and the standard shell utilities used by the script.
Tests additionally require Python 3 and a writable temporary directory with a short Unix-socket path.
The test runner resolves tmux through PATH and uses Python's temporary-directory selection (`TMPDIR` supported).
The synthetic prompt tests do not establish current Claude/Codex UI compatibility on every host/version.

**Tests** (baseline suite on a private server), from the repo root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s germline/programs/pane-look/tests
```

The suggestion regression suite uses an explicitly supplied **existing test server** socket, owns only
its uniquely named synthetic session, and never starts a real CLI. Under the wake-X0 POINT 07 release:

```sh
PANE_LOOK_TEST_SOCKET=/tmp/tmux-1000/sandbox-server PYTHONDONTWRITEBYTECODE=1 \
  python3 -m unittest discover -s germline/programs/pane-look/tests -p test_suggestions.py
```

A native input-buffer/suggestion signal, wrap-aware classification and stronger snapshot consistency
are deferred to a later coder task (wake-X0 POINT 07). No other delivery program is changed here.
