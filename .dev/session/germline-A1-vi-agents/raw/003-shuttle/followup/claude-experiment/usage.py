#!/usr/bin/env python3
"""Extract per-run cost and behaviour from one Claude stream-json file. Read-only.
Usage: python3 -I usage.py <stream.jsonl>  -> one JSON object on stdout.
Requests are deduplicated by assistant message.id (stream-json repeats an id per content block);
'processed_input' = input + cache_creation + cache_read, summed over distinct requests."""
import json,sys
reqs={};tools=[];init={};result={}
for line in open(sys.argv[1],encoding='utf-8'):
    try: e=json.loads(line)
    except ValueError: continue
    t=e.get('type')
    if t=='system' and e.get('subtype')=='init':
        init={'model':e.get('model'),'cwd':e.get('cwd'),'agents':e.get('agents'),
              'skills_of_interest':sorted(s for s in (e.get('skills') or []) if s in ('octopus','medusa','runbook'))}
    elif t=='assistant':
        m=e.get('message',{}); u=m.get('usage') or {}
        if m.get('id'): reqs[m['id']]={k:u.get(k,0) or 0 for k in
            ('input_tokens','cache_creation_input_tokens','cache_read_input_tokens','output_tokens')}
        for c in m.get('content',[]) or []:
            if c.get('type')=='tool_use':
                i=c.get('input',{}); tools.append([c.get('name'),i.get('file_path') or i.get('command') or i.get('pattern')])
    elif t=='result':
        result={k:e.get(k) for k in ('subtype','is_error','num_turns','duration_ms','duration_api_ms','total_cost_usd','usage')}
tot={k:sum(r[k] for r in reqs.values()) for k in ('input_tokens','cache_creation_input_tokens','cache_read_input_tokens','output_tokens')}
tot['processed_input']=tot['input_tokens']+tot['cache_creation_input_tokens']+tot['cache_read_input_tokens']
print(json.dumps({'init':init,'requests':len(reqs),'per_request_sum':tot,'tool_uses':tools,
  'result':result,'note':'total_cost_usd is API-equivalent only; no subscription inference'},indent=1))
