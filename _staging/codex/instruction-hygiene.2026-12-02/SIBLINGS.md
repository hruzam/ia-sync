# Sibling inventory — POINT 75, 2026-12-02

Scope: home top-level instruction names; bounded Markdown/TOML inspection under
~/.codex, ~/.agents, ~/.config and the three named repositories. 3,916 eligible paths
were inspected; runtime session/plugin/cache/log trees, auth/credentials, node_modules,
Git internals and private vaults were excluded. Symlinks and files over 1 MiB were not
content-scanned. This is not a complete forensic image of the host. Inventory files
record paths, hashes and classifications, not private file bodies.

## Active home skill candidates — proposal only

All rows below lack a matching portable `codex/skills/<slug>/SKILL.md` source route.
Nineteen mtimes fall in the recorded import burst, 2026-08-26 21:01:55 UTC (23:01 local).
Canvas has a later mtime. No exact or tested name-substituted match to a same-name
portable Claude skill was found. These may be native app-owned artifacts; age or lack
of ia-sync ownership alone is not proof of corruption or permission to delete.
All twenty same paths are absent on office and monitor. Nothing below was changed.

| Home path | Evidence | Proposed action |
|---|---|---|
| `~/.agents/skills/babysit/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Identify app/package owner and current usefulness; retain until Majkee chooses adoption or private retirement |
| `~/.agents/skills/canvas/SKILL.md` | Later mtime (2026-09-17); no ia-sync source | Keep pending owner identification; no August-import attribution established |
| `~/.agents/skills/create-hook/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Review the runtime/tool this actually targets before reuse; choose native adoption or retirement after that review |
| `~/.agents/skills/create-rule/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Review the runtime/tool this actually targets before reuse; choose native adoption or retirement after that review |
| `~/.agents/skills/create-skill/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Review the runtime/tool this actually targets before reuse; choose native adoption or retirement after that review |
| `~/.agents/skills/create-subagent/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Review the runtime/tool this actually targets before reuse; choose native adoption or retirement after that review |
| `~/.agents/skills/loop/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Identify app/package owner and current usefulness; retain until Majkee chooses adoption or private retirement |
| `~/.agents/skills/migrate-to-skills/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Review the runtime/tool this actually targets before reuse; choose native adoption or retirement after that review |
| `~/.agents/skills/new-repo/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Identify app/package owner and current usefulness; retain until Majkee chooses adoption or private retirement |
| `~/.agents/skills/origin/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Identify app/package owner and current usefulness; retain until Majkee chooses adoption or private retirement |
| `~/.agents/skills/rename-chat/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Identify app/package owner and current usefulness; retain until Majkee chooses adoption or private retirement |
| `~/.agents/skills/review/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Identify app/package owner and current usefulness; retain until Majkee chooses adoption or private retirement |
| `~/.agents/skills/review-bugbot/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Identify app/package owner and current usefulness; retain until Majkee chooses adoption or private retirement |
| `~/.agents/skills/review-security/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Identify app/package owner and current usefulness; retain until Majkee chooses adoption or private retirement |
| `~/.agents/skills/sdk/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Review the runtime/tool this actually targets before reuse; choose native adoption or retirement after that review |
| `~/.agents/skills/share/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Identify app/package owner and current usefulness; retain until Majkee chooses adoption or private retirement |
| `~/.agents/skills/shell/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Identify app/package owner and current usefulness; retain until Majkee chooses adoption or private retirement |
| `~/.agents/skills/split-to-prs/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Identify app/package owner and current usefulness; retain until Majkee chooses adoption or private retirement |
| `~/.agents/skills/statusline/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Review the runtime/tool this actually targets before reuse; choose native adoption or retirement after that review |
| `~/.agents/skills/update-cli-config/SKILL.md` | Import-burst mtime; no same-name ia-sync source | Review the runtime/tool this actually targets before reuse; choose native adoption or retirement after that review |

## Other candidates and exclusions

| Path | Home / office / monitor | Evidence and proposed action |
|---|---|---|
| `~/AGENTS.md` | existed / absent / absent | Operator confirms handmade. Repaired under POINT 75: private backup then removal. Do not attribute authorship to Desktop migration. |
| `~/ia-sync/.agents/skills/multihost/SKILL.md` | present / present / present | Tracked project-local source, not an unowned deployment ghost. Lines 21/27/127 retain `.Codex` references and the text describes retired `sync.sh`. Propose a separate scoped review/correction of the skill's current transport contract; do not invoke its instructions during this audit. |
| `~/.codex/hooks.json` | present / present / absent | Home declares a SessionStart hook; source deploy intentionally excludes hooks as machine-local. Historical journal records imported hooks, but current provenance/function is not established by that history. Propose a narrow hook-owner/behavior review, retaining current files meanwhile. |
| `~/.codex/agents/*` | nine canonical role names on all three hosts | All nine home agents match portable source bytes. No extra mirrored agent names observed on peers. Keep. |
| `~/.config/zsh/{AGENTS,CLAUDE}.md` | inspected home | Both match ia-sync zsh sources; deployed and owned. Keep. |
| `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md` | inspected home | Canonical deployed globals, separate from the removed ancestor copy. Keep. |
| Home `AGENTS.override.md`, `CLAUDE.md`, `CLAUDE.local.md`, `.Codex`, `.codex/AGENTS.override.md`, `.agents/AGENTS.md` | absent on all three hosts | No action. Warning guard covers recurring entrypoint candidates. |

Home's `external-agent-import-sync-enabled` is false; not modified. Runtime system
skills and plugin-managed trees have separate owners and were excluded from this
legacy-copy scan. `.config/Claude/local-agent-mode-sessions` is runtime-managed state,
not presumed abandoned copied instructions; excluded rather than opened.

Other `.Codex` string hits in the bounded scan are journal/record/staging or dated bus
reports describing the defect. They are evidence, not active instructions to repair.
The helper's historical-or-owned flag is only a coarse filter: this narrative classifies
bus reports explicitly and does not infer a live defect from a textual hit alone.

## Peer verification

Read-only SSH returned `hruzam-120922` for office and `hruzam-mntr` for monitor.
The local `monitor` SSH alias did not resolve; the known machines.json address was used.
Only named file existence/hash and agent names were returned; no remote file changed.
See ACTIVE-INVENTORY.json, BOUNDED-SWEEP.json and PEER-PATH-CHECKS.json for exact results.
Before close, all 42 home active skill/agent inventory hashes were rechecked unchanged.
