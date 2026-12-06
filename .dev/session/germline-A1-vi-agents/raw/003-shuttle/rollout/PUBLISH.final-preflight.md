# Final-result publication worktree — prepared

Observed 2026-12-06T08:16:20Z · flight_commit · bounded preparation only.

Cycle34 POINT, frozen codex-rag RETURN and head VERDICT read. The chosen route keeps home's complete dirty journal physically present; it does not briefly restore HEAD bytes or absorb other owners' entries.

## Prepared pins

- **Owned clean detached worktree:** `/tmp/flight-final-publish-kw54n_8w/work`
- **Base/fetched origin/main:** `78ac7ac6b20fef11e4b75f80cc8ee334bd0fbd1b`
- **Base tree:** `276bf67173d4dda048d968b6b0054b2f3d709c78`
- **Transport C:** `b08d9957879dfc84c3908c6c3e3ee440a211631a`; `git merge-base --is-ancestor C origin/main` exited 0.
- Descendants above C: `c051788e010d22430b04d94bbf5f277198e6f008` and `78ac7ac6b20fef11e4b75f80cc8ee334bd0fbd1b`.
- Exact descendant changed paths: `_mail/home/inbox/office.tailnet-key-reminder-deploy.2026-12-06.md`, `journal.host-cleanup.md`, `zsh/system/tailscale.zsh`. No instruction to execute that mail or deploy those unrelated shell changes follows.
- All **15 production source SHA-256 values** in C's `SOURCE.octopus.json` equal C, the fetched tip and the actual new worktree bytes. Manifest SHA-256: `4754e2f3e58c8a02ceb3fd7d9711c4865719019538261bb1a12afc5e0b6e437a`.
- `deploy.sh` is unchanged from C; blob `a7b1b9812b277ea4a2aea15b88fe2c8da10a3e84`.

## Actual commands and checks

Origin fetch completed with exit 0:

```sh
timeout 45s git --no-optional-locks -c maintenance.auto=false -c gc.auto=0 fetch --no-tags origin
```

Fetched branch metadata agrees with `origin/main` at the pinned tip. The detached checkout was created with exit 0:

```sh
git --no-optional-locks -c core.hooksPath=/dev/null worktree add --detach --quiet /tmp/flight-final-publish-kw54n_8w/work 78ac7ac6b20fef11e4b75f80cc8ee334bd0fbd1b
```

Hooks were disabled for that invocation only to avoid unrelated checkout side effects; no repository configuration was edited. Worktree HEAD/tree match the pins. `symbolic-ref -q HEAD` exits 1 (detached), `status --porcelain -uall` is empty, and the index diff is clear. New-worktree logical index-entry SHA-256: `15bdaeedad073394a5d724968d283b48356a92b193044eb13f9485a5e17b9e3e`.

Home main remains at **C**, with `refs/heads/main` unchanged. Its clear-index logical-entry SHA-256 before/after is `1d11a2c683e7f51afd83d8986d93dae4be360871074626d577f0a3eb4def8ba6`. Its full dirty journal's SHA-256 before/after is `7625fdaf1fb35533b2345f28a6621e01d0531ca8472ffc9801edfb3aa8cb6851`; bytes stayed present and unchanged through this preparation. Optional Git index refreshes were disabled for read probes. Fetch updated only ordinary fetch state; no main branch advance, index operation, journal reconciliation or source/live write was performed.

## Next assigned edge

No evolving result files or journal section have been copied to the clean worktree. No stage, commit, push, deployment or cross-host transport was performed. The sole source-tree write in this phase is this prep report; the temporary worktree is owned by this committer.

Wait for root's exact frozen result paths, authorized **003-only** journal section and publication release. Before copying that payload, re-fetch and reconcile the owned worktree's base with the then-current origin using only the subsequently authorized ordinary fast-forward workflow. Do not copy home's entire dirty journal. Do not treat this observed origin tip as a promise that another seat cannot publish later. Root owns all STATUS and rollout cards.
