#!/usr/bin/env python3
# Prova di tools/uscita-kit.py (Mario 22/12/2026: uscite del kit a gruppi): un pezzo finito resta da parte, il gruppo esce
# solo se chiesto e se porta una cosa utile, mai con un orologio, e un invio fallito si riprova. Repo finto.
import json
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

with tempfile.TemporaryDirectory() as d:  # E98 (23/12): il sì c'era, l'ordine «esci» no, e il robot verde non mandava niente
    def g(dove, *a):
        return subprocess.run(['git', '-c', 'user.name=x', '-c', 'user.email=x@example.invalid', *a], cwd=dove, capture_output=True, text=True).stdout.strip()

    def scrivi(dove, nome, testo):
        os.makedirs(os.path.dirname(os.path.join(dove, nome)), exist_ok=True)
        with open(os.path.join(dove, nome), 'w', encoding='utf-8') as f:
            f.write(testo)
    casa, la = os.path.join(d, 'casa'), os.path.join(d, 'la')
    vuoto = '# Uscite\n\n## Da parte\n\n## Uscite\n'
    scrivi(casa, 'proposte/uscite.txt', vuoto)
    scrivi(casa, 'tools/pubblica-kit.py', "print('da pubblicare: verde')\n")
    scrivi(la, 'docs/kit-progetto/VERSIONE', 'Kit 7 · x\n')
    for x in (casa, la):
        g(x, 'init', '-q', '-b', 'claude/kit-ramo-definitivo'), g(x, 'add', '-A'), g(x, 'commit', '-q', '-m', 'uno')
    qui = os.path.join(QUI, 'uscita-kit.py')

    def p(dove=la):
        r = subprocess.run([sys.executable, '-I', qui, 'pronto', dove], cwd=casa, capture_output=True, text=True)
        return r.returncode, r.stdout
    controlla(p()[0] == 1 and 'Dalla casa' in p()[1], 'pronto: di là nessuna copia', p()[1])
    g(la, 'commit', '-q', '--allow-empty', '-m', 'File del kit\n\nDalla casa ' + g(casa, 'rev-parse', 'HEAD'))
    controlla(p()[0] == 1 and "l'uscita no" in p()[1] and 'Kit 7' in p()[1], 'pronto: sì senza «esci» = NON ESCE', p()[1])
    scrivi(casa, 'proposte/uscite.txt', vuoto + '- 23/12/2026 11:00 · UTILE: serve · cosa\n')
    controlla(p()[0] == 0 and p()[1].startswith('ESCE'), 'pronto: con «esci» esce', p()[1])
    scrivi(casa, 'tools/pubblica-kit.py', "print('attesa: sì non ancora nell\\'archivio')\nraise SystemExit(3)\n")
    controlla(p()[0] == 1 and 'attesa' in p()[1], 'pronto: sì in attesa = NON ESCE', p()[1])
    # C29 (26/12): il rosso di là si legge, e vale solo per l'ultima copia mandata
    def e(*a):
        r = subprocess.run([sys.executable, '-I', qui, 'esito', *a, la], cwd=casa, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def scrive_il_robot(**k):
        scrivi(la, 'casa/esito.json', json.dumps(k))
        g(la, 'add', '-A'), g(la, 'commit', '-q', '-m', 'Esito')

    def copia_di_la():
        g(casa, 'add', '-A'), g(casa, 'commit', '-q', '-m', 'uscita')
        g(la, 'commit', '-q', '--allow-empty', '-m', 'File del kit\n\nDalla casa ' + g(casa, 'rev-parse', 'HEAD'))
    copia_di_la()
    controlla(e()[0] == 3 and 'IN CORSO' in e()[1], 'esito: il robot non ha ancora scritto', e()[1])
    scrive_il_robot(esito='rosso', commit=g(la, 'rev-parse', 'HEAD'), motivo='ROSSA test-x.py · esce 1 · FALLITA: il bordo ', giro='https://x')
    controlla(e()[0] == 1 and e()[1].startswith('ROSSO: ROSSA test-x.py · esce 1 · FALLITA: il bordo · copia di '), 'esito: rosso col perché', e()[1])
    # 26/12 19:10: push appena fatto, copia nuova ancora per strada: il rosso di prima non è l'esito di questa uscita
    scrivi(casa, 'proposte/uscite.txt', vuoto + '- 23/12/2026 12:00 · UTILE: riprova · cosa\n- 23/12/2026 11:00 · UTILE: serve · cosa\n')
    controlla(e()[0] == 3 and 'per strada' in e()[1], "esito: uscita chiesta e non ancora arrivata di là = IN CORSO", e()[1])
    copia_di_la()
    controlla(e('--aspetta', '0')[0] == 3, 'esito: il rosso di una copia vecchia non vale più', e()[1])
    scrive_il_robot(esito='verde', numero=8, commit=g(la, 'rev-parse', 'HEAD'), giro='https://x')
    controlla(e()[0] == 0 and e()[1].startswith('USCITO: Kit 8 · '), 'esito: uscito', e()[1])
    controlla(p(os.path.join(d, 'niente'))[0] == 1 and 'NON SO' in p(os.path.join(d, 'niente'))[1], 'pronto: di là non risponde')

print('Uscite del kit: ' + ('TUTTO VERDE' if not rossi else f'{rossi} ROSSI'))
sys.exit(1 if rossi else 0)
