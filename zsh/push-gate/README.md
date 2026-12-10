# Push-gate approval keyboard

Machine-layer commands outside `ai/`. `system/base.zsh` P10 sources `base.zsh`;
the signpost loads the aliases-only `keyboard.zsh` and the `push-gate.zsh` engine.
Control-panel convention: `../AGENTS.md`; grammar: `../guides/keyboard.md`.
Sourcing defines commands only and is silent/idempotent. Shared system wiring
reaches home, office and monitor without changing another host's config file.

| Command | Operation |
|---|---|
| `push-gate-approve REPO BRANCH FULL_SHA` | Review each outgoing commit and the JSON receipt; confirm before sudo installation |
| `push-gate-list` | Read installed receipts: repo, ref, tip, commit count |
| `push-gate-revoke FULL_SHA` | Confirm before sudo removal of exactly one receipt |
| `push-gate-log [N]` | Read the last N confirmation lines, default 20 |

Run as the ordinary user. Approval must run inside a registered worktree and needs
the existing `~/ia-sync` checkout (its gate library and `prepare_approval.py`) plus
an installed protected policy and approval directory. List/revoke need that
protected directory; log needs its readable confirmation file. Missing installation
fails; the keyboard never creates policy or falls back to caller-owned receipts.
The host installation remains the explicit `install-pkgs/push-gate.md` recipe in
ia-sync. No install wrapper is added: that review/download/root step is separate.

Approval uses the current local `origin/BRANCH` tracking ref, matching the existing
helper. Fetch it beforehand if needed. No fetch/push/merge runs here; cancelling
therefore writes nothing. The publication gate rechecks remote state and the exact
set independently. An empty set, unknown repo/ref, wrong worktree or wrong origin
refuses before confirmation. Commit subjects and JSON are escaped for the terminal.

Confirmation requires interactive stdin; only `y` or `yes` accepts. No/empty/EOF
cancels. Root is used only for `install` or `rm`, never for Git or this Python engine.
Approved JSON bytes go directly from memory through stdin to GNU `install`, with
root ownership and mode 0644; no mutable temporary receipt is copied after review.
Protected parent directories and any existing target must be root-owned, without
group/world write or symlinks, checked again after confirmation. Other privileged
operators can still race a root operation; this is not a lock between root users.
Existing receipts for the same tip may be replaced after explicit confirmation.

The keyboard returns 0 for success or cancellation, 1 for an operation failure and
2 for argument errors. These are keyboard statuses; the gate's exit codes/checks
are unchanged. List and log use no sudo and render tabular escaped fields; an
invalid receipt/log entry refuses rather than presenting it as valid. Log reading
does not qualify actual access from another login.

Tests: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -v -s zsh/push-gate/tests`.
Git cases use disposable repositories. Privileged install/remove are substituted
with ordinary-user fixtures: they do not prove root ownership or sudo password/TTY
behaviour. Real installation and second-login reading remain operator checks.
