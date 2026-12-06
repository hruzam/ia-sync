# office Stage A — summary (atlas-harness child, trajectory)

Written 2026-12-06T08:24:28Z (date -u on home). Release: `rollout/releases/office.stage-a.json`. Stage A only; no live deploy, no copy, no retirement.
Office receipt dir: `/home/hruzam/.local/state/ia-sync/flight-rollout-20261206T082104Z/` (office host).

## Flags first

- UNEXPLAINED: none. LIVE-DRIFT: none. STOP: none.
- ia-sync was already at reviewed D `78ac7ac` (clean, local origin/main = D). It was not moved and not fetched. Pre-move HEAD = D, not 1fcddd9. The map therefore carries both pre(78ac7ac) and orig(1fcddd9). orig is the source of the last office deploy, per `~/.local/state/ia-sync/germline.deployed` = `deployed 2026-12-06T08:06:15+01:00 … (1fcddd9)`.
- reposoma is at `916e1d7`, a newer descendant of pin `2448a07`. Not moved. `2448a07..916e1d7` = one commit, `916e1d7 cold-start: routine card for tailnet node-key expiry (ia-sync)`, changing only `_cold-start/routines/ISS.tailnet-node-key-expiry.2026-12-05.md`.
- nablarva fast-forwarded `13c1be4 → 61a964f` (pin). It was clean before and after.
- Office inbox now holds a second file, `home.ACTION-FIRST.flight-octopus.2026-12-06.md`. It is tracked and arrived in C `b08d995`. It was not read or archived. `trajectory.registry-and-zram.2026-11-13.md` is still present, unread and unarchived.
- Same-day copy_file backups already exist: `~/.codex/{AGENTS.md,houston.config.toml,oraculum.config.toml}.bak-2026-12-06`, created at 07:06:16Z by the 1fcddd9 deploy. `backup_live` keeps an existing same-day .bak. A Stage B run on local date 2026-12-06 will therefore print "backup kept" and take **no** new copy_file backup. Today each existing .bak equals current live by sha256, but the B tar must cover these files itself.
- After the nablarva ff, the full and scoped dry-runs report codex instruction budget `[live] nablarva: 200/200` (was 196/200 in preflight). This is at the limit, not over. Observation only.
- No timeouts, no reconnects, no denied commands. One local script failed `bash -c` parsing on office (an unclosed quote in my own map script). It was rejected at parse, before any brace-group command ran, and A.map.txt was absent before the corrected run.

## A1 identity — MATCH (2026-12-06T08:20:41Z)

hostname `hruzam-120922` · tailscale Self.ID `n5f4JzTU5Z11CNTRL` · machines.json `hruzam-120922` → `office` / `n5f4JzTU5Z11CNTRL` / `100.126.182.111`.

## A3 repos (snapshot 08:21:04Z; nablarva fetch 08:21:35Z, merge 08:21:37Z; post-check 08:21:55Z and 08:24:17Z)

| repo | branch | before | after | action | porcelain / cached | index sha256 before → after |
|---|---|---|---|---|---|---|
| ~/ia-sync | main | 78ac7ac6b20fef11e4b75f80cc8ee334bd0fbd1b | same | none (HEAD == D) | empty / empty → same | 375500b9… → 375500b9… (unchanged) |
| ~/reposoma | core | 916e1d7af8eef68e2147653d995147640517f36b | same | none (newer descendant of pin) | empty / empty → same | 5dc7583e… → 5dc7583e… (unchanged) |
| ~/unikuklatrix/nablarva | core | 13c1be4015de9e61fc2b49c239c39e8ba77e94eb | 61a964fca5006d0ebce124f508e99e389b29f697 | fetch + `merge --ff-only 61a964f` | empty / empty → same | f9b1333b… → f12d7d69… (ff only) |

nablarva checks before the merge: HEAD is an ancestor of the pin (rc 0). The pin is reachable from origin/core (rc 0, origin/core = 61a964f). 40 commits, 370 files. Dirty set: none in all three repos, before or after.

Note: the preflight's dirty `journal.host-cleanup.md` and `zsh/system/tailscale.zsh` are no longer dirty on office. They are committed in `c051788`/`78ac7ac` (C..D).

## A4 pins

- deploy.sh sha256 `add228e025caceb5c2eb95e9ea55217752945e68a5d8f3dfc1df60a06eaae57a` matches the pin (worktree and HEAD blob).
- C is an ancestor of HEAD. 1fcddd9 is an ancestor of C. e821e5e is an ancestor of 1fcddd9 (YES).
- `git diff --name-only C HEAD` returns exactly `_mail/home/inbox/office.tailnet-key-reminder-deploy.2026-12-06.md`, `journal.host-cleanup.md` and `zsh/system/tailscale.zsh`.
- Source equivalence: 15/15 manifest paths match at both HEAD and the worktree, 0 mismatches.

## Receipt hashes (office receipt = home copy, verified by sha256)

| office file → home copy | sha256 | exit |
|---|---|---|
| A.snapshot.txt → stage-a.snapshot.txt | c12abf0adf4567f59bfe40049b93c22a4e12efd8ab45087522778562b7ed4590 | — |
| dryrun.full.txt | 7601a7471f6ec35e36cd5f499af9797ff19e8c8df541c71ab6f5490166a796f4 | 0 |
| dryrun.germline.txt | 5c8d1d6c3b5133343e09c921893e45556b9eb8135106b1ed60dbc7bda91ba5b3 | 0 |
| dryrun.codex.txt | 5f556e8611bbacd2e86edec961a49f307abb00635abf11c4d7fba21125dc51b0 | 0 |
| A.map.txt → stage-a.map.md | 5ccc5ea2f07234e5e5bf648b5a375dd5c711c1ba19f305df345dd05a7891d15a | — |

No HOLD or REFUSE line appears in any dry-run. After the dry-runs, all 63 live target files are identical to the snapshot by sha256. The protected baseline is unchanged. The germline marker is unchanged.

## A6 changed-target map

pre = 78ac7ac (pre-move HEAD, = D). orig = 1fcddd9 (last deployed). C = b08d995. In every row pre == C. "= orig" means the live sha256 equals the 1fcddd9 source.

| leg | live target | live | orig | C sha256 (short) | class | trace (orig..C) |
|---|---|---|---|---|---|---|
| germline | ~/.germline/agents/flight/identity.md | ABSENT | not-in-source | cdce2a2a | OURS | 2f4ca4a |
| germline | ~/.germline/agents/flight/binding.claude.md | ABSENT | not-in-source | bd7addd2 | OURS | 2f4ca4a d7b36ed 80b2f6b |
| germline | ~/.germline/agents/flight/binding.codex.md | ABSENT | not-in-source | 83233869 | OURS | 2f4ca4a d7b36ed |
| germline | ~/.germline/agents/flight/cards/plan.md | ABSENT | not-in-source | 5334eb10 | OURS | 2f4ca4a d7b36ed |
| germline | ~/.germline/agents/flight/cards/work.md | ABSENT | not-in-source | 8f244bf3 | OURS | 2f4ca4a d7b36ed 13708a0 |
| germline | ~/.germline/programs/pane-look/{checklist.md,controller.md,scripts/look.sh,tests/test_look.py,tests/test_suggestions.py} | c9c86cdb / 88b4eecf / 16853fa6 / 0f9f6d7d / 2ad2bb9f = C | = C | same | UNCHANGED (e821e5e already live) | none |
| codex | ~/.codex/AGENTS.md (copy_file, UPDATE) | 2a750d04 -rw-r--r-- = orig | 2a750d04 | 46e8808c | OURS | 2f4ca4a |
| codex | ~/.codex/houston.config.toml (copy_file, same) | 15f8bbee -rw-r--r-- = C | 15f8bbee | 15f8bbee | UNCHANGED | none |
| codex | ~/.codex/oraculum.config.toml (copy_file, same) | ee984879 **-rw-------** = C | ee984879 | ee984879 (100644) | UNCHANGED (hash equal; live mode 600 vs source 644, no write) | none |
| codex | ~/.agents/skills/codex-harness/references/cross-runtime-roles.md | ce6da200 = orig | ce6da200 | 1f304773 | OURS | 2f4ca4a 80b2f6b |
| codex | ~/.agents/skills/medusa/SKILL.md | b1f6604b = orig | b1f6604b | 251e3611 | OURS | 2f4ca4a |
| codex | ~/.agents/skills/octopus/SKILL.md | 2a393eea = orig | 2a393eea | c096fe53 | OURS | 2f4ca4a |
| codex | ~/.codex/agents/ | — | — | — | UNCHANGED (checksum rsync empty) | — |
| copy | ~/.claude/agents/flight.md | 06a33a55 -rw-r--r-- = orig | 06a33a55 | 200ddaa5 | OURS | 2f4ca4a d7b36ed |
| copy | ~/.claude/skills/octopus/SKILL.md | ABSENT | not-in-source | 7b8af61a | OURS | 80b2f6b |
| copy | ~/.claude/skills/medusa/SKILL.md | ABSENT | not-in-source | f629ba79 | OURS | 2f4ca4a |
| copy | ~/.claude/skills/track-run/SKILL.md | d2001ebf -rw-r--r-- = orig | d2001ebf | b8554d22 | OURS | 80b2f6b |
| copy | ~/.config/zsh/session/help/ovitmugen/HELP.md | 524a7166 -rw-r--r-- = orig | 524a7166 | b0b382e3 | OURS | 80b2f6b |
| retire (not a copy) | ~/.claude/skills/runbook/SKILL.md | 7425ab0c -rw-r--r-- = orig | 7425ab0c | deleted at C | RETIRE-CANDIDATE | 2f4ca4a 80b2f6b |

All OURS C hashes equal `SOURCE.octopus.json`. The manifest's `codex/README.md` matches at HEAD but no deploy leg ships it. Germline live-only (ghosts): none. `~/.agents/skills` live-only: none. Full 64-char hashes are in `stage-a.map.md`.

## NOT-APPLIED (full dry-run only, outside SCOPE)

- `~/.claude/settings.json` UPDATE (backup would be taken). Same top-level key set on both sides. The only differing top-level key is `modelSettings`. Differing leaf paths: `modelSettings.<model>.autoCompactWindow` for 9 models (claude-fable-5, -fable-5-1, -haiku-5-5, -opus-4-7, -opus-4-8, -opus-5, -opus-5-5, -sonnet-5, -sonnet-5-5). Key paths only, no values.
- `~/.claude/CLAUDE.md` same. `~/.claude/commands/` and `~/.claude/hooks/` have no items.
- `~/.claude/skills/` rsync (medusa, octopus, track-run) and `~/.claude/agents/flight.md` rsync. Scope carries these as exact copies instead. Live-only in `~/.claude/skills` (never touched by additive rsync): `synced/` (310 entries), `.trash/` (13 entries), and `runbook/` (the retire candidate).
- `~/.gemini`: agents/ and config/projects/ have no items. state.json, GEMINI.md, config/mcp_config.json, antigravity-cli/settings.json and antigravity-cli/keybindings.json are all same.
- `~/.majkee` has no items. `~/.nanorc` same.
- `~/.config/zsh` (zsh leg, out of scope): it itemises `session/help/ovitmugen/HELP.md` (in scope as an exact copy) and `system/tailscale.zsh`. **tailscale.zsh would be mtime-only**: live `abd3cfea…` equals HEAD/D. Checksum rsync shows `.f..t` (no content transfer). Its content already went live through the office seat's own `--zsh-only`. No other zsh file differs by checksum. config.office.zsh → config.zsh same. zshrc.office → ~/.zshrc same. gen-temple-map up to date.
- systemd user: harness.service and harness.timer same. The full deploy would run `systemctl --user daemon-reload` and `enable --now harness.timer`.

## A7 Stage B backup facts

- The tar must cover: `~/.germline/` (whole tree), `~/.codex/agents/`, `~/.agents/skills/` (all entries), `~/.codex/AGENTS.md`, `~/.codex/houston.config.toml`, `~/.codex/oraculum.config.toml` (keep mode 600), `~/.codex/{AGENTS.md,houston.config.toml,oraculum.config.toml}.bak-2026-12-06`, `~/.claude/agents/flight.md`, `~/.claude/skills/{track-run,runbook}/`, and `~/.config/zsh/session/help/ovitmugen/HELP.md`. Record ABSENT for `~/.claude/skills/{octopus,medusa}/` and `~/.germline/agents/flight/`. Also record `~/.local/state/ia-sync/germline.deployed` (the marker is rewritten by the germline leg).
- copy_file side effect: in live mode, `copy_file` runs `backup_live` then `cp` **unconditionally**; the same/UPDATE check is dry-only (deploy.sh lines 126–151). So all three targets are rewritten: AGENTS.md with new content, and houston and oraculum with identical bytes (new mtime). `cp` onto an existing file keeps the destination mode, so oraculum stays 600 (inference from cp semantics). All three `.bak-2026-12-06` already exist, each with sha256 equal to current live, so deploy.sh prints "backup kept" and writes no new backup. If B runs after 23:00Z (local date 2026-12-07), new `.bak-2026-12-07` files would be created for all three instead (inference from `backup_live`).
- PATH: non-interactive SSH bash and `zsh -c` both have `PATH=/usr/local/sbin:/usr/local/bin:/usr/bin`. **claude and codex are NOT on PATH.** Both live in `~/.local/bin`:
  - `claude` → `~/.local/share/claude/versions/2.1.337`
  - `codex` → `~/.codex/packages/standalone/current/bin/codex`

  The login shell is `/usr/bin/zsh`. Probes need `PATH=$HOME/.local/bin:$PATH` or absolute paths. No probe was run.
