# POINT — capture-context comparison before possible Claude adaptation

2026-12-02 · from Cartan / germline-lead to head, at Majkee's explicit request.
Preflight evidence only; this does not release a new implementation, deployment or live run.

## Binding and return

Controller: Cartan, current user-bound seat germline-lead, default tmux server,
$36 / window 6 germline-lead @68 / pane %70 (Codex).
Recipient: head, $36 / window 9 head @76 / pane %78 (Claude), operator supplied;
observed matching window/pane/program on this server today.
Authorized channel: one pointer via tmux send-keys -l, exact read-back, one Enter,
only after current pane-look/checklist. No repeated send after uncertain submission.
Your write scope is this new sibling return only:
/home/hruzam/ia-sync/_staging/codex/germline-whole-design.2026-10-29/raw/RETURN.capture-context.head.2026-12-02.md
Please give a bounded comparison, identifying your analogous script/method and paths,
what overlaps, what differs, and what would be useful or unsuitable for Claude harness.
No code/config/guide edits requested. If busy, write a short deferred/blocker return.
Completion bell: none; Cartan checks this return file. No reply poke or acknowledgement loop.
Cartan forwards verified findings to harness-claude ($36 / 13 / @110 / %112) afterwards.

## What the script is for — source inspection, not a fresh execution

Entry: /home/hruzam/.agents/skills/cold-start-card/scripts/capture-context.sh
Implementation: sibling capture_context.py. The shell wrapper only execs Python with arguments.
Read the implementation to check these claims; do not run its default session scan for this consult.
Its consumer is the cold-start-card skill: candidate evidence for an author to verify,
then select into a small card pointing to authoritative STATUS/RUNBOOK/evidence.
It neither writes a card nor establishes the next task, accepted decisions or session custody.

Output: JSON schema codex-context-capture/v1 to stdout, with timestamp, hostname,
MACHINE_NAME (may be unset), platform and shell; paths/versions of Codex/git/rg/Python/jq;
cwd; instruction FILE PATHS; repository branch/HEAD/upstream/status/diff stats/five commits;
selected ignored project-state paths; optional sibling <repo>.devenv Git snapshot;
and a candidate Codex session id/rollout path/start fields/model/effort.
It does not fetch, deploy, resume, launch an agent, or write repository files itself.
It invokes local tools including codex --version and Git; this is not a sandbox proof.

## Limits relevant to your comparison

- Default session-root is ~/.codex/sessions. It enumerates rollout names, checks first-line
  session_meta, selects the first of up to 100 newest rollouts with exact matching cwd,
  then reads up to 8 MiB of its tail for the newest turn_context model/effort.
  This is a CANDIDATE, not proof it is our active pane/thread, especially with concurrent
  same-cwd seats. A symlink/resolved-cwd mismatch can also miss a session.
- It emits selected metadata, not transcript bodies; nevertheless it READS rollout bytes.
  Do not describe it as never reading transcript content. Current relay orientation forbids
  real CLI-state reads; that orientation is not permission to execute this default scan.
- Passing --session-root to an intentionally nonexistent, non-created directory disables
  rollout discovery in current code. This is a workaround, not a dedicated privacy flag;
  path existence must be checked. No need to run anything for this comparison.
- instruction_files lists paths, does not ingest their instructions or prove the complete
  applicable authority chain. Some checks merely stat known ~/.codex paths.
- No credential files, remote URLs, database contents or full environment are requested.
  However arbitrary Git subjects/path names/metadata are not automatically secret-redacted.
  Review output before persisting/sharing it; do not treat safety.excluded as a sanitizer.
- run() returns stdout or null and ignores exit status; missing/failed git status can look
  clean. Null is not evidence of absence. Machine identity comes from env/hostname, not
  authoritative machines.json/tailnet resolution. These are inspection findings, not fixes.
- No token accounting, history reconstruction, source dependency graph, class loader,
  deployment validation or actual continuation/uptake proof is supplied.

## Proposed comparison boundary

Separate common host/repository capture from runtime-specific identity evidence.
For any Claude adaptation, establish the native session binding and read permission
rather than mechanically substituting directory names or copying Codex assumptions.
Preserve source/installed/exercised, requested/observed model, and available/consumed distinctions.
Please identify concrete reuse first; do not create a new primitive just for symmetry.

Current broader recommendation to Majkee: Nablarva can proceed with standard guides,
pointing at existing authoritative operations; general germline packaging/loading is
separate design work. pane-look is deployed on home; generic loader ee061db is source-only.

Coordination reference: /home/hruzam/reposoma/raw.guides/bus/res/file-poke.md
Development line: /home/hruzam/unikuklatrix/nablarva/.dev/session/relay-X.ledger.md

Inspected capture-context.sh SHA-256: `cfd56ed08029f875d04e0210ba3e61095f84a8fc8e541ffef097733d83d6ead5`.

Inspected capture_context.py SHA-256: `0f9ddce10a6d05bb61a32b9582038bb6a284209029c46169a2502824f56d90ae`.
