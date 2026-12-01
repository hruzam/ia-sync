#!/usr/bin/env bash
# look.sh [-S socket] %PANE — look first by POSITION (../checklist.md), read only. Never types.
# Prints identity, mode, caret, the input row (at cursor_y) with escapes made visible, the rows around it,
# the footer, and whether two reads 1 s apart are equal. The head decides; this script only reports.
# -S names a private tmux server's socket; without it, tmux's default server is read, as before.
# A missing or dead pane prints one line on stderr and exits 3 (missing or gone) or 4 (dead). tmux 3.7c answers
# `display -t <missing pane>` with exit 0 and empty fields, so the pane is found only if it reads back its own id.
S=(); [ "$1" = "-S" ] && { [ -n "$2" ] || { echo "usage: look.sh [-S socket] %N"; exit 2; }; S=(-S "$2"); shift 2; }
P="$1"; [[ $# -eq 1 && $P =~ ^%[0-9]+$ ]] || { echo "usage: look.sh [-S socket] %N"; exit 2; }
tm() { tmux "${S[@]}" "$@"; }
gone() { echo "look.sh: pane $P not found${S:+ on ${S[1]}} (no such pane, or no server); nothing was looked at" >&2; exit 3; }
fmt='#{window_name} #{pane_id} #{pane_current_command} dead=#{pane_dead} in_mode=#{pane_in_mode} x=#{cursor_x} y=#{cursor_y} h=#{pane_height}'
[ "$(tm display -p -t "$P" '#{pane_id}' 2>/dev/null)" = "$P" ] || gone
id=$(tm display -p -t "$P" "$fmt") || gone
dead=$(tm display -p -t "$P" '#{pane_dead}') || gone
[ "$dead" = 0 ] || { echo "look.sh: pane $P is dead (its program exited); nothing was looked at: $id" >&2; exit 4; }
date -u '+looked %Y-%m-%dT%H:%M:%SZ'
echo "$id"
y=$(tm display -p -t "$P" '#{cursor_y}') || gone; x=$(tm display -p -t "$P" '#{cursor_x}') || gone
A=$(tm capture-pane -p -e -t "$P") || gone; sleep 1; B=$(tm capture-pane -p -e -t "$P") || gone
[ "$A" = "$B" ] && echo "settled: yes (two reads 1 s apart equal)" || echo "settled: NO (screen changed within 1 s)"
mapfile -t L <<< "$B"
row() { local i=$1; [ "$i" -ge 0 ] && [ "$i" -lt "${#L[@]}" ] && printf '%3d| %s\n' "$i" "$(printf '%s' "${L[$i]}" | cat -v | cut -c1-180)"; }
echo "--- around the caret row (y=$y, x=$x); the input row is marked >"
for i in $((y-3)) $((y-2)) $((y-1)); do row $i; done
printf '>'; row "$y"
for i in $((y+1)) $((y+2)) $((y+3)) $((y+4)); do row $i; done
echo "--- plain text of the input row: [$(tm capture-pane -p -t "$P" | sed -n "$((y+1))p")]"
echo "--- hints: dim = ^[[2m · Claude empty row: caret x=2 after the prompt · a dialog shows '❯ 1.' in the box"
