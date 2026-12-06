# Foreign caller publication — phase 1 complete

Recorded 2026-12-06T07:49:52Z · flight_commit · for cartan-harness.

## Exact release and result

Root explicitly selected the **real-index selective commit route**, with an exception allowing only each named target index entry to change. The operator's complete rollout/publication release is recorded in `rollout/AUTHORITY.md`; the name ruling is in `NAME.octopus.md`. Both commit bodies point to those ia-sync records and carry the machine-to-machine receiver header. Root retains STATUS, source/live rollout and the ia-sync handoff payload.

Both caller corrections were committed and **plain-pushed to origin/core**, then freshly fetched and verified. No routine operator confirmation or tool rejection occurred. No checkout, reset, stash, rebase, amend, force push, live deployment or unrelated source change was used.

| Repository | Published commit | Scanned/committed tree | Committed target blob |
|---|---|---|---|
| reposoma | `2448a079fcd7d34359690783205ddcc767cbb597` | `8463db9c700f7011d824f32dedb8ed91a4d2eca6` | `58148a9257f771cd4e21771b29f7598cd650ada5` |
| nablarva | `61a964fca5006d0ebce124f508e99e389b29f697` | `88eacc74065ddc8cf619b96c1a39a9a997f5fd7f` | `f0d557a4f81b7d88ab5ee2f53bbc85b97a0474ba` |

## Commit construction and checks

Reposoma's candidate was its one-name working correction, verified against HEAD: only `/runbook` → `/octopus`. The one target was staged with ordinary `git add -- <target>`.

Nablarva's candidate was independently constructed from committed HEAD `fcd782a9f1e2274227212fbbc8738e3e7697856e`: only the sitting caller changes to `/octopus`, `updated` becomes the observed edit date `2026-12-06`, and a fresh random stamp from `openssl rand -hex 4` becomes **`a95388c4`**. This differs from both HEAD's `d9ee9067` and the complete dirty working version's `e1997c57`. The candidate excludes the pre-existing project-conventions row.

The candidate was written as blob `f0d557a4f81b7d88ab5ee2f53bbc85b97a0474ba` and only its exact target index entry was staged using:

```sh
git --no-optional-locks update-index --cacheinfo 100644,f0d557a4f81b7d88ab5ee2f53bbc85b97a0474ba,.germline/agents/houston/nablarva.md
```

The complete Nablarva working file was never rewritten. Its remaining unstaged difference is intentionally the prior conventions row and its distinct working stamp; the Octopus name agrees in both versions.

For **each** staged payload: exact one-path/hash agreement, frontmatter parsing, zero credential/private shapes in added text or paths, zero denied/ignored paths, zero binaries, and `git diff --cached --check` PASS. `git write-tree` captured the scanned tree. Ordinary `git commit --file=<private prepared message>` committed that exact index; committed tree equality, parent, target path, target blob hash and authority body were verified.

## Before/after preservation evidence

Before publication both indexes were clear. Before each commit and each push, a fresh origin fetch completed with exit 0, and the fetched core tip still equaled the expected original parent; no incoming remote commits were found.

### reposoma

- Branch `core`: `6a1c5c5288a6ac745d2aafc359f080fd5163cef5` → `2448a079fcd7d34359690783205ddcc767cbb597`. Fetched `origin/core` equals the new HEAD, with ancestry exit 0 and remote/local ahead counts 0/0.
- Exact committed path: `raw.guides/runbook/res/csharp-head-protocol.md` (mode 100644).
- Committed target SHA-256: `bbd05d8fa6ad18039ccd3a2a4298bb4a11d5415fec1b5259a6172e8c31aa6de8`.
- Preserved working target SHA-256, before and after: `bbd05d8fa6ad18039ccd3a2a4298bb4a11d5415fec1b5259a6172e8c31aa6de8`.
- All 3 pre-operation dirty/untracked path fingerprints still match byte-for-byte (symlink targets or absent-path state where applicable); no new unrelated dirty path appeared.
- Every other index entry is unchanged: SHA-256 `54ae37e3bb57182e51e36347f9b8d2ab0516bdd6f559057f3bb2f22d80accd74` over the NUL-delimited entries excluding the target. Whole-index logical-entry SHA-256 after commit: `83e54694addcdc57b51ac9ce2850702df503397a715dc2942bf115bff71e279e`.
- Index is clear. Current status counts: staged 0, unstaged 0, untracked 2.

### nablarva

- Branch `core`: `fcd782a9f1e2274227212fbbc8738e3e7697856e` → `61a964fca5006d0ebce124f508e99e389b29f697`. Fetched `origin/core` equals the new HEAD, with ancestry exit 0 and remote/local ahead counts 0/0.
- Exact committed path: `.germline/agents/houston/nablarva.md` (mode 100644).
- Committed target SHA-256: `f6f91ca8c7844ebc22a3e3a9bcd003aa2bcd37c8588c7604cf7b016cbb959a87`.
- Preserved working target SHA-256, before and after: `be50ab18f6f2b096eace1ec9ca40d42bf9fb8d3eb3e2fdf4c020043f0313b8de`.
- All 75 pre-operation dirty/untracked path fingerprints still match byte-for-byte (symlink targets or absent-path state where applicable); no new unrelated dirty path appeared.
- Every other index entry is unchanged: SHA-256 `3691015c146287f240189ef12b2863ee01c1d330179c070786d1d4185cdc4045` over the NUL-delimited entries excluding the target. Whole-index logical-entry SHA-256 after commit: `3125b79758bfc4393285c43b0cce8f5a1e72ce50bc31619c669bac17d0ad947d`.
- Index is clear. Current status counts: staged 0, unstaged 10, untracked 65.


Reposoma's target is now clean because its working bytes equal the committed correction. Its two pre-existing untracked paths remain. Nablarva's target remains dirty by design: the published source has no conventions row, while the full home working version retains it. No unrelated dirty or untracked contents have entered either commit.

## Actual network commands and receipts

In each foreign repository, the following fetch was run before staging, immediately before commit, immediately before push, and after push. All eight phase-1 fetches exited 0 without diagnostics or timeout:

```sh
timeout 45s git --no-optional-locks -c maintenance.auto=false -c gc.auto=0 fetch --no-tags origin
```

Each ordinary push used:

```sh
timeout 45s git --no-optional-locks push origin core
```

Reposoma push receipt (exit 0):

```text
To github.com:hruzam/reposoma.git
   6a1c5c5..2448a07  core -> core
```

Nablarva push receipt (exit 0):

```text
To github.com:hruzam/nablarva.git
   fcd782a..61a964f  core -> core
```

Post-push `git rev-parse origin/core` equaled the exact respective commit above, and `git merge-base --is-ancestor <commit> origin/core` exited 0. Both primary `core` branches advanced normally; the isolated-worktree lag described as an alternative in `PUBLISH.preflight.md` did not occur.

## ia-sync boundary and remaining work

Ia-sync HEAD remains `899f69bece88c487dedb8c3d9249bce60e043e56`; its index is clear and its logical-entry fingerprint remains `e4d09b8d247d489af1ab10142247e7a1050cf5c83bbca14026375493fde34b4a`. All production15 hashes still equal `SOURCE.octopus.json`. This lane performed **no ia-sync index, commit or push operation**. This report and private preparation artifacts are the only authored files in this phase; no login or credential bytes were copied.

Root can now name these exact foreign commits in the monitor → home → office rollout. Receiver dirty-state/drift checks, backups, pulls, deployments and live retirement remain root's authorized rollout work; the machine-to-machine headers explicitly do not claim SAFE-PULL. Remote tips above are freshly verified observations, not a distributed lock against later legitimate commits.
