#!/usr/bin/env python3
"""Riproposta in fondo al messaggio (C16; Mario 20/12: «se rimango indietro domande importanti … me le deve riproporre
in fondo alla chat … un sistema per non perderle mi serve»).

Uso: python3 -I tools/riproponi.py --titolo "<titolo di adesso>" [--progetto CARTELLA] [--sessione ID] [--guarda]
Stampa, per il messaggio finale di QUESTA chat, al massimo due blocchi pronti:
- «❓ DOMANDE» con UNA domanda aperta della chat, intera (docs/domande/B<n>.txt, scritto da tools/domanda.py; sennò
  rifatta dalla riga di Da fare), segnata «🔁 te la ripropongo»;
- «👉 DA FARE TU» con UNA cosa da fare aperta (la sua riga, col link), segnata «🔁».
Ordine: 🛑 decisive, poi ❗ importanti, poi la più vecchia. A giro: l'ultima riproposta per tipo sta in
.git/riproposta-<sessione>.json, così una che Mario salta non blocca le altre. Mai i controlli 🔎 (Mario: «le posso
constatare direttamente provando l'app»). `--guarda`: stampa senza far avanzare il giro.
Le righe della chat sono quelle di `righe_mie` in .claude/hooks/titolo-giallo.py (lo stesso conto del « ❓N»).
Si usa solo in un messaggio senza una domanda NUOVA (B358: un numero da solo risponde al blocco ❓ del messaggio).
Uscita 0 (niente da riproporre: niente su stdout) · 1 errore (il perché su stderr). Prova: python3 -I tools/test-riproponi.py
"""
import argparse
import glob
import datetime
import importlib.util
import json
import os
import re
import subprocess
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
TIPO = re.compile(r'📮 B(\d+) · (❓|👉) *')
LAVORO = re.compile(r'^[A-Z]\d+[A-Z]?\d*[,:] *')  # «C17, …» / «C17: …»: sigla del lavoro, mai da sola davanti a Mario


def titolo_giallo():
    s = importlib.util.spec_from_file_location('titolo_giallo', os.path.join(RADICE, '.claude', 'hooks', 'titolo-giallo.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def ordinate(righe):
    """🛑 prima, poi ❗, poi la più vecchia (in Da fare le righe nuove stanno in cima)."""
    return [r for _, r in sorted(enumerate(righe), key=lambda x: ('🛑' not in x[1], '❗' not in x[1], -x[0]))]


def prossima(lista, ultima):
    """La riga dopo `ultima` (numero B) nel giro; la prima se `ultima` non è più aperta."""
    numeri = [TIPO.search(r).group(1) for r in lista]
    return lista[(numeri.index(ultima) + 1) % len(lista)] if ultima in numeri else lista[0]


def blocco_domanda(riga, progetto):
    n = TIPO.search(riga).group(1)
    try:
        with open(os.path.join(progetto, 'docs', 'domande', f'B{n}.txt'), encoding='utf-8') as f:
            testo = f.read().strip()
        testo = testo.replace(f'DOMANDA B{n}', f'DOMANDA B{n} · 🔁 te la ripropongo', 1)
        return testo if testo.startswith('❓') else '❓ DOMANDE\n' + testo
    except OSError:
        pass
    corpo = LAVORO.sub('', riga[TIPO.search(riga).end():].strip())
    domanda, _, scelte = corpo.partition(': 1 · ')
    righe = ['❓ DOMANDE', f'DOMANDA B{n} · 🔁 te la ripropongo', f'📌 Di cosa parliamo: {domanda.strip()}']
    if scelte:
        righe += [p.strip() for p in re.split(r' · (?=\d+ · )', '1 · ' + scelte)]
    return '\n'.join(righe)


DATA = re.compile(r'^\s*-\s*(\d{1,2})/(\d{1,2})\b')
CODICE = re.compile(r'[❓👉] *([A-Z]\d+)\b')


def da_controllare(riga, progetto, oggi=None):
    """Mario 20/12 («verificare le domande riproposte vecchie se sono sempre valide … se rispondo possono creare
    conflitti perché magari abbiamo già scritto sul codice»): i commit sul suo lavoro dopo la data della riga, per chi
    ripropone (stderr, mai a Mario)."""
    m, c = DATA.search(riga), CODICE.search(riga)
    if not m or not c:
        return ''
    oggi = oggi or datetime.date.today()
    anno = oggi.year if (int(m[2]), int(m[1])) <= (oggi.month, oggi.day) else oggi.year - 1
    # 20/12 23:2x: «--since=AAAA-MM-GG» git lo legge all'ora di ADESSO (saltava i commit di quel giorno) → da mezzanotte;
    # i commit del kit hanno per titolo il titolo della chat, senza la sigla: contano quelli sul diario del lavoro
    diario = sorted(glob.glob(os.path.join(progetto, 'docs', 'lavori-in-corso', f'{c[1]}-*.md')))
    dove = ['--', os.path.relpath(diario[0], progetto)] if diario else [f'--grep={c[1]}']
    try:
        out = subprocess.run(['git', '-C', progetto, 'log', f'--since={anno}-{int(m[2]):02d}-{int(m[1]):02d} 00:00',
                              '--format=%h %ad %s', '--date=format:%d/%m %H:%M', '-n', '5'] + dove,
                             capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        out = ''
    return '\n'.join([f'CONTROLLO B{TIPO.search(riga).group(1)} (vale ancora?): commit su {c[1]} dal {m[1]}/{m[2]}'
                      + (f' (leggi la coda di {dove[1]}):' if diario and out else ':'),
                      out or '(nessuno)',
                      'Superata, con prova: togli la riga e dillo in una riga. In conflitto col codice: riscrivila col '
                      'fatto nuovo. Nel dubbio resta.'])


def blocco_cosa(riga):
    m = TIPO.search(riga)
    return f'👉 DA FARE TU\n🔁 Te la ripropongo · B{m.group(1)} · {LAVORO.sub("", riga[m.end():].strip())}'


def main():
    a = argparse.ArgumentParser(description='Una domanda e una cosa da fare rimaste indietro, per il fondo del messaggio.')
    a.add_argument('--titolo', required=True)
    a.add_argument('--progetto', default=RADICE)
    a.add_argument('--sessione', default=os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or 'locale')
    a.add_argument('--guarda', action='store_true', help='stampa senza far avanzare il giro')
    arg = a.parse_args()
    tg = titolo_giallo()
    mie = [r for r in tg.righe_mie(arg.titolo, tg.righe_aspetta(arg.progetto) or [], arg.progetto) if TIPO.search(r)]
    domande = ordinate([r for r in mie if TIPO.search(r).group(2) == '❓'])
    cose = ordinate([r for r in mie if TIPO.search(r).group(2) == '👉'])
    stato_file = os.path.join(arg.progetto, '.git', f'riproposta-{re.sub(r"[^A-Za-z0-9_-]", "", arg.sessione)}.json')
    try:
        with open(stato_file, encoding='utf-8') as f:
            stato = json.load(f)
    except (OSError, ValueError):
        stato = {}
    fuori, nuovo = [], dict(stato)
    if domande:
        r = prossima(domande, str(stato.get('domanda', '')))
        fuori.append(blocco_domanda(r, arg.progetto))
        print(da_controllare(r, arg.progetto), file=sys.stderr)
        nuovo['domanda'] = TIPO.search(r).group(1)
    if cose:
        r = prossima(cose, str(stato.get('cosa', '')))
        fuori.append(blocco_cosa(r))
        print(da_controllare(r, arg.progetto), file=sys.stderr)
        nuovo['cosa'] = TIPO.search(r).group(1)
    if fuori:
        print('\n\n'.join(fuori))
    if fuori and not arg.guarda and os.path.isdir(os.path.dirname(stato_file)):
        with open(stato_file, 'w', encoding='utf-8') as f:
            json.dump(nuovo, f)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        print(f'riproponi.py: {e}', file=sys.stderr)
        sys.exit(1)
