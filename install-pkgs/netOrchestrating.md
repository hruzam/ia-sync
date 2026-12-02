# netOrchestrating — retired install task

version:     1.1
hosts:       home office
automation:  manual

POINT 80 / Majkee decision 41, 2026-12-02 retires the remote-task box. Do not install
this old relay into it. Historical instructions are retained at
`maintenance/remote-retirement/netOrchestrating.md`, outside the runner's task scan.
No external application code or existing data is removed by this task.

<!-- install:check -->
```bash
echo "RETIRED: old remote-task box; do not install netOrchestrating from this recipe"
exit 1
```
<!-- /install:check -->
