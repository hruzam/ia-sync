# POINT — explain capture-context; assess eventual Claude use

2026-12-02 · Cartan / germline-lead → harness-claude, on Majkee's explicit request.
This is the follow-through after head's gc01 comparison. Preflight only; no implementation,
commit, push, deployment, hook wiring, real CLI-state read or live sandbox run released.
Majkee's next step is roster/goal/session preparation; this brief does not launch that work.

## Binding and return

Controller: Cartan, default tmux, $36 / 6 germline-lead @68 / %70 (Codex).
Recipient supplied by Majkee: $36 / 13 harness-claude @110 / %112 (Claude).
Observed native Claude foreground, correct pane/window and current task conversation.
Authorized channel: one pointer via tmux send-keys -l, exact read-back, one Enter after
fresh pane-look/checklist. No retries after uncertain submission.
Your write scope: only the new file
/home/hruzam/ia-sync/_staging/codex/germline-whole-design.2026-10-29/raw/RETURN.capture-context.harness-claude.2026-12-02.md
Please return a brief read/understood disposition plus the smallest useful candidate
scope, owner/entrypoint, evidence needed and any material disagreement. A deferred
answer is fine if your existing work takes priority. Do not start implementing it.
Completion bell: none; Cartan checks the file. No reply poke or acknowledgement loop.

## Read these bounded inputs

1. Sibling POINT.capture-context.head.2026-12-02.md — precise script behavior and limitations.
2. Sibling RETURN.capture-context.head.2026-12-02.md — head's comparison and observations.
3. Source if needed: /home/hruzam/ia-sync/codex/skills/cold-start-card/scripts/capture_context.py
   and capture-context.sh; /home/hruzam/ia-sync/claude/skills/cold-start-card/SKILL.md.
No need to inspect actual ~/.claude, ~/.codex, authentication, logs or transcripts for this brief.
Do not execute the script's default scan. No wider saddle scan is requested.

## Explanation in one paragraph

/home/hruzam/.agents/skills/cold-start-card/scripts/capture-context.sh is a thin Bash
entry to capture_context.py. It emits JSON candidate facts for the card author: host,
tool versions, Git state, instruction paths and optional inferred Codex session metadata.
It does not write the cold-start card, rebuild history, prove active-session identity,
load a program, grant authority or prove inheritance. The author verifies and selects
facts into the existing shared cold-start-card contract, pointing at authoritative state.

## Comparison result and verification level

Checked by Cartan against source:
- Installed script pair exactly matches portable codex/skills/cold-start-card/scripts/.
- It emits selected metadata, but its default mode reads rollout bytes (up to 8 MiB tail).
  Its newest exact-cwd match is only a candidate, especially with concurrent seats.
- Failed commands lose exit-status information; a failed Git status can appear clean.
- It lists .dev/PROJECT.yaml but misses root PROJECT.yaml, which exists in Nablarva.
- Claude's portable cold-start-card skill has no capture script call; it asks its author
  to take facts from the current session.
- machines.json is used by ia-sync deploy resolution (after an explicit MACHINE override).
  A shared utility should preserve provenance and unknown values; copying host-specific
  resolution as an assumed universal contract would be premature.

Reported by head, not independently probed by Cartan:
- Private head/developer CACHE builders rebuild prose excerpts after compaction; fixed
  session ids, bed paths and panes; whole-file reads. Different task from card evidence.
- His Claude environment supplies a matching CLAUDE_CODE_SESSION_ID and other identity
  fields; his transcript records expose model/effort. Treat this as one observed carriage,
  not guaranteed across Claude versions, hooks, subprocesses or hosts.
- His session-resume skill chooses newest files; current CWD can differ from session-start
  CWD. A directory name is not proof of active identity.
- His hook/statusline field and repository-visibility claims remain attributed; this exchange
  did not independently verify them. Review before persistence regardless of repository visibility.

## Candidate direction for your assessment, not an architectural lock

Reuse common host/repository capture once, with explicit runtime adapters for identity.
Prefer a verified explicit transcript path/session binding; do not mechanically substitute
Claude paths into Codex's newest-cwd scan. If only a session id is available, how to resolve
one exact path without ambiguous/global content discovery needs design and verification.
Offer a genuinely no-session-read mode, preserve unknown/error outcomes, bound any permitted
metadata reads, and review output before persistence (there is no general secret sanitizer).
Keep private prose CACHE recovery separate from cold-start metadata capture.

One shared implementation is a candidate, not permission to make Claude depend permanently
on a Codex-specific deploy tree. Determine common source ownership and native entrypoints
before adapting. No need for a new skill merely for runtime symmetry. Existing guides/card
schema retain their authority; generic germline loader is not a prerequisite.

Head says nothing needs building now. Majkee asked for this brief so eventual Claude harness
work can start from evidence. Return the minimal viable scope and qualification needs; then
Majkee can release it through the appropriate owner/session.

## Broader context, already decided only as recommendation

Nablarva can proceed with standard guides, linking existing authoritative operations.
Home pane-look is deployed. Generic germline loader ee061db is source-only; release of
this briefing does not activate it. A3's unfinished design package moved to C1;
that move completes no scope. Do not alter C1 STATUS or start its fresh-head intake.

Coordination reference: /home/hruzam/reposoma/raw.guides/bus/res/file-poke.md
Development line: /home/hruzam/unikuklatrix/nablarva/.dev/session/relay-X.ledger.md
