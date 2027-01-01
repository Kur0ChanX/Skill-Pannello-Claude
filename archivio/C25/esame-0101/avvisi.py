"""E7 · quale controllo scrive cosa nella chat, quante volte, quanti caratteri; e cosa faccio dopo (nota: a mano)."""
import json,re
from collections import Counter,defaultdict
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl'
n=Counter();c=Counter();es={}
for l in open(P,errors='ignore'):
    if 'hook_additional_context' not in l: continue
    o=json.loads(l);a=o.get('attachment') or {}
    if a.get('type')!='hook_additional_context': continue
    for s in a.get('content') or []:
        s=str(s);k=(a.get('hookName'),re.sub(r'[\d:/«»r]+','#',s)[:42]);n[k]+=1;c[k]+=len(s);es[k]=s[:260].replace('\n',' ')
for k,v in c.most_common(45): print(n[k],v,k[0],'|',es[k][:170])
