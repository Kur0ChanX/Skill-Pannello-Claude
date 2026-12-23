#!/usr/bin/env python3
# Prova del momento «chat parallele» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-parallele.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
PARALLELE, storto, senza = m.giro.MOMENTI['chat parallele'], m.hook_storto, m.senza
# Guasto vero trovato dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ('stesso numero di domanda',)
TUTTI = ('apre una chat', 'nasce parallela', 'due parallele', 'stesso numero di voce', 'stesso numero di domanda', 'scorte unite', 'altri rami', 'aiutanti',
         'file fra chat')
CASI = [
    *((PARALLELE, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((PARALLELE, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (PARALLELE, 'chat nuova non guardata', senza(r'controlla-nuova-sessione\.py'), 'nasce lo stesso', ('apre una chat',)),
    (PARALLELE, 'parallela presa per Main', storto('scorta.py', 'return "parallela" if AVVIO_PARALLELA.match(testo) else "principale"', 'return "principale"'),
     'la scorta della parallela si chiama', ('nasce parallela',)),
    (PARALLELE, 'numeri doppi non guardati', senza(r'numeri-doppi\.py'), 'due voci con lo stesso numero', ('stesso numero di voce',)),
    (PARALLELE, 'avvio che non prepara git', senza(r'avvio-check\.py'), 'dà conflitto', ('scorte unite',)),
    (PARALLELE, 'rami vecchi proposti', storto('avvio-check.py', 'ALTRI_GIORNI = 7', 'ALTRI_GIORNI = 700'), 'propone il ramo vecchio', ('altri rami',)),
    (PARALLELE, 'aiutanti non guardati', senza(r'aiutanti\.py'), 'parte lo stesso', ('aiutanti',)),
]
if os.path.isfile(os.path.join(m.RADICE, '.claude', 'hooks', 'numeri-doppi.py')):
    m.lancia(CASI)
m.fine('giro-parallele')
