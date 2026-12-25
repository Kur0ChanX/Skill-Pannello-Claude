# Sola lettura: da dove vengono le riletture a prezzo pieno (cache scritta) nella chat principale, 7 giorni.
import json, collections, datetime as d
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
PR={'opus':(4,20,8,.2),'fable':(8,40,16,.2)}
visti={}; ord_=[]; ev=None; prec=None; prec_m=None
tot=collections.Counter(); cau=collections.defaultdict(lambda:[0,0,0.0]); ttl=collections.Counter()
def ts(x): return d.datetime.fromisoformat(x.replace('Z','+00:00'))
for l in open(P,'rb'):
    if b'"isSidechain":true' in l: continue
    try: r=json.loads(l)
    except Exception: continue
    if r.get('type')=='system':
        s=str(r.get('subtype'))
        if 'compact' in s: ev='riassunto'
    if r.get('type')=='attachment' and r['attachment'].get('type') in ('deferred_tools_delta','mcp_instructions_delta') and ev is None: ev='strumenti cambiati'
    if r.get('type')=='attachment' and 'SessionStart' in str(r['attachment'].get('hookEvent')) and ev!='riassunto': ev='contenitore riavviato'
    if r.get('type')!='assistant' or r['message']['id'] in visti: continue
    visti[r['message']['id']]=1; m='fable' if 'fable' in r['message'].get('model','') else 'opus'; p=PR[m]; u=r['message']['usage']; t=ts(r['timestamp'])
    w=u.get('cache_creation_input_tokens',0); rd=u.get('cache_read_input_tokens',0); i=u.get('input_tokens',0); o=u.get('output_tokens',0)
    for k,v in (u.get('cache_creation') or {}).items(): ttl[k]+=v
    tot['uscita']+=o*p[1]/1e6; tot['lettura memoria']+=rd*p[3]/1e6; tot['scrittura memoria']+=w*p[2]/1e6; tot['ingresso']+=i*p[0]/1e6
    ctx=w+rd+i
    if w>30000 and w>0.3*ctx:
        gap=(t-prec).total_seconds()/60 if prec else 0
        c=ev or ('cambio motore' if prec_m and m!=prec_m else 'pausa oltre 60 min' if gap>60 else 'pausa 5-60 min' if gap>5 else 'altro, senza pausa')
        if prec_m and m!=prec_m and ev!='riassunto': c='cambio motore'
    else: c='normale (pezzi nuovi)'
    x=cau[c]; x[0]+=1; x[1]+=w; x[2]+=w*p[2]/1e6
    prec=t; prec_m=m; ev=None
print({k:round(v) for k,v in tot.items()}, 'totale', round(sum(tot.values())), 'chiamate', len(visti)); print('durata memoria',dict(ttl))
for k,(n,w,c) in sorted(cau.items(),key=lambda x:-x[1][2]): print(f'{c:6.0f} $ · {n:5d} volte · {w/1e6:5.1f}M · {k}')
