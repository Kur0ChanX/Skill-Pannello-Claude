# Sola lettura: peso della ripartenza dopo ogni riassunto (ultimi 25) + strumenti fissi + ritmo di spesa di questa chat.
import json, collections, statistics as st
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
R=[]
for l in open(P,'rb'):
    if b'"isSidechain":true' in l: continue
    try: R.append(json.loads(l))
    except Exception: pass
comp=[i for i,r in enumerate(R) if r.get('type')=='system' and 'compact' in str(r.get('subtype'))]
fam=collections.defaultdict(list); primo=[]; post=[]; skills=collections.Counter(); hook=collections.defaultdict(list)
for k in comp[-25:]:
    c=collections.Counter(); post.append((R[k].get('compactMetadata') or {}).get('postTokens') or 0)
    for r in R[k+1:]:
        if r.get('type')=='assistant':
            u=r['message']['usage']; primo.append(u.get('input_tokens',0)+u.get('cache_read_input_tokens',0)+u.get('cache_creation_input_tokens',0)); break
        if r.get('type')=='attachment':
            a=r['attachment']; t=a.get('type')
            n=len(json.dumps(a,ensure_ascii=False))
            if t=='invoked_skills':
                for s in a['skills']: skills[s['name']]+=1
            if 'hook' in str(t):
                x=str(a.get('content') or a.get('stdout') or '')
                if t=='hook_success' or t=='hook_additional_context': c['hook SessionStart']+= len(x)
            else: c[t]+=n
        elif r.get('type')=='user':
            c['riassunto' if r.get('isCompactSummary') else 'altro user']+=len(json.dumps(r['message']['content'],ensure_ascii=False))
    for a,b in c.items(): fam[a].append(b)
print('riassunti in tutto',len(comp),'· primo contesto mediano',st.median(primo),'min',min(primo),'max',max(primo),'· postTokens mediano',st.median(post))
for a,b in sorted(fam.items(),key=lambda x:-st.median(x[1])): print(f'{int(st.median(b)):8d} car · in {len(b)}/25 · {a}')
print('skill rimesse dopo il riassunto:',skills.most_common(12))
u=[r['attachment'] for r in R[comp[-1]:] if r.get('type')=='attachment' and r['attachment'].get('type')=='prompt_snapshot'][0]
print('snapshot chiavi',[(k,len(json.dumps(v,ensure_ascii=False))) for k,v in u.items()])
t=u.get('tools') or []
s=sorted(((len(json.dumps(x,ensure_ascii=False)),x.get('name')) for x in t),reverse=True)
print('strumenti sempre caricati',len(t),sum(a for a,_ in s)); print([(n,a) for a,n in s[:26]])
g=collections.Counter(); m=set(); PR={'opus':(4,20,8,.2),'fable':(8,40,16,.2)}
for r in R:
    if r.get('type')!='assistant' or r['message']['id'] in m: continue
    m.add(r['message']['id']); x=r['message']['usage']; p=PR['fable' if 'fable' in r['message'].get('model','') else 'opus']
    c=(x.get('input_tokens',0)*p[0]+x.get('output_tokens',0)*p[1]+x.get('cache_creation_input_tokens',0)*p[2]+x.get('cache_read_input_tokens',0)*p[3])/1e6
    ts=r['timestamp']; g[ts[:10]]+=c
    if '2026-12-22T07:48'<=ts<='2026-12-25T03:36': g['fra 14 e 99']+=c
    if ts>='2026-12-25T03:36': g['dopo il 99']+=c
print({k:round(v) for k,v in sorted(g.items())})
