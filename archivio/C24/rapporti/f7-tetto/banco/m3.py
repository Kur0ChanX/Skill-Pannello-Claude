# m3.py <base> <codice> <giri>: le tre fasi col tetto; quel che resta nel diario e quel che arriva alla chat
import sys;sys.path.insert(0,'/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco')
from comune import *
B,cod=C+'/misure/'+sys.argv[1],sys.argv[2];P=f'{C}/{cod}';H,K,R=casa(cod,B)
for g in range(int(sys.argv[3])):
    n=len(diario(K))
    for m in ('prima','dopo','dopo2'):
        c=carico();t,rc,o=lancia(P,H,R,m)
        try: x=json.loads(o)['hookSpecificOutput']['additionalContext']
        except Exception: x=o
        print(f'giro {g+1} {cod} {m}: {t} s, esito {rc}, carico {c}, arriva alla chat: {len(x)} caratteri'+(' · ripiego' if 'non era partito' in x else '')+(' · in costruzione' if 'IN COSTRUZIONE' in x else ''),flush=True)
    print('   diario:',[(d['evento'],d.get('ms'),d.get('stato'),d.get('tagliato')) for d in diario(K)[n:] if d['evento']!='confine'],'· pronto da',json.load(open(K+'/ponte-pronto.json')).get('da'),flush=True)
