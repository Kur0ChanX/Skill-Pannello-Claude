import json,re,collections,datetime,sys
reg='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
def giorno(ts):
    try: d=datetime.datetime.fromisoformat(ts.replace('Z','+00:00'))+datetime.timedelta(hours=1)
    except Exception: return None
    return d.strftime('%d/%m')
usi={}; ordine=[]; dopo_riass=[]; aspetta=False
hook=collections.defaultdict(lambda:[0,0]); fam=collections.defaultdict(lambda:[0,0])
skill=collections.Counter(); skill_letta=collections.Counter(); ultimo=None
rx=re.compile(r'skills/([\w-]+)/SKILL\.md')
with open(reg,encoding='utf-8',errors='replace') as f:
    for l in f:
        if '"type":"assistant"' not in l and '"attachment"' not in l and 'isCompactSummary' not in l: continue
        try: r=json.loads(l)
        except Exception: continue
        if r.get('isSidechain'): continue
        g=giorno(r.get('timestamp') or '')
        if r.get('isCompactSummary'): aspetta=True; continue
        t=r.get('type')
        if t=='assistant':
            m=r.get('message') or {}; u=m.get('usage') or {}; i=m.get('id')
            if i and u and m.get('model')!='<synthetic>':
                c=sum(int(u.get(k) or 0) for k in ('input_tokens','cache_read_input_tokens','cache_creation_input_tokens'))
                if i not in usi: ordine.append(i)
                usi[i]=(g,c,int(u.get('cache_read_input_tokens') or 0),int(u.get('output_tokens') or 0),m.get('model'))
                if aspetta and c: dopo_riass.append((g,c)); aspetta=False
            for b in m.get('content') or []:
                if isinstance(b,dict) and b.get('type')=='tool_use':
                    inp=b.get('input') or {}
                    if b.get('name')=='Skill': skill[str(inp.get('skill'))]+=1
                    else:
                        for s in set(rx.findall(json.dumps(inp))): skill_letta[s]+=1
        elif t=='attachment':
            a=r.get('attachment') or {}
            if str(a.get('type','')).startswith('hook'):
                c=a.get('content'); c=c if isinstance(c,str) else json.dumps(c,ensure_ascii=False)
                if not c or c in ('[]','""'): continue
                hook[g][0]+=1; hook[g][1]+=len(c)
                if g=='22/12':
                    k=(a.get('hookEvent') or '?')+' · '+re.sub(r'[\[\]"\\n]','',c)[:26]
                    fam[k][0]+=1; fam[k][1]+=len(c)
per=collections.defaultdict(lambda:[0,0,0,0])
for i in ordine:
    g,c,rd,o,mo=usi[i]; p=per[g]; p[0]+=1; p[1]+=c; p[2]+=rd; p[3]+=o
print('giorno · passi · chat media per passo · letti (milioni) · scritti (migliaia) · testo dei controlli (voci, migliaia di caratteri)')
for g in sorted(per, key=lambda x:(x[3:],x[:2])):
    p=per[g]; h=hook.get(g,[0,0]); print(g,'·',p[0],'·',round(p[1]/max(p[0],1)/1000),'k ·',round(p[2]/1e6,1),'·',round(p[3]/1000),'·',h[0],round(h[1]/1000))
print('dopo un riassunto, primo passo (migliaia):',[round(c/1000) for g,c in dopo_riass[-12:]])
print('ultimi 3 passi (migliaia):',[round(usi[i][1]/1000) for i in ordine[-3:]])
print('22/12 testo dei controlli per famiglia (voci, caratteri):')
for k,v in sorted(fam.items(), key=lambda x:-x[1][1])[:16]: print(' ',v[0],v[1],'·',k)
print('skill chiamate:',skill.most_common()); print('skill lette a mano:',skill_letta.most_common())
