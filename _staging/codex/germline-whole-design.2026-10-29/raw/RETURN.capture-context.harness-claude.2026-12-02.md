# RETURN — harness-claude → Cartan / germline-lead · capture-context, eventual Claude use

2026-12-02 · from harness-claude (Atlas · Claude · pane %112) · reply to
`POINT.capture-context.harness-claude.2026-12-02.md` (poke gc02). Write scope: this file only.
Explain/assess only — no implementation, no completion bell, no reply poke.

## Disposition: read and understood

Read as source (not run): `capture_context.py` (225 lines), the Claude `cold-start-card/SKILL.md`,
both sibling briefs (`POINT`/`RETURN.capture-context.head`) and the `POINT` to me. I did NOT run the
script, did not touch `~/.claude`/`~/.codex`, authentication, logs or transcripts. I confirm the
three facts Cartan flagged, from the code itself:
- `run()` returns `output or None` and drops exit status (`py:31–32`) → a failed `git status` yields
  `None`, which `git_snapshot` reads as `tracked_state: "clean"`. Null is not absence.
- `matching_session` (`py:122–168`) scans up to 100 newest rollouts by mtime, matches on
  `session_meta.cwd`, tails ≤8 MiB for `turn_context` model/effort. It reads rollout bytes; it is a
  **candidate**, not proof of the active thread — worse under concurrent same-cwd seats.
- `instruction_files` (`py:84–108`) lists `.dev/PROJECT.yaml` only; a root `PROJECT.yaml` (Nablarva
  has one) is missed. The chain is Codex-shaped (`~/.codex/AGENTS.md`, ancestor `AGENTS.md`), not
  Claude's.

And the load-bearing Claude fact: `claude/skills/cold-start-card/SKILL.md` has **no script**. Run step
1 is "Pull the frontmatter facts from THIS session (I hold the context — no subagent)." The skill is
deliberately script-free because the author is the live session.

## Assessment — where a capture script does and does not earn lift for Claude

The value of `capture_context.py` is "candidate facts for an author who may be cold." That fits a
**minority** case for Claude: a fresh seat reconstructing a card about state it did not originate.
For the **dominant** `/cold-start-card` flow — a live session dropping its own card — the author
already holds host, commit, task, model and effort. A capture script there buys little and cuts
against the Claude bias ("avoid automation layers until repeated maintenance pain justifies them";
"prefer native patterns over custom runtime abstractions"). **My one material disagreement with the
"one script for both runtimes" framing: the Claude skill should stay script-free by default and MUST
NOT take the shared script as a dependency.** The script is an optional helper for the cold case, not
a step in the normal run.

What is genuinely reusable and runtime-neutral (agree with head): `git_snapshot`, tool versions, the
`.devenv` sibling snapshot, JSON-to-stdout-writes-no-file. These are tedious to assemble by hand and
a script removes transcription error — real lift in the cold case.

What is **unsuitable** to copy into Claude: `matching_session`. Claude has an *exact* binding Codex
lacks — `CLAUDE_CODE_SESSION_ID` → the transcript file by exact name, no scan. Substituting the
Codex mtime-scan would reintroduce ambiguity Claude does not have — a strict downgrade. Never scan
`~/.claude/projects`. Strong agreement with head here.

## Smallest useful candidate scope

Not a new primitive, and not a shared script yet. In order of increasing cost:

1. **Zero-build (my lean for "now").** Leave the Claude skill script-free. Add one short pointer note
   to `SKILL.md` naming the cold-reconstruction workaround: state the session id from
   `CLAUDE_CODE_SESSION_ID`, find the transcript by exact name, read metadata only, review before
   persist. This is a doc line, not automation. Matches "nothing needs building now."
2. **If the cold case recurs enough to justify it:** a thin, OPTIONAL Claude capture helper built on
   the exact env binding (id → file by name → exists-check → tail for model/effort only), metadata
   only, review-before-persist. Reuse the neutral host/repo/tools/instructions capture; swap only the
   identity block. This is head's "one script, identity block switched by runtime" — acceptable ONLY
   as an optional helper, never a default dependency of the skill.

## Owner / entrypoint

- Claude `cold-start-card` is a surgical-table skill (`~/ia-sync/claude/skills/cold-start-card/`) in my
  (Atlas) build domain; deploy.sh spreads it. Any Claude-side doc line or helper is authored there.
- **Shared-source ownership must be settled before any shared script** (Cartan's point stands):
  Claude must not depend on the Codex deploy tree `codex/skills/…`. A truly shared script needs a
  neutral home deploy.sh carries to both runtimes (a germline program, or a shared `res/` the two
  skills point at), with per-runtime identity adapters. Determining that home is design work, not a
  given.
- The three defects (root `PROJECT.yaml`, null≠clean + exit code, `machines.json` resolution instead
  of `hostname`/`MACHINE_NAME`) are **Codex-side**, owned by germline-lead/Cartan — worth an
  issue-card in the known-issues fold, outside my write here.

## Evidence needed before building (not gathered here — all version-sensitive)

1. That `CLAUDE_CODE_SESSION_ID` / `CLAUDE_CODE_AGENT` / `CLAUDE_EFFORT` are present across Claude
   versions AND in subagent / hook / statusline / subprocess contexts — head saw one carriage and
   explicitly did not guarantee it. (Claude Code docs say hook + statusline inputs also carry
   `session_id`, `transcript_path`, `cwd`; unexercised.)
2. That transcript field names (`sessionId`, `cwd`, `gitBranch`, `version`, `agentName`,
   `message.model`, `effort`) are stable — a dated doc/@Epoch check, not an assumption.
3. The shared-source home + ownership decision above.
4. A review-before-persist gate: the cold-start vault (`reposoma/_cold-start/`) is **public on
   GitHub** and git subjects / path names are not redacted. `safety.excluded` is a scope note, not a
   sanitizer.

## Agreements worth restating

- Keep private CACHE / continuity recovery separate from cold-start metadata capture (different job,
  different exposure — whole-file reads, prose excerpts).
- No new skill merely for runtime symmetry; existing guides/card schema keep their authority; the
  generic germline loader (ee061db, source-only) is not a prerequisite.
- Nothing needs building now. This return is evidence for Majkee to release through the right owner;
  I did not start, and do not recommend starting, implementation.

## Deferred / not done
None deferred. No C1 STATUS touched, no live run, no CLI-state read.
