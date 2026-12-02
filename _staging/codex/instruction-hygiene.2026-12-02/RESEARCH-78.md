# POINT 78 — research and disposition, 2026-12-02

Authority: relay-X3-tests `_bus/78.head.point.md`, Majkee decision 40.
Researcher: `/root/research_point78`; integration and office inspection: Cartan.
Read-only research preceded the multihost repair. No hooks, remote-task pulls, model
sessions, transport prompts or deployment were executed. CLI reports 0.172.0 on home
and office (office required explicit `~/.local/bin/codex`; default SSH PATH lacked it).

## Primary sources

Checked 2026-12-02 (access date, not claimed publication date):

- [OpenAI CLI reference, coding-agent installation table](https://developers.openai.com/api/reference/cli#use-the-cli-from-a-coding-agent):
  Codex project `.agents/skills/`, user `~/.agents/skills/`; Claude uses `.claude/skills/`.
- [OpenAI hooks guide](https://learn.chatgpt.com/docs/hooks): user hooks at
  `$CODEX_HOME/hooks.json` (default `~/.codex/hooks.json`); event/group/handler schema;
  all three office events are documented. Non-managed definitions need hash-specific
  trust; `/hooks` exposes review. `SessionStart` includes startup, resume, clear,
  compact and fork; its plain stdout supplies developer context.
- Local authority: `SYNC_DISCIPLINE.md` retires `sync.sh` on 2026-07-31; `deploy.sh`
  lines 9–23 resolve host via the registry, lines 240–270 exclude host-local hooks
  and deploy portable skills to `~/.agents/skills/`. `codex/README.md` agrees.

The researcher confirmed home CLI's hooks feature as stable/true and SessionStart
wire names in the installed binary. Current documentation plus static inspection
is not an end-to-end execution/trust test of either installed client.

## Verdicts and repairs

| Item | Verdict and disposition |
|---|---|
| Codex multihost `.Codex` paths | Error. Correct project/user skill homes to `.agents/skills`; config/hooks remain lower-case `.codex`, a separate surface. |
| Both skills' active `sync.sh` explanations | Error. Replace retired payload, deploy-before-sync and obsolete rule-4 explanations with compose-first routes and host-local state ownership. Keep an explicit prohibition on `sync.sh`. |
| Codex live-first/hand-mirror run sequence | Error against SYNC_DISCIPLINE. Edit source, inspect drift/dry run, locally deploy/verify unless explicitly source-only, then commit/authorized push and receiver review/deploy/verify. A local commit alone does not deliver to peers. |
| Home hooks.json | Valid schema and shell syntax; retained unchanged. Intended behavior/trust not established by this audit. |
| Office hooks.json | Valid schema; existing executable Superset target passes `bash -n`; retained unchanged. Delivery and current trust not tested. |
| Twenty home skill entries | Operator-confirmed Codex app property; keep. Ownership metadata corrected; no installer reproduction claimed. |
| 200-line budget | Attribute Majkee's community-opinion research and project-capacity purpose. No independently reviewed community citations or vendor limit claimed. Existing 120 rules unchanged. |

No hook change means **no new hook backup was needed**. The private POINT 75 AGENTS
backup remains recorded in REPAIR.json. Monitor's hook file was previously observed
absent; this task did not create one or modify either peer.

## Home hook: retain, explicit intent question

Observed command checks `~/.remote/OFF`, otherwise attempts a four-second
`git pull --ff-only origin core` in `~/.remote`, then prints `task.md` if its `what:`
field is nonempty. The OFF file is absent. A failed pull does not prevent printing
an existing task file. No matcher limits which SessionStart sources trigger it.
The August 27 journal describes an imported remote-task hook and then-current trust;
it does not establish today's trust or renewed intent. No task body or trust state
was read. Hash: `7748182f2b8a3711daba90e64ce3b5091da8cf86771d7f7cdf01e8408bc61fbc`.

Majkee's remaining choice: keep remote-task intake for all SessionStart sources,
restrict it (for example to startup/resume), or retire it if that workflow is unused.
Use `/hooks` to review actual trust. A syntax-valid hook must not be deleted merely
because its owner/purpose was previously unclassified. Any later edit requires a
private backup and deliberate trust review; this task neither enabled nor disabled it.

## Office hook: retain

Three events (SessionStart, UserPromptSubmit, Stop) run the same Superset notification
script with `SUPERSET_AGENT_ID=codex`. Target `~/.superset/hooks/notify.sh` exists,
mode 0755, accepts stdin and recognizes lifecycle event names. It sends notifications
to the configured Superset service or localhost fallback. Only source and shell syntax
were inspected; no notification was sent and no trust/runtime config changed.

- hooks.json (0644): `d3eee6d9c7dbd9a2daf5df1dded872347603c6ea55518e74000c7db39896bbe8`
- notify.sh: `5aea83278411c96daa7ad2c59944c5a2bfbf00895009005cd6ad6d3c27c09b71`

## Boundaries left visible

The guard does not inspect skill directories; no code exception for the twenty app
skills is needed. ACTIVE-INVENTORY keeps all measured hashes and mtimes, with owner
attribution added. No skill was copied, removed or adopted into portable source.

This repairs specified contradictions, not a full multihost redesign. Claude's pre-existing claim that deploy backs up every
overwrite is too broad (rsync legs do not); it also belongs to that next maintenance
pass. Codex's old
sunset remains expired; Claude's separately recorded November 25 reaffirmation is not
automatically copied to Codex. The Claude twin also retains a stale office-only timer
explanation (current deploy source includes all three hosts); report it for its next
scoped maintenance pass, without changing rollout policy here. No transport authority
was renewed by this repair.

POINT 75 commit `eb1f837` and this repair await separate release authorization. No push,
real deploy, hook execution, instruction compression or 120→200 canon change occurs here.
