#!/usr/bin/env python3
# Prova del momento «PR e versioni» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-pr.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
PR, storto = m.giro.MOMENTI['PR e versioni'], m.hook_storto
# Guasti veri trovati dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ('unione', 'PR pronta', 'scorciatoie da GitHub', 'nastro', 'programmi nominati')
TUTTI = ('unione', 'PR pronta', 'scorciatoie da GitHub', 'nastro', 'numeri doppi', 'posto delle prove', 'programmi nominati')


def in_file(rel, da, a):
    def rompi(copia):
        f = os.path.join(copia, rel)
        x = open(f, encoding='utf-8').read()
        m.controlla(x.count(da) >= 1, f'guasto finto: «{da}» non c\'è più in {rel}')
        open(f, 'w', encoding='utf-8').write(x.replace(da, a, 1))
    return rompi


CASI = [
    *((PR, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((PR, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (PR, 'unione senza messaggio lasciata passare', storto('guardia.py', 'if not str(ingresso.get("commit_message") or "").strip():', 'if False:'),
     'senza messaggio (strumento): passa', ('unione',)),
    (PR, 'unione giusta fermata', storto('guardia.py', 'if not str(ingresso.get("commit_message") or "").strip():', 'if True:'), 'giusta (strumento): fermata', ('unione',)),
    (PR, 'pubblicità non vista', storto('guardia.py', 'if re.search(PUBBLICITA,', 'if False and re.search(PUBBLICITA,'), 'con la pubblicità nel testo, giusta (strumento): passa', ('unione',)),
    (PR, 'PR pronta senza guardare il ramo', storto('guardia.py', 'if ramo and re.search(SALTA_CI,', 'if False and re.search(SALTA_CI,'), 'segnata pronta (strumento): passa', ('PR pronta',)),
    (PR, 'PR sempre fermata', storto('guardia.py', 'if ramo and re.search(SALTA_CI,', 'if ramo or re.search(SALTA_CI,'), 'aperta già pronta (strumento): fermata', ('PR pronta',)),
    (PR, 'nastro mai ricordato', storto('nastro-check.py', "merge_pull_request$')", "merge_mai$')"), 'versione unita (strumento), nastro vecchio', ('nastro',)),
    (PR, 'nastro ricordato anche se fatto', storto('nastro-check.py', 'giorno not in riga', 'True'), 'nastro e notifica fatti', ('nastro',)),
    (PR, 'numeri doppi non visti', storto('numeri-doppi.py', '        if x in visti and x not in dop:', '        if False:'), 'due voci C uguali: il push parte', ('numeri doppi',)),
    (PR, 'versione senza novità non vista', storto('numeri-doppi.py', "m.group(1) not in numeri", 'False'), 'versione senza la sua novità: il push parte', ('numeri doppi',)),
    (PR, 'numeri giusti fermati', storto('numeri-doppi.py', '        if x in visti and x not in dop:', '        if x not in dop:'), 'numeri giusti: il push è fermato', ('numeri doppi',)),
    (PR, 'prove di qui mandate fuori', in_file('tools/scegli-giro.py', "json.load(f).get('giro') == 'locale'", "json.load(f).get('giro') == 'qui'"), 'progetto con le prove qui', ('posto delle prove',)),
    (PR, 'minuti finiti non guardati', in_file('tools/scegli-giro.py', "gh_ok = gh_per_prove >=", 'gh_ok = True or gh_per_prove >='), '2100 minuti usati, versione: github', ('posto delle prove',)),
    (PR, 'programma inventato', in_file('.claude/skills/versioni/SKILL.md', '# Versioni delle app', '# Versioni delle app\nPrima `tools/numera.py`.'), 'nomina tools/numera.py', ('programmi nominati',)),
]
if 'unione' not in APERTI:  # la strada di oggi, `gh api`: si rompe solo dove è coperta
    CASI += [
        (PR, '`gh api` non letto', storto('guardia.py', '    controlla_gh(cmd)\n', ''), 'senza messaggio (gh api): passa', ('unione',)),
        (PR, 'ramo cancellato da GitHub', storto('guardia.py', 'metodo == "DELETE" and', 'metodo == "MAI" and'), 'ramo cancellato (gh api): passa', ('scorciatoie da GitHub',)),
        (PR, 'nastro cieco su `gh api`', storto('nastro-check.py', "if nome == 'Bash' else ''", "if nome == 'Mai' else ''"), 'versione unita (gh api), nastro vecchio', ('nastro',)),
        (PR, 'lettura chiamata unione', storto('nastro-check.py', "x['metodo'] == 'PUT' and", 'True and'), 'PR solo guardata', ('nastro',)),
    ]
if os.path.isfile(os.path.join(m.RADICE, 'casa', 'elenco.txt')):
    m.lancia(CASI)
m.fine('giro-pr')
