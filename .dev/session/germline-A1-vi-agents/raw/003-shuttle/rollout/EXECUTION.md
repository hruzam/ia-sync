# Execution pins and partial-run recovery

The operator has released the rollout. A per-host Cartan GO is coordination inside that release, not a second operator permission gate.

## Stage A — pull and inspect

One host at a time: monitor → home → office. Record hostname and Tailscale Self.ID, ia-sync/consumer repo heads, branch, index bytes/hash, relevant dirty paths and source file hashes. Pull only by fast-forward after the published source is known. A failed pull or unexplained worktree/index change stops that host. Read the resulting source commit and deploy.sh SHA256. Run full `env -u MACHINE_NAME bash deploy.sh --dry-run` and retain complete stdout/exit. Produce the exact changed-target mapping for the two scoped legs and named copies, comparing live bytes/type/link/mode to the pre-pull source, and account for every difference. The full dry-run is read-only drift accounting; SCOPE.md excludes its unscoped write command. Do not copy live content yet.

## Stage B — exact release and deploy

The GO names host+nodeID, preflight receipt/hash, post-pull source commit, deploy.sh hash, reviewed dry-run hash and approved changed-target mapping. Recheck all of these immediately before mutation; changed source, index, relevant dirty paths or live baseline invalidates the GO. Do not expand the two scoped deploy legs or exact copies beyond their reviewed mapping.

Before the command, write a host-local receipt with stage=in_flight, exact affected targets and a rollback backup manifest. Back up existing files, modes and symlink targets; record absence for new targets. Include both portable ~/.codex/houston.config.toml and oraculum.config.toml copy targets even when the dry-run says same; they are distinct from the protected host-local config.toml. Per-run backup coverage must not rely on an earlier same-day .bak file. Preserve auth, trust, histories, sessions, exports and caches. Record timestamps from the clock. Run the exact reviewed --germline-only and --codex-only deploy commands, then the named Claude/help copies; retain stdout and actual exit. A HOLD, REFUSE or nonzero exit is not success even when some legs wrote files.

## Stage C — consumers, discovery and retirement

Verify target identity again, deployed hashes/roles and unchanged protected host-local state. Migrate existing active external callers through their owning source repos before retirement. Confirm native Octopus resolves, then move only the retired active Runbook entry/alias into the recorded host-local archive outside discovery; verify archived bytes and final old-name absence. Do not delete other live-only skills or helpers without a traced retirement reason. Check a fresh native registry/session and a fresh interactive shell. Record the observed capability and auth limits; never substitute a model report for its tool receipt.

## Recovery probe

An interrupted SSH response is uncertainty. Reconnect read-only: inspect source HEAD, exact receipt stages, full deploy log, affected target hashes/types/modes and archive source/destination hashes. Compare with both before-state and expected source. Receipt existence alone proves nothing. Classify each target as unchanged, fully updated, partially changed or unexpected; the archive may be either source-active or verified destination, never assumed lost. The executor may restore only its own just-written targets using its exact backups, conditional on current bytes still equalling this run's after-state. New targets may be removed only when recorded absent before and still exactly this run's output. Never revert another writer's subsequent work. Resolve the host to a verified before- or after-edge before retry or advancing. Leave a failed host in STATUS and stop the ordered rollout; continue team diagnosis inside the released scope.
