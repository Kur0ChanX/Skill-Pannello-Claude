# Giudice 25 · chat principale: costo per motore, uscite grosse per tipo, serie meccaniche, Agent (brief/ritorno), rapporti riletti
import json,re,collections,statistics as S
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl'
PREZZI={'claude-opus-5-5':(4.0,20.0,5.0,8.0,0.20),'claude-fable-5-2':(8.0,40.0,10.0,16.0,0.20),'claude-sonnet-5-5':(2.0,10.0,2.5,4.0,0.10)}  # da tools/gemello-token.py:31-37
def prezzo(m):
    for k,v in PREZZI.items():
        if m.startswith(k): return v
    return None
calls={};order=[];results={};ev=[]
for l in open(P,encoding='utf-8',errors='replace'):
    try: d=json.loads(l)
    except Exception: continue
    if d.get('isSidechain'): continue
    t=d.get('type'); m=d.get('message') or {}
    if t=='assistant' and m.get('usage'):
        i=m.get('id')
        if i not in calls:
            calls[i]=dict(id=i,ts=d.get('timestamp',''),mod=m.get('model',''),blocks=[],u=None); order.append(i); ev.append(('a',i))
        c=calls[i]; c['u']=m['usage']
        for b in m.get('content') or []:
            if isinstance(b,dict): c['blocks'].append(b)
    elif t=='user':
        c=m.get('content')
        if isinstance(c,list):
            tr=[x for x in c if isinstance(x,dict) and x.get('type')=='tool_result']
            for x in tr:
                cc=x.get('content'); s=cc if isinstance(cc,str) else json.dumps(cc,ensure_ascii=False)
                results[x.get('tool_use_id')]=(len(s),bool(x.get('is_error')))
            if not tr: ev.append(('u',None))
        elif isinstance(c,str): ev.append(('u',None))
    elif t=='system' and d.get('subtype')=='compact_boundary': ev.append(('c',None))
def usage(c):
    u=c['u']; cc=u.get('cache_creation') or {}
    w5=cc.get('ephemeral_5m_input_tokens',0) or 0; w1=cc.get('ephemeral_1h_input_tokens',0) or 0
    tot=u.get('cache_creation_input_tokens',0) or 0
    if w5+w1==0: w5=tot
    return (u.get('input_tokens',0) or 0, u.get('output_tokens',0) or 0, w5, w1, u.get('cache_read_input_tokens',0) or 0)
def costo(c):
    p=prezzo(c['mod'])
    if not p: return 0.0
    i,o,w5,w1,r=usage(c); return (i*p[0]+o*p[1]+w5*p[2]+w1*p[3]+r*p[4])/1e6
def parti(c):
    i,o,w5,w1,r=usage(c); p=prezzo(c['mod']) or (0,0,0,0,0)
    return dict(entr=i*p[0]/1e6,usc=o*p[1]/1e6,scr=(w5*p[2]+w1*p[3])/1e6,let=r*p[4]/1e6)
A=[calls[i] for i in order]
print('== (i) per motore =='); agg=collections.defaultdict(lambda: collections.Counter())
for c in A:
    k=c['mod'][:18]; a=agg[k]; a['n']+=1; pp=parti(c)
    for kk,v in pp.items(): a[kk]+=v
    i,o,w5,w1,r=usage(c); a['ctx']+=i+w5+w1+r; a['out']+=o; a['w1']+=w1; a['w5']+=w5
T=collections.Counter()
for k,a in agg.items():
    tot=a['entr']+a['usc']+a['scr']+a['let']
    if a['n']<3 or tot<=0: continue
    print(f"{k}: chiamate {a['n']} · $ {tot:.2f} · $/chiamata {tot/a['n']:.3f} · letture {100*a['let']/tot:.0f}% scritture {100*a['scr']/tot:.0f}% uscita {100*a['usc']/tot:.0f}% · contesto medio {a['ctx']/a['n']:.0f} · uscita media {a['out']/a['n']:.0f} · scritti 1h {a['w1']} 5m {a['w5']}")
    for kk in('entr','usc','scr','let'): T[kk]+=a[kk]
tt=sum(T.values()); print(f"TOTALE chat $ {tt:.2f}: letture {100*T['let']/tt:.0f}% scritture {100*T['scr']/tt:.0f}% uscita {100*T['usc']/tt:.0f}% entrata {100*T['entr']/tt:.0f}%")
print('\n== (ii) uscite >4000 token per tipo ==')
def classe(c):
    best=('testo',0); th=0; vis=0
    for b in c['blocks']:
        ty=b.get('type')
        if ty=='thinking': th+=len(b.get('thinking') or '')
        elif ty=='text':
            n=len(b.get('text') or ''); vis+=n
            if n>best[1]: best=('testo a Mario',n)
        elif ty=='tool_use':
            inp=b.get('input') or {}; n=len(json.dumps(inp,ensure_ascii=False)); vis+=n; nome=b.get('name')
            lab=nome
            if nome in('Write','Edit'):
                fp=str(inp.get('file_path',''))
                lab=nome+(' scratchpad' if '/scratchpad/' in fp or fp.startswith('/tmp') else (' docs/lavori' if 'lavori-in-corso' in fp else (' DA-FARE/diari' if re.search(r'DA-FARE|ERRORI|DIARIO|CHI-FA',fp) else (' codice' if re.search(r'\.(py|tsx?|mjs|js|json|sh)$',fp) else ' altro .md'))))
            elif nome=='Bash':
                cmd=str(inp.get('command',''))
                lab='Bash con testo dentro (heredoc/python -c)' if ('<<' in cmd or 'python3 -c' in cmd or 'python3 - ' in cmd) else 'Bash'
            elif nome in('Agent','Task'): lab='Agent (brief)'
            if n>best[1]: best=(lab,n)
    return best[0],vis,th
G=collections.defaultdict(lambda:[0,0,0,0,0.0]); allout=0; allvis=0
for c in A:
    o=usage(c)[1]; allout+=o
    lab,vis,th=classe(c); allvis+=vis
    if o>4000:
        g=G[lab]; g[0]+=1; g[1]+=o; g[2]+=vis; g[3]+=th; g[4]+=o*(prezzo(c['mod']) or (0,0))[1]/1e6
big=sum(g[1] for g in G.values())
print('tipo | n | token uscita | caratteri visibili | visibile stimato (car/3) % | $ uscita')
for lab,g in sorted(G.items(),key=lambda x:-x[1][1]): print(f"{lab} | {g[0]} | {g[1]} | {g[2]} | {min(100,round(100*g[2]/3/max(1,g[1])))}% | {g[4]:.2f}")
print(f"tutte >4000: {sum(g[0] for g in G.values())} chiamate, {big} token su {allout} ({100*big/allout:.0f}%), $ {sum(g[4] for g in G.values()):.2f}")
print(f"TUTTA la chat: uscita {allout} token; caratteri visibili {allvis} → stima visibile {allvis/3:.0f} token ({100*allvis/3/allout:.0f}%), il resto ({100-100*allvis/3/allout:.0f}%) pensiero non scritto nel registro (STIMA 3 car/token)")
# fasce di uscita
fasce=[(0,300),(300,1000),(1000,2000),(2000,4000),(4000,10**9)]
for lo,hi in fasce:
    xs=[c for c in A if lo<=usage(c)[1]<hi]; print(f"  uscita {lo}-{hi if hi<10**8 else '∞'}: {len(xs)} chiamate, {sum(usage(c)[1] for c in xs)} token")
print('\n== (iii) serie meccaniche (solo Bash/Read/Grep/Glob di fila nello stesso turno) ==')
MEC={'Bash','Read','Grep','Glob'}
RITO=re.compile(r'git (commit|push|add|merge|fetch)|kit\.py|numero-scheda|--aspettano|titolo|consegne|DA-FARE|send_message')
def mecc(c):
    tu=[b for b in c['blocks'] if b.get('type')=='tool_use']
    if not tu: return False
    for b in tu:
        if b.get('name') not in MEC: return False
        if b.get('name')=='Bash' and RITO.search(str((b.get('input') or {}).get('command',''))): return False
    return True
runs=[];cur=[]
for k,i in ev:
    if k=='a' and mecc(calls[i]): cur.append(calls[i])
    else:
        if cur: runs.append(cur)
        cur=[]
if cur: runs.append(cur)
totc=sum(costo(c) for c in A)
print('serie:',len(runs),'· chiamate meccaniche',sum(len(r) for r in runs),'su',len(A))
for th in (3,5,8,12,20):
    rs=[r for r in runs if len(r)>=th]; n=sum(len(r) for r in rs); usd=sum(costo(c) for r in rs for c in r)
    outm=S.median([usage(c)[1] for r in rs for c in r]) if rs else 0
    ret=sum(results.get(b.get('id'),(0,0))[0] for r in rs for c in r for b in c['blocks'] if b.get('type')=='tool_use')
    print(f"  serie da ≥{th}: {len(rs)} serie · {n} chiamate ({100*n/len(A):.0f}%) · $ {usd:.2f} ({100*usd/totc:.0f}% della chat) · uscita mediana {outm:.0f} · caratteri di risultati entrati nel contesto {ret}")
print('\n== (iv) Agent: brief e ritorno ==')
rows=collections.defaultdict(list); 
for c in A:
    for b in c['blocks']:
        if b.get('type')=='tool_use' and b.get('name') in('Agent','Task'):
            inp=b.get('input') or {}
            rows[(inp.get('subagent_type') or '?',inp.get('model') or '-')].append((len(str(inp.get('prompt',''))),results.get(b.get('id'),(0,0))[0],bool(inp.get('run_in_background')),str(inp.get('prompt',''))))
for k,v in rows.items():
    print(f"  {k}: {len(v)} lanci · brief mediana {S.median([x[0] for x in v]):.0f} car (max {max(x[0] for x in v)}) · ritorno diretto mediana {S.median([x[1] for x in v]):.0f} car (max {max(x[1] for x in v)}) · sullo sfondo {sum(1 for x in v if x[2])}")
allb=[x for v in rows.values() for x in v]
print('  brief in tutto',len(allb),'· caratteri',sum(x[0] for x in allb),'· con «?»: mediana domande per brief',S.median([x[3].count('?') for x in allb]),'· con «al massimo/tetto/passi»:',sum(1 for x in allb if re.search(r'al massimo|tetto|passi',x[3])),'· con «fermati/stop/basta quando»:',sum(1 for x in allb if re.search(r'[Ff]ermati|quando hai|basta quando|non oltre',x[3])))
rep=[];
for c in A:
    for b in c['blocks']:
        if b.get('type')=='tool_use':
            inp=b.get('input') or {}; s=json.dumps(inp,ensure_ascii=False)
            if re.search(r'rapporti\d?/|archivio/C9/rapporti',s) and b.get('name') in('Read','Bash'):
                rep.append((results.get(b.get('id'),(0,0))[0],b.get('name')))
print('  letture di rapporti dalla chat (Read/Bash su cartelle rapporti):',len(rep),'· caratteri entrati',sum(x[0] for x in rep),'· oltre 8.000 car:',sum(1 for x in rep if x[0]>8000))
tn=[results[b.get('id')][0] for c in A for b in c['blocks'] if b.get('type')=='tool_use' and b.get('id') in results]
print('  risultati di strumenti: n',len(tn),'· caratteri',sum(tn),'· oltre 8.000 car:',sum(1 for x in tn if x>8000),'=',sum(x for x in tn if x>8000),'car')
