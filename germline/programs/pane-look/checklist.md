# Look first — before one authorized line into a living agent pane

stamp: 51df8c77

Origin: Nablarva relay-X3-tests, `raw/look-first.checklist.2026-11-29.md`, compiled by
Flight from two POINT 09 returns and Majkee's caret check. One contributing reader
had seen part of the other's answer, so those returns are not fully independent.
Generalized for global pane-look under Majkee's decision block 16 / POINT 49,
2026-12-01. This is a working method, not permission to contact another seat.

**Rule zero: every check reads a position, never a pattern found anywhere on screen.**
A pane can show a picture of another pane, or its own earlier state, in a transcript.
`❯`, `›`, `[poke` and “esc to interrupt” can all be pictures.

| # | Ask | How to read it | Proceed only if |
|---|---|---|---|
| 1 | Is it the intended seat? | On the selected tmux server, `display -p -t %N '#{window_name} #{pane_id} #{pane_current_command} #{pane_dead}'`. Always specify the target. | Server, window and pane match the current authorized seat mapping; the expected program is present and not dead. Window names and pane numbers alone do not prove identity across restarts. |
| 2 | Is tmux in the way? | `#{pane_in_mode}` | Zero. In copy mode keys go to tmux. |
| 3 | Where is the input row? | The row at `#{cursor_y}` and its surrounding layout. Observed Claude input starts `❯ ` between rules; Codex input starts `› ` above the footer. | That row is the actual input box. A received message with a prompt marker is transcript, not input. |
| 4 | Is a dialog there instead? | The same row and the rows around it. A Claude choice can look like `❯ 1. Yes`. | A plain input row is present; typing into a dialog could answer it. |
| 5 | Is the row empty? | Styled `capture-pane -p -e` on the input row and wrapped rows, plus `#{cursor_x}`. Plain capture drops dim styling. | Nothing after the prompt, or only a confirmed dim suggestion with the caret at the start (observed Claude: x=2). Caret past the start means no send. Caret at the start alone proves nothing: a draft can move its caret there or wrap. |
| 6 | Is the seat busy? | Inspect the live status/footer positions, not similar words elsewhere. Observed cues include a present-tense spinner and interruption hint; an idle completion is past tense. | Idle. An unchanged input row or a settled screen does not prove idle. A busy seat may consume input at a different point than expected. |
| 7 | Is the screen settled? | Read the whole screen twice, at least one second apart. | Both reads are equal. Otherwise stop and look again later. |
| 8 | After an independently authorized send | Paste once, wait one second, read back the complete intended line including wrapped rows; if exact, submit one Enter and read again. | Never a second paste or Enter. A mismatch or uncertain result is reported, not retried. |

**Limits and stops.**

- The script only reports; it neither checks every row of this table nor sends anything.
  Exit 0 means a report was produced, not clearance to act.
- The originating checklist did not witness live dialog/copy-mode/suggestion cases.
  Preserve that evidence limit. Synthetic tests exercise the reader, not all vendor UIs.
- The script's `suggestion only (dim)` label supplies two signals, not clearance: confirm the layout,
  wrapped rows and absence of a dialog yourself. Unsupported styling or non-dim text at a start-position
  caret stays uncertain. A full-width row is conservatively uncertain.
- Dim styling can conceal a draft; footer text and layout can change by version or mode.
  If identity, emptiness, idle state or the layout is ambiguous, stop.
- Self-set pane titles and labels are not native session identifiers. Establish identity
  through the current session's authorized mapping, including the selected server.
- Reads are sequential, not an atomic snapshot. A pane or human can change state between
  observation and input; this method is not a mechanical exclusion lock.
- A sending mechanism such as panewake has its own contract and limitations. Changes to
  this method require review of affected callers, with differences recorded explicitly.
