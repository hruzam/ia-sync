# Publication preflight — Flight / Octopus three-host rollout

Observed 2026-12-06T07:39:02Z · flight_commit · bounded committer preparation for cartan-harness.

## Authority and work performed

Read `rollout/AUTHORITY.md` and `.agents/skills/multihost/SKILL.md`, plus the applicable foreign repository instructions. The operator released the full rollout; this lane is currently **read-only plus origin fetch and this report only**. No commit, push, source edit, index staging, branch advance, reset, rebase, amend, force, deployment or remote-host operation was performed. Root owns STATUS, the exact publication payload and receiver cards; Atlas owns remote preflight.

Fetched each repository with this exact command, in its repository directory:

```sh
timeout 45s git --no-optional-locks -c maintenance.auto=false -c gc.auto=0 fetch --no-tags origin
```

All three commands completed with **exit 0**, no diagnostic output and no timeout. The selected branch tips agree with their freshly written `FETCH_HEAD` records. Maintenance/automatic GC were disabled for these fetches. Other subsequent Git probes use `--no-optional-locks`.

## Actual Git state after fetch

`ahead` counts below are **remote / local**, measured with `git rev-list --left-right --count origin/<branch>...HEAD`.

| Repository | Branch | HEAD | Fetched origin tip | Ahead remote / local | Index |
|---|---|---|---|---|---|
| ia-sync | `main` | `899f69bece88c487dedb8c3d9249bce60e043e56` | `1fcddd96fba569600180ae25a5b6bbca28ed1fd5` | 0 / 6 | clear |
| reposoma | `core` | `6a1c5c5288a6ac745d2aafc359f080fd5163cef5` | `6a1c5c5288a6ac745d2aafc359f080fd5163cef5` | 0 / 0 | clear |
| nablarva | `core` | `fcd782a9f1e2274227212fbbc8738e3e7697856e` | `fcd782a9f1e2274227212fbbc8738e3e7697856e` | 0 / 0 | clear |

For all three, `git merge-base --is-ancestor origin/<branch> HEAD` and `git diff --cached --quiet` exited 0.

- **ia-sync:** dirty counts before this report: staged 0, unstaged 2, untracked 13. Tracked-index-entry SHA-256 `e4d09b8d247d489af1ab10142247e7a1050cf5c83bbca14026375493fde34b4a`; unchanged across fetch.
- **reposoma:** dirty counts before this report: staged 0, unstaged 1, untracked 2. Tracked-index-entry SHA-256 `1a3ac23d2a655698d3b527ce3831925469a61f1200881f0e9cc6d266d6fe005b`; unchanged across fetch.
- **nablarva:** dirty counts before this report: staged 0, unstaged 10, untracked 65. Tracked-index-entry SHA-256 `4512b50804e1b7afda7cf21b6c93ec81ed23d0426a7e1b0ea9b9d8f225cba65c`; unchanged across fetch.

These counts omit the report being created now and are a time-specific observation; root may continue its assigned STATUS/card writes. Unrelated paths are neither published nor cleaned by this lane. All 15 production source hashes still equal `SOURCE.octopus.json`.

Ia-sync's exact local publication ancestry, oldest first:

1. `2f4ca4ae3438d5f81a6cd8c53750ab7014ff6245` — shared Flight head identity and plan/work cards.
2. `d7b36edde3fc70225a2d6bc7ba9cbc085083bf6a` — tightened source/state checks.
3. `13708a05365b2c1c6e7e23c5a56309c4e141a51c` — final STATUS parser evidence.
4. `7ee814022827ef269811bbaa9c7ad098bff2f9b2` — qualification/home install evidence.
5. `80b2f6b1da81e6ff6189bddfab3542104c36f697` — common Octopus planning name.
6. `899f69bece88c487dedb8c3d9249bce60e043e56` — naming/discovery/retirement evidence.

No fetched commit is missing from this ia-sync ancestry. Do not absorb the dirty journal, live STATUS or notes into a publication commit unless root supplies their exact approved payload.

## Target dirty diffs and source separation

**Reposoma** — `raw.guides/runbook/res/csharp-head-protocol.md` has exactly one body replacement: `/runbook` → `/octopus` in the planning-exit comparison. Its index is clear. HEAD-file SHA-256 is `0722c9e205a764ec48221d56b1e80bb19da10016ec39d93137ec4950be12621e`; working-file SHA-256 is `bbd05d8fa6ad18039ccd3a2a4298bb4a11d5415fec1b5259a6172e8c31aa6de8`. No other tracked body change is needed for this caller.

**Nablarva** — `.germline/agents/houston/nablarva.md` differs from HEAD in three ways:

- An existing `project conventions` row is added to the documentation-home table. This belongs to prior work and must stay out of our published caller change.
- The sitting row's planning entry is `/octopus` instead of `/runbook`; this is the authorized caller change.
- `updated` and `stamp` have changed. Current working values are `2026-12-06` and `e1997c57`. The HEAD values are `2026-10-17` and `d9ee9067`.

The full working-file SHA-256 is `be50ab18f6f2b096eace1ec9ca40d42bf9fb8d3eb3e2fdf4c020043f0313b8de`; HEAD-file SHA-256 is `13f49b1005be54aec18f9e82738aa79c0e829a6f056a734e2ca0756f30ebbf79`. A read-only normalization probe proved that excluding the conventions row and metadata leaves exactly the one-name replacement. Current frontmatter parses.

The global germline stamp law (`ia-sync/germline/README.md`, lines 10–11) uses a fresh **random** 8-hex stamp on every edited loaded file (`openssl rand -hex 4`), rather than a body hash. A published name-only version therefore needs its own fresh stamp, distinct from both HEAD and the combined working version; it must not claim `e1997c57`, which identifies the version containing the prior row.

## Concrete publication plan — proposed, not executed

The smallest safe source payload is one file in reposoma and one file in Nablarva, in two repository-local commits. No conventions row or unrelated change belongs in either commit.

To keep the occupied foreign indexes and working files untouched, use **isolated detached worktrees at the exact fetched core tips** after root supplies the approved payload. Each worktree has its own new index:

1. Reposoma candidate: take the committed target from `6a1c5c5288a6ac745d2aafc359f080fd5163cef5`; replace only the single `/runbook` occurrence with `/octopus`. It should equal the currently corrected working target exactly.
2. Nablarva candidate: take the committed target from `fcd782a9f1e2274227212fbbc8738e3e7697856e`; replace only the sitting row's `/runbook` with `/octopus`, set `updated` to the actual edit date, and generate one fresh unique stamp. Preserve every other committed line. Assert the conventions row is absent from the candidate and still present, unchanged, in the occupied working file.
3. Parse candidate metadata, inspect the one-file diff, stage **only that target in the isolated worktree**, scan its exact index under Carriers §5 and capture the tree. Commit with ordinary Git in that isolated worktree. Prove the committed tree/path set and that both occupied primary indexes and working-file hashes are unchanged.
4. Fetch/recheck origin immediately before publication. Publish only by a plain fast-forward `git push origin HEAD:core` from each isolated worktree, then fetch and prove each exact commit is an ancestor of the corresponding `origin/core`. Any new divergent remote tip is a hold; no rebase, force or amend.
5. These isolated commits leave each occupied home `core` checkout at its original HEAD, while the published remote becomes one commit ahead. **Do not run an ordinary pull there over the dirty caller file.** Record the preserved checkout state for its owner. Home already has the corrected runtime caller bytes; root must explicitly account for this deliberate source-checkout lag. Advancing either occupied primary branch/index requires a separately named integration step, beyond this lane's current no-index-mutation constraint.

If root instead chooses to advance the occupied home `core` branches now, the smaller operational alternative is an explicitly scoped real-index commit of each target. In Nablarva, stage an independently constructed HEAD-based candidate blob with its own stamp, leaving the full combined working file untouched; the pre-existing row/stamp then remains an unstaged difference after the commit. This preserves the prior body, but it **does mutate the foreign index during the operation**, so it requires root to name that exception in the next exact grant. It is not authorized by this preparation task and has not been attempted.

For ia-sync, wait for root's exact handoff/payload, verify its additional path set and scanned tree, then publish the reviewed ancestry plus that handoff to `origin/main` using a plain push. Its fetched origin is presently an ancestor, so no merge/rebase/reset is needed. The multihost receiver workflow needs an ACTION-FIRST card for multi-step work and a `MACHINE<>MACHINE: home -> monitor,office` header with actual pull/deploy hazards and the authorized gate. Root owns those records and the monitor → home → office rollout; this report does not declare any receiver SAFE-PULL before remote preflight.

## Commands/outcomes and remaining edge

- Repository/branch/upstream/status/index queries: successful. Initial discovery assumed `origin/main` for reposoma; that read-only lookup exited 128 because its branch is `core`. The corrected `origin/core` queries succeeded before any fetch or publication decision.
- Three origin fetches: exit 0. Branch refs match `FETCH_HEAD`; ancestry queries and clear-index checks: exit 0. Tracked-index-entry fingerprints are unchanged across fetch.
- Target `git diff` inspection: one-word reposoma change; Nablarva row + metadata + one-word change, separated as above. No target is staged.
- Ia-sync source15 hash verification: PASS. No foreign source/index/branch mutation command was run.

**No fetch, ancestry or credential blocker remains.** Publication is intentionally unperformed until root supplies the exact approved handoff/payload and selects the foreign-checkout integration route. The existing Nablarva row is a preservation boundary, not a reason to include it in this rollout. No routine operator permission request is needed from this preflight.
