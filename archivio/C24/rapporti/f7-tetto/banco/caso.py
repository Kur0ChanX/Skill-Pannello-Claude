# il riassunto delle 00:34Z di questa chat, rifatto: registro vero (sola lettura) tagliato al confine; prima, poi confine, poi dopo+dopo2 insieme come il motore
import sys;sys.path.insert(0,'/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco')
from comune import *
import threading
D=C+'/misure/caso';K0=D+'/stato';V='/root/.claude/projects/-home-user-Skill-Pannello-Claude/'+I+'.jsonl';os.makedirs(K0,exist_ok=True)
Q='2026-12-24T00:34:49.958Z';off=0;conf=None
for l in open(V,'rb'):
    if conf is not None: resto=l;break
    if b'"compactMetadata"' in l and json.loads(l).get('timestamp')==Q: conf=off;riga=l
    off+=len(l)
print('confine a',conf/1e6,'MB')
for f in os.listdir(C+'/misure/base/stato'):
    if not os.path.exists(K0+'/'+f): (os.link if f=='storia-vecchia.jsonl' else shutil.copy2)(C+'/misure/base/stato/'+f,K0+'/'+f)
reg=f'{D}/{I}.jsonl'
def taglia():
    with open(V,'rb') as v,open(reg,'wb') as o:
        n=conf
        while n: b=v.read(min(n,1<<24));o.write(b);n-=len(b)
for cod in sys.argv[1].split(','):
    P=f'{C}/{cod}'
    for g in range(int(sys.argv[2])):
        taglia();H,K,R=casa('caso-'+cod,D);n=len(diario(K));ris={}
        def fai(m): c=carico();ris[m]=lancia(P,H,R,m)+(c,)
        fai('prima')
        with open(reg,'ab') as o:o.write(riga)
        tt=[threading.Thread(target=fai,args=(m,)) for m in ('dopo','dopo2')]
        [t.start() for t in tt];[t.join() for t in tt]
        p=json.load(open(K+'/ponte-pronto.json'))
        print(cod,g+1,' · '.join(f"{m} {t} s esito {rc} uscita {len(o)} carico {c}"+(' ripiego' if 'non era partito' in o else '')+(' in costruzione' if 'IN COSTRUZIONE' in o else '') for m,(t,rc,o,c) in ris.items()),'· diario',[(d['evento'],d.get('ms'),d.get('tagliato')) for d in diario(K)[n:]],'· pronto da',p.get('da'),flush=True)
os.remove(reg)
