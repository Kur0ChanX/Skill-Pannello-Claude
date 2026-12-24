import json,re,collections
R='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
M=collections.Counter();E=collections.Counter();A=collections.Counter();T=collections.Counter();vis=set();sp=collections.Counter()
for r in open(R,encoding='utf-8',errors='replace'):
    if '"assistant"' not in r and 'stop_hook_summary' not in r:continue
    d=json.loads(r);g=d.get('timestamp','')[:10]
    if d.get('subtype')=='stop_hook_summary':T[g]+=1;continue
    if d.get('type')!='assistant':continue
    for c in d['message'].get('content') or []:
        if c.get('type')!='text' or 'ATTENZIONE' not in c['text']:continue
        m=re.search(r'⚠️ \**ATTENZIONE\**(.*?)(?:\n─|\Z)',c['text'],re.S)
        if not m or hash(m.group(1)) in vis:continue
        b=m.group(1);vis.add(hash(b));A[g]+=1
        if re.search(r'token|spreco',b,re.I) and not re.search(r'error|sbagli',b,re.I):sp[g]+=1
        if re.search(r'\bmio (errore|sbaglio)|error[ei] mi[oe]i?|ho sbagliato|avevo (detto|scritto|messo|dimenticato)|colpa mia|sbagliat',b,re.I):M[g]+=1
        elif re.search(r'guast|ross[ao]|rott[ao]|non (è )?(partit|funzion|arrivat)|ferm[oa]\b|annullat|fallit|difett',b,re.I):E[g]+=1
print('giorno: turni, blocchi ATTENZIONE, errore mio, guasto, solo token')
for g in sorted(T):print(g,T[g],A[g],M[g],E[g],sp[g])
