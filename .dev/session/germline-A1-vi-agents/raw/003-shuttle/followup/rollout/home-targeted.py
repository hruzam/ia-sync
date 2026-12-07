#!/usr/bin/env python3
"""Task-only home exception: preserve its existing Oraculum model; no Codex-wide leg."""
from pathlib import Path
import hashlib,importlib.util,json,os,subprocess,sys,tomllib
sys.dont_write_bytecode=True
SOURCE=Path('/tmp/cartan-flight-integration.l4xhnl3_/work')
COMMIT='eaff10f8717a5003672e30ef71a85cf799733cea'
HOME=Path.home()
STATE=Path(sys.argv[1]).resolve()
APPLY=len(sys.argv)>2 and sys.argv[2]=='--apply'
spec=importlib.util.spec_from_file_location('checked',SOURCE/'.dev/session/germline-A1-vi-agents/raw/003-shuttle/followup/rollout/flight_deploy.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
manual=('codex/skills/octopus/SKILL.md','codex/skills/medusa/SKILL.md','claude/agents/flight.md')
def snapshot():
    h.source_checks(SOURCE,COMMIT,h.BASE)
    identity=h.host_identity(SOURCE)
    assert identity['logical']=='home'
    targets={}
    for src,dst in h.TARGETS.items():
        live=h.file_record(HOME/dst)
        assert live['sha256']==h.sha_bytes(h.git_show_bytes(SOURCE,h.BASE,src)),('unknown target drift',dst)
        targets[src]=live
    profiles={src:h.file_record(HOME/dst) for src,dst in h.CODEX_PROFILES.items()}
    live=tomllib.loads((HOME/'.codex/oraculum.config.toml').read_text())
    expected=tomllib.loads((SOURCE/'codex/profiles/oraculum.config.toml').read_text())
    assert live.pop('model')=='gpt-6.1-sol'
    assert expected.pop('model')=='gpt-6-astra'
    assert live==expected,'unexpected profile drift beyond protected model choice'
    assert profiles['codex/profiles/oraculum.config.toml']['mode']=='0o600'
    assert profiles['codex/profiles/houston.config.toml']['sha256']==h.sha_file(SOURCE/'codex/profiles/houston.config.toml')
    protected={p:h.file_record(HOME/p) for p in h.PROTECTED}
    assert not (HOME/'.claude/skills/runbook').exists()
    return {'identity':identity,'targets':targets,'profiles':profiles,'protected':protected}
STATE.mkdir(mode=0o700,parents=True,exist_ok=True)
os.chmod(STATE,0o700)
before=snapshot()
env=dict(os.environ);env.pop('MACHINE_NAME',None)
r=h.run(['bash','deploy.sh','--germline-only','--dry-run'],cwd=SOURCE,env=env)
(STATE/'targeted.dry-run.log').write_text(r.stdout)
assert r.returncode==0 and 'HOLD' not in r.stdout and 'REFUSE' not in r.stdout
expected={'agents/flight/'+p for p in ('identity.md','binding.codex.md','binding.claude.md','cards/work.md')}
rows=h.rsync_rows(r.stdout);seen=set();metadata=[]
for code,path in rows:
    if path in expected:
        assert code.startswith('>f') and '+' not in code
        seen.add(path)
    else:metadata.append(h.allow_mtime_only('germline',code,path,SOURCE,HOME))
assert seen==expected,(seen,expected)
assert not any('[dry] UPDATE' in line or '[dry] CREATE' in line for line in r.stdout.splitlines())
pre={'stage':'preflight','utc':h.utc(),'source_commit':COMMIT,'before':before,'dry_sha256':h.sha_bytes(r.stdout.encode()),'metadata_rows':metadata,'manual':list(manual),'reason':'Preserve the live home-only Oraculum model gpt-6.1-sol; no profile or Codex-wide copy.'}
if not APPLY:
    h.write_json(STATE/'targeted.preflight.json',pre)
    print(json.dumps({'stage':'preflight','state':str(STATE),'host':'home','targets':len(before['targets']),'germline_updates':len(seen),'manual_copies':list(manual),'protected_model':'gpt-6.1-sol'}));sys.exit(0)
saved=json.loads((STATE/'targeted.preflight.json').read_text())
assert saved['before']==before,'state changed since reviewed preflight'
backup=h.backup(HOME,STATE)
h.write_json(STATE/'targeted.receipt.json',{'stage':'in_flight','utc':h.utc(),'backup':backup,'reason':pre['reason']})
assert snapshot()==before,'drift while backing up; no copy started'
r=h.run(['bash','deploy.sh','--germline-only'],cwd=SOURCE,env=env)
(STATE/'targeted.deploy.log').write_text(r.stdout)
assert r.returncode==0 and 'HOLD' not in r.stdout and 'REFUSE' not in r.stdout
for src in manual:
    dst=HOME/h.TARGETS[src];h.require_regular(dst,'existing manual target')
    r=h.run(['install','-m','0644',str(SOURCE/src),str(dst)])
    assert r.returncode==0
post={src:h.file_record(HOME/dst) for src,dst in h.TARGETS.items()}
assert all(v['sha256']==h.sha_bytes(h.git_show_bytes(SOURCE,COMMIT,src)) for src,v in post.items())
assert {src:h.file_record(HOME/dst) for src,dst in h.CODEX_PROFILES.items()}==before['profiles']
assert {p:h.file_record(HOME/p) for p in h.PROTECTED}==before['protected']
assert not (HOME/'.claude/skills/runbook').exists()
receipt={'stage':'verified','utc':h.utc(),'identity':before['identity'],'source_commit':COMMIT,'backup':backup,'targets':post,'profiles_preserved':before['profiles'],'protected_preserved':before['protected'],'reason':pre['reason']}
h.write_json(STATE/'targeted.receipt.json',receipt)
print(json.dumps({'stage':'verified','state':str(STATE),'targets':len(post),'profiles_preserved':True,'protected_preserved':True}))
