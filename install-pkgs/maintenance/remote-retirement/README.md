# Remote-task box retirement — POINT 80

Majkee decision 41, 2026-12-02 retires the mobile/desktop task box. This is a bounded
migration, not a general hook manager or a deletion policy for all deployments.

```sh
bash deploy.sh --remote-retirement-only --dry-run
bash deploy.sh --remote-retirement-only
```

The mode is mutually exclusive with other deploy scopes. Normal deploys remain
additive. Only home is released by POINT 80; office and monitor are preview-only until
Majkee's further word. A dry run performs no writes, backup creation, Git or network
operations. The caller must separately control host authorization.

`plan.json` names five source→live copies and their allowed pre-change hashes. Matching
current source is a no-op; unknown live drift or symlinks stop the entire preflight.
The two original skill sources live here as historical `.md` files, outside skill
discovery; their hashes guard retirement of installed `.claude` or `.agents` copies.
Unknown skill bytes or extra files stop preflight rather than being erased.

The migration also removes only the retired `additionalDirectories` grant from Claude
settings. All other semantic settings survive, including a known home model difference.
Therefore copied files must match source bytes; settings are verified by the exact
JSON-key change, not by claiming full-file equality. Normal full deploy still follows
its existing whole-settings copy policy; this special migration does not change it.

On home only, remove the known remote-task SessionStart handler by its exact command
SHA-256. Unrelated handlers are preserved; an unfamiliar remote-task hook stops the
plan. Office's Superset hook is unrelated. No runtime hook definition/trust is copied
into portable configuration and no hook executes during this migration.

Before any live change, every affected existing file is backed up and verified under
`~/.local/state/ia-sync/remote-retirement/point80-*/` (0700 directories, 0600 files),
with before/after hashes in `receipt.json`. Source copies and JSON edits use atomic
replacement. Retired skill files are backed up there, then removed from discovery;
only empty skill directories are removed. A second preview must report zero changes.
An I/O error during apply can leave partial progress: stop, consult the printed backup
receipt, and rerun preview; this is not a multi-file transaction or automatic rollback.

`~/.remote` itself and its Git remote are never modified. Inventory/retention is a
separate operator decision. A running session may retain already-loaded skill or hook
state until reload/re-entry; this release verifies disk state, not model forgetting.

Tests:
`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s install-pkgs/maintenance/remote-retirement -p test_deploy.py -v`

The archived netOrchestrating recipe would recreate the old box. Its top-level install
task now refuses installation; historical instructions remain here. No external relay
source or service is changed by this migration.
