import json,re,collections
R='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
G=collections.defaultdict(collections.Counter)
for r in open(R,encoding='utf-8',errors='replace'):
    if 'Copia vecchia' in r and ('hook error' in r or 'hook_additional_context' in r):G['copia vecchia'+(' ferma' if 'hook error' in r else ' avviso')][json.loads(r)['timestamp'][:10]]+=1
    if 'File nuovo in docs/' in r and 'hook error' in r:G['file nuovo'][json.loads(r)['timestamp'][:10]]+=1
print({k:dict(v) for k,v in G.items()})
