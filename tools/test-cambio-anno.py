#!/usr/bin/env python3
# Cambio d'anno (C21, 23/12/2026): i file di lavoro scrivono i giorni «gg/mm» senza anno. Dal 1° gennaio una riga del
# 30/12 è la più VECCHIA, non la più nuova: la lista «⚠️ Aspettano te» la metteva in fondo e ripeteva a Mario quella sbagliata.
# Uso: python3 -I tools/test-cambio-anno.py · esce 0 = verde, 1 = rosso. Progetto finto, niente rete.
import datetime
import importlib.util
import os
import subprocess
import sys
import tempfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(RADICE, '.claude', 'hooks', 'avvio-check.py')
errori = []


def controlla(vero, cosa):
    if not vero:
        errori.append(cosa)
        print('ROSSO ·', cosa)


def modulo(nome, percorso):
    s = importlib.util.spec_from_file_location(nome, percorso)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def scrivi(tmp, nome, testo):
    p = os.path.join(tmp, nome)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(testo)


def lancia(tmp, oggi, *a):
    return subprocess.run([sys.executable, '-I', HOOK, *a], cwd=tmp, capture_output=True, text=True, timeout=60,
                          env=dict(os.environ, CLAUDE_PROJECT_DIR=tmp, AVVIO_OGGI=oggi)).stdout.strip().split('\n')


with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(['git', 'init', '-q', tmp], check=True)
    scrivi(tmp, 'docs/CHI-FA-COSA.md', '## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n|---|---|---|---|---|---|\n'
           '| Principale | cerchi | 🟢 🟡 🔴 ⚫ | 9 | `s` | — |\n')
    # scritte apposta dalla più nuova alla più vecchia: l'ordine del file non deve salvare il programma
    scrivi(tmp, 'docs/DA-FARE.md', '# Da fare\n\n## 0. Aspetta Mario\n'
           '- 02/01 · 🟡 Principale 9 · 📮 B4 · ❓ C4: quarta domanda nata oggi\n'
           '- 01/01 · 🟡 Principale 9 · 📮 B3 · ❓ C3: terza domanda di Capodanno\n'
           '- 31/12 · 🟡 Principale 8 · 📮 B2 · ❓ C2: seconda domanda di San Silvestro\n'
           '- 30/12 · 🟡 Principale 8 · 📮 B1 · ❓ C1: prima domanda di dicembre\n\n## 1. Lavori\n')
    ordine = lambda righe: [b for r in righe if r.startswith('- ') for b in ('B1', 'B2', 'B3', 'B4') if f'{b} ·' in r]
    dopo = lancia(tmp, '2027-01-02', '--aspettano', 'Principale', '9')
    controlla(ordine(dopo) == ['B1', 'B2', 'B3', 'B4'], f'2 gennaio: le domande di dicembre sono le più vecchie, vanno prima: {dopo}')
    controlla('B1 ·' in dopo[0] and '(dal 30/12)' in dopo[0], f'2 gennaio: si ripete la più vecchia (30/12), col giorno giusto: {dopo[0]}')
    prima = lancia(tmp, '2026-12-31', '--aspettano', 'Principale', '9')
    controlla(ordine(prima)[-2:] == ['B1', 'B2'], f'31 dicembre: 30/12 prima del 31/12: {prima}')
    # l'età in giorni di --tutte passa l'anno: il 2 gennaio una riga del 30/12 ha 3 giorni, non -362
    controlla(any('B1' in r and r.startswith('| 3 |') for r in lancia(tmp, '2027-01-02', '--tutte')), '2 gennaio: --tutte conta 3 giorni per il 30/12')
    # riga scritta male (31/02): non rompe la lista e resta in fondo
    scrivi(tmp, 'docs/DA-FARE.md', '# Da fare\n\n## 0. Aspetta Mario\n- 31/02 · 🟡 Principale 9 · 📮 B2 · ❓ C2: giorno che non esiste mai\n'
           '- 30/12 · 🟡 Principale 8 · 📮 B1 · ❓ C1: prima domanda di dicembre\n\n## 1. Lavori\n')
    controlla(ordine(lancia(tmp, '2027-01-03', '--aspettano', 'Principale', '9')) == ['B1', 'B2'], 'giorno impossibile: in fondo, senza rompere')

registro = os.path.join(RADICE, 'tools', 'registro.py')
if os.path.isfile(registro):
    r = modulo('registro_anno', registro)
    if hasattr(r, 'data_dm'):
        controlla(r.data_dm('30', '12', datetime.date(2027, 1, 2)) == datetime.date(2026, 12, 30), 'registro: 30/12 letto a gennaio è dell\'anno prima')
        controlla(r.data_dm('02', '01', datetime.date(2027, 1, 2)) == datetime.date(2027, 1, 2), 'registro: oggi è oggi')

print(f'ERRORI: {len(errori)}' if errori else 'OK: cambio d\'anno, prove verdi')
sys.exit(1 if errori else 0)
