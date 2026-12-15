import json, sys, collections
REG='/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl'
DA,A='2026-12-14T08:00:00','2026-12-15T08:30:00'
recs=[]
for l in open(REG,encoding='utf-8',errors='replace'):
    try: recs.append(json.loads(l))
    except Exception: pass
def inw(r):
    t=r.get('timestamp') or ''
    return DA<=t[:19]<A
def vero_utente(r):
    if r.get('type')!='user' or r.get('isMeta') or r.get('isSidechain'): return False
    c=(r.get('message') or {}).get('content')
    if isinstance(c,str): return True
    if isinstance(c,list): return any(b.get('type') in('text','image') for b in c if isinstance(b,dict)) and not any(b.get('type')=='tool_result' for b in c if isinstance(b,dict))
    return False
tot=err=prev=cont=0; lev=collections.Counter(); keys=collections.Counter()
for i,r in enumerate(recs):
    if r.get('type')=='system' and r.get('subtype')=='stop_hook_summary' and inw(r):
        tot+=1
        he=r.get('hookErrors') or []
        if he:
            err+=1; lev[str(r.get('level'))]+=1
            if r.get('preventedContinuation'): prev+=1
            for k in r: keys[k]+=1
            # il modello riparte prima di un messaggio vero?
            for s in recs[i+1:i+40]:
                if s.get('type')=='assistant' and not s.get('isSidechain'): cont+=1; break
                if vero_utente(s): break
print('stop_hook_summary in finestra:',tot,'· con hookErrors:',err,'· preventedContinuation vero:',prev,'· il modello riparte subito dopo:',cont)
print('level dei',err,':',dict(lev))
# costo dei due aiutanti (prezzi 15/12)
P={'haiku':(0.10,0.50,0.125,0.20,0.01),'sonnet':(2,10,2.5,4,0.10)}
import glob,os
for nome,fid in(('haiku','a9064915e6ba1c532'),('sonnet','abf64a612f53993da')):
    f='/tmp/claude-0/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e/tasks/%s.output'%fid
    seen={}; mod=collections.Counter()
    for l in open(f,encoding='utf-8',errors='replace'):
        try: r=json.loads(l)
        except Exception: continue
        m=r.get('message') or {}
        if r.get('type')=='assistant' and m.get('id') and m.get('usage'):
            u=m['usage']; old=seen.get(m['id'])
            if not old or u.get('output_tokens',0)>=old.get('output_tokens',0): seen[m['id']]=u
            mod[m.get('model','?')]+=0
    i_,o_,w5,w1,rd=P[nome]; d=0
    for u in seen.values():
        cc=u.get('cache_creation') or {}
        e1=cc.get('ephemeral_1h_input_tokens'); e5=cc.get('ephemeral_5m_input_tokens')
        if e1 is None and e5 is None: e1=u.get('cache_creation_input_tokens',0); e5=0
        d+=(u.get('input_tokens',0)*i_+(e5 or 0)*w5+(e1 or 0)*w1+u.get('cache_read_input_tokens',0)*rd+u.get('output_tokens',0)*o_)/1e6
    print(nome,'· passi',len(seen),'· dollari %.3f'%d,'· motori',list(mod))
