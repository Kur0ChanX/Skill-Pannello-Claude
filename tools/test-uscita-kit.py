#!/usr/bin/env python3
# Prova di tools/uscita-kit.py (Mario 22/12/2026: uscite del kit a gruppi): un pezzo finito resta da parte, il gruppo esce
# solo se chiesto e se porta una cosa utile, mai con un orologio, e un invio fallito si riprova. Repo finto.
import os
import subprocess
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
rossi = 0


def controlla(vero, cosa, detto=''):
    global rossi
    rossi += not vero
    print(('ok ' if vero else 'ERRORE: ') + cosa + ('' if vero else f' · {detto}'))


with tempfile.TemporaryDirectory() as d:
    def git(*a):
        return subprocess.run(['git', '-c', 'user.name=p', '-c', 'user.email=p@p.invalid', *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()

    def u(*a, ora='23/12/2026 09:00'):
        r = subprocess.run([sys.executable, '-I', os.path.join(QUI, 'uscita-kit.py'), *a], cwd=d, capture_output=True, text=True,
                           env=dict(os.environ, USCITA_ADESSO=ora))
        return r.returncode, r.stdout + r.stderr

    def commit():
        git('add', '-A')
        git('commit', '-q', '--allow-empty', '-m', 'x')
        return git('rev-parse', 'HEAD')

    git('init', '-q')
    base = commit()
    controlla(u('decidi', '--da', base)[0] == 1, 'senza il file: ferma, mai un\'uscita per caso')
    os.makedirs(os.path.join(d, 'proposte'))
    with open(os.path.join(d, 'proposte', 'uscite.txt'), 'w', encoding='utf-8') as f:
        f.write('# Uscite\nPrima di questo elenco: Kit 7 · 22/12/2026 22:00\n\n## Da parte\n\n## Uscite\n')
    commit()
    c, detto = u('decidi', '--da', base)
    controlla(c == 3 and '0 pezzi' in detto, 'file nuovo, niente chiesto: da parte', detto)
    c, detto = u('esci')
    controlla(c == 1 and 'niente da parte' in detto, 'uscita senza pezzi: no', detto)
    u('aggiungi', 'la lista  aperte')
    c, detto = u('aggiungi', 'le uscite a gruppi')
    controlla(c == 0 and '2 pezzi' in detto and 'esce' in detto, 'due pezzi da parte, e dice quando escono', detto)
    commit()
    c, detto = u('decidi', '--da', base)
    controlla(c == 3 and '2 pezzi' in detto, 'pezzi su GitHub ma nessuna uscita chiesta: il robot non manda', detto)
    controlla('- la lista aperte' in u('stato')[1], 'stato: elenca cosa è da parte')
    c, detto = u('esci', ora='30/12/2026 11:00')
    controlla(c == 1 and 'cosa porta di utile' in detto, 'senza dire cosa porta di utile: no, nemmeno una settimana dopo', detto)
    c, detto = u('esci', '--utile', 'la lista delle cose aperte', ora='22/12/2026 22:05')
    controlla(c == 0 and '2 pezzi' in detto, 'funzione utile pronta 5 minuti dopo l\'altra uscita: esce subito, nessun orologio (Mario 23/12)', detto)
    uno = commit()
    c, detto = u('decidi', '--da', base)
    controlla(c == 0 and 'la lista aperte; le uscite a gruppi' in detto, 'il robot manda il gruppo intero, in ordine', detto)
    commit()
    controlla(u('decidi', '--da', base)[0] == 0, 'invio non riuscito: al push dopo si riprova da solo')
    c, detto = u('decidi', '--da', uno)
    controlla(c == 3 and '0 pezzi' in detto, 'già mandata: non esce due volte', detto)
    u('aggiungi', 'correzione', ora='23/12/2026 11:00')
    controlla(u('esci', '--urgente', '', ora='23/12/2026 11:00')[0] != 0, 'urgenza senza motivo: no')
    file = os.path.join(d, 'proposte', 'uscite.txt')
    prima = open(file, encoding='utf-8').read()
    with open(file, 'w', encoding='utf-8') as f:
        f.write(prima.replace('## Uscite\n', '## Uscite\n- 23/12/2026 11:00 · correzione\n'))
    commit()
    c, detto = u('decidi', '--da', uno)
    controlla(c == 3 and 'cosa porta di utile' in detto, 'riga scritta a mano senza la cosa utile: il robot la tiene', detto)
    with open(file, 'w', encoding='utf-8') as f:
        f.write(prima)
    controlla(u('esci', '--urgente', 'la guardia blocca tutto', ora='23/12/2026 11:00')[0] == 0, 'urgenza col motivo: esce')
    commit()
    c, detto = u('decidi', '--da', uno)
    controlla(c == 0 and 'URGENTE: la guardia blocca tutto · correzione' in detto, 'il robot manda l\'urgenza', detto)
    controlla(u('decidi', '--da', 'f' * 40)[0] == 1, 'commit che non c\'è: ferma')
    due = commit()
    u('aggiungi', 'il pannello nuovo')
    controlla(u('esci', '--utile', '')[0] != 0, '--utile senza dire cosa: no')
    controlla(u('esci', '--utile', 'vedi le chat per progetto')[0] == 0, 'un pezzo solo ma utile: esce')
    commit()
    c, detto = u('decidi', '--da', due)
    controlla(c == 0 and 'UTILE: vedi le chat per progetto · il pannello nuovo' in detto, 'il robot lo manda', detto)

print('Uscite del kit: ' + ('TUTTO VERDE' if not rossi else f'{rossi} ROSSI'))
sys.exit(1 if rossi else 0)
