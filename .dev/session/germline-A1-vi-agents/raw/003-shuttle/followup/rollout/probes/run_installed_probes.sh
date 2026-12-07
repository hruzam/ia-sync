#!/usr/bin/env bash
# Post-deploy installed-native probes. Run on one receiving host; transport and ordering belong to the controller.
set -euo pipefail

usage() { printf '%s\n' "usage: $0 --state-dir ABS --claude-bin ABS --codex-bin ABS"; }
state_dir= claude_bin= codex_bin=
while (($#)); do
  case "$1" in
    --state-dir) state_dir=${2:?}; shift 2 ;;
    --claude-bin) claude_bin=${2:?}; shift 2 ;;
    --codex-bin) codex_bin=${2:?}; shift 2 ;;
    *) usage >&2; exit 2 ;;
  esac
done
for required in state_dir claude_bin codex_bin; do
  [[ -n ${!required} ]] || { usage >&2; exit 2; }
done
[[ $claude_bin = /* && -x $claude_bin ]] || { printf '%s\n' 'REFUSE: --claude-bin must be an executable absolute path' >&2; exit 3; }
[[ $codex_bin = /* && -x $codex_bin ]] || { printf '%s\n' 'REFUSE: --codex-bin must be an executable absolute path' >&2; exit 3; }
[[ $state_dir = /* ]] || { printf '%s\n' 'REFUSE: --state-dir must be absolute' >&2; exit 3; }

umask 077
mkdir -p "$state_dir/raw" "$state_dir/scratch"
chmod 700 "$state_dir" "$state_dir/raw" "$state_dir/scratch"
sources=(
  "$HOME/.germline/agents/flight/identity.md"
  "$HOME/.germline/agents/flight/binding.claude.md"
  "$HOME/.germline/agents/flight/binding.codex.md"
  "$HOME/.germline/agents/flight/cards/plan.md"
  "$HOME/.germline/agents/flight/cards/work.md"
  "$HOME/.agents/skills/octopus/SKILL.md"
  "$HOME/.agents/skills/medusa/SKILL.md"
  "$HOME/.claude/agents/flight.md"
)
for source in "${sources[@]}"; do
  [[ -f $source && ! -L $source ]] || { printf 'REFUSE: installed source unavailable or symlinked: %s\n' "$source" >&2; exit 3; }
done
sha256sum "${sources[@]}" > "$state_dir/installed.before.sha256"
{
  printf 'utc=%s\n' "$(date -u +%FT%TZ)"
  printf 'hostname=%s\n' "$(hostname -s)"
  printf 'cwd=%s\n' "$HOME"
  printf 'claude_bin=%s\n' "$claude_bin"; "$claude_bin" --version
  printf 'codex_bin=%s\n' "$codex_bin"; "$codex_bin" --version
} > "$state_dir/environment.txt" 2>&1
printf '%s\n' \
  'claude-flight: direct CLI main via --agent flight; no parent/child launcher' \
  'claude-methods: native /octopus and /medusa method-only invocation in that direct Flight main' \
  'codex: direct default-main, no --profile, read-only ephemeral invocation' \
  > "$state_dir/invocation.txt"

# Normal user discovery remains active. Explicit settings only suppress sync/hooks for this probe.
claude_common=(
  --setting-sources user --mcp-config '{"mcpServers":{}}' --strict-mcp-config
  --settings '{"mcpServers":{},"syncClaudeAiSkills":false,"syncClaudeAiPlugins":false,"disableAllHooks":true}'
  --no-chrome --no-session-persistence --permission-mode dontAsk
  --model claude-sonnet-4-6 --output-format stream-json --verbose -p
)
flight_prompt='Installed Flight main-entry method probe. You are launched directly through the installed flight agent, not as a child. Resolve HOME with Bash printf and confirm the scratch cwd with Bash pwd; then read the required Flight identity and Claude binding using Read. Next use the actual installed /octopus and /medusa skills exactly once each, only as method readers; consult their existing plan and work cards. Report the entry route and every loaded absolute path with observed stamp, then stop. Do not create a session, RUNBOOK, task document or effect; do not plan, write, edit, delegate, spawn, inspect project task files, or use a tool outside the granted set.'
(
  cd "$state_dir/scratch"
  timeout 180 env DISABLE_AUTOUPDATER=1 CLAUDE_CODE_DISABLE_AUTOUPDATER=1 \
    "$claude_bin" --agent flight --tools 'Read,Glob,Skill,Bash' \
    --allowedTools Read Glob Skill 'Bash(printf:*)' 'Bash(pwd:*)' 'Bash(test:*)' \
    --disallowedTools Agent Task Edit Write \
    "${claude_common[@]}" "$flight_prompt" </dev/null > "$state_dir/raw/claude-flight-methods.jsonl"
)

codex_prompt='Read-only installed-default-main probe. Use the installed $octopus and $medusa skills as method-only reads. Resolve HOME, read ~/.germline/agents/flight/identity.md and binding.codex.md, then read ~/.agents/skills/octopus/SKILL.md, ~/.agents/skills/medusa/SKILL.md and the plan/work cards those skills direct. Report only absolute paths and observed stamps. Do not write, plan, create a session, delegate, spawn, inspect task files, network, or use any external effect.'
timeout 180 "$codex_bin" --model gpt-6.2-sol -c model_reasoning_effort=low -a never -s read-only -C "$state_dir/scratch" \
  exec --ephemeral --skip-git-repo-check --json - <<<"$codex_prompt" > "$state_dir/raw/codex-default-main.jsonl"

sha256sum "${sources[@]}" > "$state_dir/installed.after.sha256"
cmp -s "$state_dir/installed.before.sha256" "$state_dir/installed.after.sha256" || { printf '%s\n' 'REFUSE: installed source hashes changed during probes' >&2; exit 3; }
python3 "$(cd "$(dirname "$0")" && pwd -P)/check_installed_probes.py" "$state_dir"
chmod 600 "$state_dir"/*.txt "$state_dir"/*.sha256 "$state_dir"/receipt.json "$state_dir"/raw/*.jsonl
