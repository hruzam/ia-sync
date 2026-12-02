---
name: germline
description: "List installed germline programs from frontmatter or load one named controller into the current seat."
stamp: 5f768487
---

# Germline program loader

One method, read by thin Claude and Codex skill entries. Use Python 3 and the deployed
reader `~/.germline/skills/germline/scripts/load.py`. No registry, model selection,
delegation, installation or action authority is introduced.

Invoke with `python3 ~/.germline/skills/germline/scripts/load.py` for the catalog,
or append one safely quoted program name for selected loading.

1. With **no program name**, run the reader without arguments. Display its catalog of
   names/descriptions and stop. It reads only the frontmatter of
   `~/.germline/programs/*/controller.md`; do not open program bodies to list them.
2. With **one name**, pass that literal name as one safely quoted argument (or a process
   argument array); never interpolate raw caller text into shell syntax. The reader checks
   the exact controller and `~/.local/state/ia-sync/germline.deployed` before loading.
   A missing controller/marker stops with:
   ``not deployed on this host; run `deploy.sh --germline-only` ``.
   Relay that diagnostic; do not deploy automatically or fall back to source copies.
3. On success, show the printed deploy-marker line, read the returned controller fully,
   quote its `stamp:` and follow its method within the current task's authority. Resolve
   relative references beside that controller. If it needs inputs not supplied by the
   current task, ask for those inputs. Loading alone does not authorize a send or mutation.
4. On any reader error, stop and report it; do not infer missing metadata from body text.

If the shared method/reader itself is absent, the native entry reports the same
not-deployed diagnostic. A malformed header names the offending controller; fix source
through the normal reviewed path, never edit the deployed file from this loader.

The marker is a deployment receipt, not a per-file integrity attestation or proof of
fresh-session adoption. The current controller stamp identifies the loaded revision.
Listing does not require the marker and does not attest deployment completeness.

Source: `~/ia-sync/germline/skills/skill.germline.md`; support code/tests:
`~/ia-sync/germline/skills/germline/`. Hand-maintained native entries point here;
they do not duplicate this procedure. Claude's slash and Codex's skill mention/picker
are native entry differences, not separate methods.
