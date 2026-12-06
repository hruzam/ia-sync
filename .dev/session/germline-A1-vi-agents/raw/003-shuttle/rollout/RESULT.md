# Flight / Octopus — three-host rollout complete

2026-12-06 · cartan-harness, atlas-harness/Trajectory and codex-rag. Majkee released the whole process, including push/deploy and active-skill retirement. No manual operator step was needed.

One shared Flight identity serves Claude and Codex; Cartan remains the Codex resident. **Octopus plans; Medusa executes.** Native selectors retain the caller’s identity, grant and pen. The former Claude Runbook command has no active alias. RUNBOOK artifacts and their guide/template names stay unchanged.

| Host | Verified live payload | Native check | Retired Runbook archive |
|---|---|---|---|
| monitor / hruzam-mntr | 14/14 hashes = SOURCE.octopus.json | Claude skills+commands: Octopus/Medusa, no Runbook; Flight source reads/canary; Codex source read exit0 | `~/.local/state/ia-sync/retired-skills/runbook-20261206T081317Z` |
| home / hruzam | 14/14 already current; rechecked after probes | Fresh Claude entry/registry; Codex reads both selectors/cards with actual stamps; tty shell | `~/.local/state/ia-sync/octopus-naming-20261206T071130Z/archive/claude/skills/runbook` |
| office / hruzam-120922 | 14/14 hashes = SOURCE.octopus.json | Claude skills+commands after retirement; Flight source reads/canary; Codex both selectors/card stamps exit0; tty shell | `~/.local/state/ia-sync/retired-skills/runbook-20261206T083122Z` |

Root independently checked all42 installed hashes, actual host/node IDs, both caller states and old-name absence. Monitor and office tar/archive hashes were re-read on the actual hosts and match receipts. Home’s archive still equals NAME.before.json. Fresh tty shells resolve monitor/rb-board and home+office/fo/rb-board. All three native CLIs completed using their own host login. No credentials were transferred. Full native streams, backups and archives stay host-local; portable compact proofs retain commands, exits, event names, stamps, hashes and source paths.

## Deployment and publication

Transport/source C: `b08d9957879dfc84c3908c6c3e3ee440a211631a`, ordinary push verified. Production15 is unchanged throughout the rollout (14 installed, README source-only). Office already had D `78ac7ac6b20fef11e4b75f80cc8ee334bd0fbd1b`, a reviewed descendant changing only journal/tailscale/home mail; its harness source15 and deploy script equal C. No checkout was rewound.

Caller corrections were committed/pushed in their owners: reposoma `2448a079fcd7d34359690783205ddcc767cbb597`, Nablarva `61a964fca5006d0ebce124f508e99e389b29f697`. Office reposoma’s reviewed `916e1d7` adds only a routine card and preserves the caller. Home’s pre-existing Nablarva conventions row/working stamp and all unrelated dirty files remain uncommitted with their owners.

Monitor → home → office order completed. Monitor and office ran **`bash deploy.sh --germline-only` then `--codex-only`**, followed by five exact Claude/help copies, with per-run rollback coverage and successful exits. Home needed verification only; its identical payload had already been deployed and qualified. Unscoped deployment was excluded because it would change unrelated settings. Monitor’s live absence of idleCompaction, office’s modelSettings, home Gemini state, main config, live-only skills and unrelated shell/timer/service work were preserved. Office Oraculum profile remains0600; new Octopus/Medusa directories are owner-readable0700 and native discovery succeeds. Codex naturally refreshed monitor auth; deployment wrote no credentials.

## Evidence and limits

- [Monitor actual map/receipts](monitor/stage-bc.summary.md), [compact native proof](monitor/native.proof.json), [root live check](monitor/ROOT.verify.json).
- [Home fresh verification](home/receipt.json), [root after-check](home/ROOT.after.json).
- [Office actual map/receipts](office/stage-bc.summary.md), [compact native proof](office/native.proof.json), [root live check](office/ROOT.verify.json).
- [Foreign publication preservation](PUBLISH.callers.md), [transport publication](PUBLISH.iasync.md), [_bus cycles32–36](../_bus/36.cartan-harness.verdict.md).

These are deployment, native availability and source-uptake witnesses. The earlier full plan/work, independent-child, parser and required-source failure fixtures remain qualified at their recorded home/source revisions. Codex0.170/0.172 emits no registry event; actual source reads are the evidence. Neutral Claude entry has optional-addendum/format limitations (including denied helpers in monitor/home probes); no new project-addendum walk, interactive TUI, long-session, compaction-retention or comparative-performance claim follows. Retained launcher/parser failures are not counted as passes.

Final result publication uses a separate clean Git worktree so home’s older uncommitted shared-journal entries never disappear or enter this patch. Home main remains at C with its complete existing dirty journal; all relevant installed/source bytes are current. Unrelated tailnet shell-deploy mail remains pending, as does office registry/zram mail. No broader host maintenance is claimed.
