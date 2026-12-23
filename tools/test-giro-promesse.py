#!/usr/bin/env python3
# Prova del momento «promesse» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-promesse.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
PROMESSE, storto, senza = m.giro.MOMENTI['promesse e richieste'], m.hook_storto, m.senza
# Guasti veri trovati dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ('stesso minuto', 'chat morta', 'promessa tolta', 'promessa chiusa')
TUTTI = ('stesso minuto', 'fino in fondo', 'voce tolta', 'chat morta', 'due chat insieme', 'promessa', 'promessa tolta', 'promessa chiusa')
CASI = [
    *((PROMESSE, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((PROMESSE, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (PROMESSE, 'promesse non guardate', senza(r'promesse\.py'), 'nessuna nota al messaggio dopo', ('promessa',)),
    (PROMESSE, 'avvio muto', senza(r'avvio-check\.py'), 'PROMESSE APERTE', ('promessa',)),
    (PROMESSE, 'prove mai ricontrollate', storto('../../tools/richieste.py', "            for perche in [regge(progetto, q, esito, dett)] if perche]",
                                                 "            for perche in [''] if perche]"), 'la prova si è rotta', ('fino in fondo',)),
    (PROMESSE, 'voce sparita non vista', storto('../../tools/richieste.py', "        if breve(chiave) not in (leggi(progetto, DA_FARE) or ''):", '        if False:'),
     'la voce tolta: manca', ('voce tolta',)),
]
if os.path.isfile(os.path.join(m.RADICE, 'tools', 'richieste.py')):
    m.lancia(CASI)
m.fine('giro-promesse')
