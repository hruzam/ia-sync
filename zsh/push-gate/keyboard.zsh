# Approval control panel — aliases/comments only; bodies in push-gate.zsh.
alias push-gate-approve='_push_gate_keyboard approve' # REPO BRANCH FULL_SHA: review, confirm, sudo install
alias push-gate-list='_push_gate_keyboard list'       # installed repo/ref/tip/commit count
alias push-gate-revoke='_push_gate_keyboard revoke'   # FULL_SHA: confirm, sudo remove one receipt
alias push-gate-log='_push_gate_keyboard log'         # [N]: last N confirmations (default 20)
