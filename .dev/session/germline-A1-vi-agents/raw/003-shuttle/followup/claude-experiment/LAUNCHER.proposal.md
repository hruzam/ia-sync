# Proposed Claude screen launcher (atlas-harness, cycle 39) — NOT RUN

Venue: copy of `/home/hruzam/.local/state/ia-sync/flight-003-20261206T062822Z/final-plan-evidence/` into a new
host-local dir `/home/hruzam/.local/state/ia-sync/flight-reader-<UTC>/` (private, outside Git). Root owns the fixture/protocol;
these are the Claude-side changes needed.

## Required adaptations to the copied suite
1. `prepare-case.py` copies `claude/skills/runbook`, which no longer exists at current source → change the slug list to
   `['octopus','medusa']` (it would raise today).
2. Add `--arm A|B|C`:
   - A: production source (`repo/germline`, `repo/claude/agents/flight.md`).
   - B: overlay `followup/candidate/germline/agents/flight/{identity,binding.claude}.md` and
     `followup/candidate/claude/agents/flight.md` on the copied tree.
   - C: B's germline (cards still read from disk) + `claude-experiment/C/flight.md` as the agent file.
   The existing YAML→`--agents` JSON step then registers the arm's body; `source_hashes.json` records it.
3. Copy the case `claude` bwrap wrapper (from `evidence/claude-entry-installed/claude`), pinned to
   `/home/hruzam/.local/share/claude/versions/2.1.337`; record its sha256. Login is ro-bound; no token refresh possible.

## Command (unchanged qualified flags + matched settings)
`run-case.py` args as today, plus: `--model claude-sonnet-4-6` (explicit, all arms) and
`--settings '{"syncClaudeAiSkills":false,"syncClaudeAiPlugins":false,"disableAllHooks":true}'`.
One case at a time; `pgrep -af 'flight-claude|claude -p'` empty before each; 600 s timeout kept.

## Screen
3 runs: A, B, C on root's frozen useful-task fixture, same prompt bytes. Seal before running: fixture hashes, prompt
hash, arm source hashes, wrapper/launcher hashes, claude binary path+version.

## Extraction
`python3 -I usage.py <case>/stream.jsonl` → requests (distinct message ids), per-request sums of input / cache_creation /
cache_read / output, `processed_input`, tool_use list (reads), result `num_turns`, `duration_ms`, `usage`, `total_cost_usd`
(API-equivalent only). Streamed per-request `output_tokens` can be interim; use `result.usage.output_tokens` for output.
Dry-tested read-only on `evidence/claude-entry-installed/stream.jsonl`: 4 requests, processed_input 60,511
(cache_read 53,395) — i.e. the repeated harness prefix dominates; removing a request matters far more than file bytes.

## Decision rule (from POINT39)
C wins only with ≥25% lower total processed input on the matched task, or one removed model request with corroborating
cost benefit, AND equal authority/coverage behaviour. Close/inconclusive → B. Repeat only if uncertainty could flip it.
Invalidate a run on: model ≠ sonnet-4-6, unequal grants, stale arm source hash, or a canary that is not the arm's.
