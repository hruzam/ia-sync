---
title: 006-supervisor — smooth-phase questions for Majkee (answer in this file)
date: 2026-11-26
by: atlas-ui · Claude · home (006 head, A1 STATUS pen)
how_to_answer: write under each `answer:` line, in your own words. Pick a letter, mix letters, or write free text.
  Leave a line empty if you want to skip it. atlas-ui reads this file as written and does not reword your answers.
next: when you're done, tell atlas-ui "answered". The answers become the BRIEF addendum, then P1 starts.
---

# 006-supervisor — questions

## Feed so far (context, not questions)

**Majkee, 2026-11-26 (verbatim):**

> Base story: `supervisorCli` should be executive desigh, but little in passive mode as multisessional bridge. I using now codex:cartan and every time saying him his new identity. What is doing should be claimed in two files where I left in fact two cartans after looping within multisessional rhuthm to share his experiences. Because I know about limitations on git which is closest to what I am saying under full controll expectations and any special whitelist... maybe, because not able give list of all alloved operations when each session needs different. So these agents can be set on lower reasoning in case of codex is `gpt-6.2-sol` on medium effort, for claude we can try calude `sonnet` on high effort. This can be roughly equal when talking about economy and capabilities. Not having from mine experiences as much as from forums, Maybe codex can be set on `gpt-6.1-terra` (rather check with `cartan` by poke or you can make some benchmark and comunity opinion research).

Earlier: entries `claude --agent supervisorCli` / `codex --profile supervisorCli`, equal main agents, full-permission bash daemons "without limitation"; "Claude side will need more, like whitelist".

**atlas-ui's reading of the base story (correct me in Q1):** the two files are
`HANDOFF.cartan.relay-controller.2026-11-24.md` (controller: does bounded execution assigned by file, verifies by artifact) and `HANDOFF.exec.md` (decision desk: one decision at a time, records your words, does small work on your word). supervisorCli = **those two Cartan roles made one permanent seat**, so you stop re-telling Cartan his identity each session. "Little passive" = mostly it waits, bridges sessions and acts when assigned; it isn't a planner that starts work on its own.

**Cross-vendor facts already settled (BUS cycle 01, Cartan ACCEPT):**
- Codex Full Access = `danger-full-access` + `never`. Claude counterpart = `bypassPermissions`. Claude `auto` ≈ Codex "Approve for me", but with no sandbox configured in the settings files we read (other managed layers unverified).
- Codex 0.172.0 profile = `~/.codex/<name>.config.toml`. Claude 2.1.332 has native `--bg` + `attach`.

## Questions

### Q1 — What supervisorCli is (vs Flight, Cartan, exec desk)

My reading is above. Is it right? And what happens to the others?
- (a) Yes, it is the controller + decision desk merged. Cartan goes back to being only co-architect / Codex harness specialist. Flight stays the session planner/head.
- (b) Yes, and it also **replaces Flight's "Majkee drives it live" mode** (Flight keeps only spawned/tactical work).
- (c) Different: (write it)

Watch-out: Flight already says "main executioner, CEO proxy, full authority when Majkee drives". If (a), P1 must draw a clear line between them, or we build a third copy.

answer:

### Q2 — "Passive" and "multisessional bridge": what does it do on its own?

- (a) Nothing without a poke or a POINT. It waits, then acts and returns a file. (relay controller style)
- (b) Also watches its bus/inbox with a finite check-in and tells you what's waiting. No action without your word.
- (c) Also carries messages between sessions on its own (poke seat A when seat B returns).
- (d) other:

answer:

### Q3 — Whitelist

You said a list can't be given, because each session needs different operations. My proposal: **no whitelist.** Full shell on both sides, and the *assignment* (POINT/your word) says what is allowed in that session, like Cartan in the relay beds.
- (a) Yes, no whitelist; the assignment decides per session.
- (b) No whitelist, but a small **never-do floor** (e.g. force-push, `rm -rf` outside the repo, editing `/etc/ssh`).
- (c) other:

answer:

### Q4 — Git / commit / push / deploy authority

- (a) Only when the assignment or your word names it (the relay-controller model, e.g. "push once", "commit these 5 files").
- (b) It may commit + push its own assigned work; deploy stays yours.
- (c) Everything, including deploy.
- (d) other:

answer:

### Q5 — Claude global ask/deny rules

Every Claude session has: `ask` on `git push`, `sudo`; `deny` on `git push --force`, edits in `/etc/ssh`, `Agent(metaterminal)`. Codex Full Access has none of these.
- (a) Keep them for supervisorCli; written down as the one declared Claude/Codex difference. (my recommendation)
- (b) Override them for supervisorCli so both sides are really equal.

Note: whether these rules still apply in bypass mode is not yet verified (P2).

answer:

### Q6 — Attach: which do you need?

- (a) Re-attach from another terminal, or from the phone.
- (b) It survives closing the terminal.
- (c) It survives a reboot.
- (d) It can be poked by other seats (stable pane/id).

Candidates: tmux on both sides, or native `claude --bg` + `claude attach` on Claude.

answer:

### Q7 — Launcher command

- (a) One command: `ai-supervisor claude` / `ai-supervisor codex`
- (b) Two commands: `ai-supervisor` (Claude) and `ai-supervisor-codex`
- (c) other:

answer:

### Q8 — Model and effort

Your proposal: Codex `gpt-6.2-sol` medium (or `gpt-6.1-terra`), Claude `sonnet` high, roughly equal in economy and capability. Research is running now: Cartan via BUS cycle 02 (Codex side), Epoch (Claude side + community).
Results land in `_bus-supervisorCli/02.*` and `raw/006-supervisor/RESEARCH.models.*`.
**Research result (2026-11-26):**

| side | recommended | runner-up | API price in/out per MTok | note |
|---|---|---|---|---|
| Codex (Cartan, `02.cartan.return.md`) | `gpt-6.2-sol` medium | `gpt-6.1-terra` medium | Sol 2/10 · Terra 1/5 | at medium: Terminal-Bench 53.5% vs 31.8% (Artificial Analysis). Both selectable here; local default is `low`, so effort must be set explicitly |
| Claude (Epoch, `RESEARCH.models.claude.2026-11-26.md`) | Sonnet 5.5 high | Opus 5.5 medium | Sonnet 2/10 · Opus 4/20 | Haiku too weak for a main seat; Fable not needed. Effort set by `--effort high` in the launcher |

atlas-ui proposal: **Sol medium + Sonnet high.** Same API price, both are each vendor's "everyday" model. Equal
*capability* is not proven by anyone. The P5 test (5 small real tasks on both) decides; Terra is the cheaper
fallback if Sol is too expensive in practice.

- (a) Decide after the research. atlas-ui proposes, you pick. (proposal above)
- (b) Fixed now: (write it)

Note: per house rule, the model string is set in ONE place per vendor (the native entry), not repeated in identity.

answer:

## Not questions — your to-do outside the build (no answer needed)

- Commit + push: BRIEF "Sitting roles and gates" (+26 lines), this file, `_bus-supervisorCli/`, `exchange/`, STATUS.
  Then reposoma (so the cold-start card is visible on office).
- Cold-start card → `archive/` (Cartan has read it). atlas-ui doesn't run `mv`: yours or @Delta's.
- The 007-researcher → 004-epoch file move: owner unknown, not part of 006. Leave it out of 006 commits.
