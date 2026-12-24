import json,collections,re
R='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
c=collections.Counter();L=collections.Counter();T=collections.Counter();dur=collections.defaultdict(list)
def norm(s): return re.sub(r'\d+','#',re.sub(r'\s+',' ',s)).strip()[:75]
for r in open(R,encoding='utf-8',errors='replace'):
    if '"attachment"' not in r: continue
    d=json.loads(r);a=d.get('attachment')
    if not isinstance(a,dict):continue
    t=a.get('type','')
    if t.startswith('hook'):T[(t,a.get('hookEvent'))]+=1
    if t=='hook_success':
        m=re.search(r'([\w-]+\.py)"?( \w+)?',a.get('command',''))
        dur[(m.group(1)+(m.group(2) or '') if m else '?')].append(a.get('durationMs'))
    if t=='hook_additional_context':
        x=a.get('content');x=x if isinstance(x,list) else [x]
        for y in x:
            y=y if isinstance(y,str) else json.dumps(y,ensure_ascii=False)
            k=(a['hookEvent'],norm(y));c[k]+=1;L[k]+=len(y)
    if t=='hook_blocking_error':
        b=a['blockingError'];b=b.get('blockingError','') if isinstance(b,dict) else str(b)
        c[('BLOCCO '+a['hookEvent'],norm(b))]+=1
print(T)
for k,v in c.most_common(75):print(v,L[k]//v,k)
for k,v in sorted(dur.items()):
    v=[x for x in v if x is not None]
    if v: print(k,len(v),sorted(v)[len(v)//2],max(v))
