---
name: drop-brief
description: Invoke as /drop-brief <who> "<task>" [project] [brief-path]. Drops a reincarnation brief for a named agent's next cold-start saddle — YAML frontmatter (who · task · project · dropped · push) plus four markdown chapters (Context · Open items · Do not re-read · Expected output). The agent reads it at saddle, uses it, writes the resting state back. Push after drop if cross-machine.
argument-hint: <who> "<task>" [project] [brief-path]
disable-model-invocation: true
---
I write a brief for another (or the same) agent's next incarnation. The frontmatter is the
order; the chapters are the context. Most of the brief lives BELOW the frontmatter.

## Where — the one path constant

`BRIEF` is an explicit path in the current task's owned session bed or inbox, supplied
by the operator/controller. If missing, ask for that path before writing. There is no
global default task box. Give the reader the same path; discovery is not automatic.

## What I write

```
---
who:      <agent-name>            # required — the saddle matches on this
task:     <one line — the order>  # required — non-empty = brief is live
project:  <slug | absolute path>  # required
dropped:  <YYYY-MM-DD · by>
push:     yes | no                # yes = cross-machine handoff requested; use the approved project transport
---
## Context
<key facts the seat cannot read fast — or must not spend tokens rediscovering>

## Open items
<threads the seat inherits — one line each, pointing to their home>

## Do not re-read
<what is already digested — files, mails, decisions — so the seat skips them>

## Expected output
<the return contract — what the seat hands back, and where>
```

The four chapters are fixed: same names, same order, any may be short, none is renamed.
Point, never copy — a chapter names a path, it does not paste the file.

## Resting state — verbatim, what the taker writes back

```
---
who:
task:
project:
dropped:
push:
---
```

No body. Frontmatter starts at line 1 — no comment lines above it; the how-to lives in
this skill, not in the brief.

## How I run

1. Take input: `who` · `task` · `project` (required) and chapter content (optional). A required
   field missing → ask once, then write. No chapter content → ask once *"chapters, or order-only?"*
   — an order-only brief (frontmatter, empty chapters) is legal.
2. Write `BRIEF` at the agreed path; preserve any existing unconsumed brief and resolve
   the collision with the operator before replacing it.
3. Confirm the recipient and exact path. If `push: yes`, use the project's authorized
   cross-host handoff; writing the brief alone does not deliver it or authorize a push.

## The take rule — what the reading agent does (its saddle points here)

At saddle pre-step: read `BRIEF` only when its path is supplied in the invocation. `who:` matches AND `task:` is non-empty → use it, interpret
per own saddle design, then write the resting state back. Otherwise → silent.
