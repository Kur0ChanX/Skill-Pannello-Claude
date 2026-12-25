#!/usr/bin/env python3
# Prova del momento «cambio di motore» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-motore.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
MOTORE, storto, senza = m.giro.MOMENTI['cambio di motore'], m.hook_storto, m.senza
# Guasto vero trovato dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ()
TUTTI = ('da Fable a Opus', 'passo delicato', 'voce di altri', 'solo Fable sigilla', 'esegue Fable', 'motore di ripiego', 'cambio a metà', 'memoria persa',
         'aiutanti')
CASI = [
    *((MOTORE, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((MOTORE, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (MOTORE, 'cambio non sentito', senza(r'fermo-fable\.py" cambio'), 'si crede ancora Fable', ('cambio a metà',)),
    (MOTORE, 'sigillo non guardato', senza(r'piano\.py" prima'), 'Opus può mettere il sigillo', ('solo Fable sigilla',)),
    (MOTORE, 'freno al push di Opus', storto('piano.py', '    if not PRONTO_CMD.search(cmd) or', "    if not (PRONTO_CMD.search(cmd) or 'git push' in cmd) or"),
     'non può spingere', ('passo delicato',)),
    (MOTORE, 'piano muto al messaggio', senza(r'piano\.py" inizio'), 'manca «⏸ PIANO PRONTO»', ('da Fable a Opus',)),
    (MOTORE, 'parole di altri prese per sue', storto('fermo-fable.py', "    if any(s in t for s in NON_MARIO):\n        return ''\n    return t.strip()",
                                                       "    return str(prompt or '').strip()"), 'passa per la scelta di Mario', ('voce di altri',)),
    (MOTORE, 'aiutanti non guardati', senza(r'aiutanti\.py'), 'un aiutante senza motore parte', ('aiutanti',)),
]
if os.path.isfile(os.path.join(m.RADICE, '.claude', 'hooks', 'piano.py')):
    m.lancia(CASI)
m.fine('giro-motore')
