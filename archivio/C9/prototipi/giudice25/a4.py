# Giudice 25 · chat principale: pensiero, livello di sforzo, dove cadono le uscite grosse, notifiche degli aiutanti, ToolSearch, preferenze
import json,re,collections,statistics as S
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl'
PR={'claude-opus-5-5':(4.0,20.0,5.0,8.0,0.20),'claude-fable-5-2':(8.0,40.0,10.0,16.0,0.20)}
calls={};ev=[];keys=collections.Counter();notif=[];snap=None;att=collections.Counter();attn=collections.Counter()
for l in open(P,encoding='utf-8',errors='replace'):
    try: d=json.loads(l)
    except Exception: continue
    if d.get('isSidechain'): continue
    t=d.get('type'); m=d.get('message') or {}
    for k in d.keys():
        if re.search(r'effort|think|level',k,re.I): keys[k]+=1
    if t=='assistant' and m.get('usage'):
        i=m.get('id')
        if i not in calls:
            calls[i]=dict(mod=m.get('model',''),blocks=[],u=None,ts=d.get('timestamp','')); ev.append(('a',i))
        calls[i]['u']=m['usage']; calls[i]['blocks']+= [b for b in (m.get('content') or []) if isinstance(b,dict)]
    elif t=='user':
        c=m.get('content'); s=c if isinstance(c,str) else json.dumps(c,ensure_ascii=False)
        istr=isinstance(c,list) and any(isinstance(x,dict) and x.get('type')=='tool_result' for x in c)
        if 'task-notification' in s[:3000] or 'task_notification' in s[:3000]:
            notif.append(len(s)); ev.append(('n',len(s)))
        elif not istr: ev.append(('u',len(s)))
        else: ev.append(('r',len(s)))
    elif t=='attachment':
        a=d.get('attachment') or {}; ty=a.get('type','?'); n=len(json.dumps(a,ensure_ascii=False))
        att[ty]+=n; attn[ty]+=1
        if ty=='prompt_snapshot': snap=a
    elif t=='system' and d.get('subtype')=='compact_boundary': ev.append(('c',0))
A=[v for v in calls.values()]
th=sum(len(b.get('thinking') or '') for c in A for b in c['blocks'] if b.get('type')=='thinking'); nth=sum(1 for c in A for b in c['blocks'] if b.get('type')=='thinking')
print('blocchi di pensiero',nth,'· caratteri di pensiero scritti nel registro',th,'· chiavi con effort/think/level nelle righe:',dict(keys))
# sforzo per risposta
lv=collections.Counter()
for c in A:
    for b in c['blocks']:
        if b.get('type')=='text':
            for mm in re.finditer(r'🧠 Sforzo: ([^\n*_]{1,60})',b.get('text') or ''): lv[mm.group(1).strip()[:40]]+=1
print('righe «🧠 Sforzo» nei testi:',lv.most_common(12))
# posizione delle uscite grosse
pos=collections.defaultdict(lambda:[0,0]); prev='u'; byModBig=collections.Counter(); 
for k,v in ev:
    if k=='a':
        c=calls[v]; o=c['u'].get('output_tokens',0) or 0
        if o>4000:
            lab={'u':'prima chiamata dopo un messaggio di Mario','n':'dopo la notifica di un aiutante','r':'a metà corsa (dopo un risultato)','c':'dopo il riassunto','a':'a metà corsa (dopo un risultato)'}[prev]
            pos[lab][0]+=1; pos[lab][1]+=o; byModBig[c['mod'][:16]]+=o
    prev=k
print('uscite >4000 per posizione:',{k:tuple(v) for k,v in pos.items()},'· per motore',dict(byModBig))
# uscita per motore: media e quota
for mod in ('claude-opus-5-5','claude-fable-5-2'):
    xs=[c['u'].get('output_tokens',0) or 0 for c in A if c['mod'].startswith(mod)]
    if xs: print(mod,'n',len(xs),'uscita mediana',S.median(xs),'media',round(S.mean(xs)),'p90',sorted(xs)[int(.9*len(xs))],'somma',sum(xs),'$ uscita',round(sum(xs)*PR[mod][1]/1e6,2))
# uscita media nelle chiamate solo-strumento meccanico (Bash/Read/Grep/Glob), per motore
MEC={'Bash','Read','Grep','Glob'}
for mod in ('claude-opus-5-5','claude-fable-5-2'):
    xs=[]
    for c in A:
        if not c['mod'].startswith(mod): continue
        tu=[b for b in c['blocks'] if b.get('type')=='tool_use']
        if tu and all(b.get('name') in MEC for b in tu):
            vis=sum(len(json.dumps(b.get('input') or {},ensure_ascii=False)) for b in tu)+sum(len(b.get('text') or '') for b in c['blocks'] if b.get('type')=='text')
            xs.append((c['u'].get('output_tokens',0) or 0,vis))
    if xs: print(' ',mod,'chiamate meccaniche',len(xs),'uscita somma',sum(x[0] for x in xs),'di cui visibile (car/3)',round(sum(x[1] for x in xs)/3),'→ pensiero stimato',sum(x[0] for x in xs)-round(sum(x[1] for x in xs)/3),'token = $',round((sum(x[0] for x in xs)-sum(x[1] for x in xs)/3)*PR[mod][1]/1e6,2))
print('notifiche degli aiutanti: n',len(notif),'· caratteri',sum(notif),'· mediana',S.median(notif) if notif else 0,'· max',max(notif) if notif else 0)
print('allegati per tipo (n, caratteri in tutto il registro):',[(k,attn[k],v) for k,v in att.most_common(16)])
ts=[(b.get('input') or {}).get('query') for c in A for b in c['blocks'] if b.get('type')=='tool_use' and b.get('name')=='ToolSearch']
print('ToolSearch:',ts)
if snap:
    full='\n'.join(x if isinstance(x,str) else json.dumps(x,ensure_ascii=False) for x in snap.get('systemPrompt',[]))
    for pat in (r'[Pp]referen',r'italian',r'userPreferences|user_preferences|<userStyle|global CLAUDE'):
        hits=[mm.start() for mm in re.finditer(pat,full)]
        print('prompt di sistema, «%s»:'%pat,len(hits),[full[max(0,h-80):h+160].replace('\n',' / ') for h in hits[:2]])
    big=max((x for x in snap.get('systemPrompt',[]) if isinstance(x,str)),key=len)
    print('blocco più grosso del prompt (titoli):',re.findall(r'^#+ .*$',big,flags=re.M)[:30])
