#!/usr/bin/env bash
# locate.sh — resolve a passage locator to exactly that passage, or lint a document's anchors. Read only.
#
#   locate.sh '<path> · ## <exact H2> · row "<bold row label>"'     one string, as written in briefs (an H1 intro '# …' also works)
#   locate.sh <path> '## <exact H2>' ['<row label>']                 the same, as arguments
#   locate.sh --check <path>                                         lint: duplicate H2s, duplicate row labels per H2
#   locate.sh --map <dir> [depth]                                    thin tree: one line per .md file, `path  label`
#                                                                    (label = frontmatter description, else the H1, both within the first
#                                                                    40 lines; "(no label)" flagged; stderr: count, root, depth, git rev)
#   locate.sh --geo [global|local|both] [root]                      publishable GEO view: `## scope` + `- **path** — label` rows;
#                                                                    global = ~/.germline tree · local = <root>/.germline tree (same pattern;
#                                                                    root defaults to the working directory) · md, json, yaml files
#   locate.sh --pointers <path>                                      every `path · ## H2 [· row "label"]` written in <path> resolves
#                                                                    (paths relative to <path>'s repo root, or ~; spans with <…> are skipped)
#
# A section runs from its H2 to the next H1/H2. A row is a list item whose bold lead is the label
# (`- **label** …`) and runs to the next list item, heading or blank line.
# Exit: 0 found/clean · 2 usage · 3 anchor or row missing or not unique (nothing printed) · 4 lint or pointer problems found ·
#       5 map scan incomplete (find or read error). Code blocks: ``` and ~~~ fences are skipped everywhere.
set -uo pipefail
SELF="$(cd "$(dirname "$0")" && pwd -P)/$(basename "$0")"   # absolute; recursive calls and helpers survive a cd
usage() { echo 'usage: locate.sh "<path> · ## <H2> · row \"<label>\"" | locate.sh <path> "## <H2>" [label] | locate.sh --check <path>' >&2; exit 2; }

lint() {
  local f="$1" rc=0
  [ -f "$f" ] || { echo "locate.sh: no such file: $f" >&2; exit 2; }
  local dup
  dup=$(awk '/^(```|~~~)/{m=substr($0,1,3); if(!c){c=1; fm=m} else if(m==fm){c=0}} !c && /^## /' "$f" | sort | uniq -d)
  [ -n "$dup" ] && { printf 'duplicate H2: %s\n' "$dup"; rc=4; }
  dup=$(awk '/^(```|~~~)/{m=substr($0,1,3); if(!c){c=1; fm=m} else if(m==fm){c=0}; next} c{next} /^(# |## )/{h=$0; next}
             match($0,/^- \*\*[^*]+\*\*/){print h " :: " substr($0,5,RLENGTH-6)}' "$f" | sort | uniq -d)
  [ -n "$dup" ] && { printf 'duplicate row label in %s\n' "$dup"; rc=4; }
  [ $rc -eq 0 ] && echo "clean: $f"
  exit $rc
}

pointers() {
  local f="$1" root n=0 bad=0 span loc
  [ -f "$f" ] || { echo "locate.sh: no such file: $f" >&2; exit 2; }
  root=$(git -C "$(dirname "$f")" rev-parse --show-toplevel 2>/dev/null) || root=$(dirname "$f")
  while IFS= read -r span; do
    loc="${span:1:${#span}-2}"
    [[ $loc == *'<'* ]] && continue
    n=$((n+1))
    if ( cd "$root" && bash "$SELF" "$loc" >/dev/null 2>&1 ); then echo "ok    $loc"; else echo "MISS  $loc"; bad=$((bad+1)); fi
  done < <(grep -oE '`[^`]* · #{1,2} [^`]*`' "$f")
  echo "pointers: $n checked, $bad missing ($f)"
  [ $bad -eq 0 ] && exit 0 || exit 4
}

map() {
  local dir="$1" depth="${2:-2}" f label n=0 weak=0 bad=0 list rev
  [ "$dir" = "/" ] || dir="${dir%/}"                      # normalize once: output stays relative with a trailing slash
  [ -d "$dir" ] || { echo "locate.sh: no such directory: $dir" >&2; exit 2; }
  [[ $depth =~ ^[0-9]{1,3}$ ]] || usage
  list=$(find "$dir" -maxdepth "$depth" -type f -name '*.md' -not -path '*/.git/*' -not -path '*/node_modules/*') \
    || { echo "locate.sh: map: scan of $dir failed; output incomplete" >&2; exit 5; }   # -type f: no symlinks, no dirs
  while IFS= read -r f; do
    [ -n "$f" ] || continue
    if ! head -n 40 -- "$f" >/dev/null 2>&1; then echo "locate.sh: map: cannot read $f" >&2; bad=$((bad+1)); continue; fi
    label=$(head -n 40 -- "$f" | awk 'NR==1 && /^---$/ {fm=1; next} fm && /^---$/ {exit} fm && /^description:/ {sub(/^description:[ ]*/,""); gsub(/^"|"$/,""); print; exit}')
    [ -n "$label" ] || label=$(head -n 40 -- "$f" | awk '/^(```|~~~)/{m=substr($0,1,3); if(!c){c=1; fm=m} else if(m==fm){c=0}; next} !c && /^# /{sub(/^# /,""); print; exit}')   # labels: first 40 lines only
    [ -n "$label" ] || { label="(no label)"; weak=$((weak+1)); }
    printf '%s  %s\n' "${f#"$dir"/}" "$label"; n=$((n+1))
  done < <(printf '%s\n' "$list" | LC_ALL=C sort)
  rev=$(git -C "$dir" rev-parse --short HEAD 2>/dev/null || echo none)
  echo "map: $n files, $weak without a label, $bad unreadable · root $dir · depth $depth · rev $rev · labels from the first 40 lines" >&2
  [ $bad -eq 0 ] || exit 5
  exit 0
}

geo() {
  local scope="${1:-both}" root="${2:-$PWD}" here lbl n=0 weak=0 bad=0 rev f
  here="$(dirname "$SELF")"
  case "$scope" in global|local|both) ;; *) usage ;; esac
  [ -d "$root" ] && root="$(cd "$root" && pwd -P)"
  emit() {   # emit <section title> <base dir> <file list>
    local title="$1" base="$2" list="$3"
    echo "## $title"; echo
    while IFS= read -r f; do
      [ -n "$f" ] || continue
      if ! lbl=$(python3 -I "$here/geo_label.py" "$f" 2>/dev/null); then echo "locate.sh: geo: cannot read $f" >&2; bad=$((bad+1)); continue; fi
      [ -n "$lbl" ] || { lbl="(no label)"; weak=$((weak+1)); }
      printf -- '- **%s** — %s\n' "${f#"$base"/}" "$lbl"; n=$((n+1))
    done < <(printf '%s\n' "$list" | LC_ALL=C sort)
    echo
  }
  echo "# GEO map"; echo
  if [ "$scope" != "local" ]; then
    local g="$HOME/.germline" gl
    [ -L "$g" ] && { echo "locate.sh: geo: $g is a symlink; refusing a linked scope root" >&2; exit 5; }
    [ -d "$g" ] || { echo "locate.sh: geo: no $g" >&2; exit 5; }
    gl=$(find "$g" -maxdepth 4 -type f \( -name '*.md' -o -name '*.json' -o -name '*.yaml' -o -name '*.yml' \) -not -path '*/.git/*') \
      || { echo "locate.sh: geo: scan of $g failed" >&2; exit 5; }
    emit "global · ~/.germline" "$g" "$gl"
  fi
  if [ "$scope" != "global" ]; then
    [ -d "$root" ] || { echo "locate.sh: no such directory: $root" >&2; exit 2; }
    [ -L "$root/.germline" ] && { echo "locate.sh: geo: $root/.germline is a symlink; refusing a linked scope root" >&2; exit 5; }
    if [ -d "$root/.germline" ]; then                       # same pattern as global: the project's own germline tree
      local ll
      ll=$(find "$root/.germline" -maxdepth 4 -type f \( -name '*.md' -o -name '*.json' -o -name '*.yaml' -o -name '*.yml' \) -not -path '*/.git/*') \
        || { echo "locate.sh: geo: scan of $root/.germline failed" >&2; exit 5; }
      emit "local · $root/.germline" "$root/.germline" "$ll"
    else
      echo "## local · $root"; echo; echo "(no local .germline)"; echo
    fi
  fi
  rev=$(git -C "$root" rev-parse --short HEAD 2>/dev/null || echo none)
  echo "geo: $n files, $weak without a label, $bad unreadable · scope $scope · root $root · rev $rev · depth 4" >&2
  [ $bad -eq 0 ] || exit 5
  exit 0
}

[ $# -ge 1 ] || usage
if [ "$1" = "--geo" ]; then [ $# -le 3 ] || usage; geo "${2:-both}" "${3:-$PWD}"; fi
if [ "$1" = "--map" ]; then [ $# -ge 2 ] && [ $# -le 3 ] || usage; map "$2" "${3:-2}"; fi
if [ "$1" = "--check" ]; then [ $# -eq 2 ] || usage; lint "$2"; fi
if [ "$1" = "--pointers" ]; then [ $# -eq 2 ] || usage; pointers "$2"; fi

if [ $# -eq 1 ]; then   # one-string form: path · ## H2 [· row "label"]
  s="$1"
  file="${s%% · *}"; rest="${s#* · }"
  [ "$file" != "$s" ] || usage
  if [[ $rest == *' · row "'*'"' ]]; then
    h2="${rest%% · row \"*}"; label="${rest#* · row \"}"; label="${label%\"}"
  else
    h2="$rest"; label=""
  fi
else
  file="$1"; h2="${2:-}"; label="${3:-}"; [ $# -le 3 ] || usage
fi
file="${file/#\~/$HOME}"
[[ $h2 == '## '* || $h2 == '# '* ]] || usage     # an H2 section, or the H1 introduction (navigation.md)
[ -f "$file" ] || { echo "locate.sh: no such file: $file" >&2; exit 3; }

n=$(awk '/^(```|~~~)/{m=substr($0,1,3); if(!c){c=1; fm=m} else if(m==fm){c=0}} !c' "$file" | grep -c -x -F -- "$h2")
[ "$n" = 1 ] || { echo "locate.sh: anchor '$h2' found $n times in $file; nothing printed" >&2; exit 3; }

section=$(awk -v h="$h2" '/^(```|~~~)/{m=substr($0,1,3); if(!c){c=1; fm=m} else if(m==fm){c=0}} !c && $0==h {f=1; print; next} f && !c && /^(# |## )/ {exit} f' "$file")   # H1 runs to the first H2
if [ -z "$label" ]; then printf '%s\n' "$section"; exit 0; fi

lead="- **$label**"
n=$(printf '%s\n' "$section" | awk -v l="$lead" '/^(```|~~~)/{m=substr($0,1,3); if(!c){c=1; fm=m} else if(m==fm){c=0}; next} !c && index($0,l)==1{n++} END{print n+0}')
[ "$n" = 1 ] || { echo "locate.sh: row \"$label\" found $n times under '$h2'; nothing printed" >&2; exit 3; }
printf '%s\n' "$section" | awk -v l="$lead" '/^(```|~~~)/{if(f) exit; m=substr($0,1,3); if(!c){c=1; fm=m} else if(m==fm){c=0}; next} !c && index($0,l)==1 {f=1; print; next} f && (/^- / || /^#/ || /^$/) {exit} f'
