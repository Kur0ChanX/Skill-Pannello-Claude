"""Kit 127: applica 55 e 63 in una copia del ramo e scrive i file del sì (B459 = 1, Mario 24/12 11:10). Uso: prepara-uscita.py <copia>"""
import os,subprocess,sys,re
copia=sys.argv[1]
frase,quando='B459 1 poi perché non ti sei accorto tu con tutti i check controlli test','24/12/2026 11:10'
R='archivio/C24/rapporti/'
def g(*a,ok=True):
    r=subprocess.run(['git','-C',copia,*a],capture_output=True,text=True)
    if ok and r.returncode: sys.exit(f'git {a}: {r.stderr[-600:]}')
    return r.stdout
for p in ('55-pacchetto.patch','63-pacchetto-127.patch'): g('apply','--index',os.path.join(copia,R+p))
cambiati=[x for x in g('diff','--cached','--name-only').split('\n') if x]
SI={
 'fermata':('24/12/2026 09:15','457 1','C24-n: le domande intere una volta sola, nel messaggio in cui la chat si ferma (domanda B457).',
   'domande-chiare da-solo nota-turno fine-turno prevolo riproponi skills/domande/ giro-momento-domande giro-momento-da-solo giro-notte test-giro-domande test-giro-da-solo test-giro-notte'),
 'prove-ospite':('24/12/2026 08:35','b455 1','C24: un difetto del progetto non ferma il kit nuovo (domanda B455).',
   'kit-aggiorna tutte-le-prove LEGGIMI-AGGIORNA test-archivio-messaggi test-controlla-js test-giri-fermi test-kit-check test-lavoro test-manifesto-kit test-pagella test-piano test-promesse test-scegli-giro test-tetti test-hook-mancante test-prove-nel-finto test-giro-pr'),
 'bilancio':('24/12/2026 08:37','453 1 ottimizziamo meglio 3 settimane è ecessivo correggiamo tutto','C25: bilancio della settimana, freno e nota «da solo» corta (domanda B453).',
   'registro avvio-check da-solo'),
 'sette-correzioni':('24/12/2026 08:37','452 1','C24: le sei correzioni della domanda B452 che escono insieme, dopo il ponte.',
   'aperte guardia nastro-check ora-futura scorta skills/pr/ skills/unione-pr/ fuori-dal-kit giro-momento- test-giro-lavoro'),
 'pagina-installa':('24/12/2026 10:00','vai avanti da solo ok a correggere le installazioni del kit è giusto ma prima pensiamo al kit se funziona il tutto al meglio','C17-f: la pagina per installare il kit in un progetto nuovo.',
   'PRIMO-MESSAGGIO test-primo-messaggio'),
}
if frase: SI['arrivo']=(quando,frase,'C24-t, C24 F3 e C19: il kit che torna indietro non tocca il lavoro della chat; chiavi nella scorta; foto lette (domanda B459).','installa-kit kit-aggiorna giro-momento-arrivo test-giro-arrivo scorta scorta-chiavi spreco-token')
VECCHIE=subprocess.run(['git','apply','--numstat',R+'60-frasi-vecchie.patch'],cwd=copia,capture_output=True,text=True,check=True).stdout
VECCHIE={r.split('\t')[2] for r in VECCHIE.splitlines()}|{'tools/scegli-giro.py','.claude/hooks/file-nuovi.py','tools/installa-kit.py','.claude/hooks/kit-check.py','tools/test-kit-check.py'}
SI['pulizia-notte']=('24/12/2026 11:40','sì metti nel kit anche la correzione della pulizia notturna','C21-g: la pulizia notturna non perde messaggi né domande (domanda B460).','pulisci-scorte archivio-messaggi giro-rami')
SI['frasi-vecchie']=('24/12/2026 10:58','vai avanti da solo e fai uscire il kit','C24-v: le informazioni vecchie nei testi del kit, corrette prima dell\'uscita.','')
presi=set()
for nome,(q,f,cosa,chiavi) in SI.items():
    righe=[]
    for x in cambiati:
        if nome=='frasi-vecchie':
            if x in VECCHIE: righe.append(x); presi.add(x)
            continue
        base=os.path.basename(x)[:-3] if x.endswith('.py') else x
        for k in chiavi.split():
            if (k.endswith('/') and k in x) or (k.endswith('-') and base.startswith(k)) or base in (k,'test-'+k) or (not x.endswith('.py') and k in x):
                righe.append(x); presi.add(x); break
    p=f'proposte/approvate/2026-12-24-C24-{nome}-si.md'
    open(os.path.join(copia,p),'w',encoding='utf-8').write(f'# {cosa}\nSì di Mario {q}: «{f}»\n'+''.join(f'- {x}\n' for x in sorted(righe)))
    g('add',p); print(nome,len(righe))
print('SENZA SÌ:',[x for x in cambiati if x not in presi])
