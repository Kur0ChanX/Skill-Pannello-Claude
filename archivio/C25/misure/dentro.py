# Sola lettura: cosa riempie il contesto dall'ultimo riassunto (caratteri per fonte) e la crescita per chiamata.
import json, collections, re
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
righe=[]
for l in open(P,'rb'):
    if b'"isSidechain":true' in l: continue
    try: righe.append(json.loads(l))
    except Exception: pass
ult=max(i for i,r in enumerate(righe) if r.get('type')=='system' and 'compact' in str(r.get('subtype')))
print('riassunto', righe[ult].get('timestamp'), json.dumps(righe[ult].get('compactMetadata') or {})[:400])
c=collections.Counter(); n=collections.Counter(); nomi={}; big=[]; visti=set(); uso=[]
def add(k,t,d=''):
    s=t if isinstance(t,str) else json.dumps(t,ensure_ascii=False); c[k]+=len(s); n[k]+=1; big.append((len(s),k,d or s[:90].replace('\n',' ')))
for r in righe[ult+1:]:
    ty=r.get('type')
    if ty=='assistant':
        m=r['message']
        for b in m.get('content') or []:
            if b['type']=='tool_use': nomi[b['id']]=b['name']; add('mio: comandi',b['input'],b['name'])
            elif b['type']=='text': add('mio: testo',b['text'])
            elif b['type']=='thinking': add('mio: pensiero',b.get('thinking') or '')
        if m['id'] not in visti:
            visti.add(m['id']); u=m['usage']; uso.append((r['timestamp'][11:16],u.get('input_tokens',0)+u.get('cache_read_input_tokens',0)+u.get('cache_creation_input_tokens',0),u.get('cache_read_input_tokens',0),u.get('output_tokens',0)))
    elif ty=='user':
        x=r['message']['content']
        if isinstance(x,str): add('riassunto' if r.get('isCompactSummary') else 'avvisi e messaggi',x)
        else:
            for b in x:
                if b.get('type')=='tool_result': add('esiti: '+nomi.get(b['tool_use_id'],'?'),b.get('content') or '')
                elif b.get('type')=='text': add('riassunto' if r.get('isCompactSummary') else 'avvisi e messaggi',b['text'])
                else: add('immagini','x')
    elif ty=='attachment':
        a=r['attachment']; add('allegato: '+str(a.get('type'))+(' '+str(a.get('hookEvent') or '') if 'hook' in str(a.get('type')) else ''),a)
print('totale caratteri',sum(c.values()))
for k,v in c.most_common(26): print(f'{v:8d} · {n[k]:3d} · {k}')
print('-- più grossi'); 
for x in sorted(big,reverse=True)[:14]: print(x[0],x[1],'|',x[2][:80])
print('-- contesto', [(a,b//1000) for a,b,_,_ in uso[::4]], 'chiamate',len(uso))
