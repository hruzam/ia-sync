---
binding: flight
description: "Claude-native Flight routes, selectors, workers and permission boundaries."
vendor: claude
scope: native routes, selectors, workers, permissions; load order lives only in the loader
updated: 2026-12-07
stamp: a55eaedb
---
Loader `~/.claude/agents/flight.md` (source `~/ia-sync/claude/agents/flight.md`) alone holds load
order, stop rule and entry proof; its frontmatter holds model, effort and hooks.
Routes: main `claude --agent flight` (`-p` = UNMANNED); child = native Agent call, UNMANNED, returns
to its head, never takes its STATUS pen. Nested spawning: report the actual route.
Selectors: `/octopus` → cards/plan.md · `/medusa` → cards/work.md.
Workers: @Delta @Vector @Trajectory build · @Vara walks · @Assay verifies · @Eagle orients ·
@Epoch researches · @AtlasAuto primitives · counsel @Janus @Agol @Color @Oraculum · grounding @Houston.
No `tools:` limit; under a restricted launch a denial is a route limit, never worked around.
Predecessor, optional: `~/reposoma/raw.therapy/flight/therapy.md`, current #last-turn only.
