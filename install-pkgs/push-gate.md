# push-gate — protected host installation

version:     1.0
hosts:       home
automation:  manual
src-root:    ~/ia-sync

G11, Majkee 2026-12-10: protected approval receipts and root-owned deployed policy
selected. Normal-user tests pass; this seat's `sudo -n true` requires a password,
so this is a concrete **operator-run** recipe, not an installed-state claim.
Only home is qualified as a build host. No other host/login is changed by this task.

## First installation only

Read `germline/programs/push-gate/README.md` first. Review the committed source and
the compiled policy. If any target already exists, STOP and plan an update with
backup/review; these are not blind replacement instructions.

```bash
python3 - <<'PY'
from pathlib import Path
paths = ['/etc/push-gate', '/usr/local/libexec/push-gate', '/usr/local/bin/push-gate', '/var/log/push-gate']
assert not any(Path(p).exists() or Path(p).is_symlink() for p in paths), 'Existing installation: stop and review update/backup'
PY
# All four new target homes must be absent. Any failed command below is STOP.
```

```bash
gate_stage=$(mktemp -d /tmp/push-gate-install-XXXXXXXX)
python3 ~/ia-sync/germline/programs/push-gate/scripts/compile_policy.py ~/ia-sync/zsh/registries/projects.json ~/ia-sync/zsh/registries/push-gate.json > "$gate_stage/policy.json"
python3 -m json.tool "$gate_stage/policy.json"
# Compile as the normal user; inspect the four roots, origin URLs and branches before root copies.
```

```bash
curl -fL https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz -o "$gate_stage/gitleaks.tar.gz"
printf '%s  %s\n' 551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb "$gate_stage/gitleaks.tar.gz" | sha256sum --check
tar -xzf "$gate_stage/gitleaks.tar.gz" -C "$gate_stage" gitleaks
# Pin/check the official archive before extracting; never continue after a failed digest check.
```

```bash
sudo install -d -o root -g root -m 0755 /etc/push-gate /etc/push-gate/approvals /usr/local/libexec/push-gate /var/log/push-gate
sudo install -o root -g root -m 0755 ~/ia-sync/germline/programs/push-gate/scripts/push_gate.py /usr/local/libexec/push-gate/push_gate.py
sudo install -o root -g root -m 0755 "$gate_stage/gitleaks" /usr/local/libexec/push-gate/gitleaks
sudo install -o root -g root -m 0644 ~/ia-sync/germline/programs/push-gate/gitleaks.toml /etc/push-gate/gitleaks.toml
sudo install -o root -g root -m 0644 "$gate_stage/policy.json" /etc/push-gate/policy.json
sudo ln -s /usr/local/libexec/push-gate/push_gate.py /usr/local/bin/push-gate
# Install reviewed files into new root-controlled locations. No Git command runs as root.
```

```bash
sudo install -o "$(id -un)" -g "$(id -gn)" -m 0644 /dev/null /var/log/push-gate/attempts.jsonl
# FIRST INSTALL ONLY, after the absence guard: create an ordinary-user-writable, all-user-readable log.
```

Never re-run that log-creation command on an existing log; it would truncate history.
Keep the stage as installation evidence until checks pass; no cleanup/deletion is implied.

## Verify and record

The check below validates installed protection and source identity, not caller-role
enforcement. From the intended second login, read
`/var/log/push-gate/attempts.jsonl` without changing that login's configuration.
Then the guides seat qualifies its Claude hook: krakens can call the gate; raw push
is refused; local commit still works. Those are separate pending integration checks.

<!-- install:check -->
```bash
python3 - <<'PY'
import hashlib, importlib.util, json, os
from pathlib import Path
src = Path(os.environ['SRC']) / 'germline/programs/push-gate'
installed = Path('/usr/local/libexec/push-gate/push_gate.py')
assert installed.read_bytes() == (src/'scripts/push_gate.py').read_bytes(), 'Program source/install mismatch'
spec = importlib.util.spec_from_file_location('push_gate_check', installed)
gate = importlib.util.module_from_spec(spec); spec.loader.exec_module(gate)
policy = gate.read_json(gate.POLICY, gate.SYSTEM_UID)
gate.protected(policy['scanner']); gate.protected(policy['scanner_config'])
assert hashlib.sha256(Path(policy['scanner']).read_bytes()).hexdigest() == '88f91962aa2f93ac6ab281d553b9e125f5197bbbce38f9f2437f7299c32e5509', 'Pinned scanner mismatch'
assert Path('/usr/local/bin/push-gate').resolve() == installed
assert gate.LOG.is_file() and not gate.LOG.is_symlink() and gate.LOG.stat().st_mode & 0o004, 'Log not readable'
print('Protected program, policy, pinned scanner and readable log present; native-hook qualification remains separate')
PY
```
<!-- /install:check -->

After the actual check and second-login reading succeed:
`bash ~/ia-sync/install-pkgs/run.sh mark push-gate`.
This task has no automatic run block; ordinary deploy never silently invokes sudo.
