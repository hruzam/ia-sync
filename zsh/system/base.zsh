#!/usr/bin/env zsh
# =============================================================================
# BASE.ZSH — the system/ signpost (scope folder, ai/-pattern)
# =============================================================================
# Location: ~/.config/zsh/system/base.zsh (authored on the surgical table
# ~/ia-sync/zsh/ — deploy.sh spreads to both machines; never edit live copy)
# Sourced by: config.zsh (interactive shells), guarded — same hook as ai/base.zsh
# Contract: idempotent + side-effect-free on source — defines only, never runs
#           work or prints (decision 0009 L2 discipline carried over). The
#           `_ts_header` status-line call stays in config.*.zsh, AFTER this
#           source line — that is genuine "work" (prints), not a definition,
#           so it does not belong in a signpost. Unchanged from pre-WP5.
#
# Scope: system — shell utilities + Tailscale + host-specific PHP/Composer.
# Reach differs by machine for the PHP/Composer engines only (host-specific
# runtime split — Docker vs native, see the machine table in AGENTS.md).
# shell.zsh (PARTITION 3) is cross-machine since 2026-09-16 — was wrongly
# office-guarded here despite always being cross-machine by design:
#   office: keyboard + tailscale + shell.zsh + office.php-switch.zsh
#   home:   keyboard + tailscale + shell.zsh + home.php-composer.zsh
# PARTITIONS 4-5 below are MACHINE_NAME-guarded to reproduce the PHP split
# exactly, mirroring the guard idiom office.php-switch.zsh already uses
# internally (not a new mechanism).
#
# Pre-existing violation (config.*.zsh sourced keyboard.zsh directly,
# predates WP4) — fixed under WP5 per operator instruction, same pass as the
# WP4 archx/piql/sync/projects retrofit.
# Retrofit 2026-08-05 (WP5) — reference: nablarva/base.zsh.
# =============================================================================

# -----------------------------------------------------------------------------
# PARTITION 1: control panel (aliases only — bodies live in engines)
# -----------------------------------------------------------------------------
[[ -f ~/.config/zsh/system/keyboard.zsh ]] && source ~/.config/zsh/system/keyboard.zsh

# -----------------------------------------------------------------------------
# PARTITION 2: Tailscale engine (cross-machine — both home + office)
# -----------------------------------------------------------------------------
[[ -f ~/.config/zsh/system/tailscale.zsh ]] && source ~/.config/zsh/system/tailscale.zsh

# -----------------------------------------------------------------------------
# PARTITION 3: general shell utilities engine (cross-machine — both home +
# office; widened 2026-09-16, was office-only here despite the engine's own
# header always having claimed cross-machine reach — zombie-sweep needs to
# exist on home too, see sublime-zombie-tsmount diagnosis)
# -----------------------------------------------------------------------------
[[ -f ~/.config/zsh/system/shell.zsh ]] && source ~/.config/zsh/system/shell.zsh

# -----------------------------------------------------------------------------
# PARTITION 4: office PHP version switching engine (office only — also
# self-guards internally via its own MACHINE_NAME check; guarded here too so
# the source attempt itself matches pre-WP5 reach on home)
# -----------------------------------------------------------------------------
[[ "$MACHINE_NAME" == "office" && -f ~/.config/zsh/system/office.php-switch.zsh ]] && source ~/.config/zsh/system/office.php-switch.zsh

# -----------------------------------------------------------------------------
# PARTITION 5: home PHP/Composer engine (Docker PHP 7.4 + Composer; native PHP 8+)
# -----------------------------------------------------------------------------
[[ "$MACHINE_NAME" == "home" && -f ~/.config/zsh/system/home.php-composer.zsh ]] && source ~/.config/zsh/system/home.php-composer.zsh

# -----------------------------------------------------------------------------
# PARTITION 6: startup dashboard engine (cross-machine — both home + office)
# -----------------------------------------------------------------------------
[[ -f ~/.config/zsh/system/dashboard.zsh ]] && source ~/.config/zsh/system/dashboard.zsh

# -----------------------------------------------------------------------------
# PARTITION 7: remote-cli control panel (both hosts; defines only)
# -----------------------------------------------------------------------------
[[ -f ~/.config/zsh/remote-cli/base.zsh ]] && source ~/.config/zsh/remote-cli/base.zsh

# -----------------------------------------------------------------------------
# PARTITION 8: machine registry reader (defines only) — must precede zram
# -----------------------------------------------------------------------------
[[ -f ~/.config/zsh/system/machine.zsh ]] && source ~/.config/zsh/system/machine.zsh

# -----------------------------------------------------------------------------
# PARTITION 9: zram swap engine (cross-machine; defines only — acts on call)
# -----------------------------------------------------------------------------
[[ -f ~/.config/zsh/system/zram.zsh ]] && source ~/.config/zsh/system/zram.zsh

# -----------------------------------------------------------------------------
# PARTITION 10: push-gate approval keyboard (defines only; no root action on source)
# -----------------------------------------------------------------------------
[[ -f "${${(%):-%N}:A:h:h}/push-gate/base.zsh" ]] && source "${${(%):-%N}:A:h:h}/push-gate/base.zsh"
