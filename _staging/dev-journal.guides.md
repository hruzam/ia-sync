---
title: dev-journal.guides — guides-unification thread (drop-place + running log)
scope: _staging
audience: agent + operator
machine: office (authored) · both (via git)
verified: 2026-08-20
---

# dev-journal.guides — guides-unification thread (drop-place + running log)

`session: REP.Offc.Atlas-fable.guides · opened 2026-08-20 · seat: atlas-ui (Fable) · operator: majkee`
`pattern precedent: dev-journal.sella.md (this folder) — journal here, ONE pointer line in pulse.atlas.md`
`deploy-inert by construction (_staging/ is outside every deploy.sh leg). Git-tracked from birth.`

---

## HANDOFF BLOCK (next incarnation reads THIS first)

**State [2026-12-08] — the guides keeper seat.** Majkee named a seat for the guides' pen on
2026-12-07 (nablarva `.dev/session/eSharp/` decisions record §19, notice `_bus/18`): Atlas as
"guide master", session helloWorld, window guides, pane %61, home. Changes to a guide come to
this seat, not around it; work that crosses lines goes to the eSharp manager (%77) as one file.
The seat has no bed: its updates and the operator's words land in this journal (Majkee
2026-12-08). Last guide change before the seat existed: reposoma `c2ee754` (roster line; receipt
`~/unikuklatrix/nablarva/.dev/session/team-X2-roster/_bus/15.hemisphere.verdict.md`).
**Resume = the newest FINDINGS LOG entry's "Open" list.**

_The 2026-08-20 state below belongs to the unification thread: historical, except P4b and P5,
which are still unticked._

**State [2026-08-20]:** P0 GAVELED = **B′** (majkee: "go by B, fair option"). P1 + P1b
DELIVERED same session. **Resume = first unticked box below (P3′ — the move).**
Standing blessing granted same gavel: **every emitted document carries YAML frontmatter**
(token sparing, overview) — dogfooded on this journal, the skill, the manual.

**The lock (P0 → B′):** `raw.guides/` = SINGLE guide surface. Invariant:
**executable/deployed = surgical table · knowledge/readable = temple.** Machine guides
move home to `raw.guides/machine/`; zsh `guides/` → pointer stub + config artifacts;
`guide-publishing.md` project-publish convention survives unchanged. Hard dependency
accepted by operator: reposoma commit hygiene is now load-bearing for guides (no deploy
net).

---

## PLAN OF RECORD

- [x] **P0 — Directionality GAVELED → B′** (majkee, 2026-08-20). Route: @mirror
      position-aware audit (REVISE — staleness coupling) → operator movement (substrate
      colocation + pre-RAG argument) → atlas concession A′→B′ → gavel. First live fire of
      @mirror seat: SUCCESS, contract honored.
- [x] **P1 — `/guide` skill DELIVERED** → table `~/ia-sync/claude/skills/guide/SKILL.md`.
      Bare = derived overview (Glob + one frontmatter Grep, no hand-index) · `<name>` =
      verbatim read (fuzzy basename) · `<scope>` = folder listing. Staleness organ
      (half-life warn + mirror-banner note). 3-line writer law + pointer to manual.
      **⚠ NOT LIVE until `deploy.sh`** (skill must reach `~/.claude/skills/` on both boxes).
- [x] **P1b — `raw.guides/guide-writing.md` DELIVERED** (authored directly in reposoma —
      its rightful home under B′). The full treatment manual: law, scope-folder table,
      frontmatter shape (incl. the emitted-document blessing), 5 writer rules (migrated
      from zsh index convention + new rule 4 "trust disk over doc"), project-agent
      treatment section. Needs reposoma commit.
- [x] **P3′ — THE MOVE: WRITES DONE 2026-08-20** (taxonomy = skill-model slugs, see
      findings entry). 10 files → 9 slugs (services + resource-control = machine-home
      chapters); remote-control rewritten (P2b); CLASS 2 five stay table-side (atlas lean,
      majkee silent — reversible). **残 REMOVALS pending:** @Delta list in findings entry,
      dispatch ONLY after majkee commits reposoma. Original plan text below (superseded
      where it conflicts with the taxonomy gavel):
      zsh guides →
      `raw.guides/machine/`. Per file: add/normalize YAML frontmatter (P2 folded in) →
      Write new home → @Delta git-journaled removal from `ia-sync/zsh/guides/` + live tree
      (deploy ordering!). Candidates (from live tree, 17 files): home.md · office.md ·
      services.md · resource-control.md · remote.md · keyboard.md · claviature.global.
      spec.md · toolbox.tree-converter.md · guide-for-user.md · guide-for-builder.md ·
      guide-temple-mail.md · guide-harness-check.md · guide-regime-session.md ·
      codex-relay.contract.md · codex-relay.metadata-scripting.2026-07-31.md · index.md
      (→ becomes the stub, not moved) · sudoers.valet-php.conf (config artifact — STAYS).
      ⚠ judgment per file: codex-relay.contract.md is load-bearing for agent seats
      (astrobley/vega/mirror point at it) — verify pointers before moving; some guides may
      be `.zsh`-engine-adjacent enough to argue they're "executable-coupled" — adjudicate
      each, don't bulk-move.
- [x] **P2b — DONE 2026-08-20** (`remote-control/GUIDE.md` rewritten against rc.sh truth,
      single-seat law + `--continue` fork trap captured). Original text:
      remote.md content rewrite DURING its move (drift fix): guide teaches tmux;
      engine `ai/rc.sh` (2026-08-15 redesign) is TMUX-FREE (Mode A bare server / Mode B
      `script -qfc` pty, both `setsid nohup`). Rewrite to disk truth; rc.sh itself verified
      table==live byte-identical (deploy clean).
- [x] **P4a — STUB AUTHORED on table 2026-08-20** (`ia-sync/zsh/guides/index.md`
      rewritten: pointer to raw.guides + /guide, stays-here table for CLASS 2 + configs).
      Deploy-inert until majkee's deploy — ordering safe.
- [ ] **P4b — residual guards:** one discipline line in ia-sync README ("surgical
      knowledge → raw.guides, not here") · deploy.sh zsh/guides leg reviewed (stub +
      configs + CLASS 2 only) · verify stub live on both boxes after deploy.
- [x] **HOME MIRROR PASS — DONE 2026-08-20** (executed cross-host by office @Delta under
      the operator voice directive, superseding the local-seat plan below). ia-sync
      commit `329ece4` pushed · reposoma `93e542f` pushed · office deploy OK (SKILL-LIVE
      + stub verified) · home ff-pulls + deploy (MACHINE_NAME=home) OK · 10 lingerers
      removed · stub + HOME-SKILL verified. **🔫 SMOKING GUN FOUND: `ai.md` on home live
      guides/** — the guide RETIRED 2026-07-11 (index: "§1 → guide-harness-check, hygiene
      → guide-for-user"), squatting on home ever since because deploy never deletes =
      majkee's rogue-file theory CONFIRMED with a 40-day specimen. LEFT IN PLACE as
      evidence (report-only rule). Disposition = majkee's word (lean: rm — it's the
      retired corpse, content lives on in its successors). Feeds P5 as evidence #1.
      Home final state: 7 protected + ai.md. Original local-seat plan (superseded):
      1. `git -C ~/reposoma pull` && `git -C ~/ia-sync pull` && `bash ~/ia-sync/deploy.sh`
         (slugs + stub + /guide skill arrive; deploy copies, never deletes)
      2. Remove the 10 deployed lingerers from live `~/.config/zsh/guides/`:
         `cd ~/.config/zsh/guides && rm -v home.md office.md services.md \
          resource-control.md remote.md guide-for-user.md guide-temple-mail.md \
          guide-harness-check.md guide-regime-session.md toolbox.tree-converter.md`
         (recovery archive = ia-sync git history; verified on office pass)
      3. DO NOT touch: index.md (stub) · sudoers.valet-php.conf · keyboard.md ·
         claviature.global.spec.md · guide-for-builder.md · codex-relay.contract.md ·
         codex-relay.metadata-scripting.2026-07-31.md
      4. Verify: `ls ~/.config/zsh/guides/` → exactly the 7 protected files;
         head of index.md shows the pointer-stub frontmatter; tick this box + note here.
- [ ] **P5 — PARKED: guide-drift audit** (eagle/Kraken pass — doc↔code drift detection,
      the P2b bug class; overlaps `harness-stale`). Separate session. This line exists so
      it cannot orphan.
- [x] **CLOSING STEPS — DONE 2026-08-20** (agent-executed under operator voice directive):
      ia-sync `329ece4` + reposoma `93e542f` committed+pushed · deployed office + home ·
      `/guide` skill LIVE on both boxes (active next sessions) · stub live both boxes.
      Both machines converged on the guides layer.

---

## FINDINGS LOG (newest on top)

### [2026-12-08 · atlas/guides · home] g05 — the journal and the poke log, committed by supervisor-sync

Majkee, to this seat:
> supervisor-sync pushes 0e65add too

- Checked at 11:31:43Z (`date -u`) before writing the POINT: `0e65add` is already on `origin/main` (ancestor exit 0),
  pushed by its owner with `2b7e3aa` and `79956e3` (editor-pin 1.3, 11:06–11:10Z); ahead/behind `0 0`;
  `journal.host-cleanup.md` clean. His instruction was overtaken by the owner — nothing of it is left to do.
- POINT g05 to supervisor-sync: commit A (the staged `pokes.log.md`), commit B (this journal), one push; step 1 =
  fetch + `merge --ff-only` (carriers §5 as of `0a8f513`). This entry is the journal's last before that commit.

### [2026-12-08 · atlas/guides · home] carriers §5 step 1 → fetch + merge --ff-only; harvest commit through @delta

Majkee, to this seat:
> yes fetch+merge, commit harvest via delta if meaning CWD `~/reposoma` i have no codex runing in this CWD.

- `bus/res/carriers.md` §5 step 1: `git fetch origin <branch>` + `git merge --ff-only origin/<branch>`, with the
  reason (`pull.rebase=true` makes a pull rebase and refuse a dirty tree; a fast-forward merge passes unless it
  touches a dirty path). The only `pull --ff-only` in the guides.
- One reposoma commit through @delta (two paths: carriers + the light harvest in `runbook/GUIDE.md`), its brief
  using the new step 1 — the rule's first run.
- Still open for Majkee: the owner of the unpushed `0e65add` + 16 unstaged lines in `journal.host-cleanup.md`;
  then a new POINT to supervisor-sync (poke log + this journal), with the new step 1.
- **Committed and verified:** reposoma `0a8f513` on `origin/core` (`33cb75a..0a8f513`; ancestor exit 0; two files,
  +16/−4; worktree = commit). @delta: 14 steps, sequential; the new step 1 ran clean ("Already up to date.").

#### p04 — to the eSharp manager, %77, typed by this seat (carries the held p03 too)
- look (11:30:42Z): eSharp %77 claude, alive, not in mode; input row dim suggestion only (styled `^[[2m`), caret x=2;
  no spinner; settled.
- line: `[guides done] from guides -> reposoma 33cb75a + 0a8f513 on origin/core: … flag.md … the light harvest …
  carriers §5 step 1 = git fetch + merge --ff-only … ; no echo`
- carrier: tmux paste 11:30:53Z → read-back exact (398 chars, rows 54–58) → one Enter 11:31:01Z → look: input
  empty, "esc to interrupt" (a turn started).
- operator had to step in: no

### [2026-12-08 · atlas/guides · home] e57 received — audits released by the manager, one team at a time

- `eSharp/_bus/57.manager.notice.md` (decisions §27): the global auditor (%66) takes work only on the manager's POINT,
  one audit at a time; heads ask by one file + one pointer line to %77, never into %66. Audit = a build or a logic
  rail; NOT "bureaucratic ceremonies, closing work, or process logic" (Majkee). → Guide wording (the last phase, the
  light harvest) is not auditor material; this seat's own checks stay its own. If ever needed: `in.guides.<n>.*` on
  the eSharp bus. No conflict with the guides; no objection.

### [2026-12-08 · atlas/guides · home] g04 BLOCKED — ia-sync's pull.rebase, and an unpushed 0e65add

- g04 queued 10:31:24Z; RETURN frozen 10:32:40Z: STOP at step 1 (`git pull --ff-only` exit 128). Cause found:
  `~/ia-sync/.git/config` `pull.rebase=true` — the pull rebases, a rebase refuses a dirty tree. VERDICT
  `in.guides.4.verdict.md`: BLOCKED.
- **Guide gap (my pen):** carriers §5 step 1 fails in any repo with `pull.rebase=true` and a dirty tree. Candidate:
  `git fetch origin <branch>` + `git merge --ff-only origin/<branch>`. Drafted for Majkee, not yet written.
- `0e65add` (10:28:21Z, "summarize home maintenance receipts for public history") is LOCAL, unpushed; 16 more
  unstaged lines in `journal.host-cleanup.md` (same mtime). Someone is curating it now; owner unknown → Majkee.
  My g04 treated 0e65add as published without checking — my miss.
- **Time slips today:** g03 said "~10:30" (clock ~10:05–10:09); g04's draft said "~10:40" (clock 10:31:10Z), caught
  and amended before handoff. Rule for this seat: every time in a POINT comes from `date -u` in the same breath.

### [2026-12-08 · atlas/guides · home] The light harvest drafted; supervisor-sync commits the staged work

Majkee, to this seat:
> 1. harvest yes, draft it; can be oneliner in separate sector in ledger.
> 2. `supervisor-sync` commits the staged

- **Light harvest (drafted, reposoma working tree, not committed):** `runbook/GUIDE.md` last phase step 3 — one
  line into the ledger's `## Carry` section: `- <date> · <session> · <one line> → <pointer>`; "Why" bullet: replaces
  the agol harvest, create on first use, append only, readers (next head · guides seat · a coordinating seat) read
  that section only. Real ledgers have `## Open` / `## Standing` / `## Solved` (`team-X.ledger.md`); none has a carry
  section yet. My earlier proposal (a `carry:` block in the observation file) is superseded by his "in ledger".
- **The staged ia-sync work:** POINT g04 to supervisor-sync — commit A: the two staged paths (Cartan's content, the
  residue of its pull), on Majkee's word; commit B: this journal, one path. Its stash stays its maker's call.

### [2026-12-08 · atlas/guides · home] g03 — the staged ia-sync work asked about; the light harvest proposed

Majkee, to this seat:
> 1. staged: ask on situation here `$36 | 2 supervisor-sync @58 | %60`.
> 2. I have no optimal solution instead - agent|head or who is in charge or can have this role, can collect special outputs as agol was intended but light, not such big collection.

- **g03** to supervisor-sync (%60, Codex; thread `01a253e0-…eff38` from `eSharp.board.md`, one source):
  `eSharp/_bus/in.guides.3.point.md`, queued by `codex queue` 10:09:51Z (exit 0; queued ≠ read). RETURN frozen
  10:11:43Z. VERDICT `in.guides.3.verdict.md`: ACCEPT, one claim REFUTED — `stash@{0}^1..^2` is empty, so nothing
  was staged when its stash was made; the staging is most likely its own `stash pop` meeting a conflict. Content is
  Cartan's (germline-A1, HOME). Stash still listed; 13/16 paths equal the worktree, none lost. → Majkee names the
  committer of those two paths; then supervisor-sync takes my one-path journal commit (it agreed).
- `$36` vs tmux `$79`: grouped sessions (`helloWorld` / `helloWorld-79`); window `@58`, pane `%60` exact.
- **My slip:** the POINT says "seen at ~10:30 UTC"; the clock was ~10:05–10:09Z. An estimated time — carriers'
  named repeat fault. Not edited after handoff; corrected here.
- **Light harvest — proposed to Majkee, not written:** (1) at source — the closing head opens each promoted
  observation file with a `carry:` block, ≤3 lines, each with its pointer (last phase step 2); (2) collectors that
  already exist read only those blocks (`grep -A4 '^carry:' .dev/observations/*`): the guides seat for
  guide-shaped candidates (to the journal, Majkee gavels), the manager for cross-session patterns (his per-group
  page, §24), the next head via `observations_read`. Optional @field run on carry blocks only, on demand. Not the
  global auditor (§25: it audits built work; a harvest is not an audit). Forward only.

### [2026-12-08 · atlas/guides · home] flag.md is the fallback ledger — Majkee decided

Majkee, to this seat:
> fine, flag.md as fallback yes

- `runbook/GUIDE.md` §On gate closure: step 3 names the fallback in the list ("no line ledger: `flag.md`"); the
  "Why" bullet now cites his word instead of "a proposal; Majkee's to decide". One file, +5/−4.
- Commit through @delta (sequential, explicitly briefed after the p02-round slip); then tell the manager — this was
  on his "Open, and whose" list in VERDICT e40.
- Still Majkee's: the gavel on the provisional phase as a whole · the harvest's future (the global auditor) · the
  bus kinds.
- **Committed and verified:** reposoma `33cb75a` on `origin/core` (`b3b4f95..33cb75a`; ancestor exit 0; one file,
  +5/−4; worktree = commit). @delta ran all 13 steps sequentially this time.

#### p03 — NOT SENT (held at checklist row 5)
- look (09:25:18Z): eSharp %77 claude, alive, not in mode, idle footer, settled — but the input row holds
  "fine, go ahead" **without dim styling** (styled capture: no `^[[2m`; at p01/p02 the same words were dim), caret
  x=2. pane-look: "text present or uncertain — do not treat as empty". Possibly a real draft (the operator's). Typed
  nothing; the line went to Majkee by hand instead.
- operator had to step in: yes (the line handed to him)

### [2026-12-08 · atlas/guides · home] The provisional last phase written; VERDICT e40 ACCEPT

- Manager's VERDICT e40 (`eSharp/_bus/40.manager.verdict.md`, 09:16Z): ACCEPT, "a head can do it in one pass",
  three changes — (1) the six numbered steps first, reasons after; (2) step 6 is the one step that leaves the
  head's hands, the phase completes on the committer's receipt, `checkpoint:` never names the closing commit;
  (3) `pulse.md` is shared — the head removes its own row and warns the committer about foreign uncommitted lines.
  He was late (read at 09:16) because e40 said "no poke"; his POINTs now ask for one pointer line on return.
- Written: `runbook/GUIDE.md` §On gate closure (steps first, then "Why, and what changed": step 2's refusal with its
  second reason, step 3's `flag.md` fallback as Majkee's to decide, the bed stays, late snapshot allowed, agol + prune
  retired, PADs) · `status/GUIDE.md` §The closing snapshot (`checkpoint: concluded — … · <pointer>`; surviving hold →
  ledger row with holder; step order) · `csharp-head-protocol.md` closing sweep → the last phase · RUNBOOK template
  "## At closure" pointer.
- **Caught in my own plan:** e40 proposed `checkpoint: concluded: <sentence>` — a colon-space inside a plain YAML
  value is a `ScannerError` under `yaml.safe_load` (tested). Written as `concluded — …`, with the quoting rule. The
  filled snapshot template parses (tested).
- Pre-scan of the four paths: 61 added lines, 0 shapes, 0 paths, 0 binary. Commit through @delta, then one pointer
  line to %77 with the commit (the manager asked for it).
- **Committed and verified by this seat:** reposoma `b3b4f95` on `origin/core` (`0a5a126..b3b4f95`; ancestor
  exit 0; tree `355dcb98` = staged tree; four files, +61/−27; cards untracked). @delta's own note: it ran
  `git add` and the staged-list check in parallel, not one at a time — a checklist deviation (the check depends
  on the add); the gate result was right, verified here. Next brief: say "sequential" for that pair explicitly.

#### p02 — to the eSharp manager, %77, typed by this seat
- look (09:19:45Z): eSharp %77 claude, alive, not in mode; input row dim suggestion only, caret x=2; no spinner;
  settled.
- line: `[e40 done] from guides -> reposoma b3b4f95 on origin/core: the provisional last phase (…) ; your three
  changes in ; checkpoint form is "concluded — <sentence> · <pointer>" (a colon breaks yaml.safe_load) ; no echo`
- carrier: tmux paste 09:19:55Z → read-back exact (335 chars, rows 55–58, by position) → one Enter 09:20:04Z →
  look: line in transcript, spinner, input empty.
- operator had to step in: no

### [2026-12-08 · atlas/guides · home] The closing @agol harvest retired; consult POINT 40 to the manager

Majkee, to this seat:
> fine: retire this agol turn, you may consult wiht, `eSharp` set timer on 10 minutes to poke|relay, now working.

- Drafted (reposoma working tree, not committed): `runbook/GUIDE.md` §On gate closure — the @agol harvest
  and its U-row intake (gaveled 2026-10-07) retired, citing his words and eSharp decisions §21. The
  `observations_read` reader clause stays. My earlier over-long line 245 re-wrapped. The only agol/harvest
  reference in the guides (grep).
- Consult: `eSharp/_bus/40.guides.point.md` (msg g02; deadline 10:00 UTC) — three questions: §21 stated
  right? does this discharge the roster head's unfulfilled obligation? any agol U-rows orphaned?
- Timer: 10 minutes from 08:03Z (the manager is working), then look → one pointer line, or hold if busy.
- **Overtaken, no poke sent:** the manager found POINT g02 on the bus himself and froze RETURN
  `40.manager.return.md` at 08:05Z (ACCEPT + one wording change). The timer's poke is cancelled — the
  return already exists.
- **Collision, my miss:** `eSharp/README.md` (07:54Z) already said a bed-less seat writes
  `in.<seat>.<n>.<kind>.md` with its own count; I filed g02 as `40.guides.point.md`, the same number as
  the manager's e40. From now: `in.guides.<n>.*` (g01 = 1, g02 = 2).
- Wording applied: the guide now quotes Majkee ("agol has some issue, every time", §21) and cites §24 +
  the witnessed failure. Note: October agol harvests did complete (`harvest.2026-10-23/24.agol.md`).
- VERDICT g02: `eSharp/_bus/in.guides.2.verdict.md` (ACCEPT).
- **e40 received** (manager, from Majkee §24: "cleanup and provisory last phase of session. Like drop
  conclusion, clean ledger close status, you do not have to engineer it, only navigate"). RETURN
  `40.guides.return.md`: a six-step PROVISIONAL last phase (promote results · promote observations ·
  clean ledger · closing snapshot with `concluded:` in `checkpoint:` · off the router · closing commit)
  + the places to clean + undecided-and-whose. **Not written into the guides yet** — the manager asked
  for the plan first, to judge one-pass fit.
- Found: two routed beds still order an agol pass (nablarva termpanum-X1 RUNBOOK:260; ia-sync
  incarnations-00 RUNBOOK:128) — their heads' STATUS, not a rewrite.

### [2026-12-08 · atlas/guides · home] Commit through @delta; report POINT to the eSharp manager

Majkee, to this seat:
> send POINT to eSharp manager for report your work
> delta\vector->git->push

- Committer named by Majkee: @delta (subagent of this seat), carriers §5 checklist, reposoma only.
  Pre-scan of the six-path diff (worktree vs index): 65 added lines, 0 shape hits, 0 path hits,
  0 binary. Both remotes are PUBLIC (`gh repo view … visibility`).
- **ia-sync commit of this journal: STOPPED at checklist step 2** — the ia-sync index already
  holds another seat's staged work (`.dev/session/germline-A1-vi-agents/raw/003-shuttle/pokes.log.md`,
  `journal.host-cleanup.md`). Left untouched. This journal stays uncommitted until that index is
  clear or Majkee rules otherwise.
- Poke log: eSharp has no `raw/pokes.log.md`; this seat does not create files in the manager's
  bed, so its `## pNN` entries live here, below.
- Committed and verified by this seat: reposoma `0a5a126` on `origin/core` (`c2ee754..0a5a126`;
  `merge-base --is-ancestor` exit 0; tree `d1a768ef` = staged tree; six files, +65/−29; the three
  `_cold-start/` cards still untracked). POINT written:
  `~/unikuklatrix/nablarva/.dev/session/eSharp/_bus/30.guides.point.md` (msg g01; deadline 12:00 UTC).

#### p01 — to the eSharp manager, %77, typed by this seat
- look (05:24:07Z): window eSharp, %77, claude, alive, not in mode; input row between rules, dim
  suggestion only, caret x=2; footer past tense ("Baked for 9s · done"); settled.
- line: `[POINT 30] from guides of helloWorld (Majkee, ~/ia-sync/_staging/dev-journal.guides.md 2026-12-08: report the guides work) -> read …/eSharp/_bus/30.guides.point.md ; ack: write …/eSharp/_bus/30.manager.return.md ; no poke`
- carrier: tmux paste 05:24:18Z → read-back exact (313 chars; joined wrapped rows, prompt `❯`+NBSP
  stripped) → one Enter 05:24:34Z → look: line in transcript, spinner "Crafting…", input empty.
- operator had to step in: no

#### cycle 30 closed — RETURN frozen 05:25:46Z (watch), VERDICT ACCEPT
- `eSharp/_bus/30.manager.return.md`: ACCEPT + three mismatches; `30.guides.verdict.md` written, no poke.
- **New open item for Majkee:** `runbook/GUIDE.md` §On gate closure (L250) still orders the closing head to
  spawn @agol once; Majkee 2026-12-07 (eSharp decisions §21): "agol has some issue, every time". Every
  closing head is ordered into a call that fails. Options: drop · park · name another seat for the harvest.
- Learned: the report's lines about other heads were a day stale (hemisphere re-tracked in nablarva
  `6bc2494`; lead.seswin already closed X1, X2 is its own bed). Next report: look before describing other
  lines. X1's router row ("met — GO") and its non-canonical `in_flight:` → the lead, via the manager.

### [2026-12-08 · atlas/guides · home] Option A drafted — the closing snapshot

Majkee, to this seat: "A, go ahead and draft it"

- `status/GUIDE.md` — new §The closing snapshot: before the session leaves the `pulse.md` router,
  the closing head rewrites STATUS once more: `checkpoint:` = the closing evidence, `in_flight:
  none`, `recovery_probe:` = a read-only check that the router no longer names the session,
  `holds: none` (a hold still true after the gate moves to `flag.md`/router by the seam test),
  `next: none — gate closed <YYYY-MM-DD>`, `expected: none`; `delegated:`/`join_when:` absent.
  The only non-action `next:`; nothing written after it. Beds closed before 2026-12-08 have none:
  the router, not their STATUS, says they are closed. §What STATUS is ("dies when the gate
  closes" → left in its closing snapshot), anatomy note, and style law point to it.
  `verified:` → 2026-12-08.
- `runbook/GUIDE.md` §On gate closure — the retire step now starts with the closing snapshot.
- `session-browser/GUIDE.md` — states what a closed bed shows from 2026-12-08 on.
- Checked: a filled closing snapshot parses with `yaml.safe_load` (`next:` → `'none — gate
  closed 2026-12-08'`); `in_flight: none` keeps the browser's `→`. No parser outside the
  session beds validates `next:`; there is no STATUS template; the RUNBOOK template has no
  closure steps.
- Commit now: SIX reposoma paths (+ `raw.guides/status/GUIDE.md`); this journal in ia-sync.

### [2026-12-08 · atlas/guides · home] session-browser against runbook — correction to the entry below

Majkee asked: "isnt session-browser against runbook". Yes; checked against the script
(`~/ia-sync/zsh/session/runbook.py`, identical to the live copy): `load_beds()` lists every folder
under the root (`iterdir`; no Git, no `pulse.md`) and reads each bed's `next:` from its STATUS.
- **Older than 12-07.** The 2026-11-22 rule already kept retired beds on disk, so the browser
  has listed them since then; "finished-means-pruned stands" was false from 11-22. The 12-07 word
  changes only Git tracking, which the browser does not see. The entry below blamed 12-07 — wrong.
- **My draft copied law into a client guide.** Its sentence "closure is read from the `pulse.md`
  router" restated runbook law in a guide that documents only the client. Redrafted: the
  paragraph now states what the script does and points to runbook §What a RUNBOOK is.
- **The open contradiction (law, not only code).** Runbook: the router names the live session;
  STATUS `next:` is the only current next action. The browser shows a closed bed with the same
  `→` and its last `next:`; STATUS has no closed form (`next:` = "exactly one action"), so a
  dead `next:` reads as live — in the browser, and in Git on both hosts for any reader.
  Options for Majkee: **A** (law) the closing head writes a final STATUS, `next: none — gate
  closed <date>`, with `checkpoint:` at the closing evidence (status schema change; forward
  only) · **B** (code) the browser dims beds the router does not name (changes its "never infers
  closure" contract; crosses lines → the eSharp manager). Lean A; B optional after.

### [2026-12-08 · atlas/guides · home] Closing a session keeps its bed — prune taken out of the guides (DRAFT, not committed)

**The operator's words, verbatim:**
- 2026-12-07 12:25 UTC, to the eSharp manager (`~/unikuklatrix/nablarva/.dev/session/eSharp/eSharp.decisions.majkee.2026-11-22.md` §20):
  > One thing, when heads get to part, when want to prune session bed. This is stale approach, collection of experiences yes
- 2026-12-08, to this seat (message time not recorded; this entry written 05:08Z):
  > all projects, go ahead and draft the diff. only one thing `~/reposoma` should not have active session/ or rather to say this one is not belonging to scheme -> ignore please
- 2026-12-08, to this seat:
  > some GUIDEs has journals, you can write updates there

**Drafted** — reposoma working tree, 4 files, +30/−24:
- `runbook/GUIDE.md` — §On gate closure: "retire, and keep the bed" (off the `pulse.md` router;
  the bed stays in Git; no delete, no `git rm --cached`, no `.gitignore`). Supersedes the
  untrack-and-ignore half of the 2026-11-22 gavel; its no-delete half stands. §What a RUNBOOK is
  and §The rule that delimits a session follow: live = routed from `pulse.md`, closed = taken off
  the router. `verified:` → 2026-12-08.
- `bus/GUIDE.md` — L53, §On session closure, the style law: `_bus/` stays with the bed.
  `verified:` → 2026-12-08.
- `runbook/res/csharp-head-protocol.md` (a GAVELED chapter) — "prune" → "retire" at L27 and scar 4.
- `session-browser/GUIDE.md` — "finished-means-pruned" no longer holds; closure is read from the
  router. `verified:` not bumped: its `verify_cmd` tests the tool, and I did not run it.

**Left as is, on purpose:** `runbook/res/cross-vendor-seat.md` (Cartan's verbatim doctrine; "or is
pruned" is now a branch that never fires, and "close before the session closes" still binds) ·
`meeting/` (conditional wording) · `runbook/res/presence-board.md` L17 · `runbook/raw/` (history) ·
`status/GUIDE.md` "dies when the gate closes" (= stops being current, not deleted) · reposoma's
`session/` (outside the scheme — his word).

**Mine, not his words — for his check:** (1) "private files stay out of Git as before (carriers
§6)" · (2) beds already untracked under the 2026-11-22 rule are not ordered back; each owning
head decides (follows the manager's notice `_bus/20`) · (3) closure read from the `pulse.md`
router (derived from the router law) · (4) the two `verified:` bumps.

**Open:**
- Commit: no committer named yet (carriers §5; this seat cannot commit). Stage exactly the four
  reposoma paths above; NOT the untracked `_cold-start/` cards (other seats'). This journal is in
  ia-sync and needs its own commit.
- rb-* browser: closed beds now stay in `.dev/session/` and keep their glyphs. Whether the tool
  should mark them is code — it crosses lines, so it goes to the eSharp manager. Not started.
- The bus GUIDE against practice: eSharp's `_bus/` uses the kinds `notice` (11, 16, 18) and
  `consult` (14), outside point · return · verdict. Needs Majkee's word: admit a no-task kind, or
  name another home for it.
- `bus/res/carriers.md`: `verified:` was 2026-12-04 while §7 changed on 2026-12-07 (`c2ee754`).
  Released by Majkee 2026-12-08 ("`carriers.md` -> new"): drafted `verified: 2026-12-08`, the
  body unchanged since `c2ee754`. Rides the same commit as the four files (five paths now).
- Not this seat's pen: nablarva `AGENTS.md` ~L38 still has the prune wording (Majkee's file) ·
  nablarva `docs/team-kit.md` L64 and L70 name "harness-claude" as guides keeper (the manager
  has flagged it).

### [2026-08-20] OPERATOR DIRECTIVE (voice, mobile): full agent-side close-out, BOTH hosts
majkee, live via voice (mobile, ~1h away from desk): Krakens execute EVERYTHING —
ia-sync commit+push+deploy (office), reposoma commit+push, then **cross-host ssh to home**
for pull+deploy+lingerer-cleanup. This is an **explicit operator-authorized exception**
to the 2026-08-01 no-cross-host-ssh curb (his call, his authority, this scope only —
not a precedent). Also his diagnosis on record: deploy copies/overwrites only; extras
beyond repo scope squat in place → the lingerer/rogue-file class (he suspects a past
rogue traced to home lagging). Home extras beyond the expected 7 will be REPORTED, not
deleted (evidence, not litter, until he looks). Wider zsh-layer lingerer audit = P5-adjacent,
stays parked.

### [2026-08-20] DELTA REMOVAL PASS — PASS (office). Live tree was ALREADY clean.
Gate PASSED: reposoma commit `a6a2f38` ("recanonization guides as cc skill design for
future rag approach") carries all 9 slugs, porcelain clean. Executed: 10× `git rm`
STAGED in ia-sync (protect-7 untouched) · loose `raw.guides/guide-writing.md` STAGED rm
in reposoma · recovery verified (all 10 present in ia-sync git history).
**SURPRISE:** live `~/.config/zsh/guides/` held 0 of the 10 — already removed before
Delta ran (operator's own hand, presumably — "I did my part"; ia-sync shows NO operator
commit, so it wasn't a deploy effect). Office live = clean; nothing skipped-unsafe.
**ia-sync working state for majkee's commit (git add -A covers all):** 10× D staged ·
` M index.md` (stub, unstaged) · `?? claude/skills/guide/` (the skill, untracked) ·
`?? _staging/dev-journal.guides.md` (this journal, untracked) · plus a pre-existing
staged `M devices/_shared/agentive-tmux.md` (NOT ours — rides his commit, flagged).
**reposoma:** single staged `D raw.guides/guide-writing.md` awaiting his next commit.
**Home live tree still holds the 10 deployed copies** → HOME MIRROR PASS box stands.

### [2026-08-20] MANIFEST LAW canonized (majkee asked pre-cleanup; atlas drafted + applied)
Side-document handling for slug folders, locked before the Delta cleanup so the
protect-list is law, not judgment: **four classes** — GUIDE.md (canonical entry + THE
MANIFEST) · chapter (`chapter-of:` frontmatter) · attachment (non-md, manifest entry =
only registration) · legacy (manifest-marked "superseded, do not follow", OR deleted —
git history is the archive; kept in place only when it IS the origin record).
**Orphan rule:** sibling not named in GUIDE.md `## Manifest` = drift → flag, never
silently adopt. Slug with only GUIDE.md needs no manifest.
**Applied:** guide-writing/GUIDE.md §Side documents (the law) · /guide skill (orphan
flag organ + never-read-attachments rule) · remote-control/GUIDE.md manifest (3 legacy
files marked in place — they're the origin record of the pty/glyph findings) ·
machine-home/GUIDE.md manifest (2 chapters). **Cleanup consequence:** Delta's protect
rule = anything manifest-registered stays; remote-control legacy trio PROTECTED.

### [2026-08-20] TAXONOMY GAVELED (skill-model) + P3′ EXECUTED — all writes landed
**majkee taxonomy ruling:** folder-per-guide 1:1 with the skill model —
`raw.guides/<slug>/GUIDE.md` (fixed entry filename = hardcoded-resolver contract,
RAG-ready chunk shape) + **chapter lifehack** (chapter files inside the slug = fine
taxonomy slices) + **anti-hell guard** (slugs topic-specific, never generic buckets —
"15 broad folders of unrelated chapters" is the named failure mode).
**CLASS 2 (unruled → atlas lean applied, reversible):** engine-authoring docs STAY
table-side — keyboard.md · claviature.global.spec.md · guide-for-builder.md ·
codex-relay.contract.md · codex-relay.metadata-scripting. Rationale: they govern
*modifying the executable layer*, read at the table with the code (writer rule 4).

**WRITTEN (new homes, frontmatter on, surgical-table banners stripped, pointers fixed):**
- `guide-writing/GUIDE.md` — manual UPDATED to skill-model (supersedes loose
  `raw.guides/guide-writing.md` from earlier today → REMOVE the loose one)
- `remote-control/GUIDE.md` — **REWRITTEN (P2b done)**: tmux-free engine truth, Mode A/B,
  single-seat law, the `--continue` fork trap. NB: slug already held legacy files
  (spawn-rc.sh · spawn-rc-term.sh · remote-control-spawn.md) — historical, left in place,
  GUIDE.md is the entry.
- `machine-office/GUIDE.md` · `machine-home/GUIDE.md` (STALE banner preserved — moved,
  not laundered) + chapters `machine-home/services.md` · `machine-home/resource-control.md`
  (the chapter lifehack, dogfooded)
- `gemini-seats/GUIDE.md` (stale-note frontmatter: vega/astro rows = pre-Codex-shift
  history) · `temple-mail/GUIDE.md` · `harness-check/GUIDE.md` · `tree-snapshot/GUIDE.md`
  · `regime-session/GUIDE.md`
- `/guide` skill REWRITTEN on table for slug/chapter resolution + naming guard.

**@DELTA REMOVAL LIST (dispatch AFTER majkee commits reposoma — harvest-before-remove):**
1. `git rm` from `~/ia-sync/zsh/guides/`: home.md · office.md · services.md ·
   resource-control.md · remote.md · guide-for-user.md · guide-temple-mail.md ·
   guide-harness-check.md · guide-regime-session.md · toolbox.tree-converter.md (10)
2. delete same 10 from live `~/.config/zsh/guides/` on THIS box (deploy.sh copies, never
   deletes — live needs explicit rm; home box mirrors after its pull+deploy)
3. `git rm` loose `~/reposoma/raw.guides/guide-writing.md` (superseded by slug)
4. KEEP table+live: index.md (→ P4 stub) · sudoers.valet-php.conf · the 5 CLASS 2 files

### [2026-08-20] P0 converged → B′ gavel candidate (operator movement + atlas concession)
majkee worked the fork live ("mental paralysis → I can live with reposoma"): the mirror-
model's discipline cost (3 coupled ops) IS the @mirror finding; one maintained source
kills it. His load-bearing arguments: (1) substrate colocation — pre-guide substrates
(raw.research etc.) already live in reposoma; guide lifecycle = research→synthesis→guide,
one repo; (2) reposoma = the pre-RAG corpus — guides elsewhere are RAG-invisible.
**Atlas conceded — lean updated A′→B′.** Reframed invariant that dissolves the table-
doctrine conflict: **executable/deployed = surgical table · knowledge/readable = temple.**
Guides don't execute; they were in zsh/ by adjacency accident. B′ answers the Codex
REVISE better than A′: no sync leg for machine guides = staleness structurally deleted
(reposoma is cloned+pulled on both boxes; `machine:` tag survives).

**B′ shape (gavel candidate):**
- `raw.guides/` = SINGLE read surface (skill's one target). Machine guides MOVE home →
  `raw.guides/machine/` (new scope folder), direct-edit, no banner.
- `guide-publishing.md` project→reposoma publish convention SURVIVES unchanged (piql etc.
  keep authoring in-project, one-way publish + banner). B′ changes only zsh guides'
  citizenship.
- zsh `guides/` → pointer stub + deployable config artifacts only.
- Discipline guards ×3: stub redirect · skill carries the 3-line writer law · one ia-sync
  README line ("surgical knowledge → raw.guides, not here").
- **Skill split (majkee's "manual for project agents" — point-never-copy):** skill stays
  THIN (read paths + 3-line writer law + pointer); the full treatment manual = a guide
  itself, `raw.guides/guide-writing.md`, read THROUGH the skill (dogfood).
- P3 changes meaning under B′: no new sync leg — instead a one-time MOVE (zsh guides →
  raw.guides/machine/, git-journaled) + deploy.sh zsh/guides leg shrinks to stub.

### [2026-08-20] P0 challenge landed — @mirror (Codex/Kontsevich) verdict: REVISE
First live fire of the @mirror seat (built 2026-07-31) — relay worked, contract honored
(weakest assumption · verdict · risk · alternative). Audit summary:
- **Weakest assumption of position A:** machine-layer guides do NOT fit the project-guide
  mirror model's velocity profile. Project guides = author-once, publish-occasionally,
  stale-okay. Machine guides (home.md/office.md/services/reach) = change with machine
  config, must be current-on-read. "One more leg, no new invariants" is brittle because it
  couples THREE uncoordinated operations — `deploy.sh` (copy) · `sync-guides` (publish) ·
  `git commit` (lock) — with nothing forcing them to stay together. Tool is occasional-
  publish, not transactional.
- **Verdict: REVISE** — approach doesn't fail, but staleness risk is UNMITIGATED. Lock only
  with a freshness mechanism: (i) `sync-guides` as a post-copy hook INSIDE `deploy.sh`
  (publish atomic with deploy) · (ii) push-triggered sync · (iii) `/guide` skill pre-read
  staleness warning. "A mirror nobody is contractually keeping fresh is worse than no mirror."
- **Primary risk:** silent guidance divergence — guide edited+deployed on office,
  sync-guides not run, home reads stale mirror, hours lost debugging wrong policy;
  compounds over months.
- **Alternative offered:** git submodule — mount `ia-sync/zsh/guides/` inside `raw.guides/`
  pinned to a commit; transactional freshness, no sync tool.

**Atlas fold (draft, majkee gavels):** ACCEPT the REVISE — mitigation = (i) + (iii)
combined: `sync-guides` call appended as `deploy.sh` post-copy step (one line; deploy and
publish become one act) + `/guide` skill compares mirror banner date vs a cheap freshness
signal and warns. **REJECT the submodule alternative:** contradicts the temple's
simplicity bias (global CLAUDE.md: no automation layers before maintenance pain),
couples reposoma's history to ia-sync (every clone/pull grows a `submodule update` step
for ALL seats including phone/RC sessions), kills the banner mechanism, and reposoma
must stay a flat greppable surface for every agent seat. The hook gives ~the same
freshness guarantee for one line of shell. → P3 shape updated below.

### [2026-08-20] session open — existence checks + the drift find
- **Existence check fired twice:** (1) `raw.guides/guide-publishing.md` already IS a
  gaveled guides→reposoma convention (one-way publish, `sync-guides` zsh tool +
  `registries/config.sync.json`, banner, categories `reach/` · `<project>/` · top-level).
  (2) zsh `guides/index.md` already carries a scope registry (audience/machine/scope/
  verified per guide) + writer convention (5 rules). → This thread is COLLAPSE/EXTEND,
  not greenfield. Only true gap = `/guide` skill.
- **rc.sh deploy state CLEAN:** `~/ia-sync/zsh/ai/rc.sh` == `~/.config/zsh/ai/rc.sh`
  byte-identical (180 lines). No table drift.
- **remote.md is the dirt:** doc↔code drift (guide says tmux; engine is tmux-free since
  2026-08-15 redesign — same day the guide was "verified", the card was refreshed against
  the OLD engine or vice versa). → P2b.
- **Operator context that seeded this:** `tso → claude --continue` on home forked a copy
  of an office session; phone `/remote-control` grabbed the single RC seat → home fork
  orphaned ("remote here lost"). Diagnosis: `--continue` = rehydrated fork, never the live
  session; RC bridge = single-seat, last claimer wins. Rule adopted in-chat: never
  `--continue` for remote access; pin the device = Approach A (systemd always-on RC).
  majkee killed the home fork same session.
- **majkee steers:** guides copied/homed to reposoma · `/guide <name>` skill, scope from
  frontmatter ("fast sip") · one guide per scope folder · zsh layer = shadows or big-audit
  only · Fable seat for breadth (done — `/model fable`) · challenger = @mirror first,
  @Janus fallback ("advisor-advanced not needed now").
- **Journal placement ruled (majkee accepted):** here in `_staging/`, temple flag/pulse
  stay thin — pulse.atlas gets ONE ledger line pointing here.

---

## DECISIONS PENDING (majkee gavels; atlas never locks)
1. **P0 directionality** — A (mirror-model) vs B (reposoma-as-home). Challenger verdict
   pending.
2. **TOML→YAML** — atlas pushback stands unless majkee overrules at P2.
3. **Symlinks→pointer-stub** — atlas pushback (deploy.sh is copy-based; symlinks fragile
   in git) stands unless overruled at P4.
