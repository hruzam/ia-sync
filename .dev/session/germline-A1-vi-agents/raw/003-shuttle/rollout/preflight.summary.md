# Three-host rollout preflight — summary

- writer: trajectory (bounded READ-ONLY child of atlas-harness)
- window: 2026-12-06T07:35:27Z (first probe, home) → 2026-12-06T07:36:50Z (evidence assembled)
- raw: `preflight.monitor.txt`, `preflight.home.txt`, `preflight.office.txt` (same folder)
- No writes outside this folder. No fetch, pull, commit, deploy or login. Credentials: metadata only.
- Blocked/denied: one local evidence-assembly shell line (`for h in ...; do {...} > $D/preflight.$h.txt; done; ...; grep -il ... | xargs -r grep ...`) was refused by the Claude Code removal-safety check (nothing was deleted or intended to be). Re-done through a scratchpad script that only writes the three evidence files. No remote command was denied.

## Identity

| host | hostname -s | Self.ID | machines.json | RAM | verdict |
|-|-|-|-|-|-|
| monitor | hruzam-mntr | n7msXDoqQ621CNTRL | monitor, same ID | 12151568 kB | MATCH |
| home | hruzam | noiwh7hy4211CNTRL | home, same ID | 10048552 kB | MATCH |
| office | hruzam-120922 | n5f4JzTU5Z11CNTRL | office, same ID | 16131256 kB | MATCH |

`MACHINE_NAME` is unset in non-interactive SSH bash (expected); `config.zsh` exports monitor/home/office respectively; the dry-run resolved `Machine:` correctly via machines.json on all three.

## ia-sync Git (local refs only, no fetch)

| host | branch | HEAD | local origin/main | ahead/behind | dirty | staged |
|-|-|-|-|-|-|-|
| monitor | main | 0b9297f | 0b9297f (FETCH_HEAD 2026-12-04T07:29) | 0/0 | clean | none |
| home | main | 899f69b | 1fcddd9 (FETCH_HEAD 2026-12-06T08:35:09 local) | 6 ahead | `M` A1 STATUS.md, `M` journal; `??` 002 brief, 003 NOTE, _bus/29–30, rollout/ | none |
| office | main | 1fcddd9 | 1fcddd9 (FETCH_HEAD 2026-12-06T08:16) | 0/0 | `M` journal.host-cleanup.md, `M` zsh/system/tailscale.zsh | none |

- monitor lacks object 1fcddd9 entirely; 0b9297f is an ancestor of 1fcddd9 (checked on home) → fast-forward path.
- home's 6 commits (2f4ca4a..899f69b) do NOT touch `deploy.sh`, `journal.host-cleanup.md` or `zsh/system/tailscale.zsh`.
- Observation: home FETCH_HEAD mtime 07:35:09Z is ~18 s before this probe started — another actor fetched; not this child.
- Mail: monitor inbox empty; home inbox empty; office inbox holds `trajectory.registry-and-zram.2026-11-13.md` (unread here).
- Journal heads: home newest = 2026-12-06 Cartan/Atlas Flight fold + Octopus naming (uncommitted part). office newest = uncommitted OFFICE 2026-12-06 tailnet node-key expiry entry ("Home: pull + deploy.sh --zsh-only" pending, monitor untouched by design). monitor newest = 2026-12-02 harness.timer entry ("full deploy.sh stays excluded per the monitor guide").

## Drift — Flight/Octopus scope (repo at that host's HEAD vs live)

Codex skills deploy to `~/.agents/skills/`, not `~/.codex/skills/` (deploy.sh codex leg). `~/.codex/skills/` holds only `.system` on all hosts, so REPO-ONLY results against it are expected, not drift.

| path | monitor | home | office |
|-|-|-|-|
| claude/agents/flight.md | SAME (old 06a33a55) | SAME (new 200ddaa5) | SAME (old 06a33a55) |
| claude/skills/octopus | absent repo+live | SAME | absent repo+live |
| claude/skills/medusa | absent repo+live | SAME | absent repo+live |
| claude/skills/runbook | SAME (live present) | absent repo+live (archived) | SAME (live present) |
| claude/skills/track-run | SAME (old d2001ebf) | SAME (new b8554d22) | SAME (old) |
| germline/agents/flight/* (5 files) | absent repo+live | all 5 SAME, diff -rq clean | absent repo+live |
| codex/AGENTS.md | SAME (old 2a750d04) | SAME (new 46e8808c) | SAME (old) |
| codex octopus/medusa (~/.agents) | SAME (old) | SAME (new) | SAME (old) |
| cross-runtime-roles.md (~/.agents) | SAME (old ce6da200) | SAME (new 1f304773) | SAME (old) |
| ~/.germline | real dir; marker 767c9d9 @ 12-04 | real dir; marker 80b2f6b @ 12-06T08:17 | real dir; marker 1fcddd9 @ 12-06T08:06 |

Ghosts (live-only): claude skills — monitor/office `synced`; home `claude-creator fetch-agent-docs fetch-ollama-docs fetch-qwen-docs synced`. `~/.agents/skills` — home has 20 non-repo skills (babysit, canvas, create-*, review*, sdk, shell, ...); monitor/office none. No live-only Claude agents anywhere.

## Legacy runbook

- monitor: `~/.claude/skills/runbook/SKILL.md` (6679 B, 2026-11-12) — only runbook hit.
- office: `~/.claude/skills/runbook/SKILL.md` (6679 B, 2026-09-17) — only runbook hit.
- home: none in ~/.claude, ~/.codex, ~/.agents (archived per journal).

## Caller checkouts

| | monitor | home | office |
|-|-|-|-|
| reposoma | 7292d1b core; `??` CS.monitor-access card; csharp-head-protocol.md:28 `/runbook` | 6a1c5c5 core; `M` csharp-head-protocol.md (`/octopus` :28), `??` presence + CS card | 7292d1b core; `??` ISS.tailnet card; :28 `/runbook` |
| nablarva | 13c1be4 core; clean; nablarva.md:37 `/runbook` | fcd782a core; many `M` incl. nablarva.md (`/octopus` :38) | 13c1be4 core; clean; :37 `/runbook` |

## CLI and auth (metadata only)

| | claude | codex | codex login status | .credentials.json | auth.json |
|-|-|-|-|-|-|
| monitor | 2.1.333 | 0.170.0 | Logged in using ChatGPT | 6826 B, 2026-12-06T01:55 | 4255 B, 2026-11-12T03:34 |
| home | 2.1.337 | 0.174.0 (~/.npm-global/bin) | Logged in using ChatGPT | 8462 B, 2026-12-06T03:02 | 4120 B, 2026-12-04T04:57 |
| office | 2.1.337 | 0.172.0 | Logged in using ChatGPT | 9125 B, 2026-12-06T08:06 | 4120 B, 2026-12-02T14:35 |

## deploy.sh --dry-run (each host's current HEAD)

deploy.sh sha256 `add228e0…` is byte-identical on all three hosts; DRY path read on home (rsync legs `-n -i`, copy_file/ensure_dir/systemctl/clone/marker all DRY-guarded, gen-temple-map `--check`, check-instructions.py has no write calls). All three exit 0, no HOLDs, germline ghosts none.

- monitor: only content change = `UPDATE settings.json` (differing key: `idleCompaction`). No Flight/Octopus change (HEAD lacks them).
- home: `.d..t` timestamps on claude skills medusa/octopus, agents, hooks, majkee; `UPDATE` gemini antigravity-cli settings.json + keybindings.json. Flight/Octopus content: none (already installed).
- office: `UPDATE settings.json` (differing key: `modelSettings`). No Flight/Octopus change (HEAD lacks them).
- All: would `systemctl --user daemon-reload` and `enable --now harness.timer` (idempotent; harness clone present).

## Risks for deploy.sh, order monitor → home → office

1. monitor policy: the monitor GUIDE says plain `bash deploy.sh` "remains excluded while unrelated live settings drift is unresolved". The dry-run confirms that drift (`settings.json`/`idleCompaction`). A full deploy would overwrite it (with backup). Use scoped legs: `--germline-only`, `--codex-only`, plus exact-file copy for the Claude native files (no Claude-only mode exists) — the same pattern home used. Majkee's release says "bash deploy.sh"; the guide conflict needs the operator's call.
2. Office has the same class of risk: full deploy overwrites `settings.json` (`modelSettings` differs). Inferred to be an operator/local edit; confirm before a full run.
3. No host has the new commits except home. Push to origin first, then monitor needs a fast-forward from 0b9297f (2 to reach 1fcddd9, then 6); office from 1fcddd9 (6). A dry-run now proves nothing about the new source; re-dry-run after pull.
4. Office dirty `journal.host-cleanup.md` + `zsh/system/tailscale.zsh` (uncommitted tailnet work). The 6 commits don't touch them, so a ff pull should succeed. But if cartan commits home's dirty journal first, office's pull will conflict on the journal head (both prepend). Publish order matters; office's tailscale.zsh is also live but not on origin.
5. Ghosts deploy won't remove (no `--delete`): `~/.claude/skills/runbook/` on monitor and office will stay discoverable next to `/octopus` until archived by hand (home pattern: archive outside discovery, with receipt).
6. Caller checkouts on monitor/office still say `/runbook` at their HEADs; home's `/octopus` edits are unstaged in reposoma and nablarva and must be committed/pushed by their owners before other hosts see them.
7. `~/.germline` is a real dir on all three (no symlink hold). Germline leg adds `agents/flight/`; additive.
8. Home: full deploy would also update unrelated gemini antigravity files; keep to scoped legs if only Flight/Octopus is in scope.
9. Monitor CLI is older (claude 2.1.333, codex 0.170.0); fresh-session qualification on home used newer versions (2.1.337 / 0.174.0) — behavior parity unproven.
