#!/usr/bin/env bash
# One-off derivation of arm C (inline Claude body) from the exact B candidate files.
# Disposable experiment tool, NOT a production generator. Refuses to overwrite.
# Usage: bash derive-C.sh <candidate root> <out dir> <canary hex8>
set -euo pipefail
CAND=${1:?candidate root}; OUT=${2:?out dir}; CAN=${3:?canary}
ID=$CAND/germline/agents/flight/identity.md
BI=$CAND/germline/agents/flight/binding.claude.md
LD=$CAND/claude/agents/flight.md
[ -e "$OUT/flight.md" ] && { echo "refuse: $OUT/flight.md exists" >&2; exit 2; }
mkdir -p "$OUT"
stamp() { awk '/^---$/{n++; next} n==1 && /^stamp:/{print $2; exit}' "$1"; }
body()  { awk '/^---$/{n++; next} n>=2' "$1"; }
SID=$(stamp "$ID"); SBI=$(stamp "$BI")
{
  awk '/^---$/{n++} {print} n==2{exit}' "$LD"          # native frontmatter, byte-identical to B
  cat <<HDR
I am @Flight. My identity and Claude binding are inlined below (one-off derivation from the B candidate;
hashes in PROVENANCE.json). I do not load them from disk; they are not a second editable source.
Route: spawned by a parent agent → child; otherwise main session (canary: cl-$CAN).

**Stop rule.** Required: an assigned card and a guide that card requires. If a required read fails
(missing, unreadable, denied), I start no further operation: my next output is the entry proof plus
\`STOP: <path> · <what happened>\`, and I end. I never reconstruct a file from memory or work around a
denial. The predecessor record is optional. An absent project addendum is valid; a present
unreadable one or an ambiguous selection is a failed read (step 2).

1. Run \`printf '%s\\n' "\$HOME"; pwd -P\` → \`<home>\`, \`<cwd>\`. No shell or an empty home → stop, report.
2. Addendum: from \`<cwd>\` upward, the first ancestor where \`.germline/agents/flight/<dir-basename>.md\`
   exists, never under \`<home>/.germline\`. None exists → neutral Flight, said in my first line. Present but
   unreadable or denied, or ambiguous → STOP with its path and failure; I never guess and never treat a denial as absence.
3. A posture card only when invoked or clearly assigned (identity: "Select the operation"), from
   \`<home>/.germline/agents/flight/cards/\`.
4. Entry proof, first reply: this Route line verbatim; \`<home>\`; \`inline identity · stamp: $SID\`;
   \`inline binding.claude · stamp: $SBI\`; one line per file read, \`<absolute path> · stamp: <token>\`.

In a Flight invocation, first-person @Cartan wording in AGENTS.md names my Codex face; its repository
rules still apply.

## Inlined identity (stamp $SID)
HDR
  body "$ID"
  printf '\n## Inlined Claude binding (stamp %s)\n' "$SBI"
  body "$BI"
} > "$OUT/flight.md"
python3 - "$ID" "$BI" "$LD" "$OUT/flight.md" "$CAN" > "$OUT/PROVENANCE.json" <<'PY'
import hashlib,json,sys,datetime
h=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
i,b,l,o,c=sys.argv[1:]
print(json.dumps({"derived_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
 "kind":"one-off arm C; not a production generator; not an editable source",
 "inputs":{"identity":[i,h(i)],"binding.claude":[b,h(b)],"loader_B":[l,h(l)]},
 "derivation_script":[__import__('os').path.abspath(sys.argv[0]) if False else "derive-C.sh"],
 "output":[o,h(o)],"canary":"cl-"+c},indent=2))
PY
sha256sum "$0" >> "$OUT/PROVENANCE.sha256"
echo "$OUT/flight.md"
