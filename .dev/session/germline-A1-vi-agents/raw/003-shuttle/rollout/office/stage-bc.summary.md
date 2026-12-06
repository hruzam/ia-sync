# office Stage B/C — summary (atlas-harness child, trajectory)

Release: `rollout/releases/office.stage-bc.json`. Office only. All times are UTC from `date -u` on office.
Office run dir: `/home/hruzam/.local/state/ia-sync/flight-rollout-20261206T082104Z/B-20261206T082932Z/` (mode 700; every file in it is 600).
Receipt final stage: **verified**, marker `2e9f1dad`. Started 08:29:32Z, applied 08:30:14Z, finished 08:32:34Z.

## Result: COMPLETE. B1–B5 and C1–C5 all PASS.

| step | result | time (UTC) |
|---|---|---|
| B1 identity, repos, deploy.sh, manifest, evidence, 22 targets, protected, .bak, marker | PASS | 08:28:53 |
| B1 scoped dry-runs (itemized lines identical to Stage A) | PASS | 08:29:06–08:29:07 |
| B2 run dir 700, receipt in_flight, tar, before-list | PASS | 08:29:32 |
| B3 `--germline-only` | PASS exit 0, HOLD/REFUSE 0 | 08:29:38–08:29:39 |
| B3 `--codex-only` | PASS exit 0, HOLD/REFUSE 0, 3× "backup kept" | 08:29:43 |
| B4 five `install -m 0644` copies | PASS 5/5 install 0, cmp 0 | 08:29:49 |
| B5 after-state, receipt → applied | PASS | 08:30:04–08:30:14 |
| C1 flight diff, stamps, canary | PASS | 08:30:20 |
| C2 callers | PASS | 08:30:20 |
| C3a Flight entry (before retirement) | PASS | 08:30:32–08:30:55 |
| C3b runbook retirement | PASS | 08:31:22–08:31:23 |
| C3c final Claude registry | PASS | 08:31:29–08:31:32 |
| C3d Codex | PASS (no registry event; read receipts) | 08:31:41–08:31:54 |
| C4 fresh tty shell | PASS | 08:31:59 |
| C5 receipt verified, native.proof.json | PASS (proof written on second attempt, see Incidents) | 08:32:34 |

## B1 (observed)

- hostname `hruzam-120922`, Self.ID `n5f4JzTU5Z11CNTRL`.
- ia-sync HEAD `78ac7ac6…`, porcelain empty, index `375500b9…` (before and after status; status run with `--no-optional-locks`).
- reposoma `916e1d7a…`, nablarva `61a964fc…`, both porcelain empty.
- deploy.sh `add228e0…`. 15/15 manifest paths equal `SOURCE.octopus.json` at worktree and HEAD blob.
- 7/7 `reviewed_evidence_sha256` equal the local `rollout/office/` files (ROOT.stage-a.json is in `rollout/office/`). The 5 remote A receipts also match.
- 22/22 targets equal their release `before` (hash, mode, type, or ABSENT). Protected hashes equal the A snapshot.
- Dry-runs: only the `=== ia-sync deploy started at` line ignored; remaining output byte-identical to Stage A (germline 29 lines, codex 30 lines).

## B2

`B.backup.tar` sha256 `9d16494c3b9b866da9292a2d494fec9f4b3c64f4b807179319792b143e6c2f0e`, 317440 B, 108 entries, `--numeric-owner -p`, 0 symlinks in the set. Listing equals `find` of the set. ABSENT recorded: `~/.claude/skills/{octopus,medusa}`, `~/.germline/agents/flight`.

## B5

21/21 deploy/copy targets equal source at HEAD. The runbook row is the retire target (no source at C). look.sh 755. oraculum.config.toml 600, hash `ee984879…` unchanged. houston `15f8bbee…` unchanged. The three `.bak-2026-12-06` files are unchanged by bytes, mode and mtime; no new `.bak` written. Marker rewritten: `deployed 2026-12-06T09:29:39+01:00 from /home/hruzam/ia-sync (78ac7ac)`. `tar --compare` shows only mapped targets plus the marker; houston/oraculum differ by mtime only.

## Probes

- **C3a** (claude 2.1.337, model claude-sonnet-4-6, cwd `/home/hruzam`): init `skills` and `slash_commands` both contain octopus, medusa, runbook. Tools, in order: Bash `printf '%s\n' "$HOME"` → /home/hruzam; Read identity.md → ok; Read binding.claude.md → ok; Bash `pwd -P` → /home/hruzam. No denials. Reply canary `cl-771dc3da` and stamps a18e19ec / 417585af equal the deployed files.
- **C3b**: archive `/home/hruzam/.local/state/ia-sync/retired-skills/runbook-20261206T083122Z`, SKILL.md `7425ab0c…` (match). `~/.claude/skills/runbook` ABSENT. Other 37 entries (including `.trash`, `synced`) unchanged by aggregate hash and mode.
- **C3c** (model claude-opus-5-5): octopus and medusa present, runbook absent (skills and slash_commands; slash count 92 → 91). Reply "OK.".
- **C3d** (codex-cli 0.172.0, default profile, cwd `~/ia-sync`): 4 `command_execution`, all exit 0: `head -n 6` of octopus and medusa SKILL.md (name: octopus / name: medusa), `rg -i -m 1 'stamp'` of plan.md → `stamp: 7978aa7b` and work.md → `stamp: d833b370`. No event carries a skills key.
- **C4**: `MACHINE_NAME=office`, `rb-board is an alias for _rb_board`, `fo is a shell function from /home/hruzam/.config/zsh/project-switcher.zsh`.

Stream sha256 (kept on office only, in the run dir): C.a `ec47fc0a70a14390ae8f17b913704f02c0c58681263943b1a015257cc607dbf4`, C.c `cd73e262d18379cd2de917e274b2b6376817ffb777653e63e55461d368d7afb2`, C.d `714639920f8ac09fcc84af6827e4e8c0fd66e2fe1d5b031a617185e3cd00cace`.

## Incidents and flags

- No timeouts, no reconnects, no policy denials.
- C5: the first native.proof.json write failed on my own jq precedence error, leaving a 0-byte file. The receipt update before it succeeded. A rerun of only the proof step wrote the final file (sha256 `2ed39ad1…`).
- C3a extraction: one read-only jq filter failed on office jq (no `?//`); refixed and rerun. No effect on state.
- New dirs `~/.claude/skills/{octopus,medusa}` are mode 700 (from the mandated `umask 077`); siblings are 755. Discovery worked (C3a/C3c). Left as is, flagged.
- No token refresh: `.credentials.json` and `~/.codex/auth.json` mtimes unchanged across all probes.
- Codex stderr: `Reading additional input from stdin...` (stdin was /dev/null).
- C4 stray startup lines: `rest='offline, last seen 49d ago'`, `rest=-`, `rest='active; direct …'`, plus the `gemini-line PARKED` notice.
- Token scan: 0 hits in all six copied files and all three streams.
