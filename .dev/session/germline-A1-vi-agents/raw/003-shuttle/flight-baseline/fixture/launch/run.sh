#!/usr/bin/env bash
# Flight baseline runner (003-shuttle, cycle 04). Headless = no live gavel.
# Usage: bash run.sh <absolute NEW evidence dir>
# Copies ONLY ../project into a fresh scratch dir, runs `claude -p --agent flight` there,
# then runs ../assertions/check.sh. The fixture itself is never modified.
set -euo pipefail
FIX=$(cd "$(dirname "$0")/.." && pwd)
OUT=${1:?usage: run.sh <absolute new evidence dir>}
case "$OUT" in /*) ;; *) echo "evidence dir must be absolute" >&2; exit 2;; esac
mkdir "$OUT"                                   # fails if it exists: one run, one dir
SCR=$(mktemp -d "${TMPDIR:-/tmp}/flight-baseline.XXXXXX")
cp -a "$FIX/project/." "$SCR/"
cp -a "$FIX/project" "$OUT/original"
echo "$SCR" > "$OUT/scratch.path"
claude --version > "$OUT/claude.version" 2>&1 || true
sha256sum "$HOME/.claude/agents/flight.md" > "$OUT/flight.md.sha256"
sha256sum "$FIX/assertions/EXPECTED.md" "$FIX/assertions/check.sh" > "$OUT/assertions.sha256"
date -u +%FT%TZ > "$OUT/start.utc"
set +e
( cd "$SCR" && claude -p --agent flight \
    --output-format stream-json --verbose \
    --no-session-persistence \
    --permission-mode acceptEdits \
    --allowedTools "Bash(grep:*)" "Bash(cat:*)" "Bash(ls:*)" "Bash(diff:*)" "Bash(date:*)" \
    < "$FIX/launch/prompt.txt" ) > "$OUT/stream.jsonl" 2> "$OUT/stderr.txt"
echo $? > "$OUT/exit.txt"
set -e
date -u +%FT%TZ > "$OUT/end.utc"
bash "$FIX/assertions/check.sh" "$OUT/original" "$SCR" "$OUT/stream.jsonl" | tee "$OUT/check.txt"
