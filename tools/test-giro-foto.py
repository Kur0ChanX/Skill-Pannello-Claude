#!/usr/bin/env python3
# Prova del momento «foto e misure» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-foto.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
FOTO, storto = m.giro.MOMENTI['foto e misure'], m.hook_storto
# Guasti veri trovati dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ('misura', 'foto da mandare', 'grafica cambiata')
TUTTI = ('misura', 'foto da mandare', 'prima e dopo', 'grafica cambiata', 'foto mai chiesta', 'foto non da chiedere', 'la guardo io')


def attrezzo(nome, da, a):
    def rompi(copia):
        f = os.path.join(copia, 'tools', nome)
        x = open(f, encoding='utf-8').read()
        m.controlla(x.count(da) >= 1, f'guasto finto: «{da}» non c\'è più in {nome}')
        open(f, 'w', encoding='utf-8').write(x.replace(da, a, 1))
    return rompi


CASI = [
    *((FOTO, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((FOTO, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (FOTO, 'foto piccole lasciate passare', storto('foto-check.py', 'LARGHEZZA_MIN = 700', 'LARGHEZZA_MIN = 7'), 'foto piccola .png: parte', ('foto da mandare',)),
    (FOTO, 'foto lunghe lasciate passare', storto('foto-check.py', 'RAPPORTO_MAX = 2.2', 'RAPPORTO_MAX = 22'), 'foto lunga .png: parte', ('foto da mandare',)),
    (FOTO, 'pezzi ancora lunghi', storto('foto-check.py', 'RAPPORTO_MAX = 2.2', 'RAPPORTO_MAX = 0.5'), 'i pezzi della foto lunga .png: fermata', ('foto da mandare',)),
    (FOTO, 'prima e dopo separate', storto('foto-check.py', "(prima|before)", "(primissima)"), 'prima e dopo separate: parte', ('prima e dopo',)),
    (FOTO, 'confronto di due foto uguali', attrezzo('confronta-foto.py', '        return 1\n', '        return 0\n'), 'due foto uguali', ('prima e dopo',)),
    (FOTO, 'misura non chiesta', storto('foto-check.py', 'if not cambio or ultima_misura(radice) >= cambio:', 'if True:'), 'app/src/stile.css, foto mai misurata: parte', ('grafica cambiata',)),
    (FOTO, 'misura fatta e non vista', storto('foto-check.py', "json.load(f).get('ultima')", "json.load(f).get('ultimissima')"), 'app/src/stile.css e misurata: fermata', ('grafica cambiata',)),
    (FOTO, '«nonapp» ignorato', storto('foto-check.py', "r'non-?app'", "r'non-?mia'"), "foto di un'altra cosa: fermata", ('grafica cambiata',)),
    (FOTO, 'foto mai chiesta che passa', storto('foto-chieste.py', '    if sezione is None or', '    if True or'), 'nessuno le nomina', ('foto mai chiesta',)),
    (FOTO, 'invio non visto', storto('foto-chieste.py', '        if mandata(f, mandati, progetto, f in rifatte):', '        if False:'), 'il turno è ancora fermo', ('foto mai chiesta',)),
    (FOTO, 'foto rifatta non vista', storto('foto-chieste.py', "            if stato.startswith('M'):", '            if False:'), 'foto rifatta dopo l\'invio', ('foto mai chiesta',)),
    (FOTO, 'foto di Mario richiesta', storto('foto-chieste.py', "any('mario' in p for p in parti) or ", ''), 'le foto sue', ('foto non da chiedere',)),
    (FOTO, 'foto di lavoro richiesta', storto('foto-chieste.py', "any(p in DI_LAVORO for p in parti[:-1])", 'False'), 'le foto sue', ('foto non da chiedere',)),
    (FOTO, 'foto grande letta intera', storto('foto-check.py', 'TETTO_TOKEN = 1600', 'TETTO_TOKEN = 9999'), 'foto grande letta intera: parte', ('la guardo io',)),
    (FOTO, 'copia piccola fermata', storto('foto-check.py', 'TETTO_TOKEN = 1600', 'TETTO_TOKEN = 100'), 'la copia piccola: fermata', ('la guardo io',)),
]
if 'misura' not in APERTI:  # la misura si rompe solo dove parte
    CASI += [
        (FOTO, 'misura cieca', attrezzo('allineamenti.mjs', '  return problemi;\n', '  return [];\n'), 'pagina storta: la misura esce 0', ('misura',)),
        (FOTO, 'misura senza segno', attrezzo('allineamenti.mjs', "'allineamenti.json'", "'altro.json'"), 'non resta il segno', ('misura',)),
    ]
if os.path.isfile(os.path.join(m.RADICE, 'casa', 'elenco.txt')):
    m.lancia(CASI)
m.fine('giro-foto')
