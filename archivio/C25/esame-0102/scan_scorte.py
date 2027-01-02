import subprocess,collections,sys
sys.path.insert(0,'.claude/hooks');import scorta as s
def g(*a): return subprocess.run(['git',*a],capture_output=True,text=True,errors='replace').stdout
ogg=[r.split()[0] for r in g('cat-file','--batch-all-objects','--batch-check=%(objectname) %(objecttype)').splitlines() if r.endswith(' commit')]
righe=subprocess.run(['git','log','--no-walk','--stdin','--format=%H%x09%P%x09%ad%x09%s','--date=format:%m-%d %H:%M'],input='\n'.join(ogg),capture_output=True,text=True,errors='replace').stdout.splitlines()
sc=[r.split('\t') for r in righe if '\tScorta automatica' in r]
print('commit di scorta in casa:',len(sc), 'dal',min((r[2] for r in sc),default=''),'al',max((r[2] for r in sc),default=''))
MAC=('.claude/riassunti/','docs/misure/riti')
conta=collections.Counter();file=collections.Counter()
for h,p,d,t in sc:
    p=p.split()
    if not p: conta['senza base']+=1;continue
    f=[x for x in g('diff','--name-only',p[0],h).splitlines() if x not in s.FILE_SCORTA and not x.startswith((s.ARCHIVIO+'/',s.CONSUMO))]
    if not f: conta['solo messaggi']+=1
    elif all(x.startswith(MAC) for x in f): conta['solo file degli hook']+=1
    else: conta['lavoro']+=1
    for x in f: file[x]+=1
print(dict(conta)); print(file.most_common(14))
ins=collections.Counter()
import random;random.seed(1)
lav=[]
for h,p,d,t in sc:
    p=p.split()
    if not p: continue
    f=[x for x in g('diff','--name-only',p[0],h).splitlines() if x not in s.FILE_SCORTA and not x.startswith((s.ARCHIVIO+'/',s.CONSUMO))+0 and not x.startswith(MAC)]
    if f: lav.append((h,p[0],f)); ins[' + '.join(f) if len(f)<3 else f'{len(f)//10*10}+ file']+=1
print('\nINSIEMI',ins.most_common(9))
ramo='origin/claude/kit-ramo-definitivo'
camp=random.sample(lav,min(120,len(lav)));esito=collections.Counter()
for h,b,f in camp:
    persi=0
    for x in f:
        agg=[l[1:].strip() for l in g('diff','-U0',b,h,'--',x).splitlines() if l.startswith('+') and not l.startswith('+++')]
        ora=set(l.strip() for l in g('show',f'{ramo}:{x}').splitlines())
        persi+=sum(1 for l in agg if len(l)>3 and l not in ora)
    esito['tutte le righe già nel ramo' if not persi else 'righe diverse nel ramo']+=1
print('campione',dict(esito))
