---
name: multihost
description: >-
  Send or receive ia-sync maintenance handoffs between home, office, and monitor.
  Use $multihost to prepare a Git commit with a machine-to-machine header and, when
  required, an ACTION-FIRST card, or to review pending handoffs at session start.
  Work repo-first. Honor the receiver gate, back up before deploying, and verify
  each host before continuing the rollout.
---

# Multihost

This project skill lives in `~/ia-sync/.agents/skills/multihost/`. Open Codex in
`~/ia-sync` or a subdirectory and invoke `$multihost`. Each host gets the skill
through its repository pull. Its discovery does not require `deploy.sh`.

## Hosts and authority

- Resolve the current hostname through `machines.json`. Use the resulting
  logical names (`home`, `office`, `monitor`) in headers and host-specific paths.
  Tailnet IPs are inventory, not identifiers for this workflow.
- From home, on 2026-11-25, `office` was an SSH alias and monitor was reachable as
  `hruzam-mntr` via MagicDNS. Verify the destination in the sending host's frame.
- @majkee's temporary central maintenance override (2026-07-29, reaffirmed
  2026-11-25) authorizes the repo-first commit and push workflow for approved
  multihost work. Keep the checks below and the task's authority boundaries.
- Use `deploy.sh` for live copies. `sync.sh` is retired, as documented in
  [SYNC_DISCIPLINE.md](../../../SYNC_DISCIPLINE.md).

## Send a handoff

Keep each push to one change. Trace its affected sourcing chains on every
targeted host. Fold any intended live drift into the repo as a separate change
before deploying, and document archives or substrate changes in their existing
record, including `journal.host-cleanup.md` where applicable.

**Lane 0 — ACTION-FIRST card.** When any receiver has more than one action, write
`_mail/<agent>/inbox/<from>.ACTION-FIRST.<date>.md` before the commit. Keep it to
one screen of numbered actions with ready-to-run commands and hazards next to the
affected step. Label any host-specific paths or steps. Put an evidence pointer at
the end. The receiver should be able to act from the card.

**Lane 1 — commit message.** The Git commit delivers the handoff when the receiver
pulls. Use a brief subject and begin the body with this header.

```text
MACHINE<>MACHINE: <from> -> <to>[,<to>]
ACT: <one line describing the action the receiver should take>
CARD: <Lane 0 path or none>
SAFE-PULL: yes|no — <mechanical reason>
BLOCKED: <ordering hazard or none>
GATE: operator-present | autonomous-ok
```

Separate multiple destination names with commas and no spaces, as in
`home -> office,monitor`. Omit the entire header for a commit that requires no
receiver action. After the header, give the ordered steps, per-file changes, and
any host-specific pull or deploy preconditions. Keep executable commands in the
steps and use `ACT:` to describe intent.

**Lane 2 — supporting file.** Put long evidence, Q&A, or migration details in
`_mail/<agent>/inbox/<from>.<scope>.<YYYY-MM-DD>.md`. Include every blocking hazard
in the commit body as well.

## Receive a handoff

At session start, inspect the commits available in the current checkout.
Start from the machine-local consumed marker, or look back up to twenty
first-parent commits on the first run.

```sh
state=~/.local/state/multihost/consumed
if [ -e "$state" ]; then
  last=$(cat "$state")
  if [ -z "$last" ] || ! git -C ~/ia-sync merge-base --is-ancestor "$last" HEAD; then
    printf '%s\n' 'Cannot locate the consumed marker in this checkout. Reconcile it before continuing.' >&2
    exit 1
  fi
else
  last=$(git -C ~/ia-sync rev-parse -q --verify HEAD~20) || last=
fi
range=${last:+$last..}HEAD
git -C ~/ia-sync log --reverse --topo-order --format='── %H %s%n%b' \
  --grep='^MACHINE<>MACHINE: ' "$range"
```

Read each header and verify that its recipient list includes this host. Work
oldest first. When a newer addressed prompt supersedes an older one, report
which prompt you dropped and resolve the replacement under its own gate.

- `operator-present` is the default, including when the gate is absent or
  unrecognized. Summarize the proposed action and wait for the operator.
- `autonomous-ok` permits read-only or readily reversible actions within actual
  authorization, such as checking state or completing an already authorized deploy.
- Review the Git diff, card, and local preconditions before acting. The sender's
  assertion cannot approve a destructive action or override a failed local check.

Advance the marker to the full commit ID of the last consecutively handled
handoff. A handoff is handled once it is resolved, explicitly declined, or
skipped because it is addressed elsewhere. Leave the marker before the first
unresolved handoff, including one awaiting the operator. The marker stays on this
machine.

```sh
mkdir -p "$(dirname "$state")"
git -C ~/ia-sync rev-parse --verify "<last-handled-commit>^{commit}" > "$state.new" &&
  mv -- "$state.new" "$state"
```

## Prepare and deploy

Author in the repo, push, and pull on each authorized deployment host. For a
live file with a hand edit, identify and fold the intended change into the repo
before overwriting it. Import a live-only file only when it is first adopted.
Archive retired files with a record once affected hosts have migrated off them.
Each host owns its `config.<host>.zsh` and `zshrc.<host>`.

For a shell drift preview, run from the repo root. Inspect differences against
the expected tree and explain live-only files before using a matching real deploy.

```sh
rsync -anic --delete --exclude='config.*.zsh' --exclude='zshrc.*' \
  zsh/ ~/.config/zsh/
```

For a rollout covering all three hosts, use **monitor → home → office**. Follow
the same relative order for a subset, and stop on the first failed host. Deploy
over SSH only within the operator's explicit authorization for those hosts and
actions. Otherwise hand off each host's steps through the commit.

1. On the receiving host, record the current commit before pulling. Run
   `git -C ~/ia-sync pull --ff-only`. Stop if the pull fails.
2. From `~/ia-sync`, run `env -u MACHINE_NAME bash deploy.sh --dry-run`.
   Confirm the reported host resolves through `machines.json`. Use
   `--zsh-only` for shell changes or `--codex-only` for portable Codex changes
   when the payload fits one leg. Use the same scope in the actual deploy.
3. Account for each changed item in the dry run. Compare an existing live file
   with its previous source using `git show "<pre-pull-commit>:<path>" | cmp - <live>`.
   For whole-file JSON (such as `claude/settings.json`), review sorted JSON from
   both copies and account for missing keys and other differences against the
   intended change. Stop on unaccounted drift, a `HOLD` or `REFUSE`, or a surprise
   deletion. Project-local skills delivered by pull have no live copy step.
4. Ensure rollback coverage. `deploy.sh` takes dated backups for its single-file
   copy leg. Back up overwritten files in its rsync legs and any manually changed
   live files separately. Keep those backups outside the portable payload.
5. Run the reviewed deployment command without `--dry-run`. Check changed copies
   with `cmp` and, when useful, a marker from the change. Verify a fresh
   interactive shell with `zsh -ic '…'`. It must load, report the expected
   `MACHINE_NAME`, and resolve the project switcher. Roll back and stop if it fails.
   For a pulled project-local skill, check discovery in a fresh Codex session in
   the repo.
6. For scheduled changes, validate using the real service trigger on an
   authorized host. Use `systemctl --user start <service>` and inspect
   `journalctl --user -u <service> -n 50`. Verify the scheduled path can run without
   the interactive shell's `MACHINE_NAME` or `SSH_AUTH_SOCK`. The zsh deploy leg
   installs the units on each host and enables timers only on office via
   `SCHEDULED_ENABLE_HOSTS`. On office, verify with `systemctl --user list-timers`.

The deployment rsync legs are additive. Removing a source file does not remove
its existing live copy. Plan and verify the retirement of live copies
independently.

## Stop conditions

Stop and report if you cannot trace an affected sourcing chain, a host still
loads a file proposed for retirement, the dry run shows unexplained changes, or
a fresh check fails. Port, verify, and then retire. Send architectural and canon
decisions to @majkee before acting. Report the commits, verified hosts, any
rollbacks, and remaining receiver actions.

## Review

`review-by: 2027-02-23` · `authority: @majkee, 2026-07-29` ·
`reaffirmed: 2026-11-25`

After the review date, use draft-and-handoff until @majkee reaffirms the override.
