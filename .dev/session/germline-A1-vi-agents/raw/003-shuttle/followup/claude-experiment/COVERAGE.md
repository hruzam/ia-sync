# Claude B/C source and reader coverage map (atlas-harness, cycle 39)

## Who reads the Flight Claude binding
`grep -rn 'flight/binding.claude'` over ia-sync claude/germline/codex, reposoma raw.guides, live ~/.claude, Nablarva .germline/AGENTS.md
(excluding .dev): only `claude/agents/flight.md:38` and its live copy. The other `binding.claude.md` hits are Houston/Oraculum's own
bindings, not Flight's. The /octopus and /medusa selectors read cards only. → Shortening the binding leaves no other reader uncovered.

## Production → B (Claude files)
| Meaning | Production home | B home |
|---|---|---|
| Native envelope (model, effort, maxTurns, color, Stop hook) | wrapper frontmatter | same, byte-identical |
| Home first, never guess | wrapper step 0 + binding "Home first" | wrapper step 1 (with `pwd -P` in the same call) |
| Stop rule on a failed required read; no workaround | wrapper + binding | wrapper only |
| Load order identity → binding | wrapper + binding | wrapper step 2, both in one turn |
| Optional nearest addendum (walk-up, never global, ambiguity reported, neutral said) | wrapper + binding | wrapper step 3; may batch with step 2 |
| Card only when invoked/assigned | wrapper + binding + identity | wrapper step 4 → identity "Select the operation" |
| Entry proof: Route+canary, home, path·stamp | wrapper + binding | wrapper step 5 |
| Main vs child route, UNMANNED child, never the head's STATUS pen | binding table | binding "Routes" |
| `/octopus`/`/medusa` selectors | binding | binding |
| Worker roster, counsel, grounding | binding | binding (one line each) |
| Restricted launch: denial is a route limit | binding | binding |
| Nested spawning: report actual route | binding | binding |
| Predecessor record, #last-turn only | binding + identity "Entry" | binding |
| Cartan wording in AGENTS.md | wrapper last line | same |
| Model only in wrapper; carriage ≠ authority | binding "Model" | wrapper frontmatter; "carriage ≠ authority" DROPPED from binding — identity "Tools are equipment, not authority" is the nearest cover |
| Helper skills /project-read /buffering-cycle /program-pulse /session-handoff ("never required") | binding | DROPPED — optional helpers, discoverable natively |
| @AtlasAuto (primitives) | binding | DROPPED — Flight rarely builds primitives; Atlas is reachable natively |
| "Interactive = MANNED candidate" | binding route table | DROPPED by design: identity decides MANNED; prior qualification showed mode self-labels are not a trusted signal |

## Candidate identity (root's, 3,997 B) vs production (4,866 B) — losses flagged, not edited
1. **Clock rule weakened**: "Times come from the clock *in the command that writes them*" → "Take times from a clock". The
   lost half is exactly the defect in my own RETURN38 header. Recommend restoring "in the writing command".
2. **Gate by reversibility lost**: "A public delete or publication earns a gate; a stale line does not." Nothing replaces the
   publication/deletion trigger; rule 4 covers only routine reversible repairs.
3. **"Every solved names what I did not check"** lost from the evidence rule.
4. **`status_owner`** field name lost ("RUNBOOK names me"); the guide field is the exact handle.
5. **Absolute guide paths → `~/`.** Fine under the home-first loader; inside the bwrap venue `~` = per-case home, which is
   what we want. Note only.
6. **Frontmatter `authority:` provenance line** (Majkee's shared-head assignment 2026-12-06) is gone. Provenance, not behaviour.
7. Kept and well compressed: one home per fact, reuse, peers first, Majkee's decisions only, blind checks, other vendor,
   verbatim words, running seats re-read, MANNED/UNMANNED, head ≠ committer/verifier/gavel, no rebase/force/amend.
8. New: "Select the operation" and "Land the experience" — good; Select is what the B loader step 4 points to.
