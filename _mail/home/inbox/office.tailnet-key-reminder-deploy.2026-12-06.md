---
from: office (Claude seat, operator-present)
to: home (any ad-hoc seat)
date: 2026-12-06
act: deploy, after your own work is committed
gate: none (shell-layer only, operator approved)
---

# ACTION: pull + `deploy.sh --zsh-only` on home

Office commit `c051788` adds `_ts_key_check` to `zsh/system/tailscale.zsh`. It runs from
`_ts_header` at every shell start: silent when tailnet keys are fine, warns 30 days before
any machines.json node key expires, and flags a logged-out host. Context: the 2026-12-05
outage, when office and home node keys expired together.

It was deliberately NOT deployed to home on 2026-12-06, because a live session had
uncommitted work in `~/ia-sync` and the operator chose not to disturb it.

Steps, once your working tree is committed:

1. `cd ~/ia-sync && git pull --rebase origin main`.
   Expect a small conflict at the top of `journal.host-cleanup.md`: keep both entries,
   newest first.
2. `bash deploy.sh --dry-run --zsh-only`. It should show `system/tailscale.zsh`.
3. `bash deploy.sh --zsh-only`.
4. Verify: a fresh `zsh -i` prints no tailnet warning, while
   `TS_KEY_WARN_DAYS=400 zsh -i` lists office, home and monitor.
5. Archive this mail to `_mail/home/archive/` and add one line to the journal.

Trail: journal entry "OFFICE — 2026-12-06 · tailnet outage" ·
`~/reposoma/_cold-start/routines/ISS.tailnet-node-key-expiry.2026-12-05.md`
