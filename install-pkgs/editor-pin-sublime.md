# editor-pin-sublime — install task

```
developed-on: home
source:       ~/unikuklatrix/nablarva/toolbox/editor-pin/ (nablarva core 39534b2)
              moved 2026-12-08 from applications-in-common experiments/editor-pin-sublime/ (now history;
              the markdown-preview and sublime-keymap recipes still read that old folder and are untouched here)
built:        2026-07-17 (H5) · v1.1 deployed 2026-07-18 · v1.2 2026-12-08: range pins stored low→high · v1.3: editor_pin reloads pin_core
version:      1.3
hosts:        home monitor
automation:   manual
src-root:     ~/unikuklatrix/nablarva/toolbox/editor-pin
```

> **manual**: the runner gates on `check` below, then points here. Do the steps, verify, then
> `bash ~/ia-sync/install-pkgs/run.sh mark editor-pin-sublime`.

---

## What this installs

A Sublime Text plugin that pins editor lines or ranges to `~/.wires/pins.jsonl` for agents. There is no
build step: two Python files are copied into Sublime's `Packages/User/`.

The keymap is **not** installed here. It is the operator's personal file and belongs to `sublime-keymap.md`.

## Pinned payload (nablarva core 39534b2)

```
b63f629a5b56dd00ed82352ec795ce7aaeb191acaff20150df2ebddf0b8ca2f8  editor_pin.py
890952389c540ec84945794631ecdfbddd9782ad59e410b61e693eb3d3f810d5  pin_core.py
```

## Steps (by hand)

If the source does not match the pinned hashes, `git -C ~/unikuklatrix/nablarva pull --ff-only` first. The
block below never pulls, because the nablarva checkout is shared. Paste the whole block. It stops at the first
failure and copies nothing until the checksums and every backup have succeeded.

```bash
(
set -euo pipefail
SRC=~/unikuklatrix/nablarva/toolbox/editor-pin
U=~/.config/sublime-text/Packages/User
[ -d "$U" ] || { echo "STOP: $U not found"; exit 1; }
cd "$SRC" || { echo "STOP: $SRC not found"; exit 1; }
sha256sum -c --quiet <<'EOF' || { echo "STOP: source does not match the pinned payload"; exit 1; }
b63f629a5b56dd00ed82352ec795ce7aaeb191acaff20150df2ebddf0b8ca2f8  editor_pin.py
890952389c540ec84945794631ecdfbddd9782ad59e410b61e693eb3d3f810d5  pin_core.py
EOF
stamp=$(date +%Y%m%d-%H%M%S)
for f in editor_pin.py pin_core.py; do          # 1) all backups first
  if [ -f "$U/$f" ] && ! cmp -s "$SRC/$f" "$U/$f"; then
    cp -p "$U/$f" "$U/$f.bak-$stamp" || { echo "STOP: backup of $f failed; nothing overwritten"; exit 1; }
  fi
done
for f in editor_pin.py pin_core.py; do          # 2) then the copies
  cp "$SRC/$f" "$U/$f" || { echo "STOP: copy of $f failed; restore from $U/*.bak-$stamp"; exit 1; }
done
mkdir -p ~/.wires
echo "installed editor-pin 1.3 (backups: $U/*.bak-$stamp if any)"
)
```

Sublime reloads plugins in `Packages/User/` when their files change. From 1.3 on, `editor_pin.py` also reloads
`pin_core`. **Coming from 1.2 or older: restart Sublime once**, because the old plugin host keeps the old
`pin_core` (seen 2026-12-08: `ctrl+alt+d` died until restart).

**Keymap, optional:** to make `ctrl+alt+=` name the live store, change its `target_file` in your
personal keymap from `~/.pins/pins.jsonl` to `~/.wires/pins.jsonl`. The source keymap in `$SRC` already has it.

## Verify

```bash
U=~/.config/sublime-text/Packages/User
( cd "$U" && sha256sum -c <<'EOF'
b63f629a5b56dd00ed82352ec795ce7aaeb191acaff20150df2ebddf0b8ca2f8  editor_pin.py
890952389c540ec84945794631ecdfbddd9782ad59e410b61e693eb3d3f810d5  pin_core.py
EOF
)
```

Then in Sublime, tag a range **bottom-to-top** (`ctrl+alt+a` on the lower line, `ctrl+alt+d` on the upper
line) and run:

```bash
python3 -c 'import json,os;o=json.loads(open(os.path.expanduser("~/.wires/pins.jsonl")).read().splitlines()[-1]);L=open(o["file"]).read().splitlines();print(o["line"]<=o["line_end"], L[o["line"]-1:o["line_end"]]==o["snippet"].splitlines())'
```

It must print `True True`. Then: `bash ~/ia-sync/install-pkgs/run.sh mark editor-pin-sublime`.

`pinkeys` (from `~/.config/zsh/ai/claude.zsh`, deployed by ia-sync) prints the live chord table.

## Removal / rollback

Restore the newest `Packages/User/<file>.bak-<stamp>` over each file, or delete the two files. Then run
`run.sh unmark editor-pin-sublime`.

## Update rule

When the payload in `$SRC` changes, update the two pinned hashes and bump `version:` in the same edit.
`run.sh list` then shows `STALE`.

<!-- install:check -->
```bash
# read-only: checks the pinned source and the target dir; never touches Sublime
[ -n "${SRC:-}" ] || { echo "src-root not set"; exit 1; }
for f in editor_pin.py pin_core.py; do [ -f "$SRC/$f" ] || { echo "missing $SRC/$f (pull nablarva)"; exit 1; }; done
( cd "$SRC" && printf '%s\n' \
  "b63f629a5b56dd00ed82352ec795ce7aaeb191acaff20150df2ebddf0b8ca2f8  editor_pin.py" \
  "890952389c540ec84945794631ecdfbddd9782ad59e410b61e693eb3d3f810d5  pin_core.py" | sha256sum -c --quiet ) \
  || { echo "source does not match the pinned payload — pull nablarva or update this recipe"; exit 1; }
[ -d "$HOME/.config/sublime-text/Packages/User" ] || { echo "Sublime Packages/User not found"; exit 1; }
echo "prereqs ok — do the steps in editor-pin-sublime.md by hand"
```
<!-- /install:check -->
