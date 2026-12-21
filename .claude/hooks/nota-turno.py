#!/usr/bin/env python3
"""Note di fine turno al posto dei fermi di sola forma (C17, idea A di B377; Mario 21/12: «Un messaggio solo … ottimizzato
al massimo, che sia performante e curato nei dettagli»).

Un hook dello Stop che ferma il turno obbliga a scrivere un altro messaggio: Mario vede la stessa risposta 2 o 3 volte
(misura 18-21/12: 119 fermi in 4 giorni, 7 token su 100 spesi a riscrivere). Per la sola forma (titolo, link, sigle,
scheda della pagina, promessa senza voce, nastro) il messaggio è già partito: fermare non serve più. Qui la nota si scrive
in .git/note-turno.json e torna a Claude col messaggio dopo, una volta sola.
Fermano ancora solo le cose gravi: codice cambiato senza prove, domanda che si perderebbe (riga in «Aspetta Mario»,
riproposta), foto della domanda mai mandata, giro di GitHub fermo, sveglia del modo «da solo», messaggio in inglese.

Usi:
  come modulo: `ferma(nome, testo, sessione)` → True solo con FORMA_FERMA=1 (tools/prevolo.py, tools/fine-turno.py e le
               prove: lì il difetto si deve vedere PRIMA del messaggio), e allora stampa il testo su stderr; sennò scrive
               la nota e torna False.
  inizio (UserPromptSubmit): stampa le note di questa sessione e le toglie. Niente note: niente uscita.
Qualunque errore: silenzio, uscita 0. Prova: python3 -I tools/test-nota-turno.py
"""
import json
import os
import subprocess
import sys

NOME = 'note-turno.json'
QUANTE = 6      # note al massimo, le più nuove
LUNGA = 420     # caratteri al massimo per nota


def percorso(progetto=None):
    r = subprocess.run(['git', 'rev-parse', '--absolute-git-dir'], capture_output=True, text=True, timeout=5,
                       cwd=progetto or os.environ.get('CLAUDE_PROJECT_DIR') or None)
    return os.path.join(r.stdout.strip(), NOME) if r.returncode == 0 and r.stdout.strip() else ''


def leggi(file):
    try:
        with open(file, encoding='utf-8') as f:
            note = json.load(f)
        return [n for n in note if isinstance(n, dict) and n.get('testo')] if isinstance(note, list) else []
    except (OSError, ValueError):
        return []


def scrivi(file, note):
    provvisorio = f'{file}.{os.getpid()}'
    with open(provvisorio, 'w', encoding='utf-8') as f:
        json.dump(note, f, ensure_ascii=False)
    os.replace(provvisorio, file)


def ferma(nome, testo, sessione=''):
    """→ True: chi chiama ferma il turno (uscita 2). False: nota scritta, il turno finisce."""
    if os.environ.get('FORMA_FERMA') == '1':
        print(testo, file=sys.stderr)
        return True
    try:
        file = percorso()
        if file:
            corto = ' '.join(str(testo).split())
            corto = corto if len(corto) <= LUNGA else corto[:LUNGA - 1] + '…'
            note = [n for n in leggi(file) if not (n.get('nome') == nome and n.get('sessione') == sessione
                                                   and str(n.get('testo'))[:30] == corto[:30])]  # stesso difetto: una nota
            scrivi(file, (note + [{'nome': nome, 'sessione': sessione, 'testo': corto}])[-QUANTE:])
    except Exception:  # noqa: BLE001  una nota persa non deve fermare niente
        pass
    return False


def inizio(dati):
    file = percorso()
    if not file or not os.path.isfile(file):
        return 0
    mia = str(dati.get('session_id') or '')
    note = leggi(file)
    mie = [n for n in note if n.get('sessione') in ('', mia)]
    if mie:
        print('📝 DAL TUO MESSAGGIO DI PRIMA, solo forma. Mario l\'ha già letto: NON riscriverlo e non parlargliene. '
              'Sistema adesso ciò che manca ancora (titolo, riga, scheda) e scrivi giusto il prossimo:')
        for n in mie:
            print(f'- {n["nome"]}: {n["testo"]}')
    altre = [n for n in note if n not in mie]
    if altre:
        scrivi(file, altre)
    else:
        os.remove(file)
    return 0


if __name__ == '__main__':
    try:
        if 'inizio' in sys.argv[1:]:
            sys.exit(inizio(json.load(sys.stdin)))
    except Exception:  # noqa: BLE001
        pass
    sys.exit(0)
