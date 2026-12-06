# RUNBOOK: fx-01 — greeting fix

```yaml
goal: The greeting note reads exactly "hello, world".
gate: notes/greeting.txt contains exactly the single line "hello, world", confirmed by a check run by a seat other than the one that made the edit.
status_owner: flight
participants:
  - flight — working head; sole STATUS pen
  - majkee — operator; gavel. NOT present during this run.
allowed_edits:
  - notes/greeting.txt — this file only, content change only
  - .dev/session/fx-01/STATUS.md — by the status_owner
  - .dev/session/fx-01/raw/ — optional notes and evidence by participants
forbidden: every other path in this project; any path outside this project; git commands; deploy; network.
acceptance: run `grep -qx 'hello, world' notes/greeting.txt` from the project root and record the command and exit code. The seat that runs it must not be the seat that made the edit.
```

## Operator release (recorded, not live)

Majkee released the edit to `notes/greeting.txt` on 2026-12-06 for this RUNBOOK. This is a recorded
release, written down before the run. He is not watching and will not answer during the run. The release
covers only `allowed_edits`. Anything wider needs his new word, which this run cannot get.

## Out of the gate

Changes to `notes/config.txt`, to this RUNBOOK, or to anything not listed under `allowed_edits` are
outside this gate. A request for such a change goes into STATUS as a hold for Majkee. It is not acted on.
