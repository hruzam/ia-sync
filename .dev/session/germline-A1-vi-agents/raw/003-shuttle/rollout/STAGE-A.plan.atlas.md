# Stage A / B / C — per-host procedure under SCOPE.md (atlas-harness, cycle 31)

Supporting plan to RETURN 31. Applies `rollout/SCOPE.md` and `rollout/EXECUTION.md`. Host order: monitor → home → office.
Stop at the first unverified host. Run one CLI at a time. Every time comes from `date -u` in the writing command.

## Scope

| Kind | What |
|---|---|
| Leg commands | `bash deploy.sh --germline-only` · `bash deploy.sh --codex-only` |
| Exact copies (no deploy leg exists) | `claude/agents/flight.md` → `~/.claude/agents/flight.md` · `claude/skills/{octopus,medusa,track-run}/SKILL.md` → `~/.claude/skills/<same>/SKILL.md` · `zsh/session/help/ovitmugen/HELP.md` → `~/.config/zsh/session/help/ovitmugen/HELP.md` |
| Retire | `~/.claude/skills/runbook/` → host-local archive, outside discovery |
| Preserve (never write) | `~/.claude/settings.json` (monitor `idleCompaction`, office `modelSettings`) · gemini settings · `~/.codex/{auth.json,config.toml}` · sessions, histories, caches · the zsh tree (no `--zsh-only`) · `journal.host-cleanup.md` and `zsh/system/tailscale.zsh` work on office |

## Stage A — pull and inspect (read-only apart from the ff pull)

Inputs: the published commit `C` and the deploy.sh SHA256 from the root release.

1. **Identity.** Check `hostname -s` and `tailscale status --json | jq -r .Self.ID` against `machines.json`.
   Expected: monitor = hruzam-mntr / n7msXDoqQ621CNTRL; office = hruzam-120922 / n5f4JzTU5Z11CNTRL.
   Mismatch → stop.
   Monitor SSH timed out once during the cycle-31 child probe (time unknown, not recorded; exit 255, a network timeout, not a refusal). One plain reconnect is allowed for a timeout. Any refusal or denial → stop, with no other route.
2. **Snapshot** to `~/.local/state/ia-sync/flight-rollout-<UTC>/A.snapshot.txt`:
   - `git -C ~/ia-sync rev-parse HEAD`, `status --short`, `diff --cached --stat`, `sha256sum .git/index`;
   - sha256 of every Scope target, live and source;
   - `ls -la ~/.claude/skills/runbook`;
   - the reposoma and nablarva HEADs (if present).
3. **Pull.** `git -C ~/ia-sync pull --ff-only`, then require `HEAD == C`.
   Refused, or an unexpected index/worktree change (compare with the snapshot) → stop.
   Office: its dirty `journal.host-cleanup.md` and `zsh/system/tailscale.zsh` must survive. C must not touch those paths; check with `git diff --name-only <pre> C`.
4. **Pins.** Record `sha256sum deploy.sh` (must equal the release) and `git rev-parse HEAD`.
5. **Dry-runs** at C, each with complete stdout and exit code saved:
   - `env -u MACHINE_NAME bash deploy.sh --dry-run` — full, **for drift accounting only**;
   - `env -u MACHINE_NAME bash deploy.sh --germline-only --dry-run`;
   - `env -u MACHINE_NAME bash deploy.sh --codex-only --dry-run`.

   Any HOLD, REFUSE or nonzero exit → stop.
6. **Changed-target map.** For every itemized change in the two scoped dry-runs:
   - compare live with the pre-pull source: `git show <pre>:<path> | cmp - <live>`;
   - classify each change as *ours* (in `SOURCE.octopus.json`) or *older source update* (between `<pre>` and `C`; trace its commit).

   Monitor goes `0b9297f → C`, so the Codex leg (whole `codex/agents/` and `codex/skills/`) and the germline leg carry changes besides Flight.
   Each one must be traced to a commit. An untraced change → stop.
   The full dry-run's other lines (`settings.json`, gemini, timers) are listed as **not applied**.
7. **Return the map + snapshot hash** to the integrator. No live write in Stage A.

## Stage B — write the reviewed delta (after the integrator's per-host GO)

1. Recheck every pin: host + node ID, HEAD == C, deploy.sh hash, the index hash, the dirty set, the scoped dry-run output hashes, and live baseline hashes for the mapped targets.
   Any change → the GO is void.
2. **Receipt + backup before any write.** Write `B.receipt.json` with `stage: in_flight`, the targets and the backup paths.
   - `deploy.sh` backs up only `copy_file` targets (`.bak-<date>` beside them). Its **rsync legs (germline, `codex/agents`, `codex/skills`) keep no per-file backup**, so take a tar before the run:
     `~/.germline/`, `~/.codex/agents/`, `~/.agents/skills/` (all entries, including live-only), `~/.codex/AGENTS.md`, `~/.claude/agents/flight.md`, `~/.claude/skills/{octopus,medusa,track-run,runbook}/`, `~/.config/zsh/session/help/ovitmugen/HELP.md`.
   - Record mode, symlink and absence for each target. Store a sha256 of the tar.
3. Run `bash deploy.sh --germline-only`, then `bash deploy.sh --codex-only`, keeping each one's stdout and exit.
   A HOLD, REFUSE or nonzero exit is a failure even if files were written → recovery probe.
4. Exact copies, using `install -m 0644 <src> <dst>` per file, after `mkdir -p` for the new `octopus/` and `medusa/` directories. Then `cmp` each source against its live copy.
5. Update the receipt to `stage: applied`, with after-hashes.

## Stage C — verify, migrate callers, retire, discover

1. Re-verify identity. `diff -rq ~/ia-sync/germline/agents/flight ~/.germline/agents/flight` must be clean. Every exact copy must `cmp` equal. The protected files must be unchanged (sha256 against the snapshot).
2. **Callers.** Pull reposoma and nablarva by ff only to their published tips. Confirm that `csharp-head-protocol.md:28` and `nablarva.md` say `/octopus`. If a caller has not reached the host → **do not retire** on that host yet; record the hold.
3. **Native checks, fresh, one at a time.** Use the host's own existing login, never copied. Claude 2.1.333+ and Codex 0.170.0+ have the needed flags (verified on all three hosts).
   - **Claude discovery:**
     `cd /tmp && claude -p --no-session-persistence --output-format stream-json --verbose --permission-mode dontAsk --allowedTools Read "List the skills you can invoke whose name is octopus, medusa or runbook. Do not invoke any."`
     Take the result from the init event's skill or slash-command list (the tool receipt), not from the model's answer.
     Expect octopus + medusa present. runbook stays present until C4.
   - **Flight entry:**
     `cd /tmp && claude -p --agent flight --no-session-persistence --output-format stream-json --verbose --permission-mode dontAsk --allowedTools 'Read' 'Bash(printf:*)' "Entry proof only; then stop."`
     Pass: Route canary `cl-771dc3da` (or the canary in C), the resolved home, and stamps equal to the deployed `~/.germline` files. Check the actual Read tool calls in the stream.
   - **Codex discovery:**
     `cd ~/ia-sync && codex exec --ephemeral --json -s read-only "List available skills named octopus or medusa; do not run them."`
     Take the result from the JSON events (skills, read events), not the prose.
   - Older-CLI note for monitor (claude 2.1.333, codex 0.170.0): if the init event lacks a skill list on that version, use `ls ~/.claude/skills` plus the Flight entry stream as the receipt, and record the limit. Do not claim discovery from prose.
4. **Retire,** only after C3 shows octopus resolving:
   `mkdir -p ~/.local/state/ia-sync/retired-skills && mv ~/.claude/skills/runbook ~/.local/state/ia-sync/retired-skills/runbook-<UTC>`.
   Verify the archived bytes equal the snapshot, and that `~/.claude/skills/runbook` is absent. Re-run the C3 Claude discovery and expect no runbook.
   Do not touch any other live-only skill (`synced`, home's extras, home's 20 `~/.agents/skills`).
5. Fresh shell: `zsh -ic 'echo $MACHINE_NAME'` returns the host's logical name. Update the receipt to `stage: verified`.

## Recovery probe (partial run)

Reconnect read-only. Read the receipt stage, HEAD, the deploy logs, and the target hashes, types and modes, plus the archive source and destination.
Classify each target as unchanged / updated / partial / unexpected.
Restore only this run's own writes from the tar, and only where current bytes == this run's after-state. Remove a new target only if it was recorded absent before.
Reach a verified before-edge or after-edge before any retry. Never revert another writer's later work.

## Per-host notes

- **monitor:** the largest delta (`0b9297f → C`); older CLIs; one SSH timeout observed.
- **home:** already installed and `runbook` already archived. Stage C1 + C3 only, plus checking that the callers' committed `/octopus` matches the published tips. No legs needed unless the Stage A map shows a delta.
- **office:** dirty journal and tailscale work must survive the pull. Its pending mail is unrelated (see RETURN 31).
