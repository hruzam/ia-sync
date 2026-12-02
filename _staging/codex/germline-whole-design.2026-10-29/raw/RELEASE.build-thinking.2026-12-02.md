# Build-thinking release — home, 2026-12-02

Majkee explicitly authorized deploy + Git push via a cheaper Luna subagent.
Delegate: /root/luna_build_thinking_release, requested gpt-6-luna / medium.

- `git pull --no-rebase --ff-only origin main` succeeded/current before push.
- Pushed prepared commits 618ec58 and 07127c1; remote main confirmed at
  07127c171ea31635eab9c1691702f5ba83715e3c.
- Full dry run revealed an unrelated Claude settings.json model difference;
  full deploy was not run and that live setting was preserved.
- Fresh germline-only and Codex-only dry runs and real deploys succeeded.
- Claude CLAUDE.md alone deployed through the existing backup_live/copy_file helpers,
  extracted unchanged from deploy.sh into a temporary snippet, previewed with DRY=1,
  then applied with DRY=0 and checked for holds/byte equality. This was a bounded
  reuse of the deploy helper, not a new CLI flag or source/script modification.
- Method and both global instruction files are mode 0644 and byte-identical to source.
  Installed method stamp: d781608a.
- Germline deployment marker: `deployed 2026-12-02T04:54:28+01:00 from /home/hruzam/ia-sync (07127c1)`.
- Parent independently checked all three source/live comparisons, mode, marker,
  exact helper extraction and hashes of preserved Claude settings, home-root AGENTS,
  and the archived mail. The pre-existing inbox deletion remains unstaged/uncommitted.
- Luna's final presence mark 949fa03ea9d12ed002f74daf51964196 was detached exactly.
  The initial plain rb-mark invocation was unavailable; parent supplied the repository
  source-function route, then scoped deployment used a valid mark.

No other host deployment or fresh-session behavioral trial. Installed bytes are proved;
reader uptake/behavior is not claimed. Current session received refreshed global
instructions, which is not an independent fresh-reader qualification.

Detailed command narrative and hashes: /tmp/build-thinking-release-2026-12-02/receipt.txt
(host-local temporary evidence). This record preserves the consequential release result.
