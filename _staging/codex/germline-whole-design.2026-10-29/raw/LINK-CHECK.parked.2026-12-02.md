# Link-check program — parked requirement (POINT 51 Part B)

Requested by Majkee through Flight, relay-X3-tests decision blocks 18–19 and
`~/unikuklatrix/nablarva/.dev/session/relay-X3-tests/_bus/51.head.point.md`.
Recorded 2026-12-02 by Oraculum. No build or Houston-card change is released now.

**Trigger:** Nablarva's `docs/test-places.md` is promoted and its head issues a new POINT.
**Owner:** the commissioning head selects the implementation owner on that POINT;
Majkee retains promotion authority. Oraculum holds this recoverable design note.

Given a page, the future script checks (1) every outbound link resolves and
(2) every contract listed in that page's frontmatter links back to the page.
The script reports breaks; a model may propose repairs, never silently change facts
or lock authority. First consumer: `docs/test-places.md`, the eSharp §16 orphan-protection
intent. Proposed package: `germline/programs/<name>/`; name remains unselected.

Houston audit's pointers-resolve step should call the accepted checker, keeping one
mechanical rule. That integration and any stamp re-roll require the later scope;
Houston cards are untouched in POINT 51.

**Overlap inspected:** `~/ia-sync/claude/skills/trace-refs/SKILL.md` traces inbound
references to a target across configured roots, classifies their authority/history,
and walks mechanism chains before relocation/removal. It is a model-led, read-only
judgment procedure with no stored map. Reuse its classifications where applicable;
the proposed deterministic outbound/backlink checker is narrower and should not
duplicate its cross-root judgment pass. Recheck the current skill before building.

The future POINT must settle supported link/frontmatter forms, relative path/anchor
resolution, network scope if any, and whether missing or unknown coverage blocks
promotion. Those are open implementation choices, not permissions granted here.
This note preserves an obligation and its trigger; it is not STATUS or a new live gate.
