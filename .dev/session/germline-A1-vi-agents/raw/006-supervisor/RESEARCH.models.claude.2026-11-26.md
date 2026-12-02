# RESEARCH — Claude main-seat model + effort (executive / bridge seat)
Date: 2026-11-26 · Author: @Epoch · Scope: default radar + operator question (no project contract read)
Verification: items marked LIVE were fetched this run; items marked SECONDARY are third-party blogs.
`claude --help` was NOT run (this seat had no Bash tool). Local CLI 2.1.332 is taken from the brief.

## Recommendation
**`sonnet` (Sonnet 5.5, `claude-sonnet-5-5`) at `high` effort. Runner-up: Opus 5.5 (`opus`) at `medium`.**
Not Haiku (see table). Fable is out of budget and unnecessary for this workload.
Caveat: "Sonnet-high ~ gpt-6.2-sol medium" is a price match only. No primary capability evidence exists for the pairing.

## Findings
| # | Finding | Source (date) | Conf |
|---|---|---|---|
| 1 | Current lineup, API ids = aliases (dateless, pinned): `claude-fable-5-2`, `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`. All 1M context, 128K max output, adaptive thinking. Older Opus 5/4.x and Sonnet 5/4.6 still listed. Mythos 5.2 is limited-access. | platform.claude.com/docs/en/models/overview (LIVE 2026-11-26) | H |
| 1b | CC aliases: `sonnet`=latest Sonnet, `opus`=latest Opus, `haiku`, `fable`, `best`=opus, `sonnet[1m]`, `opus[1m]`, `opusplan`. On the Anthropic API they resolve to Sonnet 5.5 / Opus 5.5 / Haiku 5.5. Other providers resolve to older versions (Foundry: Opus 4.6, Sonnet 4.5). | code.claude.com/docs/en/model-config (LIVE 2026-11-26) | H |
| 1c | Effort levels in CC: `low, medium, high, xhigh, max` for Fable, Opus 5.5, Sonnet 5.5, Haiku 5.5. Opus/Sonnet 4.6 lack `xhigh`. Unsupported level falls back to the highest supported at or below. **Claude Code default is `medium`** for Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5. | model-config (LIVE 2026-11-26) | H |
| 1d | Effort precedence: env `CLAUDE_CODE_EFFORT_LEVEL` > in-session `/effort`/picker > `--effort` > settings (`effortLevel` / per-model `modelSettings`) > model default. Model precedence: `/model` > `--model` > `ANTHROPIC_MODEL` > settings `model` > `ANTHROPIC_DEFAULT_MODEL`. | model-config (LIVE 2026-11-26) | H |
| 1e | The API-page "default effort" row differs from CC: Sonnet 5.5 = high and Opus 5.5 = medium on the API. CC sets medium for both. Sources agree once you separate API from CC. | models/overview vs model-config (LIVE) | H |
| 2 | Price per MTok (input / output / cache read): Haiku 5.5 $0.10/$0.50/$0.01 (prompts <=100K; above 100K $0.50/$2.50/$0.05). Sonnet 5.5 $2/$10/$0.10. Opus 5.5 $4/$20/$0.20. Fable 5.2 $8/$40/$0.20. 5m cache write = 1.25x input. Opus/Sonnet 5.5 cache hits are 0.05x input. | platform.claude.com/docs/en/about-claude/pricing (LIVE 2026-11-26) | H |
| 2b | Rough cost, ESTIMATE, not measured. Assumptions: 60K cached context, 3K new input, 2K output incl. thinking, per turn. Output dominates. Per 100 turns: Haiku ~$0.2, **Sonnet ~$3.4**, Opus ~$6.7, Fable ~$12. Opus is ~2x Sonnet at equal token counts. Real gap depends on tokens emitted per turn at each effort. High effort emits more thinking than medium, which narrows Opus-medium vs Sonnet-high. A Haiku long session crosses the 100K-prompt price step (~5x). | computed from the pricing page | L-M |
| 2c | New tokenizer (4.7+) yields ~30% more tokens for the same text. This applies equally to all 5.x models. | pricing page (LIVE) | H |
| 3 | Terminal-Bench 4.0, Anthropic-reported at the Sonnet 5.5 launch (2026-09-28): Sonnet 5.5 70.6% (effort not stated); Opus 5.5 66.4% at xhigh. OSWorld 2.1 partial: Sonnet 80.1 / Opus 81.8. Anthropic says Opus "remains clearly stronger at complex, open-ended work". Anthropic page was 403 on direct fetch; figures come via two relays that agree. | mixed-news.com (2026-09-28 launch); anthropic.com/news/claude-sonnet-5-5 | M |
| 3b | Opus 5.5 TB 4.0 by effort (low/med/high/xhigh/max): 38.5 / 57.6 / 64.2 / 66.4 / 64.8, with $/task 1.29 / 2.94 / 3.88 / 7.35 / 11.24. One source also gives Sonnet 5.5 at medium = 28.8%. Artificial Analysis independent: Sonnet 63.6 vs Opus 59.6. SWE-Bench Pro: Sonnet 81.3 vs Opus 89.9. These come from search snippets of system-card summaries, not read in full. | search results on mixed-news / apidog / levelup (SECONDARY, 2026-11-26) | L-M |
| 3c | Haiku 5.5: TB 4.0 39.2% (one source). It was announced as "coming weeks" on 2026-09-28 and is now live per the docs. No tau-bench, no SWE-bench for Haiku found. | secondary | L |
| 3d | Vendor tool-use claims for Sonnet 5.5 (all vendor-reported): batches tool calls (fewer steps, up to 30% cheaper per task than Sonnet 5); one customer reports "fewest failed tool calls of any model we compared". | via mixed-news launch summary | L |
| 3e | GPT-6.2 Sol: released 2026-11-17. Sol $2/$10 per MTok = same price as Sonnet 5.5. GPT-5.6 Terra $2/$12. Aggregator indices: Sol agents 40.0 vs Terra 34.0. **No Terminal-Bench / SWE-bench / tau for Sol found, and no source named `gpt-6.1-terra` as a standalone SKU.** Only a TB 4.0 self-report was found for the Terra/Sol 6.1 line: Terra 50.3 vs Sol 55.9. | llm-stats.com compare page (2026-11-26, aggregator); search snippet | L |
| 3f | Pairing verdict: **price parity is confirmed (Sonnet 5.5 = Sol, $2/$10). Capability parity is NOT established.** The TB 4.0 numbers in 3/3e come from different harnesses and effort settings. Do not claim equal. Check OpenAI primary docs for Sol before relying on this. | — | M |

## Community / third-party opinion (NOT primary; kept separate)
- Search surfaced no Reddit or HN threads. The only "community" signal is blog posts (thenewstack, claudefa.st, kingy.ai, codersera, howaiworks, emergent.sh, tech-now.io). Mostly vendor-benchmark restatements. Treat as weak.
- Consensus advice: Sonnet 5.5 as the default coding model, Opus 5.5 when a task is long, ambiguous or costly to get wrong.
- One blog argues that in long CC sessions dominated by cached re-reads, the Sonnet/Opus cost gap is well under 2x. Plausible, but this is analysis, not measurement.
- Several sources say Sonnet does as well or better at xhigh than at max. One says max triggers over-action (more code-review subagent splits). That is relevant to the "don't over-act" requirement: avoid `max`.
- Small-sample caveat: one source's comparison used 13 cases.
- No source tests the "many short bridge turns, file-contract discipline" workload.

## Item 5 — does frontmatter `model:` / `effort:` apply with `claude --agent <name>` (main session)?
Source: code.claude.com/docs/en/sub-agents (LIVE 2026-11-26), confidence H for what is quoted, then gaps.
- **model: YES.** "Pass `--agent <name>` to start a session where the main thread itself takes on that subagent's tool restrictions and model." On resume, CC "restores the agent's tool restrictions and model".
- **effort: NOT DOCUMENTED for main session.** The frontmatter row reads: "Effort level when this subagent is active. Overrides the session effort level, but not `CLAUDE_CODE_EFFORT_LEVEL`." The "Run the whole session" section names only tools and model. The docs make no explicit main-session claim. Reading it as applying is plausible but unproven.
- Explicit main-session statements elsewhere on the page: frontmatter `hooks` and `mcpServers` DO apply; `initialPrompt` is main-session only; `omitClaudeMd` ignored; **`autoCompactWindow` has NO effect with `--agent` or the `agent` setting** (use the session-level setting). The agent's system prompt replaces the default CC prompt; CLAUDE.md still loads.
- Unknown: whether the agent's `model:` beats an explicit `--model` flag at launch. The model-config precedence list does not mention agents.
- Practical action: do not rely on frontmatter effort for the main seat. Set it where precedence is documented: `--effort high`, or `effortLevel` / `modelSettings` in settings. Then confirm with `/effort` in a fresh session. A set `CLAUDE_CODE_EFFORT_LEVEL` overrides everything, so check the env.

## Open uncertainty
1. Sonnet 5.5 effort sweep (low/med/high/xhigh) on terminal-style tasks is not in any primary source I could read. The 70.6% has no stated effort. The 28.8%-at-medium figure is secondary only.
2. Whether `high` beats `medium` for the discipline-heavy bridge workload is untested. It is a judgment from the benchmark curve (effort helps agentic tasks) plus the cost step. If cost bites, trial `medium`, but the secondary medium figure for Sonnet is low.
3. gpt-6.2-sol / gpt-6.1-terra: no primary benchmarks and no OpenAI page read this run. `gpt-6.1-terra` was not confirmed as an existing SKU (found GPT-5.6 Terra and 6.1 Sol/Terra).
4. Token-per-turn cost is an estimate. Measure with `/cost` over one real session before binding.
5. Haiku 5.5 reliability on file contracts and tool discipline: no evidence found. Its 100K price step and 39% TB make it a poor main-seat choice, though it is fine for a leaf subagent.
6. Effort frontmatter on `--agent` main: verify empirically (see item 5).

Sections to refresh: [1c effort defaults, 2 pricing, 3/3e benchmarks and GPT parity, item 5 effort-on-main, model-config precedence]
