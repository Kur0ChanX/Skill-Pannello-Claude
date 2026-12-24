import json,os,glob,sys,datetime as dt
R=glob.glob('/tmp/claude-0/s/221577547265/scratchpad/mio-ponte/reg/*.jsonl')[0]
D=os.path.expanduser('~/.claude/registri-chat/')+os.path.basename(R)[:-6]+'/riassunti.jsonl'
di=[json.loads(x) for x in open(D) if x.strip()]
righe=[]; n=0
for b in open(R,'rb'):
    if b'"assistant"' not in b and b'compactMetadata' not in b: continue
    try: r=json.loads(b)
    except ValueError: continue
    if 'compactMetadata' in r: righe.append((r['timestamp'],'C',None))
    elif r.get('type')=='assistant' and not r.get('isCompactSummary') and not r.get('isSidechain'): righe.append((r.get('timestamp') or '','A',((r.get('message') or {}).get('model'),r.get('isApiErrorMessage'))))
conf=[i for i,x in enumerate(righe) if x[1]=='C']
pr=sorted(x['quando'] for x in di if x['evento']=='prima')
ms={x['quando']:x.get('ms') or 0 for x in di if x['evento']=='prima'}
print('confini registro',len(conf),'righe prima',len(pr),'confini diario',sum(x['evento']=='confine' for x in di))
usati=set(); male=[];fatti=0; 
for j,i in enumerate(conf):
    c=righe[i][0]; prec=righe[conf[j-1]][0] if j else ''
    mie=[q for q in pr if prec<q<=c]
    if not mie: continue
    fatti+=1; q=mie[-1]; usati.update(mie)
    t0=(dt.datetime.fromisoformat(q.replace('Z','+00:00'))-dt.timedelta(milliseconds=ms[q])).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3]+'Z'
    ora=[x for x in righe if x[1]=='A' and q<x[0]<=c]; ini=[x for x in righe if x[1]=='A' and t0<x[0]<=c]
    pos=[x for x in righe[(conf[j-1]+1 if j else 0):i] if x[0]>q]
    dopo=[x for x in righe[i+1:] if x[1]=='A' and q<x[0]<=c]
    if ora or ini or pos or dopo or len(mie)>1: male.append((j,q,c,'dalla riga',len(ora),'dall\'inizio di prima',len(ini),'per posizione',len(pos),'dopo il confine ma ora prima',len(dopo),'prima nel tratto',len(mie),(ini or ora)[:3]))
print('confini con la loro riga prima',fatti,'casi diversi da 0 o con piu prima:',len(male)); [print(m) for m in male]
print('righe prima senza confine',[q for q in pr if q not in usati])
print('--- per tipo di riassunto (compactMetadata.precomputed)')
pre={}
for b in open(R,'rb'):
    if b'compactMetadata' in b:
        r=json.loads(b)
        if 'compactMetadata' in r: pre[r['timestamp']]=r['compactMetadata'].get('precomputed')
from collections import Counter
cnt=Counter(); casi={m[2]:m for m in male}
for j,i in enumerate(conf):
    c=righe[i][0]; prec=righe[conf[j-1]][0] if j else ''
    if any(prec<q<=c for q in pr): cnt[(str(pre[c])[:60], 'righe assistant >0' if c in casi and casi[c][4] else '0 righe')]+=1
print(dict(cnt)); print('righe assistant per caso: min',min(m[4] for m in male),'max',max(m[4] for m in male))
