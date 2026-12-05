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
coords='#{cursor_x} #{cursor_y} #{pane_in_mode} #{pane_width}'
before=$(tm display -p -t "$P" "$coords") || gone
A=$(tm capture-pane -p -e -t "$P") || gone; sleep 1; B=$(tm capture-pane -p -e -t "$P") || gone
after=$(tm display -p -t "$P" "$coords") || gone
read -r x y mode width <<< "$after"
settled=0
if [ "$A" = "$B" ] && [ "$before" = "$after" ]; then
  settled=1; echo "settled: yes (two reads 1 s apart equal)"
else
  echo "settled: NO (screen or caret changed within 1 s)"
fi
mapfile -t L <<< "$B"
# Bounded observation, not an input-buffer API: require a prompt at column zero,
# a start-position caret and faint on every non-space tail character. SGR colour
# components are not attributes (38;2;r;g;b must never turn on faint).
# Capture rows can inherit faint from above; starting non-faint errs to uncertain.
classify_row() {
  local rest=${L[$y]} plain= normalized= ch dim=0 seen=0 bright=0 unknown=0 pos=0 code j
  local sgr=$'^\e\\[([0-9;]*)m' params=()
  while [ -n "$rest" ]; do
    if [[ $rest =~ $sgr ]]; then
      IFS=';' read -r -a params <<< "${BASH_REMATCH[1]:-0}"
      rest=${rest:${#BASH_REMATCH[0]}}
      for ((j=0; j<${#params[@]}; j++)); do
        code=${params[$j]:-0}
        case $code in
          0|22) dim=0;;
          2) dim=1;;
          38|48)
            case ${params[$((j+1))]} in
              5) ((j+=2));;
              2) ((j+=4));;
              *) unknown=1;;
            esac
            ((j<${#params[@]})) || unknown=1;;
          1|3|4|7|9|23|24|27|29|3[0-7]|4[0-7]|39|49|9[0-7]|10[0-7]) ;;
          *) unknown=1;;
        esac
      done
    else
      ch=${rest:0:1}; rest=${rest:1}; plain+=$ch
      [[ $ch == $'\e' || $ch == $'\t' ]] && unknown=1
      if ((pos>=2)) && [[ $ch != ' ' && $ch != $'\u00a0' ]]; then
        seen=1; ((dim)) || bright=1
      fi
      ((pos+=1))
    fi
  done
  printf '%s\n' "--- plain text of the input row: [$plain]"
  normalized=${plain//$'\u00a0'/ }
  if (( !settled || mode || unknown || x>2 || ${#plain}>=width )) ||
     [[ $normalized =~ ^[❯›][[:space:]]+[0-9]+\. ]] ||
     ! [[ $normalized == '❯' || $normalized == '❯ '* || $normalized == '›' || $normalized == '› '* ]]; then
    echo "input row: text present or uncertain — do not treat as empty"
  elif (( !seen )); then
    echo "input row: empty after prompt — check surrounding rows"
  elif (( !bright )); then
    echo "input row: suggestion only (dim) — treat as empty"
  else
    echo "input row: text present or uncertain — do not treat as empty"
  fi
}
row() { local i=$1; [ "$i" -ge 0 ] && [ "$i" -lt "${#L[@]}" ] && printf '%3d| %s\n' "$i" "$(printf '%s' "${L[$i]}" | cat -v | cut -c1-180)"; }
echo "--- around the caret row (y=$y, x=$x); the input row is marked >"
for i in $((y-3)) $((y-2)) $((y-1)); do row $i; done
printf '>'; row "$y"
for i in $((y+1)) $((y+2)) $((y+3)) $((y+4)); do row $i; done
classify_row
echo "--- hints: dim = ^[[2m · Claude empty row: caret x=2 after the prompt · a dialog shows '❯ 1.' in the box"
