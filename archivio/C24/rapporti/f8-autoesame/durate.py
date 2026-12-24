import json,collections,re
R='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
cmd=collections.Counter();n=0;D=collections.defaultdict(lambda:collections.defaultdict(list))
def nome(c):
    m=re.search(r'([\w-]+\.py)["\']?((?: [\w-]+)?)',c); return (m.group(1)+m.group(2)) if m else c[:60]
for r in open(R,encoding='utf-8',errors='replace'):
    if 'hook' not in r: continue
    d=json.loads(r);a=d.get('attachment')
    if isinstance(a,dict) and a.get('type')=='hook_cancelled': print('CANC',d['timestamp'],{k:str(v)[:160] for k,v in a.items()})
    if isinstance(a,dict) and a.get('type')=='hook_success':
        D[(a['hookEvent'],nome(a['command']))][d['timestamp'][:10]].append(a.get('durationMs') or 0)
    if d.get('subtype')=='stop_hook_summary':
        n+=1
        if n in(1,500): print({k:(str(v)[:700]) for k,v in d.items() if 'ook' in k})
        for h in d.get('hookInfos') or []:
            D[('Stop',nome(h.get('command','')))][d['timestamp'][:10]].append(h.get('durationMs') or 0)
for k,g in sorted(D.items()):
    print(k,' '.join(f"{x[5:]}:n{len(v)} med{sorted(v)[len(v)//2]} max{max(v)}" for x,v in sorted(g.items())))
