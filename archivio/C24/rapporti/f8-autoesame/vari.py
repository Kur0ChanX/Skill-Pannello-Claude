import json,collections,re
R='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
T=collections.Counter();F=collections.Counter();tot=collections.defaultdict(list);neg=collections.Counter();car=[]
for r in open(R,encoding='utf-8',errors='replace'):
    if 'stop_hook_summary' in r:
        d=json.loads(r)
        if d.get('subtype')!='stop_hook_summary':continue
        g=d['timestamp'][:10];T[g]+=1;F[g]+=bool(d.get('hookErrors'));tot[g].append(max([h.get('durationMs') or 0 for h in d.get('hookInfos') or [{}]]))
    elif 'hook error:' in r and '"is_error":true' in r:neg[json.loads(r)['timestamp'][:10]]+=1
    elif 'hook_success' in r and 'SessionStart:' in r:
        d=json.loads(r);a=d.get('attachment') or {}
        if a.get('command','').endswith(('hook 1','hook 2')):car.append((d['timestamp'][5:16],a['hookName'][13:],a['command'][-1],a['durationMs']))
for g in sorted(T):print(g,'turni',T[g],'respinti',F[g],f'{100*F[g]//T[g]}%','negati',neg[g],'stop piu lento med/max',sorted(tot[g])[len(tot[g])//2],max(tot[g]))
print(car[-8:])
p='/root/.claude/registri-chat/02fc46b3-d9ee-535e-ac95-a2d970cd35ac/riassunti.jsonl'
b=[];cur=set();out=[]
for r in open(p):
    d=json.loads(r)
    if d['evento']=='confine':
        m={'prima','dopo','dopo2'}-cur
        if m:out.append((d['quando'][5:16],sorted(m)))
        cur=set()
    else:cur.add(d['evento'])
print('confini con fasi mancanti',out)
