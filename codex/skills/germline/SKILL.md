---
name: germline
description: "List installed germline programs from frontmatter or load a named controller. Use $germline [program] or select germline with /skills."
---

# Germline — thin native entry

Shared source: `~/ia-sync/germline/skills/skill.germline.md`.
Hand-maintained runtime loader, not a rendered copy of the method.

Read `~/.germline/skills/skill.germline.md`, quote its stamp, and apply it to the
caller's program name, if supplied. If that method or
`~/.germline/skills/germline/scripts/load.py` is absent, stop and report:
not deployed on this host; run `deploy.sh --germline-only`.

This entry grants no additional authority, selects no model and spawns no subagent.
