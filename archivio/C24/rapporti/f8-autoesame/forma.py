import json,collections,re
R='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
t=collections.Counter();at=collections.Counter();b=collections.Counter();first=last=None;n=0
chi=collections.Counter()
for r in open(R,encoding='utf-8',errors='replace'):
    n+=1
    try:d=json.loads(r)
    except Exception:continue
    ts=d.get('timestamp')
    if ts: first=first or ts; last=ts
    t[(d.get('type'),d.get('subtype'),bool(d.get('isSidechain')))]+=1
    a=d.get('attachment')
    if isinstance(a,dict):
        at[(a.get('type'),a.get('hookEvent'),a.get('hookName'),tuple(sorted(a))[:12])]+=1
print(n,first,last)
for k,v in t.most_common(30):print(v,k)
for k,v in at.most_common(60):print(v,k)
