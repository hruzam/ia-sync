# POINT 80 — home release, 2026-12-02

Authority: relay-X3-tests POINT 80, Majkee decision 41.

Pushed after `git pull --no-rebase --ff-only origin main`:
`eb1f837` (guard), `cc59dfd` (researched corrections), `301054f` (200 rule),
`d5a8936` (remote-task retirement). Push succeeded: `c659aae..d5a8936 main -> main`.
No rebase, amend or force. These receipts are a subsequent documentation commit.

Home used `bash deploy.sh --remote-retirement-only`: exit 0, nine scoped changes;
a second dry run reports zero. The guard works from the source checkout during every
deploy preview, so has no separate live installation. The multihost entries likewise
are project-local source skills, delivered by the pushed checkout rather than copied
to global skill directories.

## What changed

- Claude global combined-line rule: 120 → 200; no instruction compression.
- `remote-read` and `remote-write`: original sources moved to the deploy-inert
  `install-pkgs/maintenance/remote-retirement/` history. Exact installed copies are
  privately backed up, then removed from `.claude/skills` discovery. Codex copies absent.
- Claude settings: removed the remote directory grant only. Its existing live `model`
  preference survives. Five copied targets match their source bytes; the settings
  verification instead proves the exact authorized JSON change. Full-file equality
  is deliberately not claimed for settings.
- `drop-brief`, Atlas and Eagle: explicit supplied brief paths, no implicit global box.
- `temple-project-surface.zsh`: generic explicit-task-brief help wording.
- `rc-launch`: unchanged; `.remote-control` is a different registry key.
- `zsh/AGENTS.md`: unchanged; recovery from `.remote/.shared` is dated history.
- Old netOrchestrating install recipe: archived and gated off, so it cannot direct a
  new installation into the retired box. Maintenance PAD/journal/archive references
  remain historical evidence. No external relay implementation or service changed.

## Home hook and backup

The new explicit deploy scope performs a guarded migration; ordinary deploy retains
its additive behavior and does not become a general hooks deployer. Only the exact
known home SessionStart command is removable; unexpected commands or host drift HOLD.
Unrelated settings/handlers remain. No hook executes or gets newly trusted.

Private backup root:
`/home/hruzam/.local/state/ia-sync/remote-retirement/point80-9qs2hh48/`

Hook preimage: `.codex/hooks.json` under that root, SHA-256
`7748182f2b8a3711daba90e64ce3b5091da8cf86771d7f7cdf01e8408bc61fbc`.
Directories 0700, files 0600; receipt.json gives all nine before/after hashes.
Installed hook file now contains an empty hooks map. A running session may retain
already-loaded content until refresh; this is disk-state proof, not model forgetting.

## Preserved data

`~/.remote` contains 31 non-Git files, 218129 bytes. Names, sizes and hashes are kept
host-local in `~/.local/state/ia-sync/remote-retirement-inventory/point80-before.json`;
the bus return supplies the full names/sizes list. No file body was read as task input.
All data hashes and Git config match afterward. The worktree is clean; sole local
branch core and the freshly queried origin/core both point to
`a41e8aebca98c281c2d921991b59326974574d97`. No unpushed commit on that branch.
Ignored historical files still need custody if Majkee later archives/deletes the folder;
clean Git does not establish that every file is tracked. No folder or Git remote removed.

## Verification

- Seven isolated migration tests: dry-run nonmutation, backup recovery, idempotence,
  unknown skill/extra data refusal, symlink refusal, exact hook selection, unrelated
  handler preservation, and stale-plan refusal.
- Twelve existing instruction-guard tests pass; bash/zsh syntax and diff checks pass.
- Claude skill YAML parses with unchanged native keys. The Codex-only validator rejects
  its pre-existing Claude keys; it is not the appropriate validator for this entry.
- All five copies byte-identical; settings exact-key change; all nine backups verified.
- Fresh PTY `zsh -ic` confirms home, loaded project-help function and changed help text.
  Initial non-PTY check produced terminal warnings, resolved by the PTY run.
- Home guard: Codex ia-sync 313/200; Claude ia-sync 232/200. Warnings remain expected;
  choosing 200 did not shorten the instructions. No fresh agent behavior trial claimed.

## Office and monitor — previews only

Exact released source was extracted to temporary snapshots, dry-run over SSH, then
removed. No live write or checkout update. Counts reference the snapshot's project
instructions with each host's actual globals; they are source-preview counts.

Both return exit 3/HOLD on `.claude/CLAUDE.md` (33-line pre-build-thinking version,
exact hash of `618ec58^:claude/CLAUDE.md`). Monitor additionally has Atlas from source
commit `fcee387d104edf9fff7c28ba337a402a1da83035`. Neither is labelled corruption.

| Target | Office | Monitor |
|---|---|---|
| Claude global | HOLD older source | HOLD older source |
| drop-brief | would update | would update |
| Atlas | would update | HOLD older source |
| Eagle | would update | would update |
| project help | would update | would update |
| remote directory grant | would remove | would remove |
| two Claude remote skills | would archive both | would archive both |
| Codex remote skills | absent | absent |
| Codex hooks | Superset retained | absent |

Peer next step requires Majkee's deployment word and reconciliation of those old
baselines/shared-method prerequisites. Do not bypass the hold or run a broad deployment
to conceal it. Raw evidence: PREVIEW-80-office.json, PREVIEW-80-monitor.json. Home
preview/apply/after logs and CHECKS-80.json record the completed home work.
