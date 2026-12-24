# costruisci.py <k> <codice>: registro ×k (copie spostate indietro di 5 giorni e 7 ore, il vero in fondo) in misure/x<k>, con lo stato
# fatto dal `prepara` di <codice> alla fine del tratto PRIMA, come dal vivo. <codice> '-' = senza stato (il pronto resta quello vecchio)
import hashlib
import sys;sys.path.insert(0,'/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco')
from comune import *
src=open(C+'/../f4-cresce/banco/costruisci.py').read().split('def buona')[0];exec(src)
from comune import *
k=int(sys.argv[1]);cod=sys.argv[2];B=C+'/misure/base';D=f'{C}/misure/x{k}';K=D+'/stato';os.makedirs(K,exist_ok=True)
for f in os.listdir(K): os.remove(K+'/'+f)
for f in os.listdir(B+'/stato'): (os.link if f=='storia-vecchia.jsonl' else shutil.copy2)(f'{B}/stato/{f}',f'{K}/{f}')
reg=f'{D}/{I}.jsonl';off=0;conf=0
if os.path.exists(reg): os.remove(reg)
for l in open(f'{B}/{I}.jsonl','rb'):
    if b'"compactMetadata"' in l and 'compactMetadata' in json.loads(l): conf=off
    off+=len(l)
with open(reg,'wb') as o:
    for j in range(k-1,0,-1):
        f=sposta(j)
        for l in open(f'{B}/{I}.jsonl','rb'): o.write(f(l))
    prima=o.tell()
    with open(f'{B}/{I}.jsonl','rb') as v:
        left=conf
        while left: b=v.read(min(left,1<<24));o.write(b);left-=len(b)
st=json.load(open(K+'/stato.json'));st['storia_fin']+=prima;st['storia_impronta']=hashlib.sha1(open(reg,'rb').readline()).hexdigest();json.dump(st,open(K+'/stato.json','w'))
if cod!='-':
    H=f'{D}/casa';os.makedirs(H+'/.claude/registri-chat',exist_ok=True);q=f'{H}/.claude/registri-chat/{I}';os.path.lexists(q) or os.symlink(K,q)
    P=f'{C}/{cod}'
    ses=f"import importlib.util as u,json,sys\ns=u.spec_from_file_location('po','{P}/.claude/hooks/ponte-riassunto.py');p=u.module_from_spec(s);s.loader.exec_module(p)\nc=p.cerca_chat();p.prepara(c,dict(transcript_path='{reg}',session_id='{I}'))"
    subprocess.run([sys.executable,'-I','-c',ses],env=amb(P,H),check=True)
with open(reg,'ab') as o, open(f'{B}/{I}.jsonl','rb') as v:
    v.seek(conf);shutil.copyfileobj(v,o)
r=json.load(open(K+'/ponte-pronto.json')).get('ripresa') or {};n=os.path.getsize(reg)
print('x%d'%k,n//10**6,'MB · punto a',round((n-r.get('punto',0))/1e6,1),'MB dalla fine')
