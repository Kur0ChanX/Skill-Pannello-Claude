#!/usr/bin/env python3
# Prova del momento «salvataggio» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-salvataggio.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
SALVA, storto, senza = m.giro.MOMENTI['salvataggio'], m.hook_storto, m.senza
# Guasti veri trovati dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ('due computer', 'GitHub rifiuta', 'file di chiavi', 'chiavi nel commit', 'file del lavoro')
TUTTI = ('a metà risposta', 'due file di fila', 'commit e push', 'push rifiutato', 'due computer', 'senza rete', 'GitHub rifiuta',
         'file di chiavi', 'chiavi nel commit', 'computer perso', 'file del lavoro')
CASI = [
    *((SALVA, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((SALVA, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (SALVA, 'scorta a metà risposta tolta', senza(r'scorta\.py" tool'), 'non arriva su GitHub', ('a metà risposta',)),
    (SALVA, 'scorta di fine turno tolta', senza(r'scorta\.py" stop'), 'non arriva su GitHub', ('due file di fila',)),
    (SALVA, 'scorta che copre l\'altra', storto('scorta.py', '            segna_ferma(gitdir, nome, remota)', '            pass'),
     'SCORTA FERMA', ('due computer',)),
    (SALVA, 'invio fallito dimenticato', storto('scorta.py', '        if push and not gia_spinta(gitdir, nome, prima):', '        if False:'),
     'la rete torna', ('senza rete',)),
]
if os.path.isfile(os.path.join(m.RADICE, 'tools', 'lavoro.py')):
    m.lancia(CASI)
m.fine('giro-salvataggio')
