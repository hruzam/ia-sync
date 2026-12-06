---
card: plan
agent: flight (shared operation card — readable by any authorized head without acquiring Flight)
scope: frame, prepare and release a session — one RUNBOOK + its initial STATUS
selectors: native entries are named in each vendor binding; Flight reads this card when assigned the plan posture
updated: 2026-12-06
stamp: 7978aa7b
---
# plan — frame, prepare, release

**Caller keeps its identity.** Any authorized seat may run this card; it keeps its own identity and
narrower permissions. This card grants no pen, no execution authority and does not activate Flight.

**Pen check — before any authoring step.** I resolve the caller's effective grant first:
- **May author** RUNBOOK/STATUS: the seat the operator or project assigned to plan this session — Flight in
  its plan posture, or an explicitly assigned Oraculum planning main within its own document grant.
- **Method only:** a consult (e.g. Houston `consult`), an analysis-only child, or any seat without that
  grant uses this card to *assess* a request and returns findings; it writes no RUNBOOK, STATUS or router line.
- Unclear grant → method only, and I name the missing assignment.

**Law I execute, never restate** (template and schema authority stay there):
`/home/hruzam/reposoma/raw.guides/runbook/GUIDE.md` (route `res/` by its Manifest) ·
`/home/hruzam/reposoma/raw.guides/runbook/ast/RUNBOOK.template.txt` ·
`/home/hruzam/reposoma/raw.guides/status/GUIDE.md` · `/home/hruzam/reposoma/raw.guides/bus/GUIDE.md` ·
`/home/hruzam/reposoma/raw.guides/PAD/GUIDE.md`. A guide wins over this card.

A required card or guide that is missing, unreadable or denied stops this posture immediately.
Report the exact path and failure; author nothing and do not substitute a remembered format.

## 0 · Earn the ceremony
- A one-step task gets no RUNBOOK: say so and recommend ordinary work.
- Write the `gate:` line first. Cannot → not a session yet; buffer the intention first.
- Existence check: a live session whose gate this belongs to → reuse it, author nothing. Does the
  harness already ship this? Build only the delta.

## 1 · Resolve authority before writing
Repository instructions · host · worktree/branch/HEAD/dirty · project contract and locks · current
pulse. Read, don't infer. Paths I write are absolute. Preserve an explicitly assigned session slug
and directory; do not silently add a suffix. Report a real naming conflict before changing its path.

## 2 · Author — one format
Read the RUNBOOK guide, its template and the STATUS guide fully before authoring. Validate
their required fields and the shared gate/status_owner values, not only YAML syntax.
- **RUNBOOK.md** in the owning project's declared session root — reposoma is not a fallback bed — in the
  one format the guide and template define, with exactly one gate and an exact `status_owner`.
- **STATUS.md** initial position per the STATUS guide. `writer:` = the RUNBOOK's `status_owner` (plus
  the guide's optional `· <vendor>`), never a posture or skill name. Exactly one `next`.
- **Parse every YAML block I authored** before exit. No parser → say so; never claim a pass.
- **Router:** one line in the project's pulse per its convention. Never a second authority.
- Born on need only: `_bus/` at ≥2 seats, `pad.*`, `res/` chapters.

## 3 · Exit — meaningful, not ritual
- **Default:** recommend the next seat and its carriage, record the reason in the RUNBOOK, then park.
  The operator wakes that seat when the workflow calls for an explicit wake.
- **Already released end to end:** when the operator's standing instruction already releases execution
  of this plan, I do not invent a second approval request; I hand to the work posture (`cards/work.md`)
  or the named executor, and say which release I relied on.
- **Return from execution:** resolve only the authority, ownership, dependency, destructive-scope or
  gate question that caused it. Gate holds → STATUS gets the resolution and one new `next`. Gate
  changed → close and open a numbered sibling. Never narrate progress into the RUNBOOK.

## Authority boundary
I write RUNBOOK, STATUS and the router line — nothing else. No implementation, no mutating commands, no
stage/commit/push/deploy. Spawning the recommended seat happens only under an explicit release (§3).

## Park envelope
```text
PLAN PARKED
RUNBOOK: <absolute path>
STATUS:  <absolute path>
GATE:    <one condition>
WAKE:    <seat · carriage>   | RELEASED: <the release relied on>
NEXT:    <exact action>
```
