import sys;sys.path.insert(0,'/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco')
from comune import *
B=C+'/misure/base'
for cod in sys.argv[1].split(','):
    P=f'{C}/{cod}';H,K,R=casa(cod,B)
    c=carico();print(cod,'hook vero, prima:',[x if i<2 else len(x) for i,x in enumerate(lancia(P,H,R,'prima',False))],'carico',c,'ms diario',diario(K)[-1].get('ms'),flush=True)
    H,K,R=casa(cod,B)
    r=subprocess.run([sys.executable,'-I',C+'/banco/sezioni.py','prima'],input=ingresso(R,P,'prima'),capture_output=True,text=True,env=amb(P,H),cwd=P)
    try:
        j=json.loads(r.stdout);print(' sezioni tot',j['tot'])
        for n,t,v in j['sez']: print(f'   {t:6.2f}  ×{v:<3} {n}')
    except Exception: print(r.stdout[-500:],r.stderr[-1500:])
