# install-pkgs — SOURCE OF TRUTH

From different projects come innovations. Not every one is a clean git sync —
some must be *installed* on the second machine (home ↔ office): application
packages, hook registrations, per-machine configs, chmod requirements — things
`deploy.sh` cannot do as a plain rsync.

Each task file here is the exact install prescription for one such thing.
`run.sh` is the local package manager over them — AUR `-Syu`, home-made.

---

## Using it — step by step (run one, read output, next)

### STEP 0 — see what this machine needs

```bash
cd ~/ia-sync/install-pkgs
bash run.sh list
```

Read the **STATE** column:
- `not-installed (auto)`   → STEP 1 installs it for you
- `not-installed (manual)` → STEP 2, you run it by hand
- `STALE (have X)`         → recipe version advanced → STEP 1 applies the update or reports its manual steps
- `current`                → local receipt matches the recipe version
- `n/a (other host)`       → not for this machine, ignore

**Nablarva components:** find the `nablarva` checkout in
[`zsh/registries/projects.json`](../zsh/registries/projects.json) and open
`docs/installation-check.md` there before applying the task. If the local
copy is absent, open the [published Nablarva installation check](https://github.com/hruzam/nablarva/blob/core/docs/installation-check.md).
If neither is available, record that in the task's host verification result.

---

### STEP 1 — install everything automatic

```bash
bash run.sh update
```

Watch each line:
- `installing... ok`            → done and recorded ✅
- `already current, skip`       → nothing to do ✅
- `check failed: <reason>`      → fix the reason, run STEP 1 again
- `manual — run steps in X.md`  → go to STEP 2

---

### STEP 2 — a manual task (runner won't auto-run it)

Some tasks are too interactive to automate (SSH host-key accept, `nano` a config,
launch a live tmux pane). The runner only checks the prerequisites, then hands it
to you. Open the file it named, do the steps, then **record it**:

```bash
# example — after doing netOrchestrating.md by hand:
bash run.sh mark netOrchestrating
```

---

### STEP 3 — confirm

```bash
bash run.sh list
```

Everything for this host should now read `current`. Done.

> Reinstall / retest a task: `bash run.sh unmark <slug>` then STEP 1 again.
> State is per-machine at `~/.local/state/ia-sync/installed.json` — **never synced**
> (or office would claim installed what home never ran — the SYNC_DISCIPLINE trap).

---

## Adding a new task — step by step

### STEP A — when does a thing belong here?

Create `install-pkgs/<slug>.md` at **build time** when ALL hold:
1. **Out-of-repo target** — lands outside any git path: Sublime `Packages/User/`,
   `~/.wires/`, `~/.bus/`, per-machine configs, hook registrations, `chmod`
2. **Must be reproduced** on the other machine
3. **`deploy.sh` cannot do it** — not a plain rsync from ia-sync

### STEP B — put these 4 lines in the header (the runner reads only these)

```
version:     1.0          # bump this when the recipe changes → triggers re-install
hosts:       home         # which machines install this: home, office, or "home office"
automation:  auto         # auto = runner runs it · manual = runner gates, you run it
src-root:    ~/www/...     # optional: project root the recipe copies FROM (~ expands)
```

Free-form docs above/below (`developed-on:`, `source:`, prose, smoke tests) are for
humans — the runner ignores them.

### STEP C — for `automation: auto`, add the two bash blocks

The HTML comments are sentinels (invisible on GitHub; the ```bash still renders):

```
<!-- install:check -->
​```bash
# preconditions. echo a reason and `exit 1` to REFUSE.
# $SRC (src-root expanded), $FRIENDLY, $MACHINE are in the env.
command -v tmux >/dev/null 2>&1 || { echo "tmux not installed"; exit 1; }
​```
<!-- /install:check -->

<!-- install:run -->
​```bash
# idempotent + NON-DESTRUCTIVE. Never blind-overwrite a hand-edited file —
# guard it: if [ -e "$f" ]; then echo "exists, merge by hand"; else cp ...; fi
python3 "$SRC/experiments/tmux-pin-bus/pin_bus.py" install "$SRC"
​```
<!-- /install:run -->
```

For `automation: manual` — omit the `run` block. Keep only `check`. The runner gates
on it, then waits for `run.sh mark`.  Copy `tmux-pin-bus.md` (auto) or
`netOrchestrating.md` (manual) as your template.

### STEP D — test it

```bash
bash run.sh list        # your task should show its version + hosts, not "?"
bash run.sh update      # (on the target host) installs it
```

---

## Current tasks

### codex-cli · v1.0 · hosts: home · auto
Installs the official Codex CLI into home's user-owned npm prefix, pinned to the
office release. Authentication and other `~/.codex` runtime state stay per-machine.
```bash
bash run.sh update      # installs @openai/codex and verifies the pinned version
```

### editor-pin-sublime · v1.3 · hosts: home · MANUAL
Sublime plugin — pins editor lines or ranges to `~/.wires/pins.jsonl` for agents.
Source: `~/unikuklatrix/nablarva/toolbox/editor-pin/` (pinned payload in the recipe; keymap stays with `sublime-keymap`)
```bash
bash run.sh update      # gates on check, then: steps in editor-pin-sublime.md, then run.sh mark editor-pin-sublime
```

### tmux-pin-bus · v1.0 · hosts: home · auto
Registers Claude `SessionStart`+`Stop` hooks for a project → `~/.bus/hooks.jsonl`.
Source: `experiments/tmux-pin-bus/`
```bash
bash run.sh update      # runs pin_bus.py install on the project
```

### markdown-core-patch · v2.0 · hosts: home office · auto
Patches `Lib/python33/markdown/core.py` — rewrites three methods (`build_parser`,
`__init__`, `registerExtensions`) to fetch ST Python 3.3 relative-import names
(`build_preprocessors`, `util`, `Extension`, etc.) from `sys.modules` at call
time instead of module globals. Fixes the full crash chain caused by the Pep562
proxy making relative imports bind `None` in core.py's globals.
```bash
bash run.sh update      # applies Python text patch; idempotent; upgrades v1.x→v2.0
# Then restart Sublime Text for in-memory sys.modules to clear.
```

### markdown-preview-settings · v1.1 · hosts: home office · auto
Overrides MarkdownPreview extension list to remove `pymdownx.*` entries that crash
in ST's bundled Python 3.3 (`ImportError: No module named 'markdown.extensions.attr_list'`).
Source: `~/unikuklatrix/nablarva/toolbox/editor-pin/MarkdownPreview.sublime-settings` (moved from applications-in-common 2026-12-08)
```bash
bash run.sh update      # copies settings file; backs up existing if present
```

### sublime-keymap · v1.4 · hosts: home office · MANUAL
Merged canonical Sublime keymap — markdown preview (`alt+m`, `alt+shift+m`), freed
nav keys, numpad navigation, editor-pin bindings.
Source: `~/unikuklatrix/nablarva/toolbox/editor-pin/Default.sublime-keymap` (moved from applications-in-common 2026-12-08)
```bash
bash run.sh update              # checks prereqs, points to sublime-keymap.md steps
# ...diff + merge the new binding groups by hand into Packages/User/...
bash run.sh mark sublime-keymap
```

### claude-desktop · v1.0 · hosts: home office · MANUAL
Official Anthropic desktop app, AUR package. Installed on home 2026-08-27; office not
yet done — do it in a live office session, then `run.sh mark claude-desktop`.
Source: https://aur.archlinux.org/packages/claude-desktop
```bash
pamac build claude-desktop
bash run.sh mark claude-desktop
```

### chatgpt-desktop · v1.0 · hosts: home office · MANUAL
OpenAI's official ChatGPT desktop app, AUR package (the app referred to loosely as
"codex" — Codex lives inside it; the separate Codex CLI is unrelated and already
tracked in `codex-cli.md`). Installed on home 2026-08-26 via `pamac build
chatgpt-desktop`; office not yet done.
Source: https://aur.archlinux.org/packages/chatgpt-desktop
```bash
pamac build chatgpt-desktop
bash run.sh mark chatgpt-desktop
```

### netOrchestrating · v1.1 · RETIRED
The old remote-task-box relay recipe is gated off by POINT 80 (2026-12-02).
Its historical instructions are archived under `maintenance/remote-retirement/`.

### sublime-observer
Sublime package `SublimeObserver` — publishes only operator-shared views as files under
`/run/user/<uid>/sublime-observer/` for agents. Copy of five payload files, never a symlink.
Read the current version, host eligibility, source and qualification status in
[the installation recipe](sublime-observer.md).
```bash
# ...check, then the copy steps in sublime-observer.md by hand...
bash run.sh mark sublime-observer
```
