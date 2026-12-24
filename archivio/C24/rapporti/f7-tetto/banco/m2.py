import sys;sys.path.insert(0,'/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco')
from comune import *
B,cod,giri=C+'/misure/'+sys.argv[1],sys.argv[2],int(sys.argv[3]);P=f'{C}/{cod}'
freddo='freddo' in sys.argv
def raffredda():
    for d,_,ff in os.walk(B):
        for f in ff:
            h=os.open(d+'/'+f,os.O_RDONLY);os.fsync(h);os.posix_fadvise(h,0,0,os.POSIX_FADV_DONTNEED);os.close(h)
for g in range(giri):
    H,K,R=casa(cod,B)
    if freddo:
        for f in os.listdir(K):
            h=os.open(K+'/'+f,os.O_RDONLY);os.fsync(h);os.posix_fadvise(h,0,0,os.POSIX_FADV_DONTNEED);os.close(h)
        raffredda()
    c=carico();u=[]
    for m in ('prima','dopo','dopo2'):
        n=len(diario(K));t,rc,o=lancia(P,H,R,m);d=[x for x in diario(K)[n:] if x['evento']==m];u.append(f"{m} {t} s (ms {d[-1]['ms'] if d else '—'}, uscita {len(o)}, esito {rc})")
    print(sys.argv[1],cod,'freddo' if freddo else '','carico',c,'·',' · '.join(u),flush=True)
