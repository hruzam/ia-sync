# Thin map, not a compiled classmap — claude-seniorDev answer to Majkee

`2026-12-10 · substrate for germline-C0-loader · replies to raw/OPINION.cartan.first-prompt.2026-12-10.md · no build release`

## Majkee's question (verbatim)

> 1. autocompiler (hardcoded)?, tree or like thinner "repomix" mechanism with small tree with appropriate `GEO` labels?

## Answer: a thin tree, derived at read time; no compiled artefact

- **Not a hardcoded autocompiler.** A stored, generated classmap is a second home for every label. It drifts the moment a file
  changes, and its regeneration is machinery that L16 asks to be earned first.
- **Not repomix.** Repomix packs file *bodies* into one blob, which is the opposite of the measured lesson: the cost is forced reading.
- **Yes, a thin tree with GEO labels, computed on demand:** one line per file, `path  label`. The label is what the file already owns:
  frontmatter `description:` (germline controllers, cards, skills), else its H1. It is the same pattern the germline loader
  uses today (names + descriptions, no bodies), and the same as `locate.sh --check` (headings only).
- The reader then opens one passage by locator (`path · ## H2 · row "label"`). The map says *what* and *where*; the locator reads *only that*.

## Evidence (one shell function, nothing stored)

```text
== ~/.germline/programs
pane-look/checklist.md        Look first — before one authorized line into a living agent pane
pane-look/controller.md       Read one tmux pane by position before an authorized send; report identity, caret and …
private-rsync/controller.md   Copy an edited private, Git-ignored folder from home to office or monitor with rsync: …
push-gate/controller.md       Verify protected repo/destination/commit approval, scan every outgoing commit, and publish …
push-gate/README.md           push-gate            ← a README without description/H1 text gives a weak label: a fix for its owner
== nablarva/docs  (464 bytes in total for 5 files)
ARCHITECTURE.md               ARCHITECTURE — nabLarva, the whole animal
installation-check.md         Nablarva installation check
team-kit.md                   Team kit — where the team's working property lives
```

## If it is built (later, only if the trial earns it)

- Smallest home: a `--map <dir> [depth]` mode in `doc-locate`, next to `--check` and `--pointers`. Read-only, stdout only, no cache.
- GEO quality is then a writing rule, not a generator: every file another seat may enter carries a one-line `description:` or a
  telling H1 saying what it is for and when to read it. `--map` exposes weak labels (like `push-gate/README.md`) for their owners.
- Trial: add the map as the *first call* in one arm of Cartan's fresh-seat comparison, and measure bytes to the first safe action.

## Update 2026-12-10 · `--map` built into the doc-locate candidate; "within deploy?"

- **Built (candidate):** `locate.sh --map <dir> [depth]` → `path  label` per `.md` file, label = own frontmatter `description`, else
  the H1 (code blocks skipped), `(no label)` flagged; count on stderr. 11/11 tests. Path:
  `/home/hruzam/unikuklatrix/nablarva/.dev/session/team-X4-geo-docs/raw/doc-locate/`.
- **Within deploy, yes, as a generated view, not a source:** the germline README says chatbot skills (ChatGPT, Claude.ai) read
  germline files *as-is* and cannot run a script. For them, the deploy's germline leg could write
  `~/.germline/MAP.md` = `locate.sh --map ~/.germline 3`. It is regenerated on every deploy, never authored, and never in source. Drift
  is bounded by one deploy. CLI seats keep calling `--map` live.
- **Owner path:** germline-lead lands doc-locate first; the deploy step is an ia-sync `deploy.sh` change (ia-sync seat +
  germline-lead), with a dry run that shows the MAP diff. Majkee's existing reposoma script (asked from the guides seat) may
  replace or shape this. Its answer: `raw/ANSWER.guides.tree-script.md`.

## Update 2 · after Cartan's review and the guides answer

- **Review changes applied** (`REVIEW.cartan.map.md`):
  - `find -type f`, so no symlinks and no directories named `*.md`;
  - the dir is normalized once (trailing slash);
  - depth is limited to 1–3 digits;
  - a find or read error gives exit 5 (scan incomplete);
  - `~~~` fences are skipped in every mode;
  - 13/13 tests (new: symlink, folder.md, trailing slash, refused depth, unreadable file, tilde fence).
- **Deploy-time MAP.md: deferred** (Cartan). The chatbot route is reposoma via connector, so a host-local file would not reach it. A later
  integration would render to a temp file, swap it only after a successful copy and scan, and only preview on dry-run.
- **Majkee's lightened repomix = `tree-snapshot`** (`~/ia-sync/zsh/ai/temple-tree.zsh` + `tree-converter.sh`; names only, no labels;
  reposoma = 42 KB). Placement: keep both. `tree-snapshot` is the configured names-only crawl; `--map` is the labelled shallow view of
  one docs folder. A label style moves into `tree-snapshot` only if the labelled-vs-plain trial earns it.
- **Fixed (ia-sync seat, decide-and-do):** the dangling guide pointer in `zsh/ai/keyboard.zsh:124` now points to the existing map rows in
  `zsh/AGENTS.md`.
