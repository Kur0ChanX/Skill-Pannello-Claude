#!/usr/bin/env python3
# Prova del momento «nascita» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-nascita.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
NASCITA, storto = m.giro.MOMENTI['nascita'], m.hook_storto
# Guasti veri trovati dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ('progetto vuoto', 'progetto con roba sua', 'prima chat', 'seconda chat')
TUTTI = ('progetto vuoto', 'progetto con roba sua', 'prima chat', 'seconda chat', 'segnaposto', 'giro del passato', 'kit rotto')


def salva(rompi):
    """La casa finta nasce dall'ultimo commit: il guasto finto ci deve entrare."""
    def fai(copia):
        rompi(copia)
        for c in (['add', '-A'], ['-c', 'user.name=x', '-c', 'user.email=x@example.invalid', 'commit', '-q', '--no-verify', '-m', 'guasto finto']):
            m.giro.subprocess.run(['git', *c], cwd=copia, check=True, capture_output=True)
    return fai


def in_file(rel, da, a):
    def rompi(copia):
        f = os.path.join(copia, rel)
        x = open(f, encoding='utf-8').read()
        m.controlla(x.count(da) >= 1, f'guasto finto: «{da}» non c\'è più in {rel}')
        open(f, 'w', encoding='utf-8').write(x.replace(da, a, 1))
    return salva(rompi)


CASI = [
    *((NASCITA, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((NASCITA, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (NASCITA, 'guardia presa senza il sì', in_file('tools/installa-kit.py', 'if sorvegliante(rel) and not annunciato:\n                unisci(rel, rel + SI_DI_MARIO, (sK, "-"))',
                                                   'if False:\n                pass'), 'senza chiedere il sì di Mario', ('progetto vuoto',)),
    (NASCITA, 'errori del progetto riscritti', in_file('tools/installa-kit.py', 'con_ereditate(At, Kt).encode("utf-8")', 'K'),
     'persa la riga del progetto', ('progetto con roba sua',)),
    (NASCITA, 'programma dell\'elenco dimenticato', in_file('casa/elenco.txt', 'uguale  .claude/hooks/lingua-check.py\n', ''), 'che nel progetto non c\'è', ('progetto vuoto',)),
    (NASCITA, 'controllo che si rompe da solo', salva(storto('avvio-check.py', 'def ripara():\n', 'def ripara():\n    raise ValueError("guasto finto")\n')), 'prima chat: ', ('prima chat',)),
    (NASCITA, 'segnaposto non guardati', salva(storto('kit-aggiorna.py', 'restano = self.segnaposto()', 'restano = ""')), 'segnaposto ancora vuoti', ('segnaposto',)),
    (NASCITA, 'fermo non rispettato', salva(storto('kit-aggiorna.py', ' or os.path.exists(os.path.join(b, FERMO))', '')), 'col file che lo ferma', ('segnaposto',)),
    (NASCITA, 'giro del passato mai finito', in_file('tools/richieste.py', "if f' · {p} · ' not in fatto]", 'if True]'), 'lo chiede ancora', ('giro del passato',)),
    (NASCITA, 'impronta non guardata', in_file('tools/scarica-kit.py', 'if sha(dati) != atteso:', 'if False:'), 'storto: ', ('kit rotto',)),
    (NASCITA, 'riga persa nel Primo messaggio', in_file('docs/kit-progetto/PRIMO-MESSAGGIO.md', 'in `hooks.Stop`', 'in Stop'), 'manca la riga per Stop', ('segnaposto',)),
]
if os.path.isfile(os.path.join(m.RADICE, 'casa', 'elenco.txt')):
    m.lancia(CASI)
m.fine('giro-nascita')
