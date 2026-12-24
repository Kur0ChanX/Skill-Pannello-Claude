import json,re,collections
R='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
visti={};den=collections.Counter()
K=['Secondo sguardo','letture o comandi di fila','File snelli (C220): docs/DA','Ora nel futuro','Turno lungo','CHIUSURA','SPRECO TOKEN','riassunto, 1','riassunto, 2','TITOLO GIALLO','USCITA ENORME']
for r in open(R,encoding='utf-8',errors='replace'):
    if 'hook_additional_context' not in r and '"is_error":true' not in r: continue
    d=json.loads(r);a=d.get('attachment')
    if isinstance(a,dict) and a.get('type')=='hook_additional_context':
        t=str(a.get('content'))
        for k in K:
            if k in t: visti[k]=(d['timestamp'][:16],a['hookName'],t[:520])
    m=d.get('message') or {}
    if d.get('type')=='user' and isinstance(m.get('content'),list):
        for c in m['content']:
            if isinstance(c,dict) and c.get('is_error'):
                t=c.get('content');t=t if isinstance(t,str) else ' '.join(x.get('text','') for x in t if isinstance(x,dict))
                den[re.sub(r'\d+','#',t)[:60]]+=1
for k,v in visti.items():print(k,v,'\n')
for k,v in den.most_common(45):print(v,repr(k))
