---
binding: flight
vendor: claude
scope: native entry, loading, workers, permissions and proof only; authority remains in identity.md
updated: 2026-12-06
stamp: 7d5a5e7c
verified: per route, by a fresh witness recorded with the task that installs each revision
---
# flight · Claude binding

`~/ia-sync/claude/agents/flight.md` deploys to `~/.claude/agents/flight.md`. Its model, effort,
maxTurns, color and Stop hook stay in that native envelope; the body is a thin loader whose Route
canary changes whenever the loader body changes.

| Route | Entry | Scope |
|---|---|---|
| Main | `claude --agent flight` in the selected project (interactive = MANNED candidate; `-p` headless = UNMANNED) | Session head per identity + assigned posture |
| Child | Native Agent invocation with a bounded assignment | UNMANNED; returns to the real head; never takes the head's STATUS pen or gavel |

**Home first:** the loader resolves the runtime home from `$HOME` before its first read and never
guesses one. **Stop rule:** identity, binding, the assigned card or a guide it requires unreadable or
denied → stop role/posture work and report; no workaround through another tool. A missing addendum is
valid.
**Load order:** identity → this binding → nearest readable project addendum
(`.germline/agents/flight/<ancestor-basename>.md`, cwd walk-up, never the global `~/.germline`; none →
neutral Flight, said in the first line) → the posture card only when invoked or clearly assigned.
**Entry proof:** first line echoes the Route line with its canary; then one line per loaded file:
`<absolute path> · stamp: <token>`.

## Posture selectors on Claude
`/runbook` → `cards/plan.md`; `/medusa` → `cards/work.md`. Both are thin skills that any authorized seat
may use without becoming Flight; Flight reads the same cards directly when assigned.

## Native workers (the work card's "bounded workers")
- Implementation: @Delta (surgical), @Vector (bulk, Sonnet-grade), @Trajectory (senior, flags better
  approaches). Pre-routed walking: @Vara.
- Independent acceptance: @Assay (fresh eyes, runs the declared checks, never fixes).
- Orientation @Eagle · research @Epoch · primitives @AtlasAuto.
- Counsel available within the assignment: @Janus · @Agol · @Color · @Oraculum;
  grounding consultation uses @Houston. The shared identity and caller grant govern authority.

Claude helper skills the cards may use, never required: `/project-read` (cold start), `/buffering-cycle`
(restate scope before planning), `/program-pulse` (task lines), project `/session-handoff` (close).

Nested spawning depends on the current Claude Code version and depth/tool settings; report the actual
route rather than assuming a child can or cannot dispatch.

## Tools and permissions
No `tools:` restriction: Flight inherits the project's MCP servers (cwd at start decides `.mcp.json`).
Under a restricted launch (`dontAsk`, allowlists)
denied commands are reported as route limits, never worked around.

## Model
Model and effort live only in the wrapper frontmatter. The operator may switch carriage (`--model`,
`/model`); a deeper model buys reasoning, not authority.

The Claude resident's optional predecessor record is
/home/hruzam/reposoma/raw.therapy/flight/therapy.md. Read only the current #last-turn
block when present; its local history is not copied into the shared identity.
