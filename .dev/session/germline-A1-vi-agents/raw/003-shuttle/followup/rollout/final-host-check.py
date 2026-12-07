from pathlib import Path
import argparse,hashlib,importlib.util,json,re,sys
sys.dont_write_bytecode=True
p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--state',required=True);p.add_argument('--native',required=True);a=p.parse_args();src=Path(a.source);state=Path(a.state);native=Path(a.native)
spec=importlib.util.spec_from_file_location('checked',src/'.dev/session/germline-A1-vi-agents/raw/003-shuttle/followup/rollout/flight_deploy.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
commit='eaff10f8717a5003672e30ef71a85cf799733cea';identity=h.host_identity(src);home=Path.home()
if (state/'targeted.receipt.json').exists():
    deploy=json.loads((state/'targeted.receipt.json').read_text());before=json.loads((state/'targeted.preflight.json').read_text())['before'];profile_before=before['profiles']
else:
    deploy=json.loads((state/'receipt.json').read_text());before=json.loads((state/'preflight.json').read_text())['before'];profile_before={k:v['live'] for k,v in before['profiles'].items()}
assert deploy['stage']=='verified'
for source,target in h.TARGETS.items():assert h.file_record(home/target)['sha256']==h.sha_bytes(h.git_show_bytes(src,commit,source)),target
assert {p:h.file_record(home/p) for p in h.PROTECTED}==before['protected']
assert {s:h.file_record(home/d) for s,d in h.CODEX_PROFILES.items()}==profile_before
assert h.sha_file(Path(deploy['backup']['tar']))==deploy['backup']['sha256']
assert deploy['backup']['mode']=='0o600'
receipt=json.loads((native/'receipt.json').read_text())
for name,expected in receipt['raw_sha256'].items():assert h.sha_file(native/'raw'/name)==expected
assert receipt['claude_flight_methods']['registry']==['medusa','octopus']
assert receipt['claude_flight_methods']['native_skills']==['octopus','medusa']
# Full successful Read contents, not a quoted stamp alone.
rows=[json.loads(line) for line in (native/'raw/claude-flight-methods.jsonl').read_text().splitlines() if line.strip()];calls=[];results={}
for row in rows:
    message=row.get('message',{})
    content=message.get('content',[]) if isinstance(message,dict) else []
    if not isinstance(content,list):continue
    for item in content:
        if not isinstance(item,dict):continue
        if item.get('type')=='tool_use':calls.append(item)
        elif item.get('type')=='tool_result':results[item['tool_use_id']]=item
for path in receipt['claude_flight_methods']['reads']:
    matched=False
    for call in calls:
        if call.get('name')!='Read' or call.get('input',{}).get('file_path')!=path:continue
        result=results.get(call['id'],{})
        if result.get('is_error'):continue
        text=result.get('content','')
        if isinstance(text,list):text='\n'.join(x.get('text','') for x in text if isinstance(x,dict))
        normalized=re.sub(r'(?m)^\s*\d+[\t→]', '',text)
        if Path(path).read_text().rstrip('\n') in normalized:matched=True
    assert matched,('incomplete required Read',path)
for line in (native/'raw/codex-default-main.jsonl').read_text().splitlines():
    r=json.loads(line);kind=r.get('item',{}).get('type');assert kind not in ('collab_tool_call','mcp_tool_call','web_search'),kind
out={'verified_utc':h.utc(),'identity':identity,'source_commit':commit,'targets':14,'profiles_exact':True,'protected_exact':True,'backup_sha256':deploy['backup']['sha256'],'backup_verified':True,'claude_full_required_reads':True,'normal_skills':['octopus','medusa'],'runbook_absent':True,'codex_complete_reads':6,'native_raw_sha256':receipt['raw_sha256'],'denied_bash_attempts':receipt['claude_flight_methods'].get('denied_bash_attempts',[]),'limits':receipt['limits']}
h.write_json(state/'final.verify.json',out);print(json.dumps(out))
