# push-gate

One vendor-neutral publication procedure. Commits remain ordinary Git operations.
The gate validates a registered repository, destination, history and explicit approval
receipt, scans all outgoing commits, then pushes the approved object ID to one ref.
It never pulls, merges, rebases, force-pushes, stages or commits.

Source release: guides POINT g11 (2026-12-10), following consult g10. Majkee selected
protected receipts and root-owned deployed policy in the current build conversation.
Manual first-install recipe: `../../../install-pkgs/push-gate.md` from this folder.
Source presence
does not establish installed enforcement. Claude hook/settings belong to the guides
seat and are not implemented here. Caller labels are log data, never trusted roles.

## Invocation and approval

```sh
push-gate REPO BRANCH FULL_SHA CALLER [--dry-run]
```

Run inside any worktree of the registered repository. Identity uses the canonical
absolute `git-common-dir`, not the current branch name or a folder basename.
`--dry-run` performs the same fetch, policy, approval and scan checks, and logs its
result; it does not push. It is not a permanent approval of moving remote state.

A tip alone cannot express which intermediate commits were approved. The source
candidate therefore uses an operator-protected receipt at
`/etc/push-gate/approvals/<FULL_SHA>.json`:

```json
{"schema":1,"repo":"ia-sync","ref":"refs/heads/main","base":"FULL_REMOTE_ID","tip":"FULL_APPROVED_ID","commits":["FULL_APPROVED_ID"]}
```

The base must equal the newly fetched remote tip. The unique `commits` set must
equal the entire fetched-base-to-tip range. The preparer prints a candidate only;
Majkee inspects the exact set before installing it with elevated permissions.
It neither authorizes itself nor grants a caller role. No agent-writable source
registry, environment variable or repo-local allowlist supplies runtime authority.

## Source, policy and installation boundary

- `zsh/registries/projects.json` is the single source of physical project roots;
  ia-sync is registered there. No root mapping is copied into the membership source.
- `zsh/registries/push-gate.json` declares membership, allowed origin URLs and branches.
  Add/drop an already registered repo by one entry; no program edit is needed.
- `scripts/compile_policy.py PROJECTS_JSON PUSH_GATE_JSON` prints the derived runtime
  policy. It never installs it. Canonical project entries describe main clones with
  `.git` directories; all linked worktrees share those directories.
- Runtime: `/etc/push-gate/policy.json`, `/etc/push-gate/gitleaks.toml`, and
  `/etc/push-gate/approvals/` are root-owned, no group/world write, no symlinks.
  Every policy parent is checked. Root's namespace-mapped uid is taken from `/etc`.
- Executable installation: `/usr/local/libexec/push-gate/` and
  `/usr/local/bin/push-gate`, root-owned. The gate runs as the calling user, not root;
  it never runs Git against agent-controlled repository config with elevated rights.
- Scanner: pinned Gitleaks **8.30.1**, official Linux x64 archive SHA-256
  `551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`.
  No binary is vendored in Git. Missing scanner/config, unsupported flags, errors
  and timeouts all refuse. The runtime binary/config are protected policy paths.
- Confirmation log: `/var/log/push-gate/attempts.jsonl`, existing regular file,
  world-readable, caller-writable, inside a root-controlled searchable directory.
  One JSON line per completed attempt: UTC, caller, repo, ref, base, tip, result,
  dry-run. No remote output, secret findings or credential details. A file lock
  serializes gate attempts. The log is a cooperative confirmation log, not a
  tamper-proof ledger against other processes of the same Unix user.
  Invalid-input/root refusals (exit 2) and unavailable-log failures (exit 40) can
  occur before a line can be written. A pre-fetch refusal records `base: null`.

The source registry and executable source remain authoring inputs. The guides
seat's deny rules must cover them as well as installed program/policy paths if
the intended runtime must deny agent edits. Root-owned deployed files provide
the separate normal-user filesystem boundary; an agent with separately granted
root authority is outside that boundary.

## Check order and exits

Valid installation/log availability is required. After input syntax checks, the
Git/policy checks run in the stated order; the first failed check stops. There
is no automatic integration or retry. Dirty worktrees warn and remain untouched.

| Exit | Meaning / next action |
|---|---|
| 0 | Push completed, or dry-run verified; read the confirmation |
| 2 | Invalid CLI/label; use the documented arguments |
| 10 | Repo unlisted; Majkee adds a membership entry |
| 11 | Untrusted/missing/malformed policy or receipt; operator repairs it |
| 12 | Wrong repository/common dir or failed local Git check; change worktree/inspect |
| 13 | Wrong origin, ref or mirror mode; restore the approved destination |
| 14 | Tip is not a full commit ID; resolve and re-approve |
| 15 | Integration/conflict or shallow/grafted graph; repair outside the gate |
| 16 | Remote fetch/ref observation failed; inspect transport without automatic retry |
| 20 | Behind; integrate outside the gate and re-approve |
| 21 | Diverged; reconcile outside the gate and re-approve |
| 22 | No outgoing commits; no push is needed |
| 23 | Exact outgoing set/base/tip not approved; obtain a new protected receipt |
| 24 | Remote changed after scan; fetch and re-approve |
| 30 | Push failed/uncertain; inspect remote before retry |
| 31 | Secret detector found a match; review privately and re-approve repaired history |
| 32 | Scanner/dependency failure; install/repair before retry |
| 40 | Confirmation log unavailable/unsafe; repair; inspect remote if push already ran |
| 99 | Interrupted; reconcile the remote and log before any retry |

## Scan coverage and limits

Gitleaks scans Git patches for **all** outgoing commits, with forced text/no-colour
and separate parent diffs for merges; added-then-removed secrets are included.
Additional filename-neutral stdin scans read raw Git objects: every outgoing
commit's complete headers/message and changed-path metadata, plus every distinct
new/modified blob in that outgoing history. It reads stored symlink text, never
follows symlinks or uses worktree/textconv output. Deletions have no new blob;
gitlink entries name external commits whose content is not pushed by this gate.

Upstream path allowlists still apply to the normal Git patch pass. The raw-object
stdin scans prevent lock files, image-named files and vendored paths from bypassing
content detection because of those path classes. Detector regex/stopword allowlists
remain; neither route promises to recognize every confidential value. The raw
stream is scanned twice, at offsets 0 and 50,021 newline bytes, to mitigate observed
chunk-boundary misses in long newline-free spans. A 180-position audit sweep and
a deterministic boundary regression qualify this mitigation; they do not prove
every layout or value length. Raw objects are streamed through private temporary
files, removed on exit; each distinct blob is read once and scanned twice per push.
The program fails closed on object-read/parser/scanner errors.
The program supplies its protected config, disables repo-local ignore files and
inline `gitleaks:allow`, and removes scanner/Git override environment variables.
Replacement objects are disabled; shallow histories and legacy grafts refuse,
because a partial or substituted graph cannot qualify the actual outgoing objects.
Secret contents and raw scanner output never enter stdout or the confirmation log.

This detects configured patterns, not every possible confidential value. Existing
base-history content and arbitrary encoded/archive contents are not a full forensic
audit. Git object IDs fix the scanned source. The remote is rechecked before push;
Git's non-fast-forward rejection remains active. A concurrent remote change after
that recheck can still race the final command; no force/lease exception is hidden.
The installed launcher uses Python isolated mode (`-I`) to ignore caller Python
module-path/user-site overrides. Repo configuration, local hooks, SSH routing and same-user credential access are
not isolated by this program. Raw push cannot be called "refused" until the
separate native hook is built and its actual launch paths are qualified.

Log write failure after successful publication is necessarily an uncertain
confirmation outcome: inspect the remote rather than blindly retrying. Process
kill/storage failure can prevent a final line; log availability is checked first,
but this is not a transactional journal shared with the Git server.

## Tests and activation evidence

```sh
PUSH_GATE_TEST_SCANNER=/absolute/verified/gitleaks PYTHONDONTWRITEBYTECODE=1 \
  python3 -m unittest discover -v -s germline/programs/push-gate/tests
```

Tests create disposable local bare remotes, ordinary working clones and a linked
worktree. No real remote is pushed, no actual login state is changed. Library
fixtures replace only protected-file ownership checks; the production CLI has
no policy-path, uid, approval or scanner override switch. Ownership checking has
its own real-filesystem test. Real scanner cases must not be skipped for release.

Activation still requires the root-owned install (this seat's noninteractive sudo
requires a password),
actual second-login readability qualification, and the guides seat's hook test.
Do not advertise one enforced push route before those separate checks pass.

## Later

- **Safety-token tiers:** operator-owned mode such as `registries/autonomy-mode.json`,
  fail-closed by default. A top tier needs a secret agents cannot obtain (operator's
  sudo password or age passphrase, cf. `zsh/env.vault.age`); a writable flag is not a token.
- **Credential isolation:** a push key available only through the trusted gate,
  or server-side rules accepting one key. No credentials are moved in this build.
- **Codex side:** use this same registry/policy; a native Codex hook routes direct
  pushes to the program. No claimed trusted Codex caller role is inferred here.
- **Merge mode:** integrating multiple worktrees is a separate approved operation.
