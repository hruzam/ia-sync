# monitor Stage B/C — summary (atlas-harness child, trajectory)

Release: `rollout/releases/monitor.stage-bc.json`. Monitor only. All times are UTC from `date -u` on monitor.
Monitor receipt dir: `/home/hruzam/.local/state/ia-sync/flight-rollout-20261206T080402Z/`. Receipt final stage: **verified**, marker `6b8f733e`.

## Result: COMPLETE. B1–B5 and C1–C5 all PASS.

| step | result | time (UTC) |
|---|---|---|
| B1 pin/baseline recheck | PASS | 08:10:02–08:10:03 |
| B1 scoped dry-runs | PASS (itemized set identical) | 08:10:13 |
| B2 receipt + backup + before | PASS | 08:10:36 |
| B3 germline leg | PASS exit 0, HOLD/REFUSE 0 | 08:10:43 |
| B3 codex leg | PASS exit 0, HOLD/REFUSE 0 | 08:10:43 |
| B4 exact copies | PASS (5/5 install 0, cmp 0) | 08:10:50 |
| B5 after-state → applied | PASS | 08:11:08 |
| C1 flight diff/stamps/canary | PASS | 08:11:18 |
| C2 callers | PASS | 08:11:18 |
| C3a Flight entry (clean run) | PASS | 08:12:27–08:13:02 |
| C3b runbook retirement | PASS | 08:13:17–08:13:18 |
| C3c final Claude registry | PASS | 08:13:27–08:13:31 |
| C3d Codex | PASS (no registry event; read receipt) | 08:13:42–08:13:52 |
| C4 shell | PASS | 08:13:58 |
| C5 verified | PASS | 08:14:12 |

## B1 pins (observed)

hostname `hruzam-mntr`, Self.ID `n7msXDoqQ621CNTRL`. ia-sync HEAD `b08d995…` with clean status, index `966ed1f5…`. reposoma `2448a079…` with only `?? _cold-start/card/CS.monitor-access.2026-11-12.md` (as in Stage A), index `949a2a96…`. nablarva `61a964fc…`, clean, index `fcad05dd…`. deploy.sh `add228e0…`. The six `reviewed_evidence_sha256` values match both the local `rollout/monitor/` files and the monitor `A.*` and dryrun files. All 22 targets equal their release `before` value. Protected state equals the A baseline.

Dry-run compare: B1 reran `--germline-only --dry-run` and `--codex-only --dry-run`, both exit 0. Only the line `=== ia-sync deploy started at <date> ===` was ignored. The rest of each output is byte-identical to Stage A, including the itemized sets: germline 17 lines, codex 11 lines.

## B2 backup

`B.backup.tar` sha256 `edb403e1fe968f6399dbfac3aeed7985f156d4fbdb335488363b01f2fe7eed13` (296960 B, 103 entries, `--numeric-owner -p`). The listing equals `find` of the set, and the set contains 0 symlinks. The set is `~/.germline`, `~/.codex/agents`, `~/.agents/skills`, `~/.codex/{AGENTS.md,houston.config.toml,oraculum.config.toml}`, `~/.claude/agents/flight.md`, `~/.claude/skills/{track-run,runbook}`, and `~/.config/zsh/session/help/ovitmugen/HELP.md`. Recorded absent: `~/.claude/skills/octopus` and `~/.claude/skills/medusa`.

## B5 after-state

Every approved target's live sha256 equals its source at C (21/21; full table in `B.after.txt`). look.sh mode 755. The houston/oraculum profiles are unchanged (15f8bbee / ee984879). A diff of the tar against the live trees shows only mapped targets.

## Probes

- **C3a** (cwd `/home/hruzam`, claude 2.1.333, model claude-sonnet-4-6): the init `skills` list contains octopus, medusa and runbook. Tool sequence:
  1. Bash `printf '%s\n' "$HOME"` returned /home/hruzam.
  2. Read `~/.germline/agents/flight/identity.md`.
  3. Read `~/.germline/agents/flight/binding.claude.md`.
  4. Bash `pwd -P` was denied by dontAsk.
  5. Read `~/.germline/agents/flight/hruzam.md` returned "File does not exist".

  Reply stamps: identity a18e19ec and binding.claude 417585af, both equal to the deployed files. The canary `cl-771dc3da` matches. The reply's Route line drops the trailing period that the deployed flight.md:23 line has.
- **C3b** basis: the C3a init skills list contained octopus. Archive: `/home/hruzam/.local/state/ia-sync/retired-skills/runbook-20261206T081317Z`, SKILL.md `7425ab0c…` (match). `~/.claude/skills/runbook` is ABSENT, and the other 37 entries are unchanged.
- **C3c**: octopus and medusa are present, runbook is absent, and the model replied "OK.".
- **C3d** (cwd `~/ia-sync`, codex 0.170.0, default profile): no skill-registry event. One `command_execution`, `/usr/bin/zsh -lc 'head -n 5 /home/hruzam/.agents/skills/octopus/SKILL.md'` (exit 0), read the deployed source.

## Incidents

- C3a attempt 1: `claude` was not on the non-interactive SSH PATH (exit 127, no session).
- C3a attempt 2: `claude -p` consumed the rest of the `bash -s` driver script from stdin, so its prompt was probably contaminated (inference). The run was read-only and succeeded with the same tool sequence. Its stream is kept on monitor as `C.flight-entry.attempt2-stdin-contaminated.jsonl`.
- The C3a evidence is the clean rerun with `</dev/null`.
- deploy.sh's codex leg wrote `~/.codex/{AGENTS.md,houston.config.toml,oraculum.config.toml}.bak-2026-12-06`, each equal to its before-content. The two profile copies were rewritten with identical bytes.
- `~/.codex/auth.json` was rewritten by codex's natural token refresh at the start of C3d (now 4270 B, mtime 09:13:42 +0100). This is metadata only. settings.json, .credentials.json and codex config.toml are unchanged.
- Another `claude --model haiku` process (pid 408622) was running on monitor. It is not part of this run.
- Token scan: 0 token-shaped strings. The raw pattern `sk-` matched the words "task-line" and "disk-verifying" in C.claude-final.jsonl. These are false positives and were not redacted.
