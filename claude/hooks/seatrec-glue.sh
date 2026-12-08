#!/usr/bin/env bash
# seatrec-glue.sh — the gate in front of the seat-record writer (nablarva seatrec; the seat record contract, §2).
#   seatrec-glue.sh statusline --refresh <seconds>   < the status-line JSON   (called by statusline.sh)
#   seatrec-glue.sh hook <working|idle|waiting>      < the hook JSON          (called by the hooks in settings.json)
# Exits 0 at once unless $TMUX and $TMUX_PANE are set and this pane carries a non-empty @seat_name: one tmux call,
# at most 0.5 s, on the server named by $TMUX. Only then it execs the writer, in the foreground, with the same stdin.
# The name is set by the seat's group launcher (seatrec.py bind), never by this file. Silent; always exits 0.
[ -n "${TMUX-}" ] && [ -n "${TMUX_PANE-}" ] || exit 0
sock=${TMUX%%,*}
[ -S "$sock" ] || exit 0
got=$(timeout 0.5 tmux -S "$sock" display-message -p -t "$TMUX_PANE" '#{pane_id} #{@seat_name}' </dev/null 2>/dev/null) || exit 0
case $got in "$TMUX_PANE "?*) ;; *) exit 0 ;; esac
writer=~/.claude/hooks/seatrec_write.py
[ -f "$writer" ] || exit 0
shopt -s execfail
exec python3 -B "$writer" "$@" >/dev/null 2>&1
exit 0
