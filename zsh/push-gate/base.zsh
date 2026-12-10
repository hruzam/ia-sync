#!/usr/bin/env zsh
# Approval control panel; definitions only. Convention: ../guides/guide-for-builder.md
[[ -n ${_PUSH_GATE_KEYBOARD_LOADED:-} ]] && return 0
typeset -g _PUSH_GATE_KEYBOARD_DIR="${${(%):-%N}:A:h}"
source "${_PUSH_GATE_KEYBOARD_DIR}/push-gate.zsh"
source "${_PUSH_GATE_KEYBOARD_DIR}/keyboard.zsh"
typeset -g _PUSH_GATE_KEYBOARD_LOADED=1
