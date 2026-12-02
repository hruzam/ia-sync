# Instruction check — deploy preview warning

`deploy.sh --dry-run` (including scoped dry runs) calls `check-instructions.py`.
It only reads files and prints warnings; it does not edit, remove, deploy, invoke a
model, contact another host or create a timer. Findings do not block deployment.
A checker failure prints an incomplete-check warning rather than claiming success.

Standalone:

```sh
python3 install-pkgs/maintenance/check-instructions.py
python3 install-pkgs/maintenance/check-instructions.py --project ~/some-project
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s install-pkgs/maintenance/tests
```

Defaults: this ia-sync checkout, `~/reposoma`, `~/unikuklatrix/nablarva`. `--project`
is repeatable and replaces that list. Missing projects are reported as unchecked.
`--home` and `--repo` allow isolated fixtures; `--limit` defaults to Majkee's revised working ceiling of 200 lines (2026-12-02).
Its basis is Majkee's community-opinion research about six months earlier, rechecked
once or twice in recent months with the same result (relay-X3-tests decision 40,
2026-12-02). His intent is to leave project capacity after the global instruction floor.
This audit has not independently reviewed those community sources; 200 is a working
attention budget, not a vendor context limit or a universally validated threshold. Older global instruction text still says 120; it has not been
rewritten by this guard task. The current operator direction sets this warning threshold;
reconcile the wording in the separately reviewed instruction fold.

## What the warnings mean

- `WARN unmanaged entry`: an instruction entry at home or above a checked repository
  has no inspected ia-sync deploy route. Includes home AGENTS/CLAUDE variants, Codex's
  global override and adjacent instruction locations. It may have a legitimate owner;
  investigate before action. Skill directories are outside this guard; app-owned skills are not unmanaged-entry
  candidates. The deploy-owned globals are `.codex/AGENTS.md` and
  `.claude/CLAUDE.md`. Repository ancestors with a `.git` marker stay project-owned.
- `WARN over budget`: the stated seat/project file set exceeds the configured physical-line ceiling.
  Every counted path and its contribution is printed. Live globals are counted; if a
  source global differs, a separate source-global preview is shown. Project files use
  their current checkout bytes. `COUNT` is a measurement, not an all-clear verdict.
- `WARN incomplete`: a read or supported expansion failed, or an import was outside
  the bounded reader. Never interpret a partial count as a complete context budget.

Codex estimate: first nonempty global override/AGENTS, then one override/AGENTS per
level from nearest `.git` marker to the selected directory; with no marker, that
directory only. Claude estimate: global CLAUDE plus ancestor CLAUDE/local files;
if no project/ancestor CLAUDE files, ancestor AGENTS files instead. Standalone
`@AGENTS.md` / other named instruction imports are expanded to four hops, with cycle
and resolved-path deduplication. No arbitrary document imports are read; they are
flagged. Missing or broken links are visible warnings.

This is **not the native loader**. Runtime configurations, alternate CODEX_HOME,
custom root markers/fallback names, Claude instruction mode/exclusions, inline imports,
managed policies, rules, agent definitions and skills can change actual context.
Comments/code fences still count as physical lines. No runtime configuration, session
history, auth state or transcript is inspected. Check actual loading separately when
qualifying a changed harness. A short signpost file does not make later reads free.

Discovery references checked 2026-12-02:
- [Codex AGENTS guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [Codex 0.172.0 discovery source](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/agents_md.rs)
- [Claude instruction discovery](https://code.claude.com/docs/en/memory)

POINT 75 authorizes this advisory guard and home-root duplicate repair; sibling
retirement and instruction compression remain operator decisions. See the evidence
in `_staging/codex/instruction-hygiene.2026-12-02/`.
