# private-copy: approved private files from this host to one other host, never through Git

**Purpose.** Some files are Git-ignored because they are private. They exist on one host only. `private-copy` copies
such files, row by approved row, from the host it runs on to **one** other host (`home`, `office`, `monitor`) over
SSH. Git never carries them. Python 3, standard library only.

**One engine, a registry per project.** The engine holds no project facts. Each project keeps one registry file (paths
and approvals only) inside its own checkout, and every command names it with `--registry`.

**Where it lives.** `~/ia-sync/_staging/private-copy/`: committed to ia-sync, deploy-inert, not promoted. Promotion
waits for the Codex audit (G7). The engine's final home is pending the germline lead.

**What it is for.** Write-once cargo that agents copy, row by approved row. It never replaces a file, so it cannot carry
folders that are edited. Those (the vaults `.majkee/` and `.hlm/`, decisionRag's notes) go by `rsync` from home:
`/germline private-rsync` (Majkee, block 53).

**Authority.** Every row ships unapproved. The first real copy of a row to another host needs Majkee's word for that
row, that host and that direction.

## Commands

```sh
python3 ~/ia-sync/_staging/private-copy/private_copy.py --registry <project>/<registry>.json --list
python3 ~/ia-sync/_staging/private-copy/private_copy.py --registry <project>/<registry>.json --to office --entry <id>
python3 ~/ia-sync/_staging/private-copy/private_copy.py --registry <project>/<registry>.json --to office --entry <id> --apply
```

- **`--registry` is required** for `--list`, the dry run and `--apply`. A relative path is taken from the current
  folder. The file must be a regular file, not a symlink, with no symlinked folder above it, at most 1 MiB.
- **`--list`** prints `{"names": [{"name", "approved", "operator_only"}]}`. It reads no cargo and checks no identity.
- **The dry run is the default.** It plans on this host and sends the other host the list only: names, sizes, modes,
  times and checksums, **no file bytes**. The other host checks everything it would write, and writes nothing.
- **`--apply`** sends the bytes and writes. It needs one host named in the registry and one approved row.
- Before either, the sender asks the other host who it is (`--probe`): its host name, and the digests of its registry
  and engine. Any difference stops the run with `HOST`, and nothing is sent.

Output is one JSON line: `{"names": [{"name", "size"}], "counts": {"nodes", "bytes", "existing", "created"}}`, or
`{"error": "<CODE>"}` with exit 1.

### Layout rules both hosts must meet

- **The registry sits inside the project**: `~/<hosts[this host].project>/…`. A registry elsewhere stops with
  `REGISTRY` (checked after the identity check, before any cargo is read). Both hosts keep it at the same path inside
  the project, with the same content.
- **The engine sits under the account home**, at the same path on both hosts (one checkout or one deploy). An engine
  outside the home stops with `PATH`, before any cargo is read.
- The sender starts the other end over SSH as
  `python3 <engine path from home> --probe|--receive --project <hosts[target].project> --registry <registry path in project>`.
  All three are plain relative paths, checked against the deny list at both ends. No cargo path is ever in the
  command. `--probe` and `--receive` are not for hand use.

## The registry

Paths only, never contents. Registries may be public.

```json
{"version": 1, "machines_file": "ia-sync/machines.json",
 "hosts": {"home": {"ssh": "hruzam@hruzam", "project": "unikuklatrix/nablarva"},
           "office": {"ssh": "office", "project": "unikuklatrix/nablarva"}},
 "entries": [{"id": "run-evidence", "base": "home", "path": ".local/share/nablarva/relaytest/runs",
              "approved_by": null,
              "children": {"pattern": "^[0-9]{8}T[0-9]{6}Z-[0-9a-f]{8}$", "requires": "summary.json"},
              "link_targets": ["/home/hruzam/relaytest-bin/codex"]}]}
```

An operator-only row looks like this (a syntax example; no such row exists):
`{"id": "<id>", "base": "project", "path": "<folder>/.majkee", "operator_only": true, "approved_by": null}`.
Reposoma's registry, `registry.reposoma.json`, has its hosts and no rows: its `majkee-vault` row was retired by block 53.

- **`machines_file`**: `~/ia-sync/machines.json`, relative to the account home. Host names and Tailscale node ids
  come from there; the registry does not repeat them.
- **`hosts`**: only the SSH target and the project folder (relative to that host's home).
- **`entries`**: `id`; `base` (`home` or `project`); `path` (plain relative: no `..`, no glob, not absolute; never a
  `.git` or `.hlm` component); `approved_by`.
  - **`approved_by`** is `null` until Majkee approves the row. Then it reads `"majkee · <decision reference> · <date>"`.
    Planning and copying refuse a row without it. It is a review gate: write it only on his recorded word.
  - **`children`** (optional) copies only the child folders whose names match `pattern` and that hold the `requires`
    file. Nothing locks a folder for its whole life: choose quiet, finished ones.
  - **`link_targets`** (optional): a symlink inside the cargo travels as a link, unfollowed, only if its literal
    target is listed here. Each listed target is an absolute path in its one canonical spelling: no leading `//`,
    no `//`, `/./` or trailing `/` inside, or the registry is refused. `//x` is the same folder as `/x` on Linux, but
    a lexical check reads it as another path (Codex audit G7, F1). The deny check also reads a leading `//` as `/`,
    at both ends.
  - **`operator_only`** (optional, `true`/`false`): only Majkee runs this row, from a terminal (see OPERATOR). A row
    whose `path` has a `.majkee` component must have `"operator_only": true`, or the registry is refused.

## What never moves, whatever the registry says

- the account's real `~/.claude/` and `~/.codex/` (each host signs in on its own), and other key and cloud
  folders such as `~/.ssh/` and `~/.gnupg/`;
- the test login home `~/.local/share/nablarva/sandbox-home/` (one nablarva fact kept in the code on purpose);
- any path with a `.git` or `.hlm` component;
- any path with a `.majkee` component, except inside an `operator_only` row whose own `path` names `.majkee` (only
  that row's own `.majkee`; another `.majkee` below its root is still refused);
- login, token and key files by name, such as `auth.json`, `.credentials.json`, `*token*.json`, `*.pem` or
  `id_ed25519*`, anywhere in the cargo, `.majkee` included;
- a link whose target is in any of the above, `.majkee` included.

The full list is `_deny` in `private_copy.py`; that is its only copy. Evidence folders named `home/.codex/` inside a
run are not the account's CLI home, and they may travel. The deny list recognises known paths and names; it does not
find a renamed credential by its contents.

Also refused: a symlinked row root or any symlinked folder above it, and a link whose target is not listed
(`LINK`); folders not `0700`, files not `0600` or `0700`, hardlinked files, and anything not owned by you (`MODE`);
special files and a missing row root (`PATH`). Project cargo (`base: project`) must be Git-ignored and untracked on
**both** hosts.

**The plan is a snapshot.** Each file is read once, while planning, and checked not to change during that read
(`CHANGED`). A change after planning is not sent: the next run sees it.

## OPERATOR: rows only Majkee runs

An `operator_only` row runs only from a terminal, with the row id typed by hand.

- Before any identity check or cargo read, **dry run included**, the sender needs a terminal on stdin. It asks on
  stderr: `operator-only row '<id>': type the row id to continue: ` and reads one line. Only the exact id goes on;
  anything else, or no terminal, stops with `OPERATOR`. An unapproved row stops earlier, with `UNAPPROVED`, unasked.
- The dry run is gated too, because planning reads every cargo file to checksum it and prints the names.
- The other host does not ask again. Same registry and engine digests mean the sender ran the gate.
- **Observed:** in a Claude Code tool shell, stdin and stdout are not terminals and opening `/dev/tty` fails with
  `ENXIO`, so an agent is refused. Codex's shell is not verified.
- **This is a friction gate, not a security boundary.** A program can fake a terminal. A program that imports this
  module and calls `build_plan(operator_confirmed=True)` also skips it, and the other host then lifts the deny too.
  Keeping agents out of `.majkee` copies still rests on agent discipline. Do not describe this gate as more than that.

### The vaults do not travel by this tool

Majkee chose `rsync` for `.majkee/` and `.hlm/` (block 53): they are edited on home, and this engine stops on every
edited file (`CONFLICT`). Their 21 relative folder links (`LINK`) and new `0644` notes (`MODE`) were blockers here, and
are moot there. The engine keeps its operator-only gate and its `.majkee` lift for a possible future row; no such row
exists. Majkee's help: `~/reposoma/.majkee/helpers/private-copy/HELP.md`. Pointer: `/guide private-copy`.

## On the target

- The whole selection is checked before anything is written.
- Missing files are created. Identical files are skipped. **Any existing file that differs stops the run**, whether
  it is older or newer: there is no overwrite.
- Nothing is ever deleted.
- New files appear atomically, never over an existing one. A race can leave part of a batch of new files written, but
  never an overwrite; a second run skips what is already there and identical.
- Modes (`0700` / `0600`) and modification times are kept.
- **Linux only on the target:** each new file is written as an anonymous `O_TMPFILE` and then linked into place
  with `linkat` through `/proc/self/fd`, which fails rather than replaces. A filesystem or kernel without these
  stops with `ATOMIC`.

**Both hosts need the same engine and the same registry** before a copy. The probe and the packet both carry the
registry and engine digests, and the packet a protocol version; either end refuses on any difference. The tool never
uploads itself. The checksums travel inside the packet; they are never printed.

Each end checks who it is from its own account: `HOME` must be the account home, its short hostname must map to a
logical name in `~/ia-sync/machines.json`, and `tailscale status --json` must report that row's `Self.ID`. The
receiver also checks that this host's project is the `--project` it was given (`HOST`).

SSH runs with `BatchMode=yes` and strict host-key checking. Limits per run: 64 MiB of file bytes, 10,000 nodes,
a 1 MiB manifest.

## Output and reason codes

Names, sizes, counts and one fixed code. Never file contents, never hash values, never raw errors from SSH.

| Code | Meaning |
|---|---|
| `REGISTRY` | no `--registry`, a registry outside the project, a malformed registry or row (bad paths, `.git`/`.hlm`, `.majkee` without `operator_only`), or the row does not exist |
| `UNAPPROVED` | the row has no `approved_by` (or no path yet) |
| `OPERATOR` | an `operator_only` row without a terminal on stdin or without the exact row id typed |
| `HOST` | unknown host, the same host as the source, an identity that does not match `machines.json`, a project that is not `--project`, or a probe answer that does not match |
| `PATH` | a missing row root, a special file, a name that is not a plain relative name, or an engine outside the account home |
| `DENIED` | a path or file on the deny list above |
| `LINK` | a symlinked root, parent or registry, or a link whose target is not listed |
| `MODE` | a folder not `0700`, a file not `0600`/`0700`, a hardlinked file, or a file not owned by you |
| `TRACKED` | project cargo tracked by Git |
| `NOT_IGNORED` | project cargo not Git-ignored (on either host) |
| `CONFLICT` | an existing target file differs, or something else stands at that name |
| `CHANGED` | a source file changed while it was being read |
| `PROTOCOL` | a damaged, truncated or mismatched packet (version, engine or registry), or a malformed far-end call |
| `TRANSPORT` | SSH or the remote end failed |
| `LIMIT` | over a size or count limit (a registry over 1 MiB included) |
| `ATOMIC` | the target filesystem cannot publish files atomically without overwriting |

## Tests

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s ~/ia-sync/_staging/private-copy/tests
```

Offline only: two temporary account homes, a temporary Git project in each with its own registry file, and a fake
runner in place of SSH that plays `--probe` and `--receive` through the engine's own entry point, in process. Identity
is a stub or a tripwire. The real CLI runs only where it touches nothing (`--list`, refusals before any identity
check, with a bogus `HOME` and no terminal). The tests never use SSH, tmux or `tailscale`, never read the real private
folders (`.majkee` is a synthetic folder), and never reach another host.

## Later

The sandbox-login deny is the one project fact left in the code; it could move to a registry deny that can only add.
