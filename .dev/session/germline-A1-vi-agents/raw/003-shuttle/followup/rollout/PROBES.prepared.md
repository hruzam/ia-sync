# Installed native probes — prepared only

Scope is entirely private: `/tmp/cartan-head-installed-probes/`. No model, SSH,
Git, deployment, installed-runtime, or source action was performed.

## Files

- `run_installed_probes.sh` — one direct Claude Flight native run plus one default
  Codex native run; creates a fresh host-local scratch cwd and private raw receipts.
- `check_installed_probes.py` — validates raw receipts and writes the compact receipt.
- `README.md` — host-local use and limits.

SHA-256:

```
995260a4f96ad2f4129ed490004040b37b2c0cd65f2509df4af4946cd20fb3f6  run_installed_probes.sh
8ab9433d98e6bf96f1e9795c28e329e771f5008f443da22cdd48061a1e07c98a  check_installed_probes.py
1512278c9b5b21a87b3f7975096fa5651e58fcfb8709810bff2bf06127ddf921  README.md
```

## Reproduction after deployment

Copy only this tool directory to each host, then run it locally in order monitor,
home, office. Supply existing absolute binary paths; it does not select or create a
login.

```sh
bash /path/to/cartan-head-installed-probes/run_installed_probes.sh \
  --state-dir "$HOME/.local/state/ia-sync/flight-head-probes-$(hostname -s)-20261207" \
  --claude-bin "$(readlink -f "$(command -v claude)")" \
  --codex-bin "$(readlink -f "$(command -v codex)")"
```

The wrapper uses `umask 077`; raw JSONL, source hashes, environment receipt and
compact receipt remain host-local. It reads neither auth nor settings/history files,
and never prints or copies credentials.

## What it verifies

- Claude is launched once directly with `--agent flight`, normal user settings source
  (not `--restricted`), empty strict MCP, disabled session hooks/sync, no Chrome,
  closed stdin, updater-disable environment, pinned `claude-sonnet-4-6`, 180-second
  timeout, and explicit `--tools Read,Glob,Skill,Bash` / constrained grants.
- That one raw stream must show successful stamped Reads of installed Flight identity,
  Claude binding, plan card and work card; exactly one native `Skill(octopus)` and
  `Skill(medusa)` receipt; normal user registry presence; and no Agent/Task/Edit/Write
  or non-method Skill.
- Codex is launched once as default main (no `--profile`) with `gpt-6.2-sol`, low
  effort, no approval, read-only, ephemeral mode and a fresh scratch cwd. It must
  issue successful installed-source commands for Flight identity/Codex binding, both
  installed skill files and both cards; stamped Flight/card output is required.
- Before/after SHA-256 manifests cover all installed sources used by either probe,
  including the Claude Flight wrapper; a change during the run refuses the result.

Current `claude --help` confirms the flags used: `--agent`, `--tools`,
`--allowedTools`, `--disallowedTools`, `--mcp-config`, `--strict-mcp-config`,
`--setting-sources`, `--no-chrome`, `--no-session-persistence`, `--model`, and
stream JSON. `--permission-prompts` is supported by this CLI but deliberately not
used, so no unneeded flag is part of the run.

## Limits / gate

This is a bounded native invocation/source-read probe, not proof of general task
behavior. Runtime acceptance of the exact configured tool grants and model behavior
can only be established by the authorized post-deploy local execution. A CLI or
policy denial leaves the raw receipt for inspection and is a failed probe, not a
pass.

Static checks completed: `bash -n run_installed_probes.sh`,
`python3 -m py_compile check_installed_probes.py`, current installed identity stamp
extraction (`a18e19ec`), and structural parsing of an earlier private Codex stream
(`item.started` command event excluded; completed exit-zero event retained).
