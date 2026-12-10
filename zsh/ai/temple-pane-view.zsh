#!/usr/bin/env zsh
# temple-pane-view.zsh — pane-view: watch one tmux pane live, read only, here or over SSH (temple utility)
# Sourced by: ~/.config/zsh/ai/base.zsh (PARTITION 5, beside temple-tree.zsh)
# Depends on: temple-project-map.zsh (resolves the nablarva checkout; no hard-coded path)
# Engine:     <nablarva>/toolbox/pane-view/pane-view.sh  (README beside it)
# Human help: ~/reposoma/.majkee/helpers/tmux-session-window-pane/HELP.md, "Watch one pane, read only"
#
# Use:    pane-view --host office %12     (Ctrl-c stops; rerun reconnects)
#         pane-view --local %12
# Agents: zsh -c "source ~/.config/zsh/ai/base.zsh && pane-view --host office %12"

pane-view() {
  if [[ $# -eq 0 || "$1" == "-h" || "$1" == "--help" ]]; then
    echo "Usage: pane-view (--host <ssh-alias> | --local) [-S socket] [-i seconds] %N"
    echo "Find %N: ssh <host> \"tmux list-panes -a -F '#{window_name} #{pane_id} #{pane_title}' | sort -u\""
    return 2
  fi
  local root
  root=$(temple-project-root nablarva) || return 1
  local engine="${root}/toolbox/pane-view/pane-view.sh"
  [[ -f "$engine" ]] || { echo "pane-view: engine not found at $engine (pull nablarva)" >&2; return 1; }
  bash "$engine" "$@"
}
