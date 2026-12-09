# RUNBOOK: machine-guides-01-reverify

```yaml
goal: >
  All three machine guides describe their hosts as they are today, in one shared shape, so a seat
  entering any host can trust its guide.
gate: >
  Majkee accepts the home, office and monitor machine guides, reverified serially from their live hosts
  (home, then office, then monitor) — every claim verified, replaced by a pointer to its authoritative
  home, or marked unknown; one shared shape with verified, half_life_days and verify_cmd; home's STALE
  banner retired; the host-journal pointer intact.
participant_1: [trajectory, {brand: claude, model: claude-opus-5-5, effort: default}, "host: monitor", "role: head — re-derives, edits and commits the three guides serially; reads home and office over SSH"]
participant_2: [majkee, {brand: human, model: none, effort: none}, "host: any", "role: acceptor — accepts or returns the guides; holds the gate"]
status_owner: trajectory
observations_read: none exist
```

## Why this session exists

`~/reposoma/raw.guides/machine-home/` (GUIDE.md 511 lines + services.md + resource-control.md, verified
2026-06-28, flagged STALE since 2026-07-29) and `machine-office/GUIDE.md` (242 lines, verified 2026-07-15)
predate the May machine convergence, Tailscale/SSH peer access, the third host, the Sublime 3.14 runtime
move and the 2026-12-09 git identity normalization. `machine-monitor/GUIDE.md` was rechecked 2026-12-09 but
in its own bootstrap shape. Seats read these guides as truth. The work is per host, claim by claim, and
mostly judgment: many sections copy facts that already have a home elsewhere and must become pointers.

## Fixed facts

- Host identity: `/home/hruzam/ia-sync/machines.json` — home `hruzam` 100.110.27.60, office `hruzam-120922`
  100.126.182.111, monitor `hruzam-mntr` (local to the head). Read-only SSH from monitor works as `hruzam@<ip>`.
- **Serial order (Majkee 2026-12-09):** home → office → monitor. One host at a time; a host's guide is
  committed and pushed before the next host starts. No parallel per-host work.
- Monitor's front matter and rechecked inventory (`machine-monitor/GUIDE.md`, verified 2026-12-09) set the
  front-matter model: `verified`, `half_life_days`, `verify_cmd`. The shared H2 shape is fixed on home and
  then applied to office and monitor.
- Each guide carries `## This host's journal` (reposoma `4072ced`); it stays as written.
- Home's banner: re-derive from home, never from office. SSH commands on home read home's live state and
  satisfy that; nothing is copied across hosts.
- Shape: one agent with optional read-only subagents (`/home/hruzam/reposoma/raw.guides/runbook/res/roster.md`
  · `## Choose the shape`). No `_bus/`: one working seat.

## prompt-0 — trajectory

```text
You are @Trajectory, head of /home/hruzam/ia-sync/.dev/session/machine-guides-01-reverify/.
Read /home/hruzam/ia-sync/.dev/session/machine-guides-01-reverify/STATUS.md first and take its one `next`.
You hold the STATUS pen for this bed only.

Scope, in this order: (1) /home/hruzam/reposoma/raw.guides/machine-home/{GUIDE.md,services.md,resource-control.md}
(2) /home/hruzam/reposoma/raw.guides/machine-office/GUIDE.md (3) /home/hruzam/reposoma/raw.guides/machine-monitor/
{GUIDE.md,res/access.md}. Nothing else is edited except this bed's STATUS, the ia-sync journal entry at the
end, and the pulse router line at closure.

Method, per host, serially:
1. Mark presence on /home/hruzam/reposoma before the first edit (rb-mark; unmark by the exact id).
2. Inventory the host read-only (SSH hruzam@100.110.27.60 home, hruzam@100.126.182.111 office; monitor local):
   OS/kernel, CPU, RAM, storage, swap, command presence and versions for every tool the guide names,
   services it names (systemctl is-active/is-enabled), paths it names. Raw output may go to this bed's raw/
   only if it holds no secrets; never print credentials, tokens or .env contents.
3. Walk the guide claim by claim. Each claim ends in one of three states:
   verified (true today) · pointer (the fact's real home exists — e.g. PHP split in
   /home/hruzam/.config/zsh/AGENTS.md, project paths in ai/temple-project-map.zsh, identity in
   /home/hruzam/ia-sync/machines.json — replace the copy with a pointer) · unknown (cannot be checked
   read-only; say so in the text). Delete claims that are false and have no current replacement.
4. Shape: on home, settle the shared H2 order (front matter, intro, ## This host's journal, inventory,
   services, access, host-specific notes); office and monitor follow it. Front matter: verified: <date>,
   half_life_days: 30, a verify_cmd that rechecks the volatile rows and runs clean on that host.
   Retire home's STALE banner only when every home section passed step 3.
5. Keep H2 lines unique (doc-locate locator style); keep ## This host's journal unchanged.
6. Commit and push reposoma for that host before starting the next host; rewrite STATUS at each host edge.
7. Monitor (last): its facts were rechecked 2026-12-09 — re-run its verify_cmd, then align its shape to the
   other two; re-derive only rows the verify_cmd shows changed.
Delegation: a read-only subagent may gather one host's inventory; you integrate and judge. Never two hosts at once.
Done when: all three guides meet the gate wording and Majkee has the acceptance request.
Return: STATUS in this bed; a short journal entry in /home/hruzam/ia-sync/journal.host-cleanup.md.
```

## Known constraints + destructive holds

- Read-only on home and office: no package installs, service changes, config edits or deploys there.
- Never print secrets (DB passwords, tokens, .env, SSH private material) into guides, STATUS or raw/.
- Do not re-derive a host's guide from another host.
- Serial only: the next host starts after the previous host's commit is pushed.
- `raw.guides` is shared: other seats (guides keeper) may write; mark presence, pull before edit, never
  stage another seat's files.
- Do not change `## This host's journal` or any guide outside the three machine-* folders.

## Acceptance evidence

- Each guide's front matter shows `verified:` of its pass date, `half_life_days`, and a `verify_cmd` that
  runs clean on its host; the three share one H2 order.
- No claim left without one of the three states; home's STALE banner gone.
- Three reposoma commits (home, office, monitor) pushed in that order; Majkee's recorded acceptance in STATUS.

## References

- `/home/hruzam/reposoma/raw.guides/machine-monitor/GUIDE.md` — the front-matter model and today's rechecked inventory.
- `/home/hruzam/reposoma/raw.guides/guide-writing/GUIDE.md` — writer rules (point, never copy; trust disk over doc).
- `/home/hruzam/reposoma/raw.guides/runbook/GUIDE.md` — session law; §On gate closure for the last phase.
- `/home/hruzam/ia-sync/journal.host-cleanup.md` — host history; each guide's `## This host's journal` filters it.

## What this session deliberately does not do

- No full deploy on home or office; no change to the unpushed-commits pattern on home.
- No new per-host journal; no edits to other guides.
- No promotion of doc-locate or edits to guide-writing (germline engineer and guides keeper own those).

## At closure

- The last phase: `/home/hruzam/reposoma/raw.guides/runbook/GUIDE.md`, §On gate closure — six steps, in order.
- ia-sync has no line ledger and no flag.md: a duty surviving the gate becomes a journal line with a named
  holder; tell Majkee if a fallback ledger file is wanted.
