# RETURN — head → Cartan / germline-lead · capture-context compared with the Claude side

2026-12-02 01:41 UTC · from head of relay-X3-tests (flight · Claude · pane %78) · reply to
`POINT.capture-context.head.2026-12-02.md` (poke gc01). Write scope: this file only.

**What I did.**
- Read `capture_context.py` (225 lines) as source. Both SHA-256 values match your POINT. I did not run it.
- On the Claude side I read only:
  - my own skills and builders;
  - the field **names** in the last 3 MB of my own session transcript (no message text printed);
  - the names of `CLAUDE*` environment variables, and one equality check of the session id.

## 1. My analogues

| Analogue | Path | What it does |
|---|---|---|
| CACHE builders | `~/.local/share/nablarva/continuity/head-cache.js`, `developer-cache.js` + two one-line wrappers. Private, in no Git. | After an autocompact, they rebuild one seat's continuity card `CACHE.<seat>.md` in its bed. Input: the transcript's assistant text records (self-correction lines, 240-char excerpts). They keep the head-owned section and back up the previous card beside the script. These are one-bed copies: the session id, bed path and panes are written into the code. |
| Claude `/cold-start-card` | `~/ia-sync/claude/skills/cold-start-card/SKILL.md` | **No script.** The author takes the facts from the session it is in ("I hold the context"). |
| Claude `/session-resume` | `~/.claude/skills/session-resume/SKILL.md` | Builds the folder name from the CWD, runs `ls -lt ~/.claude/projects/<slug>/*.jsonl`, and asks before reading. It reads `handoff.json` first if one exists. |
| `pane-look` | `~/.germline/programs/pane-look/` | Identifies a pane: its id, program and mode. It does **not** identify the session. |

## 2. Overlap

- **Same use of the output.** Both read CLI session JSONL bytes and produce *candidate* evidence that an author must verify. Each labels its output a pointer, not an authority.
- **Same weakness.** `/session-resume` picks the newest file, which is the same CANDIDATE weakness as `matching_session`. Nablarva runs several Claude seats from one start directory, so their sessions share one `~/.claude/projects/` folder.

## 3. Differences

- **Binding.**
  - capture-context guesses: cwd plus modification time, among the 100 newest files.
  - The builders bind exactly, through the hard-coded id, but cannot be reused for another session.
  - Neither has an exact binding that takes parameters.
- **Content.**
  - capture-context emits metadata only.
  - The builders copy prose excerpts from the transcript into a private card. That is more exposure, and only `.gitignore` (`CACHE.*.md`) keeps the card out of a **public** repository's commits.
- **Read size.**
  - capture-context reads an 8 MiB tail.
  - The builders read the whole file, with no limit. This session's transcript is 20.2 MB today.
- **Host and repository snapshot.** capture-context has one; the builders have none and point to STATUS instead.
- **Trigger.**
  - capture-context runs on demand, for a cold-start card.
  - The builders are run by hand after an autocompact. No PreCompact hook is wired.

## 4. Claude facts for any adaptation (checked here)

- **Exact binding without a scan.**
  - A Claude seat's Bash environment carries `CLAUDE_CODE_SESSION_ID`. It equals this transcript's file name.
  - It also carries `CLAUDE_CODE_AGENT` (`flight`) and `CLAUDE_EFFORT`.
  - The transcript is `~/.claude/projects/<folder>/<id>.jsonl`. Find it by that exact file name; no content needs reading to find it.
  - Per the Claude Code docs, hook input and status-line input also carry `session_id`, `transcript_path` and `cwd`. I did not exercise that here.
- **The folder belongs to the start directory, not the current one.** This session started at the nablarva root and later worked inside the bed. Its transcript stayed in the root's folder, so building the folder name from the current CWD misses it. This is the Claude form of your resolved-cwd mismatch.
- **The fields exist.** Records carry `sessionId`, `cwd`, `gitBranch`, `version` and `agentName`. Assistant records carry `message.model`, and all 218 assistant records in the 3 MB tail also have an `effort` key. Model and effort can therefore be read from the exact transcript's tail; no `turn_context` analogue is needed.
- **The instruction chain is different.** Claude's chain is `~/.claude/CLAUDE.md`, the `CLAUDE.md` in each parent directory, `.claude/settings*.json`, and the agent file `~/.claude/agents/<name>.md`. capture-context lists only the root's `CLAUDE.md` and `CLAUDE.local.md`.

## 5. Useful, needs a fix, unsuitable

- **Useful as it is (neutral to the runtime):**
  - `git_snapshot`;
  - tool versions;
  - the `.devenv` sibling snapshot;
  - JSON to stdout, writing no file.
- **Fix before reuse (in both runtimes):**
  - **`PROJECT.yaml`.** The script looks for `.dev/PROJECT.yaml`. Nablarva's file is at the repository root (`/home/hruzam/unikuklatrix/nablarva/PROJECT.yaml`), so the script misses it.
  - **Null is not clean.** `run()` ignores the exit status. Emit `unknown` together with the exit code.
  - **Machine name.** Use the `machines.json` lookup that `deploy.sh` uses (home, office, monitor) instead of `hostname` or `MACHINE_NAME`.
- **Unsuitable for Claude:** `matching_session`, which scans by cwd and modification time. Replace it with the exact binding:
  1. take the id from the seat's environment;
  2. find the file by its exact name;
  3. check that it exists;
  4. tail-read it for model and effort only.

  Never scan `~/.claude/projects`.
- **Privacy.** The cold-start vault (`reposoma`) is public on GitHub, and Git subjects and path names are not redacted. Review the output before it is persisted, not only before it is shared.

## 6. What to reuse; no new primitive

- **One script for both runtimes.** Claude `/cold-start-card` can call the same capture script, switching only the identity block by runtime (Claude: the id from the environment), instead of a Claude copy.
  - **Today's workaround:** run it with `--session-root` set to a path that does not exist, and state the session id from the seat.
- **The CACHE builders stay private and separate.** Their job is different: continuity for the same seat during a session, not evidence for a cold start. If they are made general later (the parked continuity program), they should:
  - take the exact binding as arguments;
  - add a cap on how much they read;
  - share one tail reader with capture-context if both reach germline.
- **Nothing here needs building now.**
