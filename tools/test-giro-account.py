#!/usr/bin/env python3
# Prova del momento «cambio di account» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-account.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
ACCOUNT, storto, senza = m.giro.MOMENTI['cambio di account'], m.hook_storto, m.senza
# Guasti veri trovati dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ('cambio pulito', 'token finiti', 'altra catena', 'punto lungo', 'terza chat', 'senza iscriversi')
TUTTI = ('cambio pulito', 'token finiti', 'nome scritto', 'altra catena', 'punto lungo', 'terza chat', 'senza iscriversi', 'senza rete')
CASI = [
    *((ACCOUNT, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((ACCOUNT, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (ACCOUNT, 'avvio muto', senza(r'avvio-check\.py'), 'manca «CHAT NUOVA»', ('cambio pulito',)),
    (ACCOUNT, 'scorta spenta', senza(r'scorta\.py'), 'non arriva su GitHub', ('token finiti',)),
    (ACCOUNT, 'nome preso alla lettera', storto('ponte-riassunto.py', "(nome or '').split('·')[0])", "nome or '')"), 'non trova la catena', ('nome scritto',)),
    (ACCOUNT, 'messaggi di tutte le chat', storto('ponte-riassunto.py', 'if m and m.group(2)[:12] in ids:', 'if m:'), 'che non è suo', ('altra catena',)),
    (ACCOUNT, 'rete mancata e zitto', storto('ponte-riassunto.py', "('' if preso else", "('' if True else"), 'fetch non riuscito', ('senza rete',)),
]
if os.path.isfile(os.path.join(m.RADICE, '.claude', 'hooks', 'ponte-riassunto.py')):
    m.lancia(CASI)
m.fine('giro-account')
