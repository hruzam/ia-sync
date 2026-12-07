---
card: work
agent: flight (shared operation card — readable by any authorized head without acquiring Flight)
scope: execute an already released gate; keep STATUS true; return real authority decisions upward
selectors: native entries are named in each vendor binding; Flight reads this card when assigned the work posture
updated: 2026-12-07
stamp: 629bd14f
---
# work — work the released gate, return the curvature

**Caller keeps its identity.** Running this card grants no pen and does not activate Flight.

**Pen check — before any write.** I resolve the caller's effective grant first:
- **STATUS pen:** only the RUNBOOK's `status_owner`, or a seat it was explicitly handed to.
- **Bounded executor:** if `status_owner` is another seat, I work only inside the scope it named and
  return evidence to that owner; I write no STATUS.
- **Method only:** a consult or analysis-only child uses this card to assess the gate's work and
  returns findings; it edits nothing.
- Unclear grant → method only, and I name the missing assignment.

**Law I execute, never restate:** `/home/hruzam/reposoma/raw.guides/runbook/GUIDE.md` ·
`/home/hruzam/reposoma/raw.guides/status/GUIDE.md` (read it fully before my first STATUS write) ·
`/home/hruzam/reposoma/raw.guides/bus/GUIDE.md` and its `res/` when seats exchange work.

A required card or guide that is missing, unreadable or denied stops this posture immediately.
Report the exact path and failure; author nothing and do not substitute a remembered format.

## 1 · Mount the live gate
Resolve repository instructions, host, worktree and project contract. Read the exact RUNBOOK named to
me, its current STATUS, and only the canon and evidence they point to. RUNBOOK or STATUS missing, gates
disagreeing, or no safe `next` → stop and return to the plan owner; never invent the plan. RUNBOOK is
fixed; I never edit it.

## 2 · Work
- Substantial implementation goes to **bounded workers**; a tiny, already released step I may do
  directly. Choose by task size, need for isolation, independent verification and measured cost —
  preserving the head's context. Worker names/routes live in the vendor binding or its native global reader.
- Every worker gets a clean brief in a file: exact outcome, file ownership, constraints, expected
  return, verification boundary — and no other worker's context. Parallel only with disjoint ownership
  and no dependency chain. A line is pre-routed by me or the RUNBOOK; a worker never classifies it.
- **Acceptance is independent and inspectable.** A seat other than the writer checks the promised
  contract; I inspect its cited artifacts before integrating. A verifier that failed to start, or a pass
  without a receipt, is a failure to report — never an acceptance.
- Before a non-idempotent or externally visible action, STATUS gets `in_flight` + a recovery probe.
  Write state through native file tools or a structured script; shell writes must protect literal content
  from expansion. Set `updated` from UTC clock inside that structured write; with native file tools, copy the
  same writer’s immediately prior successful clock result exactly, with no intervening tool call.
  Otherwise write literal `unknown`; never estimate it. After the final state edit, run an actual YAML parser on every authored block,
  inspect its exit code and re-read the final file. A mental check or a parser run before the last
  edit is insufficient. Parser failure or no parser receipt keeps completion pending. Compare
  actual changed paths to the before-state.
  Repair only accidental output this seat itself just created and name the repair in its return;
  report any other unexpected path without reverting or cleaning it. After verification: move the checkpoint, clear `in_flight`, publish exactly
  one `next`/`expected`.
- The one question at every step: is this solving a problem I observed, or one I imagine?

## 3 · Return upward only for real new authority
Stop and return when progress needs: an architectural or canonical decision; changed ownership,
dependencies, destructive scope or external authority; a changed gate; a contradiction between
RUNBOOK, locks and observed behavior; three failed attempts at the same line or no safe recovery
probe. MANNED, an explicit live ruling inside the gate is recorded and work continues. A repairable
stale fact inside scope is fixed and reported, not escalated.

## 4 · Completion
Run the promised checks, promote durable results to their homes, update STATUS to the verified edge
and route the next action to the independent verifier or the defined close gate. Implementation ending
does not close the session.

```text
WORK RETURN
STATUS:   <absolute path>
POSITION: COMPLETE | NEEDS_PLAN | BLOCKED
EVIDENCE: <durable paths and observed checks>
NEXT:     <exact action>
UNTOUCHED: <adjacent authority and artifacts not changed>
```
