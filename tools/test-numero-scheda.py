#!/usr/bin/env python3
"""Prova di tools/numero-scheda.py (C572): repo finti con numeri B nei documenti e nelle schede vecchie.
Uso: python3 -I tools/test-numero-scheda.py"""
import json
import os
import subprocess
import sys
import tempfile

STRUMENTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'numero-scheda.py')
errori = 0


def controlla(cond, nome):
    global errori
    print(('ok   ' if cond else 'ERR  ') + nome)
    errori += 0 if cond else 1


def numero(file):
    with tempfile.TemporaryDirectory() as radice:
        for nome, testo in file.items():
            percorso = os.path.join(radice, nome)
            os.makedirs(os.path.dirname(percorso), exist_ok=True)
            with open(percorso, 'w', encoding='utf-8') as f:
                f.write(testo if isinstance(testo, str) else json.dumps(testo))
        uscita = subprocess.run([sys.executable, '-I', STRUMENTO, radice], capture_output=True, text=True, timeout=20)
        return uscita.stdout.strip()


controlla(numero({}) == 'B1', 'progetto vuoto: B1')
controlla(numero({'docs/DA-FARE.md': '## 0. Aspetta Mario\n- 04/12 · 💚 Concierge 83 · 📮 B12 · 📌 Di cosa parliamo: x\n'}) == 'B13',
          'segno 📮 B12 nella riga: B13')
controlla(numero({'docs/DA-FARE.md': 'router MERCUSYS MB520-5G, B2B, AB30\n- 04/12 · 📮 B7 · y\n'}) == 'B8',
          'MB520, B2B e AB30 non sono numeri di schede: B8')
controlla(numero({'docs/DA-FARE-FATTE.md': '- 01/12 · tolta B40 (superata)\n', 'docs/DA-FARE.md': '📮 B9'}) == 'B41',
          'il più alto anche fra le fatte: B41')
controlla(numero({'docs/DA-FARE.md': '📮 B13', 'docs/lavori-in-corso/C9.md': 'scheda `mod-claude--B19` chiusa; riga 📮 B17 tolta\n'})
          == 'B20', 'scheda chiusa, numero rimasto solo nel file del lavoro: B20 (15/12, B14 data due volte)')
controlla(numero({'docs/DA-FARE.md': '📮 B13', 'docs/lavori-in-corso/C9.md': 'B333 di un altro progetto resta lì; B14 = 2\n'}) == 'B14',
          'nel file del lavoro un numero senza segno (altro progetto, appunto) non conta: B14')
controlla(numero({'atlante/bacheca.json': {'_ultimo': 248, 'schede': {'B248': {}, 'B12': {}}}, 'docs/DA-FARE.md': '📮 B200'})
          == 'B249', 'schede vecchie della Bacheca: _ultimo 248 → B249')
controlla(numero({'archivio/C572/bacheca.json': {'_ultimo': 3, 'schede': {'B300': {}}}}) == 'B301',
          'schede vecchie spostate in archivio (dopo P4): la chiave più alta → B301')
controlla(numero({'atlante/bacheca.json': 'non è JSON', 'docs/DA-FARE.md': '📮 B5'}) == 'B6', 'JSON rotto: si salta, B6')

print('Tutto verde' if not errori else f'{errori} rosse')
sys.exit(1 if errori else 0)
