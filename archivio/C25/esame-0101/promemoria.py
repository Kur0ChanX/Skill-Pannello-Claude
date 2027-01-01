import json,re
from collections import Counter,defaultdict
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl'
c=defaultdict(Counter);prima={};ult={}
for l in open(P,errors='ignore'):
    if '"rendered"' not in l: continue
    o=json.loads(l);a=o.get('attachment') or {};t=a.get('type')
    if t in('critical_system_reminder','silent_turn_reminder','auto_mode','task_reminder','remote_session_change','session_context','environment'):
        r=o['rendered'];s=r if isinstance(r,str) else json.dumps(r,ensure_ascii=False)
        k=re.sub(r'\d+','#',s)[:900];c[t][k]+=1;prima.setdefault(k,o['timestamp'][:10]);ult[k]=o['timestamp'][:10]
for t,x in c.items():
    print('##',t,sum(x.values()),'volte,',len(x),'testi')
    for k,n in x.most_common(6 if t!='environment' else 1): print(n,prima[k],ult[k],k.replace('\\n',' ')[:760]);print()
