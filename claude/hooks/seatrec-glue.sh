#!/usr/bin/env bash
# seatrec-glue.sh — the gate in front of the seat-record writer (nablarva seatrec; the seat record contract, §2).
#   seatrec-glue.sh statusline --refresh <seconds>   < the status-line JSON   (called by statusline.sh)
#   seatrec-glue.sh hook <working|idle|waiting>      < the hook JSON          (called by the hooks in settings.json)
# Exits 0 at once unless $TMUX and $TMUX_PANE are set and this pane carries a non-empty @seat_name: one tmux call on
# the server named by $TMUX, waited for at most 1 s. Only then it runs the writer, in the foreground, with the same
# stdin. The name is set by the seat's group launcher (seatrec.py bind), never by this file. Silent; always exits 0.
[ -n "${TMUX-}" ] && [ -n "${TMUX_PANE-}" ] || exit 0
sock=${TMUX%%,*}
[ -S "$sock" ] || exit 0
# The bound is `read -t`, not `timeout`: the tmux client hands its stdout to the server, so a paused server holds the
# pipe open after the client is killed, and a $( ) would wait for that pipe without end. `timeout -k` only makes sure
# the client itself is gone within 0.7 s.
IFS= read -r -t 1 got < <(timeout -k 0.2 0.5 tmux -S "$sock" display-message -p -t "$TMUX_PANE" '#{pane_id} #{@seat_name}' </dev/null 2>/dev/null) || exit 0
case $got in "$TMUX_PANE "?*) ;; *) exit 0 ;; esac
writer=~/.claude/hooks/seatrec_write.py
[ -f "$writer" ] || exit 0
python3 -B "$writer" "$@" >/dev/null 2>&1
exit 0
