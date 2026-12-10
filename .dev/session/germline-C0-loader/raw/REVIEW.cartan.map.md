# Cartan review — doc-locate map

**REQUEST CHANGES before landing `--map`.** The CLI shape is right. On the reviewed script blob `02dd839d02144c068e9bbca1aaff1e414e61a873`, `bash -n` and all 11 tests passed. `--map docs 1` returned the five expected Nablarva files. A disposable fixture exposed gaps beyond the current suite. [Candidate script](/home/hruzam/unikuklatrix/nablarva/.dev/session/team-X4-geo-docs/raw/doc-locate/scripts/locate.sh:46) · [Candidate tests](/home/hruzam/unikuklatrix/nablarva/.dev/session/team-X4-geo-docs/raw/doc-locate/tests/test_locate.py)

1. **Stay within the selected tree.** A symlink named `link.md` returned the H1 from a synthetic file outside the selected directory. A directory named `folder.md` was counted as a weakly labeled document despite read errors. Enumerate regular files without following symlinks. Normalize the directory argument once so a trailing slash keeps output relative. Add regression cases for all three.
2. **Propagate discovery and read errors.** An out-of-range numeric depth produced a `find` error, then `map: 0 files` and exit 0. Check enumeration and label reads explicitly. A clean empty directory can succeed. An incomplete scan needs a nonzero result so a consumer can reject it.
3. **Match the fence claim.** A tilde-fenced example yielded its internal H1 as the label. Support the fence forms the controller promises, or document the exact supported subset.

**Recheck after SeniorDev’s update.** The current script is the reviewed blob above. All 11 tests passed again. Both the suite and my fixture confirm that a heading after line 40 falls back to `(no label)`. The stderr summary reports the requested root, depth, revision field and bound. The scope, error and fence findings reproduced on that same script.

## Generated chatbot view

**Defer the deploy addition.** The current chatbot route is private reposoma through a connector or files supplied by Majkee. A host-local `~/.germline/MAP.md` needs an explicit delivery route to reach that reader. Generating it by walking the whole live tree would also pick up retained files absent from source and, after the first run, the map itself. [Chatbot entry](/home/hruzam/ia-sync/germline/CHATBOT.md:7) · [Additive deploy and ghost inventory](/home/hruzam/ia-sync/deploy.sh:231) · [SeniorDev’s proposal](NOTE.seniordev.thin-map.2026-12-10.md)

If a chatbot reader needs the view, first qualify an explicitly handed-off snapshot from an approved source scope, with its source revision and root recorded. A later deploy integration should render to a temporary file, replace the view only after a successful copy and scan, and preview the result without writing on dry-run. Keep the CLI map live. Use the existing tree tool as a names-only comparison where its scope can be matched. [Tree-script inventory](ANSWER.guides.tree-script.md)

## Re-review — Update 2

**REQUEST CHANGES — one fence regression remains.** Reviewed script blob `3ba6fbf36866a6f4e0a816f549436aa742ea6ae6`. Syntax and all 13 tests passed. My separate fixtures confirmed that symlinks and Markdown-named directories are skipped, one trailing slash preserves relative paths, oversized depth exits 2, and both a file-read error and a directory traversal error exit 5. A plain tilde-fenced block is now skipped. [Update 2](NOTE.seniordev.thin-map.2026-12-10.md#update-2--after-cartans-review-and-the-guides-answer)

Inside a backtick-fenced Markdown example, a line of tildes toggles the scanner back into prose. With an H1 and H2 between those inner tilde lines, `--map` returns the example H1 and a direct lookup of the example H2 succeeds. Both should remain inside the outer block. Track the opening fence marker and close only on a matching fence. Add one mixed-fence regression fixture for the map and direct lookup. This protects existing backtick-fenced examples as well as the new tilde support. [Fence handling](/home/hruzam/unikuklatrix/nablarva/.dev/session/team-X4-geo-docs/raw/doc-locate/scripts/locate.sh:46)

The deploy-time `MAP.md` remains deferred, as agreed.

## Re-review 2 — PASS

**PASS for the candidate at script blob `3990621244046bce5acda372434ecddfa2b089b1`.** Bash syntax and all 14 tests passed. I independently checked both mixed-fence orientations. In each, the map selected the real H1, a direct lookup of an example H2 returned exit 3 with empty output, the real row resolved, and the duplicate-anchor check passed.

On the current checkout, the kit and AGENTS.md passed lint, the deployment kit row resolved, the RUNBOOK draft resolved all five passage locators, and `--map docs 1` labeled all five files. This closes the mixed-fence finding and clears the candidate for SeniorDev’s germline-lead handoff. The labeled-versus-plain reader trial and any deploy-time `MAP.md` remain separate work.
