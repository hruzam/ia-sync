---
name: build-thinking
description: "Majkee's vendor-neutral method for examining a build: established patterns, solved problems, open edges and justified invention."
stamp: d781608a
---

# Build thinking

Majkee's shared method for thinking about builds, across projects and runtimes.
Use it before planning a build, when adding a component or contract, when a failure
surprises you, and before automating something a human currently approves. Scale the
research to the decision; reuse relevant evidence and identify what needs checking.

## The four questions

1. **What is this called outside our project?**
   Strip away local vocabulary and name the conventional pattern, such as a state
   machine, request–reply or a work queue. Conventional names make established work
   searchable for people and agents. Describe the underlying problem before choosing
   a tool or treating a domain label as the answer.

2. **What is already solved?**
   Find established practice, documented failure modes and typical defaults for that
   pattern. Check their assumptions against our constraints. Borrow existing solutions
   and lessons where they fit.

3. **What is still open, and who has hit it?**
   Look beyond recommended solutions to practitioners' complaints and workarounds.
   Where do users, developers and operators still struggle? Who encountered the issue,
   under which conditions, and what did they try? Keep reported experience distinct
   from verified results and our own hypotheses.

4. **What is genuinely ours?**
   Identify what has no established answer, or why established answers fail our
   constraints. Concentrate invention there. Departures from established practice
   should carry an explicit reason and supporting evidence; uncertainty should name
   the test or research needed to resolve it.

Then decide. Proposals carry their reasons; the responsible owner may amend or veto
them. Record the decision and the rejected alternative with its reason in the project's
appropriate decision record. This method does not grant approval or change ownership.

## One research request for any scope

```text
SCOPE:   <component, contract, or decision>
CONTEXT: <what we are building and the constraints that matter>

1. CONVENTIONAL NAME: Which established patterns or terms describe this? Give 2–3 where useful.
2. SOLVED: For each, the standard practice, known failure modes and typical defaults.
   Cite sources and state the assumptions under which they apply.
3. OPEN EDGES: What do practitioners still complain about or work around?
   Consider users, developers and operations as relevant. Who hit it, and what did they do?
4. OFF-MAP: Which parts have no established answer, or do not fit existing answers, and why?

OUTPUT: (a) requirements to adopt · (b) risks to test · (c) questions only we can answer
Mark observed facts, source claims, inferences and unresolved uncertainty distinctly.
```

Run the inquiry yourself or delegate within the current task's authority. Adapt scope
and depth while retaining the four questions. A research result is evidence for a
proposal; it does not by itself authorize implementation.

## Design lenses — questions, not universal architecture rules

- **Mechanism, policy and observation:** which responsibilities differ, and where must
  their boundaries be explicit?
- **Effects and writes:** who can cause each consequential effect? Would one controlled
  write path help, or are multiple paths justified with clear coordination and ownership?
- **Freshness and history:** what must be current at the moment of a decision? Does the
  needed history require events, snapshots or both, and what would each fail to preserve?
- **Definitions and liveness:** are we distinguishing what may exist from what exists
  now, and what evidence establishes the latter?
- **Control:** are commands and their effects explicit? Could ordinary content be
  mistaken for control, and how is that ambiguity prevented?
- **Naming:** which conventional terms make interfaces and code understandable outside
  this project, and where does project-specific language still help?
- **Behavior:** which claims require measurement? For model-dependent behavior, what
  structure, observations and tests justify the proposed use and its limits?
- **Scope:** does this concern belong to another layer or owner? If deferred, where is
  its disposition and return condition recorded so it is not lost?

Choose the relevant lenses and explain their application. They do not prescribe a
particular runtime, storage model, topology or agent framework.

## Maintenance

Author at `~/ia-sync/germline/skills/skill.build-thinking.md`; deploy to
`~/.germline/skills/skill.build-thinking.md` through ia-sync. Global runtime instructions
point here; project examples and decisions remain with their projects. Regenerate the
stamp on every edit. Source presence does not establish installation or reader uptake.
