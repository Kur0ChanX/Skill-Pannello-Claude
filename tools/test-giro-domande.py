#!/usr/bin/env python3
# Prova del momento «domande» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-domande.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
DOMANDE, storto, senza = m.giro.MOMENTI['domande'], m.hook_storto, m.senza
# Guasti veri trovati dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ('senza la sua riga', 'la chat riparte da sola', 'tolta senza risposta', 'due in fondo')
TUTTI = ('nasce e si risponde', 'senza la sua riga', 'Mario parla d\'altro', 'la chat riparte da sola', 'solo il codice', 'la lista «aperte»',
         'tolta senza risposta', 'due domande', 'due in fondo')
CASI = [
    *((DOMANDE, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((DOMANDE, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (DOMANDE, 'riproposta spenta', senza(r'domande-chiare\.py'), 'la domanda resta indietro', ('Mario parla d\'altro',)),
    (DOMANDE, 'codice non capito', storto('domanda_codice.py', 'SOLI = re.compile(', 'SOLI = re.compile(r\'mai\' + '), 'Mario scrive solo', ('solo il codice',)),
    (DOMANDE, 'lista muta', storto('aperte.py', 'SOLO_APERTE = re.compile(', 'SOLO_APERTE = re.compile(r\'mai\' + '), 'Mario scrive «aperte»', ('la lista «aperte»',)),
    (DOMANDE, 'fondo dimenticato', storto('nota-turno.py', '    if mancano:\n', '    if False:\n'), 'non è più in fondo', ('la chat riparte da sola',)),
]
if os.path.isfile(os.path.join(m.RADICE, 'tools', 'domanda.py')):
    m.lancia(CASI)
m.fine('giro-domande')
