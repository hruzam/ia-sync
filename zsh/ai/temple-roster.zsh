#!/usr/bin/env zsh
# temple-roster.zsh — roster: who runs where in tmux; checklists; checked layout plans (temple utility)
# Sourced by: ~/.config/zsh/ai/base.zsh (beside temple-tree.zsh and temple-pane-view.zsh)
# Depends on: temple-project-map.zsh (resolves the nablarva checkout; no hard-coded path)
# Engine:     <nablarva>/toolbox/roster/roster  (README beside it; front door over roster-input and tmux-plan)
#
# Use:    roster              live tree (server → session → window)
#         roster help         all commands (list, open, export, check, apply, new)
# Agents: zsh -c "source ~/.config/zsh/ai/base.zsh && roster tree"

roster() {
  local root
  root=$(temple-project-root nablarva) || return 1
  local engine="${root}/toolbox/roster/roster"
  [[ -x "$engine" ]] || { echo "roster: engine not found at $engine (pull nablarva)" >&2; return 1; }
  "$engine" "$@"
}
