# germline — the canonical, vendor-blind global source

**Rule (gaveled 2026-09-25, majkee):** what lives here is the *source* (ia-sync `germline/`; deployed copy: `~/.germline/`); every vendor file derived
from it is a one-way, stamped rendering (`derived from <path> @ <revision> — do not edit here`).
Edit the source, re-render; never edit a rendering. Precedent: `raw.vendor-neutral-agents/ptyra/README.md`.

- `agents/<slug>/identity.md` — an agent's identity, rendered into Claude `.md` / Codex `.toml` wrappers (ia-sync table → deploy).
  **Runtime-load variant (Houston, final fold 2026-10-10):** the wrappers carry only a loader; at entry the agent
  reads `identity.md` → `binding.<vendor>.md` → the nearest project addendum → `cards/<card>.md` and quotes each
  file's `stamp:`. **Stamp rule:** every loaded germline file carries `stamp: <8-hex random token>`, unique per
  file, **regenerated on every edit** (`openssl rand -hex 4`) — a matching token proves the current file was read.
- `skills/skill.<slug>.md` — vendor-neutral methods; the chatbot skills (ChatGPT · Claude.ai) read these files as-is.
- `programs/<name>/` — shared programs: `controller.md` defines trigger, inputs, authority, stops and return;
  `scripts/` holds executable functions and `tests/` their checks. Loaded method/checklist documents carry the
  stamp above; code is identified by its source revision and verification evidence. First program:
  [pane-look](programs/pane-look/controller.md) (Majkee, 2026-12-01, relay-X3-tests POINT 49).
  Deployment copies the bundle; it does not invoke it, install dependencies or grant action authority.
  Every controller starts with YAML frontmatter containing `name` (its directory slug), a one-line
  `description` (what/when), and `stamp` (regenerated on every edit). Keep these fields as single-line
  scalars; use a JSON-style double-quoted description for punctuation. Listing reads only that header.
  [The shared germline loader](skills/skill.germline.md) supplies discovery and selected loading through
  thin native skills: Claude `/germline [name]`, Codex `$germline [name]` or the `/skills` picker.
  Its deterministic reader/tests live in `skills/germline/`. Keep each program's operative knowledge
  beside its scripts in Git; session-only pointers are not a durable knowledge home.

Scope: ~/ia-sync/germline/ is the reviewed global source; deploy.sh copies it to a real host-local ~/.germline/ (never a symlink), while <project>/.germline/ remains that project's separate scoped layer.
Author here in ia-sync, commit, then deploy; live `~/.germline/` is a deploy target, not a source. Deploy is additive:
a file removed at source lingers live until retired by hand (`deploy.sh` lists such ghosts).

Program discovery is derived from controller frontmatter; no separate program index is maintained.
Broader agent/skill discovery remains outside this loader. Historical design + open decisions:
`~/ia-sync/.dev/session/invariance-autonomy/raw/master-brief.2026-09-23.md`.
