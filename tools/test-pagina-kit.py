#!/usr/bin/env python3
"""Prove di tools/pagina-kit.py (C24-yn). L'ultima guarda la pagina vera: rossa = la pagina è rimasta indietro."""
import datetime
import importlib.util
import json
import os
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('pagina_kit', os.path.join(QUI, 'pagina-kit.py'))
pk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pk)
rosse = 0


def prova(nome, vero, extra=''):
    global rosse
    rosse += not vero
    print(('ok    ' if vero else 'ROSSA ') + nome + ('' if vero else f' · {extra}'))


USCITE = ('Prima di questo elenco: Kit 121\n## Uscite\n- 03/01/2027 10:00 · UTILE: terzo · c; d\n'
          '- 02/01/2027 10:00 · URGENTE: mai arrivato · x\n- 01/01/2027 10:00 · UTILE: primo · a; b\n')
e = pk.uscite(USCITE, ['02/01/2027 10:00'])
prova('le versioni contano dal 122, senza quella mai arrivata', [x[0] for x in e] == [123, 122], e)
prova('un\'uscita nuova entra da sola nei Risolti', e[0][2:] == ('terzo', ['c', 'd']), e[0])

FARE = ('## 0. Aspetta Mario\n- 01/01 · 📮 B7 · 👉 cosa\n\n## 1. Claude da solo\n'
        '| C1 | rossa | Claude | 🔴 |\n| C2-a | gialla | Claude | 🟡 |\n| C3 | vecchia | Claude | alta |\n')


def dati(**cambi):
    x = lambda t, *v: {'t': t, 'r': 'r', 's': 'te', 'd': [['A', 'b']], 'voci': list(v)}
    d = {'adesso': {'lavoro': 'l', 'perche': 'p', 'voci': []}, 'aspetta': [x('domanda', 'B7')], 'problemi': [x('uno', 'C1')], 'davedere': [],
         'fa': [], 'piano': [], 'progetti': [['P', '1', 'ok', 'A posto', '01/01']], 'uscite': {}, 'taciute': {'C3': 'motivo'}}
    d.update(cambi)
    return d, x


base, x = dati()
prova('pagina in pari: nessun guaio', pk.vecchia(base, FARE) == [], pk.vecchia(base, FARE))
for nome, cambi, cerca in (('voce rossa dimenticata', {'problemi': []}, 'C1'), ('voce «alta» dimenticata', {'taciute': {}}, 'C3'),
                           ('domanda dimenticata', {'aspetta': []}, 'B7'), ('frase su una voce chiusa', {'davedere': [x('due', 'C99')]}, 'C99'),
                           ('taciuta ormai chiusa', {'taciute': {'C3': 'm', 'C98': 'm'}}, 'C98')):
    g = pk.vecchia(dati(**cambi)[0], FARE)
    prova(f'{nome}: lo dice', len(g) == 1 and cerca in g[0], g)
prova('una voce gialla non obbliga', not any('C2-a' in r for r in pk.vecchia(base, FARE)))

base['fa'] = [{'g': 'G', 'r': 'r', 'v': [dict(x('<b>furbo</b>'), s='ok')]}]
base['aspetta'][0]['d'] = [['A', 'apri [qui](https://claude.ai/x) e [no](javascript:alert)']]
h = pk.pagina(base, e, datetime.datetime(2027, 1, 3, 9, 5), '{{CORPO}}|{{TASTI}}|{{ORA}}')
prova('testi protetti, link solo https', '<b>furbo' not in h and 'href="https://claude.ai/x"' in h and 'href="javascript' not in h)
prova('versione, data e cinque tasti', '>123<' in h and '3 gennaio 2027, 09:05' in h and h.count('data-s=') == 5)

if os.environ.get('GITHUB_ACTIONS'):
    print('--    pagina vera: si guarda solo prima del push, un\'uscita urgente non si ferma per lei')
else:
    vera = json.loads(pk.leggi(pk.RADICE, 'docs/pagina-kit.json'))
    guai = pk.vecchia(vera, pk.leggi(pk.RADICE, 'docs/DA-FARE.md'))
    prova('la pagina vera è in pari con Da fare', guai == [], '; '.join(guai) + ' → docs/pagina-kit.json, poi tools/pagina-kit.py')
    n = pk.uscite(pk.leggi(pk.RADICE, 'proposte/uscite.txt'), vera['non_arrivate'])[0][0]
    prova('la pagina vera ha l\'ultimo kit', f'<p class="numero">{n}</p>' in pk.leggi(pk.RADICE, 'docs/pagina-kit.html'), f'manca il {n}: python3 -I tools/pagina-kit.py')
print(f'ERRORI: {rosse}')
sys.exit(1 if rosse else 0)
