# Giudice 25 · chat principale: costo e uscita per motore x sforzo x tipo di chiamata (meccanica o no)
import json,re,collections,statistics as S
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl'
PR={'claude-opus-5-5':(4.0,20.0,5.0,8.0,0.20),'claude-fable-5-2':(8.0,40.0,10.0,16.0,0.20)}
calls={};order=[]
for l in open(P,encoding='utf-8',errors='replace'):
    try: d=json.loads(l)
    except Exception: continue
    if d.get('isSidechain'): continue
    m=d.get('message') or {}
    if d.get('type')=='assistant' and m.get('usage'):
        i=m.get('id')
        if i not in calls:
            calls[i]=dict(mod=m.get('model',''),blocks=[],u=None,eff=None,pte=None,day=d.get('timestamp','')[:10]); order.append(i)
        c=calls[i]; c['u']=m['usage']; c['blocks']+=[b for b in (m.get('content') or []) if isinstance(b,dict)]
        if d.get('effort') is not None: c['eff']=str(d.get('effort'))
        if d.get('perTurnEffort') is not None: c['pte']=str(d.get('perTurnEffort'))
MEC=('Bash','Read','Grep','Glob')
def costo(c):
    p=PR.get(c['mod'][:16].rstrip('-')) or PR.get(c['mod'])
    for k in PR:
        if c['mod'].startswith(k): p=PR[k]
    if not p: return 0.0
    u=c['u']; cc=u.get('cache_creation') or {}
    w5=cc.get('ephemeral_5m_input_tokens',0) or 0; w1=cc.get('ephemeral_1h_input_tokens',0) or 0
    if w5+w1==0: w5=u.get('cache_creation_input_tokens',0) or 0
    return ((u.get('input_tokens',0) or 0)*p[0]+(u.get('output_tokens',0) or 0)*p[1]+w5*p[2]+w1*p[3]+(u.get('cache_read_input_tokens',0) or 0)*p[4])/1e6
G={}
for i in order:
    c=calls[i]; tu=[b for b in c['blocks'] if b.get('type')=='tool_use']
    mec=bool(tu) and all(b.get('name') in MEC for b in tu)
    vis=sum(len(json.dumps(b.get('input') or {},ensure_ascii=False)) for b in tu)+sum(len(b.get('text') or '') for b in c['blocks'] if b.get('type')=='text')
    k=(c['mod'][7:12],c['eff'] or '?','meccanica' if mec else 'altro')
    g=G.setdefault(k,[0,0,0.0,0,[]]); o=c['u'].get('output_tokens',0) or 0
    g[0]+=1; g[1]+=o; g[2]+=costo(c); g[3]+=vis; g[4].append(o)
print('motore | sforzo | tipo | chiamate | $ | $/chiamata | uscita mediana | uscita media | pensiero stimato (token, uscita - car/3)')
for k,g in sorted(G.items(),key=lambda x:-x[1][2]):
    if g[0]<5: continue
    print(' | '.join(k),'|',g[0],'|',round(g[2],2),'|',round(g[2]/g[0],3),'|',int(S.median(g[4])),'|',round(g[1]/g[0]),'|',max(0,g[1]-round(g[3]/3)))
tot=sum(g[2] for g in G.values())
for mod in ('opus-','fable'):
    for tp in ('meccanica','altro'):
        xs=[g for k,g in G.items() if k[0]==mod and k[2]==tp]
        print(mod,tp,'chiamate',sum(g[0] for g in xs),'$',round(sum(g[2] for g in xs),2),f"({100*sum(g[2] for g in xs)/tot:.0f}% della chat)")
print('valori di perTurnEffort:',collections.Counter(calls[i]['pte'] for i in order).most_common(6))
print('per giorno (UTC): ',{d:(sum(1 for i in order if calls[i]['day']==d),round(sum(costo(calls[i]) for i in order if calls[i]['day']==d),2)) for d in sorted({calls[i]['day'] for i in order})})
