"""Uscita del Kit 127 nel repo vero, SOLO dopo il giro completo verde. Uso: python3 -I 65-uscita-127.py <repo>
Applica le patch (64), sposta le proposte entrate, scrive i pezzi e l'uscita. NON fa commit né push: prima si guarda."""
import os,subprocess,sys
repo=os.path.abspath(sys.argv[1]); QUI=os.path.dirname(os.path.abspath(__file__))
def l(*a):
    r=subprocess.run(a,cwd=repo,capture_output=True,text=True); print((r.stdout+r.stderr).strip()[-300:])
    if r.returncode: sys.exit(f'FERMO: {a[:4]} esce {r.returncode}')
l(sys.executable,'-I',os.path.join(QUI,'64-prepara-uscita.py'),repo)
for n in ('2026-12-23-C19-spreco-foto','2026-12-23-C21-pr','2026-12-23-C24-scorta-chiavi','2026-12-24-C21-f-due-computer','2026-12-24-C21-g-pulizia-notte',
          '2026-12-24-C24-arrivo','2026-12-24-C24-avanzo-kit','2026-12-24-C24-avviso-tenuto','2026-12-24-C24-fermata','2026-12-24-C24-giro-copie','2026-12-24-C24-ora-futura',
          '2026-12-24-C24-ora-futura-giro-copie','2026-12-24-C24-prove-ospite','2026-12-24-C24-scorta-ferma','2026-12-24-C25-bilancio'):
    for e in ('.md','.patch'):
        if os.path.exists(os.path.join(repo,'proposte/in-attesa',n+e)): l('git','mv',f'proposte/in-attesa/{n}{e}',f'proposte/prese/{n}{e}')
for t in ('le domande aperte arrivano intere una volta sola, quando la chat si ferma; mentre lavora solo il loro numero',
          'il kit nuovo non si annulla più per un difetto del progetto o per un avanzo del kit vecchio, e tornando indietro non tocca il lavoro della chat',
          'la pulizia notturna non perde messaggi né domande, e se un suo pezzo si rompe lo dice',
          'una chiave non finisce più nel salvataggio automatico per un nome di file strano',
          'le PR fatte dal terminale passano dagli stessi controlli',
          'via 25 informazioni vecchie e 8 conflitti dai testi del kit',
          'ogni settimana un bilancio dice se il kit pesa o aiuta',
          'meno falsi avvisi: scorta ferma, foto lette, file tenuti apposta'):
    l(sys.executable,'-I','tools/uscita-kit.py','aggiungi',t)
l(sys.executable,'-I','tools/uscita-kit.py','esci','--utile','Domande intere una volta sola, niente lavoro né messaggi persi quando il kit si aggiorna o si pulisce di notte')
