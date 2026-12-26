#!/usr/bin/env python3
"""Controlli (hook) che si sono rotti: nessuno deve smettere di lavorare in silenzio (B385a, Mario 22/12 «b385 tutti e 3»).

Un hook rotto non ferma mai il lavoro (esce 0), quindi nessuno se ne accorge. Qui si vede:
- file nominato in .claude/settings.json che manca, o che Python non riesce a leggere (es. un'unione finita male);
- errore mentre girava: la coda di ogni hook lo scrive in .git/hook-guasti.log («<file> · <Tipo>: <testo>»).
Lo lanciano avvio-check.py (all'avvio) e fine-turno.py (prima di ogni messaggio a Mario). Niente di rotto: niente uscita.

Uso: python3 -I tools/controlli-rotti.py [--progetto CARTELLA] [--visti]
  --visti  gli errori già stampati passano in .git/hook-guasti-visti.log: la volta dopo escono solo i nuovi
Prova: python3 -I tools/test-controlli-rotti.py
"""
import collections, json, os, re, sys

KIT_UNICO = os.path.join(os.path.expanduser('~'), '.kit-ynoy', 'corrente')
LOG, VISTI, TETTO = 'hook-guasti.log', 'hook-guasti-visti.log', 200_000


def nominati(progetto):
    """→ i file di .claude/hooks/ nominati in settings.json; [] se il file manca. ValueError se è rotto."""
    try:
        with open(os.path.join(progetto, '.claude', 'settings.json'), encoding='utf-8') as f:
            testo = f.read()
    except OSError:
        return []
    tabelle = [json.loads(testo)]
    if os.path.isfile(os.path.join(progetto, '.claude', 'kit-unico.json')):  # C26: i controlli del kit stanno nella tabella del kit unico
        with open(os.path.join(KIT_UNICO, 'unico', 'impostazioni.json'), encoding='utf-8') as f:
            tabelle.append(json.load(f))
    comandi = [h.get('command', '') for t in tabelle for gruppi in (t.get('hooks') or {}).values() for g in gruppi for h in g.get('hooks', [])]
    return sorted({n for c in comandi for n in re.findall(r'\.claude/hooks/([\w.-]+\.py)', c)})


def rotti(progetto, visti=False):
    """→ una riga per ogni controllo rotto."""
    fuori = []
    try:
        nomi = nominati(progetto)
    except OSError:
        return ['il kit unico non c\'è (~/.kit-ynoy/corrente): i controlli del kit non lavorano']
    except ValueError as e:
        return [f'.claude/settings.json non si legge ({e}): nessun controllo lavora']
    for n in nomi:
        try:
            with open(os.path.join(progetto, '.claude', 'hooks', n), encoding='utf-8') as f:
                compile(f.read(), n, 'exec')
        except OSError:
            fuori.append(f'{n}: il file manca')
        except (SyntaxError, ValueError) as e:
            fuori.append(f'{n}: Python non lo legge (riga {getattr(e, "lineno", "?")}: {getattr(e, "msg", e)})')
    log = os.path.join(progetto, '.git', LOG)
    try:
        with open(log, encoding='utf-8', errors='replace') as f:
            conti = collections.Counter(r.strip()[:200] for r in f.read()[-TETTO:].splitlines() if ' · ' in r)
    except OSError:
        return fuori
    fuori += [f'{r}' + (f' ({n} volte)' if n > 1 else '') for r, n in conti.most_common(8)]
    if visti:
        try:
            os.replace(log, os.path.join(progetto, '.git', VISTI))
        except OSError:
            pass
    return fuori


def main(argv):
    progetto = os.environ.get('CLAUDE_PROJECT_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    if '--progetto' in argv[:-1]:
        progetto = argv[argv.index('--progetto') + 1]
    righe = rotti(progetto, '--visti' in argv)
    if righe:
        print('CONTROLLO ROTTO (non lavora più, e non lo dice): ' + ' · '.join(righe)
              + '. Prima di altro: guarda il file (`git log -3 -- .claude/hooks/<file>`), aggiustalo con la sua prova, e dillo a Mario in una riga.')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
