# monitor Stage A — summary (atlas-harness child, trajectory)

Written 2026-12-06T08:05:50Z. Release: `rollout/releases/monitor.stage-a.json`. Stage A only; no live deploy.
Monitor receipt dir: `/home/hruzam/.local/state/ia-sync/flight-rollout-20261206T080402Z/` (monitor host).

## Flags first

- UNEXPLAINED: none. LIVE-DRIFT: none. Every mapped live target equals the `0b9297f` pre-pull source byte for byte (or is ABSENT with no pre-pull source).
- Origin is ahead of the pins (observation): ia-sync `origin/main` = `c051788` (pin C = `b08d995`); reposoma `origin/core` = `916e1d7` (pin `2448a07`). Fast-forward stopped exactly at the pins.
- settings.json (full dry-run only, NOT-APPLIED): source has key `idleCompaction`; live lacks it. A full deploy would add it. Key names only.
- No timeouts, no reconnects, no denied commands.

## A1 identity — MATCH

hostname `hruzam-mntr` · tailscale Self.ID `n7msXDoqQ621CNTRL` · machines.json `hruzam-mntr` → `monitor` / `n7msXDoqQ621CNTRL` / `100.80.107.66`. (2026-12-06T08:03:35Z)

## A3 fast-forwards (2026-12-06T08:04:27Z–08:04:33Z)

| repo | branch | before | after | status --short / cached set |
|---|---|---|---|---|
| ~/ia-sync | main | 0b9297f5b11ec77c478865153c6be3a0cbdb97d0 | b08d9957879dfc84c3908c6c3e3ee440a211631a | clean → clean, unchanged |
| ~/reposoma | core | 7292d1bbe3ec6a209ca8da7e1f7551e06ffc57a5 | 2448a079fcd7d34359690783205ddcc767cbb597 | `?? _cold-start/card/CS.monitor-access.2026-11-12.md` before and after, unchanged |
| ~/unikuklatrix/nablarva | core | 13c1be4015de9e61fc2b49c239c39e8ba77e94eb | 61a964fca5006d0ebce124f508e99e389b29f697 | clean → clean, unchanged |

Index sha256 before (snapshot) / after: ia-sync cdadb2c2… → 966ed1f5…; reposoma 81a5b809… → 949a2a96…; nablarva 574a5a9e… → fcad05dd… (index rewritten by the ff; status unchanged).

## A4 pins

deploy.sh sha256 `add228e025caceb5c2eb95e9ea55217752945e68a5d8f3dfc1df60a06eaae57a` = pin. HEAD = C.

## Receipt hashes (monitor = local copy)

| file | sha256 | exit |
|---|---|---|
| A.snapshot.txt → stage-a.snapshot.txt | 92828f1e5d16481456222b5f154f32dea8b0d06c3377c8166e85a7029894ff53 | — |
| dryrun.full.txt | ab985856668b6b4d3cb3066f3464e861fc4e013edf9757133ddd89f31012e687 | 0 |
| dryrun.germline.txt | 8190a0cabf2abcb6dded2b9b283fb2a2224a2de459722c77812f9b217a6ae6f1 | 0 |
| dryrun.codex.txt | 1db0ac72393e263a19a394310fa69dc94f114894cfcc90e2d513ce5b74e43210 | 0 |
| A.map.txt → stage-a.map.md | b933f4e16b9fff68dfe8a73688c21e3e850942162fea2d45c8bd97eb1eeaee1b | — |

No HOLD / REFUSE line in any dry-run.

## A6 changed-target map

pre = `git show 0b9297f:<src>`; C = source at b08d995. "= pre" means live sha256 equals pre-pull source.

| leg | live target | live | pre | C sha256 (short) | class | trace |
|---|---|---|---|---|---|---|
| germline | ~/.germline/agents/flight/identity.md | ABSENT | not-in-source | cdce2a2a | OURS | 2f4ca4a |
| germline | ~/.germline/agents/flight/binding.claude.md | ABSENT | not-in-source | bd7addd2 | OURS | 2f4ca4a d7b36ed 80b2f6b |
| germline | ~/.germline/agents/flight/binding.codex.md | ABSENT | not-in-source | 83233869 | OURS | 2f4ca4a d7b36ed |
| germline | ~/.germline/agents/flight/cards/plan.md | ABSENT | not-in-source | 5334eb10 | OURS | 2f4ca4a d7b36ed |
| germline | ~/.germline/agents/flight/cards/work.md | ABSENT | not-in-source | 8f244bf3 | OURS | 2f4ca4a d7b36ed 13708a0 |
| germline | ~/.germline/programs/pane-look/checklist.md | 6343a532 -rw-r--r-- = pre | 6343a532 | c9c86cdb | OLDER-SOURCE | e821e5e |
| germline | ~/.germline/programs/pane-look/controller.md | 51036598 -rw-r--r-- = pre | 51036598 | 88b4eecf | OLDER-SOURCE | e821e5e |
| germline | ~/.germline/programs/pane-look/scripts/look.sh | 40e89e1b -rwxr-xr-x = pre | 40e89e1b (100755) | 16853fa6 (100755) | OLDER-SOURCE | e821e5e |
| germline | ~/.germline/programs/pane-look/tests/test_look.py | 28da460f -rw-r--r-- = pre | 28da460f | 0f9f6d7d | OLDER-SOURCE | e821e5e |
| germline | ~/.germline/programs/pane-look/tests/test_suggestions.py | ABSENT | not-in-source | 2ad2bb9f | OLDER-SOURCE | e821e5e |
| codex | ~/.codex/AGENTS.md (copy_file, UPDATE) | 2a750d04 -rw-r--r-- = pre | 2a750d04 | 46e8808c | OURS | 2f4ca4a |
| codex | ~/.codex/houston.config.toml (copy_file, same) | 15f8bbee = pre | 15f8bbee | 15f8bbee | UNCHANGED (identical) | none |
| codex | ~/.codex/oraculum.config.toml (copy_file, same) | ee984879 = pre | ee984879 | ee984879 | UNCHANGED (identical) | none |
| codex | ~/.agents/skills/codex-harness/references/cross-runtime-roles.md | ce6da200 = pre | ce6da200 | 1f304773 | OURS | 2f4ca4a 80b2f6b |
| codex | ~/.agents/skills/medusa/SKILL.md | b1f6604b = pre | b1f6604b | 251e3611 | OURS | 2f4ca4a |
| codex | ~/.agents/skills/octopus/SKILL.md | 2a393eea = pre | 2a393eea | c096fe53 | OURS | 2f4ca4a |
| codex | ~/.codex/agents/ | — | — | — | UNCHANGED (no item, checksum rsync empty) | — |
| copy | ~/.claude/agents/flight.md | 06a33a55 -rw-r--r-- = pre | 06a33a55 | 200ddaa5 | OURS | 2f4ca4a d7b36ed |
| copy | ~/.claude/skills/octopus/SKILL.md | ABSENT | not-in-source | 7b8af61a | OURS | 80b2f6b |
| copy | ~/.claude/skills/medusa/SKILL.md | ABSENT | not-in-source | f629ba79 | OURS | 2f4ca4a |
| copy | ~/.claude/skills/track-run/SKILL.md | d2001ebf -rw-r--r-- = pre | d2001ebf | b8554d22 | OURS | 80b2f6b |
| copy | ~/.config/zsh/session/help/ovitmugen/HELP.md | 524a7166 -rw-r--r-- = pre | 524a7166 | b0b382e3 | OURS | 80b2f6b |
| retire (not a copy) | ~/.claude/skills/runbook/SKILL.md | 7425ab0c = pre | 7425ab0c | deleted at C | retire candidate | 2f4ca4a 80b2f6b |

All OURS C hashes equal `SOURCE.octopus.json`. Germline ghosts (live-only): none. Full 64-char hashes in `stage-a.map.md`.

## NOT-APPLIED (full dry-run only, outside SCOPE)

- `~/.claude/settings.json` UPDATE (backup would be taken) — source-only key `idleCompaction`; no live-only or differing keys.
- `~/.claude/CLAUDE.md` same. `~/.claude/commands/`, `~/.claude/hooks/` no items.
- `~/.claude/skills/` rsync (medusa, octopus, track-run) and `~/.claude/agents/flight.md` rsync — scope carries these as exact copies instead.
- `~/.gemini`: agents/ no items; state.json, GEMINI.md, config/mcp_config.json, antigravity-cli/settings.json, antigravity-cli/keybindings.json all same.
- `~/.majkee` no items. `~/.nanorc` same.
- `~/.config/zsh`: only `session/help/ovitmugen/HELP.md` itemised (in scope as exact copy); config.monitor.zsh → config.zsh same; zshrc.monitor → ~/.zshrc same; gen-temple-map up to date.
- systemd user: harness.service / harness.timer same; would run `systemctl --user daemon-reload` and `enable --now harness.timer`.

## Notes for Stage B (inference, not observed)

- track-run/SKILL.md and HELP.md show `>f..t` (same size, mtime only) in rsync without checksum, yet their content differs (checksum rsync and sha256 confirm). Size coincidence is likely the runbook→octopus rename (same length). Stage B exact copies via `install` are unaffected.
- `~/.claude/skills/runbook/SKILL.md` live = 0b9297f source (7425ab0c, 6679 B).
