# Codex portable surface

This directory is the compose-first authoring surface for portable Codex behavior on
majkee's office and home hosts. Edit here, review, and deploy outward with `deploy.sh`.
Never harvest live `~/.codex` state back into this repository.

Preview and deploy this surface without touching Claude, Gemini, zsh, or other live
configuration:

```bash
bash deploy.sh --codex-only --dry-run
bash deploy.sh --codex-only
```

## Deployment map

| Repository source | Live target | Semantics |
|---|---|---|
| `codex/AGENTS.md` | `~/.codex/AGENTS.md` | Global Cartan identity and working contract |
| `codex/agents/` | `~/.codex/agents/` | Personal Codex custom agents, additive when present |
| `codex/profiles/{houston,oraculum}.config.toml` | `~/.codex/<name>.config.toml` | Explicitly allowlisted main-session profiles |
| `codex/skills/` | `~/.agents/skills/` | Personal Codex skills, additive when present |

## Global subagent team

`codex/agents/` holds one project-neutral definition for each common delegated role:

| Agent | Role | Default posture |
|---|---|---|
| `architect` | boundaries, options, ADR-ready recommendations | Sol/xhigh, read-only |
| `astrobley` | difficult scoped implementation with senior judgment and explicit return | Sol/high, workspace-write |
| `challenger` | adversarial pre-lock verdict | Sol/xhigh, read-only |
| `researcher` | current primary-source and local evidence | Terra/high, read-only |
| `implementer` | scoped changes and tests | Terra/high, workspace-write |
| `verifier` | independent acceptance gate | Sol/high, workspace-write for test artifacts only |
| `harness_builder` | interactive Codex primitive design and authoring | Sol/xhigh, confirm-before-write |
| `oraculum` | shared scientific strategist; bounded child or explicit `--profile oraculum` main research/planning entry | Astra/high; child analysis-only, main scope assigned by operator |
| `houston` | grounding architect — consult · audit · sitting; child via codex/agents/houston.toml, main via --profile houston (~/.codex/houston.config.toml) | Sol/high; inherits the parent's sandbox — the consult card is the only write fence |

Projects specialize these agents through their own `AGENTS.md`, `.codex/config.toml`, MCP
servers, and skills. Do not copy these TOMLs into projects or create same-name variants;
add a project-only agent only when its job is genuinely not expressible as a global role
plus local guidance.

Oraculum's personality and authority live in `germline/agents/oraculum/identity.md`;
its vendor bindings declare native mechanics. The child TOML and standalone main
profile are loaders. After reviewed deployment, use `codex --profile oraculum -C <project-root>`
for operator-assigned planning, scientific research and synthesis. The profile does not create a persistent child or change a running session.

`harness_builder` is paired with the `codex-harness` skill. The agent owns judgment and
interaction; the skill owns volatile source routing, primitive selection, and the explicit
Claude↔Codex semantic cross-section.

## Shared procedures

| Skill | Purpose | Cross-runtime invariant |
|---|---|---|
| `codex-harness` | Design and maintain Codex-native primitives | Preserve role meaning and gates, not file parity |
| `buffering` | Hold incremental input or run a creative design arc before release | Claude's cycle and creative-triad semantics in one Codex procedure |
| `cold-start-card` | Leave a verified, temporary re-entry pointer | Point to canonical state; never become another pulse |
| `issue-card` | Preserve defects and their fixes as searchable manuals | One shared flat vault; issue cards fold into `routines/` or `archive/` |
| `therapy` | Open a held-mirror session with @majkee via `$therapy` | Request-only reflection; one global seat record, shared bed law, and @majkee-only new seeds |
| `octopus` | Select the shared Flight plan card used by Claude /octopus | One RUNBOOK format and the assigned planning/release boundary |
| `medusa` | Select the shared Flight work card used by Claude /medusa | Execute the released gate, verify actual evidence and preserve one STATUS owner |
| `polyp` | Drive a human/model PAD one step and one evidence branch at a time | Raw evidence stays in the PAD; the driver never authors or fixes the work under test |
| `csharp` | Explicitly keep Cartan as navigator and status owner through a delegated RUNBOOK arc | The main thread may retain and re-address an available Oraculum target, but never promises persistence or auto-spawns it |

Cartan is the Codex resident carrying the shared Flight head role. Ordinary default-main
head work loads germline/agents/flight/identity.md and binding.codex.md through the global
AGENTS reader. Selected main identities and delegated workers keep their own role and scope.

Octopus and Medusa are thin selectors for Flight's shared plan and work cards. Claude /octopus
and /medusa read the same cards. Model and worker invocation are native binding details.
Polyp remains the PAD posture, and cSharp remains an explicit-only arc protocol. A shared
identity does not activate a posture or assign another session's pen.

Project continuity remains vendor-neutral: settled locks live in the declared `flag.md`, the
project heartbeat/router in `pulse.md`, and the machine contract in `PROJECT.yaml`. When pulse
routes to a live RUNBOOK session, that gate's sole present position is its `STATUS.md`. Codex
does not add a global or per-runtime pulse beside them.

`deploy.sh` copies only these reviewed keep-set paths. It does not copy `config.toml`,
`hooks.json`, rules, credentials, memories, histories, sessions, databases, caches, logs,
installation identity, or trust hashes. Those surfaces are host-local until each earns an
explicit portable design and merge rule.

Candidate observations and experiments belong in `_staging/codex/`, not here. Promotion
into this directory requires evidence, review, and a clear live deployment target.
