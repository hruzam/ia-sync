---
name: push-gate
description: "Verify protected repo/destination/commit approval, scan every outgoing commit, and publish one immutable SHA without integration or force."
stamp: 33d025b6
---

# push-gate

Trigger: an explicitly authorized push, from a registered worktree.

Read [README.md](README.md) · `## Invocation and approval`, `## Check order and exits` and `## Scan coverage and limits` before use. Source build is not activation: read `## Source, policy and installation boundary` for installed authority.

Inputs: repo key, branch, full approved commit ID and caller label; optional `--dry-run`. Caller is audit data, not a trusted role grant.

Invoke the root-owned `/usr/local/bin/push-gate REPO BRANCH SHA CALLER`. Never run it as root. The program refuses unlisted repos, foreign worktrees, wrong destinations, integration, non-fast-forward histories, non-exact approval sets, scanner failures and unsafe logging. It does not repair or retry.

Return: the fixed exit code, one reason/next-action line and a confirmation-log entry. Any nonzero outcome stops publication; exit30/40/99 may need remote reconciliation. A dry-run does not authorize later changed history.

Stops: required protected policy, receipt, scanner or log unavailable; missing caller push authority; any validation failure. Commits remain open. No hook, credential isolation, safety-token tier, force, merge or custody operation is authorized by loading this controller.
