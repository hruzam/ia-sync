# Flight deployment helper — preparation return

Prepared only `/tmp/cartan-head-deploy/` and this return file. No SSH, Git mutation,
model run, deployment, source edit, or host-local preflight was executed.

`flight_deploy.py` implements a minimal host-local two-phase tool. Its preflight requires a
clean supplied source at the exact published commit, exact seven-file delta from
`fd0c91ece1d4d182266a843d2b696301eb1879ce`, hostname plus Tailscale Self.ID match, fourteen
old-source/live target hashes, protected Claude/Codex state hashes, `0600` Oraculum profile,
and retired Runbook absence. It records and checks only scoped germline/Codex dry-runs.

Its apply phase repeats those checks, writes an in-flight receipt, saves a mode-preserving
`0600` tar of the affected rsync trees, Codex AGENTS/profiles plus same-day backups, marker and
Claude Flight loader, then runs only `--germline-only`, `--codex-only`, and the one manual
Claude Flight copy. It verifies all fourteen current-source hashes, protected state, mode and
Runbook absence before marking its receipt verified. Both Codex profile hashes are also checked
before and after their `copy_file` deploy path, with Oraculum required to stay mode `0600`.

Host order remains monitor → home → office. The operator/root must separately publish and
fast-forward-pull the source. On home, use `/tmp/cartan-flight-integration.l4xhnl3_/work`; never
use the dirty `~/ia-sync` main at `b08d995`.

Exact commands and caveats are in `README.md`. The tool has not been run against a host.

Revision: `flight_deploy.py` SHA-256 is
`02be48ca3bddba81ffb14a9b330df22520ed5b27468a725b0b3ad919126925f5`.
The source-delta gate permits the seven runtime files plus only the named Flight bed records,
raw `003-shuttle` evidence, journal/head note and addressed ACTION-FIRST cards. Any other path
refuses. The selected Claude loader remains pinned at 3280 bytes and SHA-256
`409f4846934a711ef363b0d0eefce0075ef780baeb086acf821fac8e0c2e596f`.

The dry-run parser rejects unexpected rsync or `copy_file` UPDATE/CREATE lines. Existing same-day
Codex `.bak-<date>` files are hash/mode preserved; absent ones may be created by `deploy.sh` and are
recorded. Protected settings/config hashes are checked before and after. The apply path restores
Oraculum profile mode to `0600` only if the scoped Codex deploy changed it, then verifies its hash
and mode. `~/.local/state/ia-sync/germline.deployed` is backed up by that exact marker path.

Known limitation: compilation and static manifest checks passed, but no host source/preflight/dry-run
or live deployment was executed here. If root wants the helper beside the receiver card, copy it
manually into the owned `raw/003-shuttle/followup/rollout/` evidence area; it is not an autoloaded
runtime file.

Dry-run revision: unchanged full-tree rsync items with only the `t` attribute are permitted only after
the helper resolves their germline/Codex source and live paths and proves equal SHA-256 plus mode for
files. Directory-only time rows are recorded as metadata. Any size/checksum, permission, ownership,
create, delete, unresolved/ambiguous path, or unequal-content row refuses. This allows the observed
mtime recopy behavior without treating a same-size hand edit as safe. The helper does not alter source
or live timestamps.

## Root final helper revision

The preparation-only hashes above are historical. The operative helper is this directory’s flight_deploy.py, SHA256 38aec26c420116f760401674561baf774570874562785cfd657351fc44793ca4. Pins now equal final identity920dd26e and worka9487168; UTC tar name uses timezone-aware clock. Apply repeats source/live checks immediately after backup and before effects. Single coordinator owns deployment; still stop on unaccounted concurrent drift. No host action yet.

Final clock-native source pin update: helper SHA256 ad81c5316414a1111c5e67931c9845bcc3a932510b9e8844ca883d14c9761d50. FINAL.SEAL.json owns exact final hashes.
