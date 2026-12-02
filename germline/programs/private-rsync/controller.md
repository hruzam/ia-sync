---
name: private-rsync
description: "Copy an edited private, Git-ignored folder from home to office or monitor with rsync: dry run first, home wins, old copies kept aside, nothing deleted."
stamp: f24c7b2e
---

# private-rsync — an edited private folder, from home to one host

**What.** One `rsync` line copies a private, Git-ignored folder from home to office or monitor:
- **Home wins.** A file that differs on the target is replaced. The target's old copy moves to a dated aside folder on
  the target.
- **Nothing is deleted.** Files that exist only on the target stay.
- **Links travel as links.**
- **Modes on the target end up private** (`go-rwx`).

Source: `~/ia-sync/germline/programs/private-rsync/`. Deployed: `~/.germline/programs/private-rsync/`.
Origin: Majkee, relay-X3-tests decision block 53 ("yes rsync": A1 = A5), 2026-12-02. Tested in POINT 101.

**When, and when not.**
- **Use it for folders that are edited:** the vaults `.majkee/` and `.hlm/`, and decisionRag's `.dev/_experiences/`
  and game-bed `raw/`.
- **Not for write-once cargo that agents copy under an approved registry:** that is the private-copy engine
  (`~/ia-sync/_staging/private-copy/`, not promoted). It refuses to replace a file, so it cannot carry edits.

## Rules

1. **Home is the only source.** Run it on home, toward office or monitor. Never from them, never toward home. Edit on
   home only (L22′).
2. **Dry run first, every time.** Read the list, then run the same line without `--dry-run`.
3. **Never `--delete`.**
4. **Trailing `/` on both paths.** `x/` means "the contents of x". Without it on the source, rsync makes `x/x` on the
   target.
5. **One folder and one host per run.**

## Inputs

| Folder | `SRC` on home | `DST`, relative to the target's home | `LABEL` |
|---|---|---|---|
| `.majkee` | `~/reposoma/.majkee/` | `reposoma/.majkee/` | `majkee` |
| `.hlm` | `~/unikuklatrix/nablarva/.hlm/` | `unikuklatrix/nablarva/.hlm/` | `hlm` |
| experiences | `~/unikuklatrix/nablarva/.dev/_experiences/` | `unikuklatrix/nablarva/.dev/_experiences/` | `experiences` |
| game raw | `~/unikuklatrix/nablarva/.dev/session/preference-prediction-X0-first-game/raw/` | the same, without `~/` | `game-raw` |

`HOST` is an SSH alias on home: `office` or `hruzam-mntr`. A new folder: add a row here, through review.

## The line

```sh
SRC=~/reposoma/.majkee/
DST=reposoma/.majkee/
LABEL=majkee
HOST=office
ASIDE=/home/hruzam/.local/share/rsync-aside/$LABEL/$(date -u +%Y%m%dT%H%M%SZ)

rsync -a --checksum --chmod=go-rwx --backup --backup-dir="$ASIDE" --itemize-changes --dry-run "$SRC" "$HOST:$DST"
```

**Real run:** the same `rsync` line without `--dry-run`. Then run the dry run again; it prints nothing when the target
matches home.

**Counts only**, for a report in a shared place (the list itself holds private names):

```sh
( set -o pipefail; rsync -a --checksum --chmod=go-rwx --backup --backup-dir="$ASIDE" --itemize-changes --dry-run "$SRC" "$HOST:$DST" | cut -c1-11 | sort | uniq -c )
```

- `pipefail` preserves a failing rsync exit through the counts pipeline. This filters stdout only; keep stderr private too.
- Choose a fresh `$ASIDE` for each real run; reusing it can replace an earlier saved version of the same file.
- `--checksum` compares content, not times.
- `--backup-dir` is an absolute path on the target, outside every repo. Home is `/home/hruzam` on all three hosts
  (checked 2026-12-02).

## Reading the list

Toward another host, rsync marks a sent file `<`. A local copy marks it `>`.

| Line starts with | Means |
|---|---|
| `<f+++++++++` | new on the target: it will be created |
| `<fc` | differs: home's copy replaces it, and the old one goes to `$ASIDE` |
| `.f...p` / `.f..t` | same content; only the mode or time is set |
| `cL+++++++++` / `cL` | a link created / changed |
| `cd+++++++++` | a folder created |
| `.d` | a folder's mode or time only |

**Files that exist only on the target do not appear.** They stay. To see them, run the reverse dry run. It reads
only, but its source is the target, so **never drop `--dry-run` from it**:

```sh
rsync --dry-run -a --checksum --itemize-changes "$HOST:$DST" "$SRC"
```

Its `>f+++++++++` lines are files on the target that home lacks. Bring any you need to home by hand first.

## Before the first real run on a host (once)

```sh
ssh "$HOST" 'mkdir -p -m 700 ~/.local/share/rsync-aside'
```

This keeps the aside folders private. If the target's parent folder does not exist yet (e.g. a folder new to that
host), check the dry run's first lines; add `--mkpath` only when you mean to create the path.

## Authority

- **Dry runs:** any seat, any time. They change nothing on home or on the target.
- **Real runs to office and monitor:** Majkee, or the germline engineer on a POINT (block 51). No other seat.
- **The aside folders** are never cleaned by this method. Remove them by hand, after checking.

## Stops

Stop, and do not do the real run, when:
- rsync exits non-zero;
- the list shows the folder inside itself (a missing `/`), or any path outside it;
- the host is home, or the run would go toward home;
- any `deleting` line appears (it must not, without `--delete`).

## Return

Counts only in shared places: new, differ, mode/time only, links, folders, exit code. Names stay with the operator.

## Tested (POINT 101, 2026-12-02)

- **A real run on a synthetic pair on home** (rsync 3.5.0). The dry run changed nothing. The real run:
  - replaced the differing file, with the old one in `$ASIDE`;
  - created the new file;
  - kept the target-only file;
  - copied a relative folder link as a link;
  - copied a name with a space;
  - left folders `700` and copied files `600`.

  A second dry run printed nothing.
- **Dry runs only against office** (rsync 3.5.0) **and monitor** (3.5.1) for `.majkee` and `.hlm`, both exit 0. Lines
  were `<f…` as described above. `_experiences` and the game `raw/` do not exist on either host yet.
