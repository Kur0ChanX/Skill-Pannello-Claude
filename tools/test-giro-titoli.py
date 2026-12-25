#!/usr/bin/env python3
# Prova del momento «titoli» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-titoli.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
TITOLI, storto, senza = m.giro.MOMENTI['titoli'], m.hook_storto, m.senza
# Guasti veri trovati dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ()
TUTTI = ('chat nuova al posto della vecchia', 'due chat gemelle', 'forma storta', 'spazi doppi', 'troppo lungo', 'lavora e basta',
         'continua con la domanda aperta', 'giallo e poi verde', 'dopo il riassunto', 'chiusa', 'titoli di altre chat')
CASI = [
    (TITOLI, 'com\'è: tutto di fila nella stessa copia', None, None, None),  # come nel giro intero: più push, e GitHub spento apposta
    *((TITOLI, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((TITOLI, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (TITOLI, 'forma spenta', senza(r'titolo-forma\.py'), 'doveva essere fermato', ('troppo lungo',)),
    (TITOLI, 'tetto alzato', storto('titolo-forma.py', 'if len(parole) > 3 or', 'if len(parole) > 9 or'), 'doveva essere fermato', ('troppo lungo',)),
    (TITOLI, 'versione ferma', storto('ponte-riassunto.py', '    r = base + n', '    r = base'), 'dice la versione', ('dopo il riassunto',)),
    (TITOLI, 'giallo dimenticato', storto('titolo-giallo.py', '    if not era_giallo:\n', '    if True:\n'), 'TITOLO GIALLO', ('giallo e poi verde',)),
]
if os.path.isfile(os.path.join(m.RADICE, 'tools', 'titolo.py')):
    m.lancia(CASI)
m.fine('giro-titoli')
