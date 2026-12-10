#!/usr/bin/env zsh
# Python handles receipt bytes and JSON; this engine supplies the keyboard body.
_push_gate_keyboard() {
  command /usr/bin/python3 -I -B "${_PUSH_GATE_KEYBOARD_DIR}/push_gate_keyboard.py" "$@"
}
