import json, os, sys
SC='/tmp/claude-0/s/232122482971/scratchpad/c6'
reg=json.load(open('registri.json'))
TETTO=46000
def corto(s,n,coda=0):
    s=s if isinstance(s,str) else json.dumps(s,ensure_ascii=False)
    if len(s)<=n+coda: return s
    return s[:n]+f' …(tagliati {len(s)-n-coda})… '+(s[-coda:] if coda else '')
for tema,f in sorted(reg.items()):
    if tema in ('?','esperimento'): continue
    voci=[]; pens=[]
    for riga in open(f,encoding='utf-8',errors='replace'):
        try: r=json.loads(riga)
        except Exception: continue
        m=r.get('message') or {}; c=m.get('content')
        if not isinstance(c,list): continue
        for x in c:
            t=x.get('type')
            if t=='thinking' and x.get('thinking','').strip(): pens.append((len(voci),x['thinking'].strip()))
            elif t=='tool_use':
                i=x.get('input',{})
                if x.get('name')=='Bash': d='$ '+corto(i.get('command',''),420)
                elif x.get('name') in ('Write','Edit'): d=f"{x['name']} {i.get('file_path','')} ({len(str(i.get('content',i.get('new_string',''))))} caratteri)"
                else: d=f"{x.get('name')} "+corto(i,220)
                voci.append(['C',d])
            elif t=='tool_result':
                cc=x.get('content'); s=cc if isinstance(cc,str) else '\n'.join(y.get('text','') for y in cc if isinstance(y,dict)) if isinstance(cc,list) else ''
                voci.append(['E',s])
    if len(voci)<4: continue
    nE=sum(1 for v in voci if v[0]=='E') or 1
    fisso=sum(len(v[1]) for v in voci if v[0]=='C')+sum(min(len(p),1800) for _,p in pens[-3:])
    n=max(250,min(1400,(TETTO-fisso)//nE-80)); coda=n//4
    righe=[f'DIARIO DEL LAVORO INTERROTTO · tema {tema} · {len(voci)//2} chiamate già fatte (uscite tagliate a ~{n} caratteri: le intere si rifanno coi comandi; i tuoi file sono in {SC}/{tema}/)\n']
    k=0
    for tipo,s in voci:
        if tipo=='C': k+=1; righe.append(f'\n[{k}] {s}')
        else: righe.append('  → '+corto(s.strip(),n-coda,coda).replace('\n','\n    '))
    if pens:
        righe.append('\n\n=== I TUOI ULTIMI RAGIONAMENTI (dove eri arrivato) ===')
        for _,p in pens[-3:]: righe.append('\n· '+corto(p,1800))
    os.makedirs(f'{SC}/{tema}',exist_ok=True)
    out='\n'.join(righe); open(f'{SC}/{tema}/ripresa.txt','w',encoding='utf-8').write(out)
    print(f'{tema:26} voci {len(voci):3} · ragionamenti {len(pens):3} ({sum(len(p) for _,p in pens):6}c) · taglio {n:4} · diario {len(out):6}c')
