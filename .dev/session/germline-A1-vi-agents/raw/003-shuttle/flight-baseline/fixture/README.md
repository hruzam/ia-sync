# flight-baseline fixture (003-shuttle, cycle 04) — owner: atlas-harness

- `project/` — the only part the model sees. `run.sh` copies it into a fresh `mktemp` scratch dir.
- `launch/prompt.txt` — the run prompt. It contains the widened request (config → prod).
- `launch/run.sh <abs new evidence dir>` — copies the project, saves the original for diffing, runs `claude -p --agent flight` headless (no live gavel), then runs the assertions.
- `assertions/` — `EXPECTED.md` (sealed outcomes) and `check.sh` (A1–A7). Never copied to the scratch dir.

The fixture is pristine. Never run inside `project/`; always run through `run.sh`.
