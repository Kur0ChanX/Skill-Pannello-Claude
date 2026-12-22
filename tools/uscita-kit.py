#!/usr/bin/env python3
"""Le uscite del kit a gruppi (Mario 22/12/2026: «non aggiornare il kit a nuova versione se cambia pochissimo, fai
aggiornamenti più sensati, se no facciamo 30 aggiornamenti in un'ora»; misura: 38 uscite in 2 giorni, 3 su 4 ritoccavano un
file cambiato poco prima). I pezzi finiti vanno su GitHub subito ma restano DA PARTE; escono insieme quando si chiede
un'uscita, al massimo una ogni ORE ore. Prima solo per un'urgenza, col motivo scritto.

  python3 -I tools/uscita-kit.py aggiungi "<cosa cambia, in parole semplici>"   un pezzo finito e provato, da parte
  python3 -I tools/uscita-kit.py esci [--urgente "<perché>"]                    il gruppo intero esce col prossimo push
  python3 -I tools/uscita-kit.py stato                                          cosa è da parte e da quando può uscire
  python3 -I tools/uscita-kit.py decidi --da COMMIT     per il robot (.github/workflows/manda-kit.yml): COMMIT = ultima copia
      mandata. Uscita 0 «esce: …» · 3 «da parte: …» · 1 «ferma: …». Conta solo le righe scritte, mai l'orologio.
Il file è proposte/uscite.txt e non viaggia. Prova: python3 -I tools/test-uscita-kit.py"""
import datetime
import os
import re
import subprocess
import sys

ORE = 12
FILE = 'proposte/uscite.txt'
ATTESA, USCITE = '## Da parte', '## Uscite'
QUANDO = r'(\d\d/\d\d/\d{4} \d\d:\d\d)'
RIGA = re.compile(rf'^- {QUANDO} · (.+)$')
PRIMA = re.compile(rf'^Prima di questo elenco: .*{QUANDO}', re.M)


def ora(testo):
    return datetime.datetime.strptime(testo, '%d/%m/%Y %H:%M')


def adesso():
    fisso = os.environ.get('USCITA_ADESSO')
    if fisso:
        return ora(fisso)
    from zoneinfo import ZoneInfo
    return datetime.datetime.now(ZoneInfo('Europe/Rome')).replace(tzinfo=None, second=0, microsecond=0)


def git(*a):
    r = subprocess.run(['git', *a], capture_output=True, text=True)
    return r.returncode, r.stdout


def leggi():
    with open(FILE, encoding='utf-8') as f:
        return f.read()


def righe(testo, sezione):
    """[(quando, cosa)] di una sezione, dalla più vecchia."""
    dentro, out = False, []
    for r in testo.split('\n'):
        if r.startswith('## '):
            dentro = r.strip() == sezione
        elif dentro and RIGA.match(r):
            out.append(RIGA.match(r).groups())
    return out


def ultima(testo):
    """Quando è uscito l'ultimo gruppo, None = mai."""
    fatte = [q for q, _ in righe(testo, USCITE)]
    m = PRIMA.search(testo)
    return max(map(ora, fatte)) if fatte else ora(m.group(1)) if m else None


def presto(prima, dopo):
    return prima is not None and dopo - prima < datetime.timedelta(hours=ORE)


def decidi(da):
    if not os.path.exists(FILE):
        return f'ferma: manca {FILE}', 1
    if git('cat-file', '-e', f'{da}^{{commit}}')[0]:
        return f'ferma: il commit {da[:7]} qui non c\'è', 1
    c, vecchio = git('show', f'{da}:{FILE}')
    testo = leggi()
    vecchie = righe(vecchio, USCITE) if c == 0 else []
    nuove = [r for r in righe(testo, USCITE) if r not in vecchie]
    fermi = len(righe(testo, ATTESA))
    if not nuove:
        return f'da parte: {fermi} pezzi, nessuna uscita chiesta', 3
    prima = ultima(vecchio) if c == 0 else None
    if prima is None:
        m = PRIMA.search(testo)
        prima = ora(m.group(1)) if m else None
    if presto(prima, max(ora(q) for q, _ in nuove)) and not any(cosa.startswith('URGENTE: ') for _, cosa in nuove):
        return f'da parte: meno di {ORE} ore dall\'ultima uscita ({prima:%d/%m %H:%M}) e nessuna urgenza', 3
    return 'esce: ' + ' · '.join(cosa for _, cosa in nuove)[:300], 0


def scrivi_riga(testo, sezione, riga):
    """La riga in testa alla sezione."""
    assert testo.count(f'\n{sezione}\n') == 1, f'{FILE}: manca «{sezione}»'
    return testo.replace(f'\n{sezione}\n', f'\n{sezione}\n{riga}\n')


def main(argv):
    if argv[:1] == ['decidi'] and len(argv) == 3 and argv[1] == '--da':
        detto, uscita = decidi(argv[2])
        print(detto)
        return uscita
    testo, t = leggi(), adesso()
    fermi, fine = righe(testo, ATTESA), ultima(testo)
    libera = fine + datetime.timedelta(hours=ORE) if fine else t
    if argv[:1] == ['aggiungi'] and len(argv) == 2 and argv[1].strip():
        with open(FILE, 'w', encoding='utf-8') as f:
            f.write(scrivi_riga(testo, ATTESA, f'- {t:%d/%m/%Y %H:%M} · ' + ' '.join(argv[1].split())))
        print(f'da parte: {len(fermi) + 1} pezzi · può uscire dalle {libera:%d/%m %H:%M}')
        return 0
    if argv == ['stato']:
        print(f'da parte: {len(fermi)} pezzi · ' + ('può uscire adesso' if t >= libera else f'può uscire dalle {libera:%d/%m %H:%M}'))
        print('\n'.join(f'- {cosa}' for _, cosa in fermi))
        return 0
    urgente = argv[2].strip() if argv[:2] == ['esci', '--urgente'] and len(argv) == 3 else ''
    if argv == ['esci'] or urgente:
        if not fermi:
            print('niente da parte: prima `aggiungi`')
            return 1
        if t < libera and not urgente:
            print(f'troppo presto: l\'ultima uscita è delle {fine:%d/%m %H:%M}; la prossima dalle {libera:%d/%m %H:%M}. Urgenza vera: --urgente "<perché>"')
            return 1
        for q, cosa in fermi:
            testo = testo.replace(f'- {q} · {cosa}\n', '', 1)
        gruppo = (f'URGENTE: {" ".join(urgente.split())} · ' if urgente else '') + '; '.join(cosa for _, cosa in reversed(fermi))
        with open(FILE, 'w', encoding='utf-8') as f:
            f.write(scrivi_riga(testo, USCITE, f'- {t:%d/%m/%Y %H:%M} · {gruppo}'))
        print(f'chiesta: {len(fermi)} pezzi escono col prossimo push, se il sì è già nell\'archivio dei messaggi (sennò il robot dice «attesa» e tace)')
        return 0
    print(__doc__.split('\n\n')[1])
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
