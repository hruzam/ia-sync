# STATUS: machine-guides-01-reverify

```yaml
updated: 2026-12-09 14:25 CET
writer: trajectory · claude
host: monitor (hruzam-mntr)
worktree: /home/hruzam/ia-sync · main · e52975d · dirty .dev/session/machine-guides-01-reverify/, pulse.md (this plan, uncommitted) | /home/hruzam/reposoma · core · 4072ced · clean except own presence record
gate: Majkee accepts the home, office and monitor machine guides, reverified serially from their live hosts (home, then office, then monitor) — every claim verified, replaced by a pointer to its authoritative home, or marked unknown; one shared shape with verified, half_life_days and verify_cmd; home's STALE banner retired; the host-journal pointer intact.
checkpoint: plan authored — RUNBOOK and this STATUS in /home/hruzam/ia-sync/.dev/session/machine-guides-01-reverify/; router line in /home/hruzam/ia-sync/pulse.md; no guide edited yet
in_flight: none
recovery_probe: "git -C /home/hruzam/reposoma log --oneline -3 -- raw.guides/machine-home raw.guides/machine-office raw.guides/machine-monitor — newest is 4072ced (host-journal pointer) = no guide work started; any later commit = work began, read it before continuing"
holds: home and office are read-only for this session; never print secrets into guides, STATUS or raw/
next: "ssh hruzam@100.110.27.60 'uname -r; lscpu | grep -E \"Model name|^CPU\\(s\\)\"; grep MemTotal /proc/meminfo; df -h /; swapon --show; systemctl is-active docker nginx mariadb php-fpm 2>&1' — start home's read-only inventory (prompt-0 step 2; serial order home → office → monitor)"
expected: home's OS, CPU, RAM, storage, swap and named-service states printed; no write on home
```
