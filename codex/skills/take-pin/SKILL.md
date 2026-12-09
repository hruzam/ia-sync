---
name: take-pin
description: Collect editor pins for the current project. Use when the user says take-pin, take pins, peek pins, or asks what they pinned in Sublime. Reads the global pin store ~/.wires/pins.jsonl and returns only pins whose root is this project's git root. Default consumes the matched pins; "peek" leaves the store untouched.
---

# take-pin

Pins come from the Sublime editor-pin plugin (`ctrl+alt+*` chords) and land in one global store,
`~/.wires/pins.jsonl`, one JSON record per line (`file`, `line`, optional `line_end`, `root`,
`snippet`, `session`, `ts`). The shared engine is Nablarva's
`~/unikuklatrix/nablarva/toolbox/editor-pin/skill/claim-pins.sh`; on any disagreement it wins.

## Consume (default)

Run from the project, or pass the root explicitly:

```bash
bash ~/unikuklatrix/nablarva/toolbox/editor-pin/skill/claim-pins.sh "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
```

It locks the store, prints the matched pins grouped by file, and rewrites the store with only the
other roots' pins. Report its output as-is. Run it once per request: a second run finds nothing.

## Peek (read-only)

```bash
python3 - "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" <<'EOF'
import json, os, sys
root, store = sys.argv[1], os.path.expanduser("~/.wires/pins.jsonl")
if not os.path.exists(store): sys.exit(print("no pins"))
for raw in open(store):
    try: p = json.loads(raw)
    except ValueError: continue
    if p.get("root") != root: continue
    span = f"{p['line']}-{p['line_end']}" if p.get("line_end") else str(p.get("line"))
    print(f"{p.get('file')}:{span}\n{p.get('snippet', '')}\n")
EOF
```

## Rules

- Never clear the whole store and never edit or drop other roots' pins.
- A pin without a `root` field is not this project's; leave it.
- No match: say `no pins for <root>` and stop.
