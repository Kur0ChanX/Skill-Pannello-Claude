#!/usr/bin/env python3
"""Estrae dal registro tutte le chiamate di strumenti della chat principale (no aiutanti) e le classifica. Solo numeri."""
import json,sys,re,collections,datetime
R=sys.argv[1]
calls=[]  # (ts, name, text, msgid)
turni=0; utente=[]
visti=set()
tipi=collections.Counter()
for line in open(R,encoding='utf-8',errors='replace'):
    try: o=json.loads(line)
    except Exception: continue
    tipi[o.get('type')]+=1
    if o.get('isSidechain'): continue
    if o.get('type')=='user':
        c=o.get('message',{}).get('content')
        if isinstance(c,str):
            utente.append((o.get('timestamp'),c[:80].replace('\n',' ')))
        elif isinstance(c,list):
            for b in c:
                if isinstance(b,dict) and b.get('type')=='text':
                    utente.append((o.get('timestamp'),b.get('text','')[:80].replace('\n',' ')))
    if o.get('type')!='assistant': continue
    m=o.get('message',{})
    for b in m.get('content',[]) or []:
        if isinstance(b,dict) and b.get('type')=='tool_use':
            if b.get('id') in visti: continue
            visti.add(b.get('id'))
            inp=b.get('input',{}) or {}
            txt=inp.get('command') or inp.get('file_path') or inp.get('title') or json.dumps(inp,ensure_ascii=False)[:300]
            calls.append((o.get('timestamp'),b.get('name'),txt,m.get('id')))
json.dump({'calls':calls,'utente':utente,'tipi':tipi},open(sys.argv[2],'w'),ensure_ascii=False)
print('righe per tipo:',dict(tipi))
print('chiamate strumenti (chat principale):',len(calls),'· risposte (message.id) con strumenti:',len({c[3] for c in calls}))
print('testi utente:',len(utente))
n=collections.Counter(c[1] for c in calls)
for k,v in n.most_common(40): print('%5d %s'%(v,k))
