import subprocess,re,json,collections,datetime as D
R='/home/user/Skill-Pannello-Claude'
def g(*a):return subprocess.run(['git','-c','core.quotepath=off','-C',R,*a],capture_output=True,text=True,errors='replace').stdout
KIT=re.compile(r'^(\.claude/(hooks|skills|agents|settings\.json)|tools/|docs/kit-progetto/|kit/)')
fine={'W49':'2026-12-07','W50':'2026-12-14','W51':'2026-12-21','W52':'2026-12-24T01:33'}
print('PESO a fine settimana (lunedi 00:00 +0100)')
for s,d in fine.items():
    c=g('rev-list','-1','--first-parent',f'--before={d if "T" in d else d+"T00:00:00"}+01:00','HEAD').strip()
    if not c:continue
    fs=g('ls-tree','-r','--name-only',c).splitlines()
    def conta(p):
        l=[f for f in fs if re.match(p,f)];r=k=0
        for f in l:
            t=g('show',f'{c}:{f}');r+=t.count('\n');k+=len(t)
        return len(l),r,k
    try:h=json.loads(g('show',c+':.claude/settings.json'))['hooks'];nh=sum(len(m['hooks']) for l in h.values() for m in l)
    except Exception:nh=None
    print(s,c[:8],'REGOLE',conta(r'docs/kit-progetto/REGOLE\.md$'),'skill',conta(r'\.claude/skills/.*\.md$'),'voci hook',nh,'hooks',conta(r'\.claude/hooks/.*\.py$'),'tools no prove',conta(r'tools/(?!test-)[^/]+\.(py|mjs)$'),'prove',conta(r'tools/test-[^/]+$'),'giri',conta(r'tools/giro-[^/]+$'),'VERS',g('show',c+':docs/kit-progetto/VERSIONE').strip()[:20])
# rilavoro
log=g('log','--no-merges','--reverse','--name-only','--format=@%H %ct %s')
ult={};S=collections.defaultdict(collections.Counter);fx=[]
for b in log.split('@')[1:] if False else re.split(r'(?m)^@(?=[0-9a-f]{40} )',log)[1:]:
    l=b.split('\n');h,t,s=l[0].split(' ',2) if l[0].count(' ')>1 else (*l[0].split(' '),'')
    t=int(t);w='W%02d'%D.datetime.fromtimestamp(t,D.timezone(D.timedelta(hours=1))).isocalendar()[1]
    ff=[f for f in l[1:] if f and KIT.match(f) and '__pycache__' not in f and f!='docs/kit-progetto/VERSIONE' and not f.endswith('manifesto.json')]
    S[w]['commit']+=1
    if not ff:continue
    S[w]['commit kit']+=1
    if any(t-ult.get(f,0)<=7*86400 for f in ff):S[w]['ritocco 7g']+=1
    if any(t-ult.get(f,0)<=2*86400 for f in ff):S[w]['ritocco 2g']+=1
    for f in ff:ult[f]=t
print('RILAVORO');[print(w,dict(v)) for w,v in S.items()]
# correzione di correzione: stesso file e stessa funzione (intestazione dell'hunk, -U0) entro 48 h, il primo non crea il file, il messaggio del secondo parla di correzione
CORR=re.compile(r'corre|corregg|ripar|rott|guast|rosso|rossa|fix|sbagli|mancava|errore|E\d+',re.I)
p=g('log','--no-merges','--reverse','-U0','--format=@@@%H %ct %s','--','.claude/hooks','tools/*.py')
prima={};C=collections.defaultdict(collections.Counter);f=None;cur=None;es=[]
def fine_():
    if not cur:return
    h,t,s,fun,nuovi=cur;w='W%02d'%D.datetime.fromtimestamp(t,D.timezone(D.timedelta(hours=1))).isocalendar()[1]
    corr=bool(CORR.search(s));C[w]['commit programmi']+=1;C[w]['di correzione (testo)']+=corr
    x=[k for k in fun if k in prima and t-prima[k][0]<=172800]
    if x:C[w]['stessa funzione entro 48h']+=1
    if corr and any(prima[k][1] for k in x):C[w]['correzione di correzione']+=1;es.append((w,h[:8],s[:70]))
    for k in fun:prima[k]=(t,corr)
for r in p.split('\n'):
    if r.startswith('@@@') and re.match(r'@@@[0-9a-f]{40} \d+',r):
        fine_();h,t,s=(r[3:].split(' ',2)+[''])[:3];cur=(h,int(t),s,set(),set())
    elif r.startswith('+++ '):f=r[6:]
    elif r.startswith('@@ ') and f and not re.search('tools/test-',f):
        m=re.search(r'@@ .*?@@ ?(?:def|class) (\w+)',r)
        if m:cur[3].add((f,m.group(1)))
fine_()
print('CORREZIONI');[print(w,dict(v)) for w,v in C.items()]
for e in es[-6:]:print(e)
# errori nuovi: prima riga in cui compare la sigla
for file in('docs/ERRORI.md',):
    vis=set();E=collections.Counter();Tn=collections.Counter()
    for b in re.split(r'(?m)^@@@(?=[0-9a-f]{40} )',g('log','--no-merges','--reverse','-U0','--format=@@@%H %ct','--',file,'docs/ERRORI-STORIA.md'))[1:]:
        t=int(b.split('\n')[0].split(' ')[1]);w='W%02d'%D.datetime.fromtimestamp(t,D.timezone(D.timedelta(hours=1))).isocalendar()[1]
        for r in b.split('\n'):
            m=re.match(r'\+- \*\*(E\d+)\*\*',r) or re.match(r'\+## (E\d+)\b',r)
            if m and m.group(1) not in vis:vis.add(m.group(1));E[w]+=1
            if r.startswith('+') and re.search(r'[Tt]ornat[oa] (?:il |2|3|\d)',r):Tn[w]+=1
    print('ERRORI nuovi',dict(E),len(vis),'righe con tornato aggiunte',dict(Tn))
