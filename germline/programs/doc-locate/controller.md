---
name: doc-locate
description: "Write documents by passage; resolve or lint document anchors and row locators before sending a reader there."
stamp: f11a4792
---

# doc-locate — point at the passage, not the file

**What.** Writing rules for any document another seat will read: Nablarva docs, kit rows, briefs, POINTs, germline
identities, cards and controllers. Also `scripts/locate.sh`, which resolves a locator to exactly that passage or lints a
document's anchors. Candidate from Nablarva team-X4 (Majkee decisions 01 and 02, 2026-12-08/09).

**Trigger.** Before you write a pointer into another document, and before you publish a document that others will
point into.

## Write

- **Sections:** an H1 introduction and H2 sections (both are locator targets). Each H2 line is unique in its file and is the only anchor
  (`raw.guides/guide-writing/res/navigation.md`; its `nav:` map is optional).
- **Rows:** in a list of assets or rules, each item starts with a bold label, `- **label** — …`, unique within its H2.
- **Pointers:** write each as ONE backticked span so `--pointers` can find it; name the passage where the reader sees it before opening the file:
  `<path> · ## <exact H2> · row "<label>"` (the row part only for lists). A line range may follow as a hint and never
  replaces the label. Pin a commit only for durable citations.
- **Labels (GEO):** every file another seat may enter says what it is for in one line: frontmatter `description:`, else a
  telling H1. `--map` shows the labels and flags files without one.
- **Instruction files:** one instruction source per scope (a repo root, or a scoped folder such as `zsh/` or `codex/`).
  A `CLAUDE.md` beside an `AGENTS.md` holds only `@AGENTS.md`; no duplicate vendor copies at the same scope.

## Check

```sh
bash ~/.germline/programs/doc-locate/scripts/locate.sh 'docs/team-kit.md · ## Scripts and tools · row "shell and agent configuration deployment"'
bash ~/.germline/programs/doc-locate/scripts/locate.sh --check <file>    # duplicate H2s or row labels
bash ~/.germline/programs/doc-locate/scripts/locate.sh --pointers <file> # every locator written in <file> resolves (run after writing)
bash ~/.germline/programs/doc-locate/scripts/locate.sh --map <dir> [depth]  # thin tree: `path  label` from each file's own description or H1
bash ~/.germline/programs/doc-locate/scripts/locate.sh --geo [global|local|both] [root]  # publishable GEO view (see below)
```

**GEO view (`--geo`).** Markdown a seat can publish or read by locator, with one pattern for both layers:
`## global · ~/.germline` (the global germline tree) and `## local · <root>/.germline` (the project's own germline tree; root =
working directory by default), one `- **path** — label` row per md/json/yaml file. Instruction files such as AGENTS.md are not
listed; they load at startup. Labels come from the file itself: markdown description/H1 (or its `@import`), JSON `description` /
`_meta.role` / `_readme`, YAML `description:` / first comment. `(no label)` rows are GEO gaps for the file's owner. Needs Python 3. Scope roots that are symlinks are refused (exit 5). Each tree is scanned to depth 4,
and the stderr summary states that bound; deeper files are not listed.

**Launch path.** For `--geo`, use the real `scripts/locate.sh` path with `geo_label.py` beside it.

**Authority: read only.** It prints text from the named file; it never edits.

**Stops.** 2 usage · 3 anchor or row missing or not unique (nothing printed) · 4 lint or pointer problems ·
5 map scan incomplete (find or read error). 0 means found or clean. Code blocks fenced with ``` or ~~~ are skipped in every mode.

**Return.** The passage (the H2 section, or the one row up to the next item, heading or blank line), or the lint report.

**Why** (team-X4 P1, n=1 per cell; `raw/P1.cartan.check.md`). Both runtimes found the row with or without a locator.
Claude's output fell 3,162 → 799 bytes; Codex's rose 28,202 → 36,064 through wide context windows. The saving comes from
narrow reading, which this script makes one call. Prose paragraphs and table rows are not rows: cite them by section
plus a quoted phrase.

**Requirements.** Bash, awk, grep; Python 3 for `--geo` and the tests (`tests/test_locate.py`).
