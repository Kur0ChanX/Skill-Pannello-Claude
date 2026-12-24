# STIMA «gli risponde»: entro le 3 chiamate dopo l'avviso c'è l'azione che l'avviso chiede (regola per tipo qui sotto).
import json,re,collections
R='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
SCR=re.compile(r"\.write\(|write_text|>>? *[\w./\"$]+|sed -i|git commit|git apply|lavoro\.py|domanda\.py|apply_patch")
def scrive(n,i):
    return n in('Edit','Write','NotebookEdit') or (n=='Bash' and bool(re.search(r"\.write\(|write_text|sed -i|>> |lavoro\.py (riga|punto)|git commit",i.get('command',''))))
def tocca(n,i,f): return scrive(n,i) and f in json.dumps(i,ensure_ascii=False)
def ferme(n,i): # passo che non è una semplice lettura
    return n=='Agent' or scrive(n,i) or n not in('Bash','Read','Grep','Glob')
def multi(n,i): return n=='Bash' and len(re.findall(r'[;\n]|&&',i.get('command','')))>=3
T=[ # nome, regex, funzione(testo, chiamate, testo_finale)
('Secondo sguardo',r'Secondo sguardo',lambda t,c,f:any(scrive(*x) or re.search('cerca-regola|cerca-chat',str(x[1])) for x in c)),
('5 letture di fila con Fable',r'letture o comandi di fila',lambda t,c,f:any(n=='Agent' for n,i in c) or (bool(c) and multi(*c[0]))),
('File snelli',r'File snelli',lambda t,c,f:any(tocca(n,i,re.search(r'docs/[\w-]+\.md|CLAUDE\.md',t).group(0).split('/')[-1]) for n,i in c)),
('Ora nel futuro',r'Ora nel futuro',lambda t,c,f:any(tocca(n,i,re.search(r'([\w.-]+\.\w{2,5}) \(\+',t).group(1)) for n,i in c)),
('Turno lungo',r'Turno lungo',lambda t,c,f:any('fine-turno' in str(i) for n,i in c) or f is not None),
('Riassunto 1° avviso',r'\(riassunto, 1° avviso',lambda t,c,f:any('lavori-in-corso' in str(i) and scrive(n,i) or 'lavoro.py' in str(i) for n,i in c)),
('Riassunto 2° avviso',r'\(riassunto, 2° avviso',lambda t,c,f:any('lavori-in-corso' in str(i) and scrive(n,i) or 'lavoro.py' in str(i) for n,i in c)),
('Riassunto non ancora partito',r'riassunto non è ancora partito',lambda t,c,f:any('lavori-in-corso' in str(i) and scrive(n,i) or 'lavoro.py' in str(i) for n,i in c)),
('Spreco token',r'SPRECO TOKEN',None),
('Uscita enorme',r'USCITA ENORME',lambda t,c,f:any(re.search(r'head|sed -n|grep|limit',str(i)) for n,i in c)),
('Titolo giallo (inizio turno)',r'TITOLO GIALLO',lambda t,c,f:any('session_title' in n or 'titolo.py' in str(i) for n,i in c)),
('Controllo di chiusura',r'CONTROLLO DI CHIUSURA',lambda t,c,f:any(scrive(n,i) for n,i in c)),
('Da solo: stato acceso',r'Modo «da solo» acceso',None),
('Da solo: ripartenza',r'Modo «da solo»: ripartenza',lambda t,c,f:bool(c)),
('Kit: ATTENZIONE',r'ATTENZIONE kit',lambda t,c,f:any(scrive(n,i) for n,i in c)),
('Motore e impegno',r'MOTORE E IMPEGNO',None),
]
P=[];ris=collections.defaultdict(lambda:[0,0,0]);visti=set();giorni=collections.defaultdict(collections.Counter)
def chiudi(p):
    nome,fn,t,c,fin=p
    if fn is None:
        if nome=='Spreco token':
            r=bool(fin and re.search(r'token|spreco',fin,re.I))
        else:return
    else:r=fn(t,c,fin)
    ris[nome][1]+=bool(r)
ult=''
for r in open(R,encoding='utf-8',errors='replace'):
    if not('"attachment"' in r or '"assistant"' in r or 'stop_hook_summary' in r or 'is_error' in r):continue
    d=json.loads(r);a=d.get('attachment')
    if isinstance(a,dict) and a.get('type')=='hook_additional_context':
        x=a.get('content');x=x if isinstance(x,list) else [x]
        tt='\n\n'.join(str(y) for y in x)
        for n,rx,fn in T:
            for m in re.finditer(rx,tt):
                k=ris[n];k[0]+=1;k[2]+=len(tt) if n!='Controllo di chiusura' else 0
                giorni[n][d['timestamp'][:10]]+=1
                P.append([n,fn,tt[m.start():m.start()+600],[],None]);break
    if d.get('type')=='assistant':
        for c in d['message'].get('content') or []:
            if c.get('type')=='text':ult=c['text']
            if c.get('type')=='tool_use' and c['id'] not in visti:
                visti.add(c['id'])
                for p in P:
                    if len(p[3])<3:p[3].append((c['name'],c['input']))
                fuori=[p for p in P if len(p[3])>=3 and p[0]!='Spreco token'];P=[p for p in P if p not in fuori]
                for p in fuori:chiudi(p)
    if d.get('subtype')=='stop_hook_summary':
        # turno chiuso (se nessuno respinge)
        for p in P:p[4]=ult;chiudi(p)
        P=[]
for p in P:chiudi(p)
for n,(v,s,l) in sorted(ris.items(),key=lambda x:-x[1][0]):print(f'{n} | {v} | risposte {s} = {100*s//v}% | caratteri totali {l} |',dict(giorni[n]))
