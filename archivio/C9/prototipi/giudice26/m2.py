import json,re,collections,statistics as S
from datetime import datetime,timedelta
F="/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl"
def P(ts): return datetime.fromisoformat(ts.replace('Z','+00:00'))+timedelta(hours=1)
tipi=collections.Counter();stops=[];ev=[]
for i,l in enumerate(open(F)):
    try:d=json.loads(l)
    except:continue
    ts=d.get('timestamp')
    if d.get('isSidechain') or not ts: continue
    t=P(ts);ty=d.get('type');st=d.get('subtype') or (d.get('attachment') or {}).get('type') or ''
    tipi[(ty,st)]+=1
    if ty=='system' and st in('turn_duration','stop_hook_summary'): stops.append((t,st,d.get('durationMs')))
    m=d.get('message') or {};c=m.get('content')
    if ty=='assistant' and isinstance(c,list):
        for x in c:
            if x.get('type')=='text' and x.get('text','').strip(): ev.append((t,'X',len(x['text'])))
            elif x.get('type')=='tool_use': ev.append((t,'T',x.get('name')))
    if ty=='user':
        if isinstance(c,str): s=c
        elif isinstance(c,list): s=' '.join(x.get('text','') for x in c if isinstance(x,dict) and x.get('type')=='text')
        else: s=''
        if isinstance(c,list) and any(isinstance(x,dict) and x.get('type')=='tool_result' for x in c): continue
        k='U'
        if 'scheduled trigger' in s or 'da solo: riprendi' in s or 'ripresa automatica' in s: k='SVEGLIA'
        elif s.lstrip().startswith('<task-notification'): k='NOTIFICA'
        elif s.startswith('Stop hook feedback'): k='BLOCCO'
        elif s.lstrip().startswith('<') or d.get('isMeta'): k='SIS'
        ev.append((t,k,s[:60]))
print([ (k,v) for k,v in tipi.most_common(30)])
td=[x for x in stops if x[1]=='stop_hook_summary']
print('fini turno (stop_hook_summary):',len(td))
allev=sorted(ev)
import bisect
tt=[e[0] for e in allev]
dur=[]
prev=None
for x in td:
    a=prev if prev else allev[0][0]
    k=bisect.bisect_right(tt,a)
    if k<len(allev) and allev[k][0]<x[0]:
        dur.append(((x[0]-allev[k][0]).total_seconds()/60,x[0],allev[k][1]))
    prev=x[0]
ms=[d[0] for d in dur]
print('turni tecnici: n',len(ms),'mediana',round(S.median(ms),1),'p90',round(sorted(ms)[int(.9*len(ms))],1),'max',round(max(ms),1),'oltre 10:',sum(1 for m in ms if m>10),'oltre 15:',sum(1 for m in ms if m>15),'oltre 20:',sum(1 for m in ms if m>20),'somma min oltre 10:',round(sum(m for m in ms if m>10)))
for d in sorted(dur,reverse=True)[:14]: print('  fine',d[1].strftime('%d/%m %H:%M'),'durata min',round(d[0],1),'iniziato da',d[2])
print('iniziati da:',collections.Counter(d[2] for d in dur))
# dentro le finestre lunghe: quante fini turno, quante riprese da sveglia o da notifica
import sys
fin=[('14/12 15:05',60.4),('14/12 18:58',38.8),('14/12 14:16',35.0),('13/12 16:15',30.4),('14/12 09:03',25.9),('13/12 08:17',23.9),('13/12 01:45',21.0),('13/12 20:05',20.3),('14/12 18:35',19.4),('14/12 07:54',18.4),('14/12 08:41',18.0)]
for a,dur in fin:
    A=datetime.strptime('2026/'+a,'%Y/%d/%m %H:%M').replace(tzinfo=td[0][0].tzinfo)
    B=A+timedelta(minutes=dur+0.5)
    n=sum(1 for x in td if A<=x[0]<=B)
    c=collections.Counter(k for t,k,_ in ev if A<=t<=B and k in('SVEGLIA','NOTIFICA','BLOCCO'))
    print(a,dur,'fini turno:',n,dict(c),'durate:',[x[0].strftime('%H:%M') for x in td if A<=x[0]<=B])
