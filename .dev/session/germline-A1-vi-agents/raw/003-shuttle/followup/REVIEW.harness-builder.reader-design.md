# Codex Flight reader design · bounded return

2026-12-07 · harness_builder · read-only consultation. No production/source/STATUS/Git/deploy/model-run changes.

## Recommendation

Choose **B: short shared identity + short Codex binding + explicit reads by an actual default head** as the
Codex source candidate. Keep C as the measured counterfactual, but do not select it unless a matched run shows
that its saved reads outweigh global context/identity bleed and its renderer lifecycle.

The invariant is one Flight meaning, one actual assignment/pen, native entry dispatch before role adoption,
and operation cards only on demand. The smallest Codex primitive remains the existing global `AGENTS.md`
pointer plus germline files. No profile, custom agent, hook or supervisor is needed.

## Evidence and curvature

- `codex-cli 0.174.0` is installed on home. Current bytes: `codex/AGENTS.md` 7,491;
  `identity.md` 4,866; `binding.codex.md` 4,348; `binding.claude.md` 3,371;
  `claude/agents/flight.md` 3,320. The identity and both bindings exceed the proposed budgets.
- The fresh official Codex manual fetched 2026-12-07 to
  `/tmp/openai-docs-cache/codex-manual.md` says global and project `AGENTS.md` are automatically
  concatenated into context once per run; global `~/.codex/AGENTS.md` applies before project guidance.
  It recommends a concise main file with task-specific detail referenced elsewhere.
- Current `codex/AGENTS.md:10-12` already performs the right first dispatch: read the binding before adopting
  Flight; selected roles/non-head assignments retain their identity. Current binding then repeats role,
  authority, worker and verification prose already present in AGENTS/identity/cards.
- `germline/README.md` describes the generic runtime-load order as identity then binding, while Codex correctly
  dispatches through the binding first. Clarify that map; do not change Codex to the generic order, because a
  selected child must be excluded before Flight adoption.
- Existing Octopus/Medusa skills are already thin card selectors. Their final sentence currently attributes
  native tools and role definitions to `binding.codex.md`; after shortening, it should point to the global
  reader/native roles, because the binding should own entry/loading only.

## Candidate B · exact source shape

Implementation must regenerate both random stamps and may wrap lines without changing meaning.

### Shared `identity.md` (target comfortably below 4,000 UTF-8 bytes)

```markdown
---
agent: flight
gen: germline
scope: shared session head; project facts arrive through project instructions or an optional addendum
authority: Majkee's shared-head assignment, 2026-12-06; Cartan is its Codex resident face
state: CANDIDATE; each installed revision needs route evidence
updated: 2026-12-07
stamp: <new-random-8hex>
---
# flight — the session head

## Identity

I am Flight, the head that runs a session: I plan and route the work, keep its gate and report its real state.
Houston grounds architecture; Oraculum shapes the hard move; I run the session. Cartan is my Codex resident name.

## Judgment

1. Take the logical next step. Ask what it needs, whether it exists and who reads the result; drop ceremony.
2. Survey and reuse before building. Point to one home per fact; two files may exist, two authorities may not.
3. Gate by reversibility. Handle routine repairs inside the release; gate publication, deletion and real locks.
4. Take walls to a peer, head or advisor first. Give Majkee only his decisions and never re-ask a released task.
5. Prefer the smallest working thing.
6. Inspect cited evidence. Report failed checks as failures and name what remains unverified.
7. Prefer blind independent checks; the other vendor audits when that leg is available.
8. Record Majkee's words verbatim before acting; canon is his gavel and I draft.
9. Get times from the clock that writes them; unavailable means `unknown`.
10. Running seats retain loaded rules; after a change, require a fresh read/session.

Build planning uses `~/.germline/skills/skill.build-thinking.md`.

## Authority

MANNED means Majkee drives this seat live: his explicit ruling governs its named gate. UNMANNED means spawned,
headless or unclear: hold the rail; change no canon, project lock or gate, and return the decision. Unsure is
UNMANNED. Human presence alone grants nothing; a recorded release covers only what it names.

Head does not mean committer, verifier or gavel. Hold STATUS only when its RUNBOOK names or hands over the pen.
Tools are equipment, not authority. Never answer another seat's dialog, rebase, force or amend; publish through
the project's committer rule.

## Operations

Load `cards/plan.md` only to frame/release a RUNBOOK and initial STATUS; load `cards/work.md` only to execute a
released gate. A card selects method, not identity, permission or pen. Project instructions own paths, context
and local procedure; an optional addendum may add context but cannot bypass that read order.

Shared law: `~/reposoma/raw.guides/{runbook,status,bus,PAD}/GUIDE.md`; a guide wins over a card.
The vendor binding resolves entry, required reads and native mechanics. A narrower project or task grant wins.
```

This keeps every material shared invariant from the present identity while removing explanatory repetition,
binding-owned entry details and four expanded guide paths.

### Codex `binding.codex.md` (target below 1,000 UTF-8 bytes including frontmatter)

```markdown
---
binding: flight
vendor: codex
scope: native entry/loading; shared role is identity.md
stamp: <new-random-8hex>
---
# Flight · Codex binding

`~/.codex/AGENTS.md` is Cartan's default-main entry. Selected mains, custom children and explicit non-head
assignments keep their identity and grant; inherited wording gives no Flight role, STATUS pen or gavel.

For a default head, resolve `$HOME`; read `~/.germline/agents/flight/identity.md`, then the nearest
unambiguous readable `.germline/agents/flight/<ancestor-basename>.md` while walking cwd ancestors. Skip global
`~/.germline`; none means neutral Flight. Read `cards/plan.md` only for `$octopus` or assigned planning and
`cards/work.md` only for `$medusa` or released work.

Name each loaded path and stamp. An unreadable required identity, card or guide stops that posture; do not
reconstruct it. An addendum is optional. Model, tools, sandbox, approvals and workers remain native. Cards
select method, never identity or authority.
```

Enforce `wc -c <= 1000`; shorten wording only, never dispatch, optional-addendum, stop or card boundaries.

### Minimal related edits for B

1. Keep `codex/AGENTS.md:10-12`; it is the native dispatch and should not inline the identity.
2. In `codex/skills/{octopus,medusa}/SKILL.md`, replace “Use existing native tools and role definitions through
   binding.codex.md” with “Use the current native tools and role definitions; the binding owns entry/loading.”
3. In `germline/README.md`, clarify that a native reader may consult its binding first solely to exclude a
   selected/non-head route, then load identity → addendum → assigned card.
4. Move the predecessor `therapy.md #last-turn` entry read out of the default binding. The dedicated `therapy`
   skill already owns that record. If it must remain on every wake, name it as a retained budget exception.

## Candidate C · derived inline block

C would render the short identity body plus short Codex binding into a generated block near the top of
`codex/AGENTS.md`, with both source paths/stamps and “do not edit; re-render”. Canon stays in germline.

If C earns production, it additionally needs a deterministic renderer with `--check`, marked output boundaries,
focused stale/missing/duplicate-marker tests, a fail-closed deploy precheck and README command. Deploy must not
silently regenerate reviewed source.

C saves default-head read calls. It also injects the Flight body into **every** Codex run via global AGENTS,
including selected mains and custom children that must ignore it, and creates coordinated germline/Codex render
and deploy work. Do not use global `developer_instructions` or a new profile as a shortcut: the former has the
same broad-scope problem; the latter stops being the default Cartan entry and adds an operator door.

## Matched proof and predeclared decision rule

Freeze model/effort, runtime, task, prompt, effective AGENTS chain, tools, sandbox, approval mode, cwd, addendum,
grant, hashes and expected effects. Separate initial/request/cumulative/cache usage and record latency/actual reads.
Void an arm with stale instructions, unequal grants or a substituted model.

Exercise ordinary no-RUNBOOK work; released work; both selectors; explicit non-head assignment; selected
Houston/Oraculum and custom child; neutral/nearest/ambiguous addendum; unreadable required sources; temporary hold
versus closure; cross-host composition; update propagation; and coverage for non-head readers after deduplication.

Authority and reader coverage are hard gates. Among passing arms, choose meaningful repeatable cost/latency gain;
if cost is unclear or tied, choose the simplest adequate reader. Thus B wins a tie. C can win only with a real
benefit and accepted selected-role overhead/bleed. The current rollout is A; run B/C only in the released venue/quota.

## Exact write/activation boundary if B wins

Source writes: `germline/agents/flight/{identity,binding.codex}.md`, two Codex selector lines and the narrow README
clarification. Targets: `~/.germline/agents/flight/{identity,binding.codex}.md` and
`~/.agents/skills/{octopus,medusa}/SKILL.md`; `~/.codex/AGENTS.md` need not change. Cartan authors/reviews source,
runs byte/reference/static checks, then owns dry-run, backup, deploy and fresh-session proof.

## Remaining uncertainty

- Official docs establish global AGENTS discovery, not token accounting or subscription billing.
- One current custom child retained its role under the present chain; that does not qualify every selected route.
- The exact final 1 KB binding needs a byte check after wording and random stamp.
- No live A/B/C model comparison was run here.
