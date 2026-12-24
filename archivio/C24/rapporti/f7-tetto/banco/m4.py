# m4.py <base> <codice>: senza stato, tre fasi, si aspetta il costruttore, poi un altro giro
import sys;sys.path.insert(0,'/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco')
from comune import *
import re
B,cod=C+'/misure/'+sys.argv[1],sys.argv[2];P=f'{C}/{cod}';H,K,R=casa(cod,B)
def vivi():
    out=[]
    for p in os.listdir('/proc'):
        if p.isdigit():
            try: a=open(f'/proc/{p}/cmdline').read().split('\0')
            except OSError: continue
            if 'costruisci' in a and R in a: out.append(int(p))
    return out
for g in range(int(sys.argv[3]) if len(sys.argv)>3 else 2):
    n=len(diario(K))
    for m in ('prima','dopo','dopo2'):
        c=carico();t,rc,o=lancia(P,H,R,m)
        try: x=json.loads(o)['hookSpecificOutput']['additionalContext']
        except Exception: x=o
        print(f'giro {g+1} {m}: {t} s, esito {rc}, carico {c}, {len(x)} car.'+(' · ripiego' if 'non era partito' in x else '')+(' · in costruzione' if 'IN COSTRUZIONE' in x else ''),'· testa',re.findall(r'RIASSUNTO n\. \S+',x),'· costruttori',len(vivi()),flush=True)
    t0=time.time();mm=0
    while vivi():
        for p in vivi():
            try: mm=max(mm,int(re.search(r'VmHWM:\s+(\d+)',open(f'/proc/{p}/status').read())[1])//1024)
            except Exception: pass
        time.sleep(.3)
    print('   costruttore finito dopo',round(time.time()-t0,1),'s · memoria',mm,'MB')
    print('   diario:',[(d['evento'],d.get('ms'),d.get('tagliato')) for d in diario(K)[n:] if d['evento']!='confine'],sorted(x for x in os.listdir(K)))
    p=json.load(open(K+'/ponte-pronto.json'));print('   pronto: da',p['da'],'n',p['n'],'ripresa',bool(p.get('ripresa')),'solo_coda',p.get('solo_coda'))
