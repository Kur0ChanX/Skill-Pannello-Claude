import json,re,collections
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl'
def testi(x):
    if isinstance(x,str): yield x
    elif isinstance(x,dict):
        for k in('text','content','value'): 
            if k in x: yield from testi(x[k])
    elif isinstance(x,list):
        for y in x: yield from testi(y)
def norma(r): return re.sub(r'[0-9a-f]{8,}|session_\w+|env_\w+|\d+|/\S+','#',r).strip()
visti=None;strum=None;k=0
for l in open(P,errors='ignore'):
    if '"prompt_snapshot"' not in l: continue
    try:o=json.loads(l)
    except: continue
    a=o.get('attachment') or {}
    if a.get('type')!='prompt_snapshot' or o.get('isSidechain'): continue
    r={norma(x):x for t in testi(a.get('systemPrompt')) for x in t.split('\n') if len(x.strip())>25}
    st={t.get('name'):norma(t.get('description','')) for t in a.get('tools') or [] if isinstance(t,dict)}
    k+=1
    if visti is None: visti=set(r);print(o['timestamp'][:16],o['version'],'righe',len(r));
    nuove=[r[x] for x in r if x not in visti];visti|=set(r)
    if nuove: print(o['timestamp'][:16],o['version'],'NUOVE',len(nuove));[print('    +',x[:230]) for x in nuove[:14]]
    if st:
        if strum is None: strum=dict(st)
        n=[x for x in st if x not in strum];c=[x for x in st if x in strum and strum[x]!=st[x]];strum.update(st)
        if n or c: print(o['timestamp'][:16],'strumenti nuovi',n[:6],'descrizione cambiata',c[:8])
print('fotografie',k)
