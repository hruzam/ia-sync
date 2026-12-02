---
title: 006-supervisor — group intake brief
date: 2026-11-24
by: Trajectory · Claude · home (hruzam)
scope: intake only — name, referent, constraints, source map; no phase started
---

# 006-supervisor — intake brief

## Intent (Majkee, 2026-11-23/24)

One vendor-invariant seat, callable as a Claude agent and as a Codex agent, running as a
full-permission open-bash process the operator can attach to. On first sight it should read
as the controller of the system. Cartan's full-permission Codex mode is the Codex-side
model of the wanted equipment; the Claude side needs the same equipment.

## Name: `supervisor` (operator-kept 2026-11-24)

Reserved vocabulary: `control` / `ctrl` / `controller` belong to
`.dev/session/germline-A3-guide-to-controller/`; this group does not use that root.

Naming evidence (first-impression reads, no repo context, 2026-11-23/24):

| reader | strongest "attachable controller" | weakest | note |
|---|---|---|---|
| Claude Haiku (blind) | supervisor (control half), console (attach half) | driver | |
| Claude Sonnet (blind) | supervisor | driver | attach is the weaker half; reached via a client |
| Codex / Cartan (CHALLENGE) | supervisor — proceed | — | runner-up `driver` (vendor split: Claude reads it as passive adapter) |

Earlier craft-name round (machinist, helm, warden, steward, …) is superseded by the
operator's criterion "reads as controller in real code".

`supervisorcli` was assessed and not adopted as the seat name: a CLI names a one-shot client,
the opposite of a persistent attachable seat, and it names the launcher rather than the seat
(exactly the referent risk below). The command-line entry follows the existing `ai-<seat>`
convention instead.

## Constraints carried into P1

1. **Referent rule (Cartan):** `supervisor` is the persistent, interactive seat that directs
   the system. The launcher / tmux|zellij session that keeps it alive is mechanism, not a
   second "supervisor".
2. **Equipment ≠ authority:** full bash and attach are equipment. Authority (what it may
   decide, mutate, deploy, delete, commit/push; what stays Majkee's) is its own contract,
   stated once in shared identity and expressed natively per vendor. Authority contract
   precedes any full-permission launcher.
3. **Attach comes from mechanism, not the name.** Candidate: named multiplexer session
   (tmux present on office and home; zellij present on both). Host pins: resolve at entry.
4. **Existing "supervisor" surfaces to reconcile, not duplicate:**
   - `codex/skills/codex-harness/SKILL.md:36,39` — "exec/SDK/app-server supervisor" (concept match).
   - `zsh/ai/tunnel-codex.zsh` — "Codex app-server stored-thread supervisor" (termbrana 03-tunnel
     v0, not deployed). Decide: reuse as Codex-side mechanism, cite, or keep distinct.
5. **Overlap check:** `claude/agents/metaterminal.md` (Claude-only, human-invoked only, never
   deploys, not a spawn target) — reuse/fold/keep-separate disposition owed in P1.
6. **Bridge to A3 is optional and later:** supervisor may consume A3 controller/function
   outputs; A3 ownership and acceptance stay A3's.

## Wiring map (source → deploy target; compose in repo, never in live dirs)

| surface | source | pattern to copy |
|---|---|---|
| shared identity | `germline/agents/supervisor/identity.md` | `germline/agents/oraculum/` |
| native bindings | `germline/agents/supervisor/binding.{claude,codex}.md` | same |
| Claude agent | `claude/agents/supervisor.md` | `claude/agents/oraculum.md` |
| Codex agent | `codex/agents/supervisor.toml` | `codex/agents/oraculum.toml` |
| launcher | `zsh/ai/claude.zsh` `_supervisor` + `zsh/ai/keyboard.zsh` alias `ai-supervisor` + `zsh/ai/keys.zsh` | `_metaterminal` / PARTITION 13 |
| deploy | `deploy.sh` dry-run, then deploy | SYNC_DISCIPLINE.md |

## Sitting roles and gates (Majkee, 2026-11-24)

| role | who | owns |
|---|---|---|
| head · integrator · A1 STATUS pen (by explicit handover from Cartan) | @atlas-ui (Claude) | `germline/agents/supervisor/identity.md`, `binding.claude.md`, `claude/agents/supervisor.md`, zsh launcher |
| countersignature · qualified opposer · Codex-half author | @Cartan (Codex) | `codex/agents/supervisor.toml`, `germline/agents/supervisor/binding.codex.md` (his turf — Claude seats point, never edit; HANDSHAKE "Ownership is by surface") |
| gavel · git · deploy | Majkee (or a @Delta he releases) | commit, push, `deploy.sh` — atlas-ui never runs write-side git or deploy (its identity) |

Exchange: each brief is a file in `raw/006-supervisor/exchange/`
(`<from>-<to>.<shape>.<topic>.<YYYY-MM-DD>.md`). The pane poke only rings the bell. Shapes are
from HANDSHAKE.md: RETURN for Codex-half authoring and CHALLENGE for opposition. A RETURN or
CHALLENGE counts as delivered only when the reply file exists. Silence is not progress.
(The relay room path in HANDSHAKE.md, `session/rellays-calude-codex/`, is stale. The live room is
`.dev/session/rellays-claude-codex/`, and this group keeps its exchange bed-local by A1's raw/<group-id>/ rule.)

Mandatory CHALLENGE gates. Cartan's reply file is required before each one passes:
1. **End of P1:** disposition for constraints 4–5 (tunnel-codex.zsh, codex-harness "supervisor", metaterminal).
2. **End of P3:** the authority contract (constraint 2). Majkee then accepts it before any
   full-permission launcher exists.
3. **P5:** cross-audit. Cartan audits the Claude half and atlas-ui audits the Codex half. Neither
   half accepts itself.

Entry correction owed at handover: A1 STATUS still says the 005 Oraculum changes are
"uncommitted / office-local". That is stale. Office and home were verified at the same HEAD with
clean trees on those paths on 2026-11-24.

Scoped acceptance: Majkee accepts a supervisor seat with a reviewed cross-vendor authority
contract, native Claude and Codex entries plus attachable launcher, dry-run-verified deploy and
fresh-session witnesses on both runtimes (or named deferrals).
