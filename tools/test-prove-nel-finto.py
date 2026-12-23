#!/usr/bin/env python3
# Le prove che viaggiano col kit, nuove o cambiate dal kit prima, lanciate in un progetto finto come fa il robot
# pubblico (E97, 23/12: verde nella casa, rossa là, perché leggeva un file di `casa/`; il Kit 124 è rimasto fermo).
# Solo nella casa del kit. Uso: python3 -I tools/test-prove-nel-finto.py · 0 = verde, 1 = rosso.
import concurrent.futures
import os
import re
import subprocess
import sys
import tempfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINTO = [sys.executable, '-I', 'tools/manifesto-kit.py', '--progetto-finto']


def lancia(comando, cartella):
    try:
        r = subprocess.run(comando, cwd=cartella, capture_output=True, text=True, errors='replace', timeout=170)
        return r.returncode, (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return 1, 'oltre 170 secondi'


def giro(radice, prove):
    """→ [(prova, ultima riga)] delle rosse nel progetto finto fatto da `radice`."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        finto = os.path.join(tmp, 'finto')
        esce, testo = lancia([*FINTO, finto], radice)
        if esce:
            return [('progetto finto', testo[-200:])]
        prove = [p for p in prove if os.path.isfile(os.path.join(finto, p))]
        with concurrent.futures.ThreadPoolExecutor(3) as gruppo:
            esiti = list(gruppo.map(lambda p: lancia([sys.executable, '-I', p], finto), prove))
        return [(p, (t.splitlines() or [''])[-1][:200]) for p, (e, t) in zip(prove, esiti) if e]


# righe «- GG/MM/AAAA HH:MM · …», dalla più nuova: la seconda è l'uscita prima di quella in corso
uscite = re.findall(r'(?m)^- (\d\d)/(\d\d)/(\d{4}) (\d\d:\d\d) ', open(os.path.join(RADICE, 'proposte', 'uscite.txt'), encoding='utf-8').read())
g, m, a, ora = (uscite + uscite)[1]
toccate = subprocess.run(['git', 'log', f'--since={a}-{m}-{g} {ora} +0100', '--name-only', '--format=', '--', 'tools/test-*.py'], cwd=RADICE,
                         capture_output=True, text=True).stdout.split()
sporche = [r[3:] for r in subprocess.run(['git', 'status', '--porcelain', '--', 'tools'], cwd=RADICE, capture_output=True, text=True).stdout.splitlines()]
prove = sorted({p for p in toccate + sporche if re.fullmatch(r'tools/test-[\w-]+\.py', p)})
rosse = giro(RADICE, prove)
for p, riga in rosse:
    print(f'ROSSA nel progetto finto: {p} · {riga}')
# il controllo si accorge davvero: una prova che legge `casa/` deve uscire rossa
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    copia = os.path.join(tmp, 'casa')
    subprocess.run(['git', 'clone', '-q', '--shared', RADICE, copia], check=True)
    with open(os.path.join(copia, 'tools/test-primo-messaggio.py'), 'a', encoding='utf-8') as f:
        f.write('\nopen(os.path.join(QUI, "casa", "tolti.txt")).read()\n')
    finta = giro(copia, ['tools/test-primo-messaggio.py'])
if [p for p, _ in finta] != ['tools/test-primo-messaggio.py']:
    rosse.append(('guasto finto', 'una prova che legge casa/ non è uscita rossa'))
    print('FALLITA: una prova che legge casa/ doveva essere rossa nel progetto finto:', finta)
print(f'ERRORI: {len(rosse)}' if rosse else f'OK: {len(prove)} prove cambiate guardate nel progetto finto, più il guasto finto')
sys.exit(1 if rosse else 0)
