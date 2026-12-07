# Installed native probes — post-deploy only

Run locally on monitor, then home, then office. Supply each host's absolute existing CLI paths,
for example `/home/hruzam/.local/bin/claude` and `readlink -f "$(command -v codex)"`.

```sh
bash run_installed_probes.sh \
  --state-dir ~/.local/state/ia-sync/flight-head-probes-20261207 \
  --claude-bin /absolute/path/to/claude \
  --codex-bin /absolute/path/to/codex
```

Claude deliberately does not use `--restricted`: normal user discovery is required. One direct `--agent flight`
run has empty strict MCP, session-only sync/hook suppression, no Chrome, closed stdin, auto-update disabling
environment, pinned Sonnet, explicit `--tools Read,Glob,Skill,Bash`, limited grants and a 180-second timeout.
It requires real installed identity/binding `Read` receipts plus native `/octopus` and `/medusa` `Skill` receipts
and their directed card reads, with prompts prohibiting planning, writes and delegation.

Codex uses its default main profile, `gpt-6.2-sol` with low effort, `read-only`, `--ephemeral`, no approval and
a 180-second timeout. It must issue successful commands naming installed identity, Codex binding, both installed
skills and both cards. A registry listing alone is not accepted.

Raw JSONL stays in host-local state with mode 0600. The compact receipt contains only paths, tool/command evidence
and stream hashes. No auth file is read, copied or printed. These probes establish bounded invocation/source-read
behavior only, not general future task behavior.
