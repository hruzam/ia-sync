# Sibling inventory — POINT 75, 2026-12-02

Scope: home top-level instruction names; bounded Markdown/TOML inspection under
~/.codex, ~/.agents, ~/.config and the three named repositories. 3,916 eligible paths
were inspected; runtime session/plugin/cache/log trees, auth/credentials, node_modules,
Git internals and private vaults were excluded. Symlinks and files over 1 MiB were not
content-scanned. This is not a complete forensic image of the host. Inventory files
record paths, hashes and classifications, not private file bodies.

## App-owned home skills — corrected by POINT 78

Majkee identifies these twenty entries as Codex application property, supplied with
his Codex CLI installation (decision 40, 2026-12-02). **Keep all twenty.** This is
operator-provided ownership evidence; this audit did not reproduce their installation.
The earlier absence of an ia-sync deploy route was not evidence of an orphan.

The observed hashes/mtimes and peer absence remain valid: nineteen share the recorded
August 26 timestamp, canvas is later, and all twenty named paths are absent on office
and monitor. Timestamps alone establish neither the installer nor a defect.

| Home path | Owner / disposition |
|---|---|
| `~/.agents/skills/babysit/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/canvas/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/create-hook/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/create-rule/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/create-skill/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/create-subagent/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/loop/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/migrate-to-skills/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/new-repo/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/origin/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/rename-chat/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/review/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/review-bugbot/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/review-security/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/sdk/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/share/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/shell/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/split-to-prs/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/statusline/SKILL.md` | Codex app-owned (Majkee); keep |
| `~/.agents/skills/update-cli-config/SKILL.md` | Codex app-owned (Majkee); keep |

The guard checks instruction entrypoints, not skill directories; it cannot flag these
skills as unmanaged. No runtime exception or code change is needed. Future readers of
the inventory must preserve this owner classification rather than infer an orphan from
`matches_source: false` or a missing ia-sync route.

## Other findings and exclusions

| Path | Home / office / monitor | Evidence and proposed action |
|---|---|---|
| `~/AGENTS.md` | existed / absent / absent | Operator confirms handmade. Repaired under POINT 75: private backup then removal. Do not attribute authorship to Desktop migration. |
| `~/ia-sync/.agents/skills/multihost/SKILL.md` | present / present / present | Tracked project-local source. POINT 78 repairs the incorrect `.Codex` paths and retired-sync/live-first workflow after research; Claude twin's shared sync errors also corrected. No transport invoked; local commit only. See RESEARCH-78.md. |
| `~/.codex/hooks.json` | present / present / absent | POINT 78: both schemas valid, both retained byte-for-byte. Home pulls the remote-task repo and may inject task text; intended matcher/trust remains unresolved. Office targets an existing Superset lifecycle notification script. No hook executed or re-trusted; see RESEARCH-78.md. |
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
