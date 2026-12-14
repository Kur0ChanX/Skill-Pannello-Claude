import json,re,sys,collections,statistics as S
from datetime import datetime,timedelta,timezone
src=open('/tmp/claude-0/s/232122482971/scratchpad/c9/attriti/misura.py').read().split('# classi')[0]
exec(src)
# seconda passata: durata delle chiamate, avvisi del turno lungo, notifiche
calls={};res={};avvisi=[];push=[];later=[]
for i,l in enumerate(open(F)):
    try:d=json.loads(l)
    except:continue
    ts=d.get('timestamp')
    if d.get('isSidechain') or not ts: continue
    t=P(ts)
    if 'Turno lungo (C218)' in l and d.get('type') in('attachment','user','system'):
        avvisi.append(t)
    m=d.get('message') or {};c=m.get('content')
    if isinstance(c,list):
        for x in c:
            if not isinstance(x,dict):continue
            if x.get('type')=='tool_use':
                calls[x['id']]=(x.get('name'),x.get('input') or {},t)
                if x.get('name')=='PushNotification': push.append((t,json.dumps(x.get('input'),ensure_ascii=False)[:200]))
                if (x.get('name') or '').endswith('send_later'): later.append((t,json.dumps(x.get('input'),ensure_ascii=False)[:120]))
            elif x.get('type')=='tool_result':
                res[x.get('tool_use_id')]=t
def union(iv):
    iv=sorted(iv);tot=0;cur=None
    for a,b in iv:
        if cur is None: cur=[a,b]
        elif a<=cur[1]: cur[1]=max(cur[1],b)
        else: tot+=(cur[1]-cur[0]).total_seconds();cur=[a,b]
    if cur: tot+=(cur[1]-cur[0]).total_seconds()
    return tot/60
print('avvisi turno lungo:',len(avvisi),'per giorno',collections.Counter(a.day for a in avvisi))
print('push:',len(push))
for t,s in push: print('  ',t.strftime('%d/%m %H:%M'),s)
print('send_later:',len(later),collections.Counter(a.day for a,_ in later))
rows=[]
for tr in turns:
    if not tr['end']: continue
    a=tr['m']['t'];b=tr['end'];dur=(b-a).total_seconds()/60
    if dur<10: continue
    fg=[];bgn=0;fgn=0;bash=[]
    for k,(n,inp,t0) in calls.items():
        if not(a<=t0<=b): continue
        t1=res.get(k)
        if n in('Agent','Task','Workflow'):
            if inp.get('run_in_background'): bgn+=1
            else:
                fgn+=1
                if t1: fg.append((t0,min(t1,b)))
        elif n=='Bash' and t1 and (t1-t0).total_seconds()>60: bash.append((t0,min(t1,b)))
    av=[x for x in avvisi if a<=x<=b]
    xs=[e['t'] for e in tr['xs']]
    gaps=[(y-x).total_seconds()/60 for x,y in zip([a]+xs,xs)]
    rows.append((dur,a,len(tr['xs']),max(gaps) if gaps else 0,fgn,bgn,union(fg),union(bash),len(av),((b-av[0]).total_seconds()/60) if av else None,len(tr['xs'][-1]['s']),tr['m']['s'][:50].replace('\n',' ')))
rows.sort(reverse=True)
print('dur | inizio | testi | buco max | aiut. primo piano / sottofondo | min dentro aiutanti in primo piano | min Bash>60s | avvisi | min da 1° avviso a fine | car. finale | msg')
for r in rows:
    print(f"{r[0]:5.1f} | {r[1]:%d/%m %H:%M} | {r[2]:2d} | {r[3]:4.1f} | {r[4]}/{r[5]} | {r[6]:5.1f} | {r[7]:4.1f} | {r[8]} | {('%.1f'%r[9]) if r[9] is not None else '-'} | {r[10]} | {r[11]}")
print('tot min >10:',sum(r[0] for r in rows),' dentro aiutanti in primo piano:',sum(r[6] for r in rows),' turni oltre 20:',sum(1 for r in rows if r[0]>=20),' con avviso:',sum(1 for r in rows if r[8]))
# finali: peso di Aspettano te e blocchi
fin=[tr['xs'][-1]['s'] for tr in turns if tr['xs']]
asp=[len(s)-s.rfind('⚠️ Aspettano te') if '⚠️ Aspettano te' in s else 0 for s in fin]
print('finali',len(fin),'con Aspettano te',sum(1 for a in asp if a),'mediana car. del blocco',S.median([a for a in asp if a]) if any(asp) else 0,'tot car. blocco',sum(asp),'su',sum(len(s) for s in fin))
for nome in ['✅ FATTO','💡 PARERE','👉 DA FARE TU','❓ DOMANDE','🔎 DA PROVARE','⚠️ ATTENZIONE','Ho capito','|---']:
    print('  ',nome,sum(1 for s in fin if nome in s))
lun=[s for s in fin if len(s)>1500]
print('oltre 1500:',len(lun),'di cui con tabella',sum(1 for s in lun if '|---' in s),'con Aspettano',sum(1 for s in lun if 'Aspettano te' in s),'mediana senza blocco Aspettano',S.median([len(s)-(len(s)-s.rfind('⚠️ Aspettano te') if '⚠️ Aspettano te' in s else 0) for s in lun]))
senza=[len(s)-a for s,a in zip(fin,asp)]
print('oltre 1200 (intero):',sum(1 for s in fin if len(s)>1200),' oltre 1200 senza Aspettano:',sum(1 for x in senza if x>1200),' oltre 1500 senza Aspettano:',sum(1 for x in senza if x>1500))
# domande e notifiche nello stesso turno
q=0;qp=0
for tr in turns:
    if not tr['xs']: continue
    s=tr['xs'][-1]['s']
    if re.search(r'(?m)^[\s>*_#]*(?:❓\s*DOMANDE|👉\s*DA FARE TU)',s):
        q+=1
        a=tr['m']['t'];b=tr['end']+timedelta(minutes=2)
        if any(a<=t<=b for t,_ in push): qp+=1
print('turni che finiscono con ❓/👉:',q,' con notifica nello stesso turno:',qp)
