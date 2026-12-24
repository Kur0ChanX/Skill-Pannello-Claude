#!/usr/bin/env python3
# Prova del momento «pulizia dei rami» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-rami.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
RAMI = m.giro.MOMENTI['pulizia dei rami']
YML, SCORTA = '.github/workflows/pulisci-scorte.yml', '.claude/hooks/scorta.py'
# Guasti veri trovati dal giro il 24/12, col testo che li dice: quando entra la correzione, la riga esce da qui.
APERTI = {}  # guasti veri non ancora corretti: {caso: cosa deve dire}
TUTTI = ('chat chiusa', 'chat aperta', 'lavoro non nel ramo', 'archivio rifiutato', 'archivio caduto', 'caduta detta', 'messaggio fra i due passi',
         'messaggio durante la pulizia', 'ramo che si muove', 'due notti', 'altri rami', 'chiavi nei messaggi', 'oltre 30 giorni', 'solo nella scorta',
         'risposta a una domanda')


def in_file(rel, da, a):
    def rompi(copia):
        f = os.path.join(copia, rel)
        x = open(f, encoding='utf-8').read()
        m.controlla(x.count(da) >= 1, f'guasto finto: «{da}» non c\'è più in {rel}')
        open(f, 'w', encoding='utf-8').write(x.replace(da, a, 1))
    return rompi


def pulitore(da, a):
    return in_file('tools/pulisci-scorte.py', da, a)


def archivio(da, a):
    return in_file('tools/archivio-messaggi.py', da, a)


CASI = [
    *((RAMI, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((RAMI, f'guasto vero: {x}', None, detto, (x,)) for x, detto in APERTI.items()),
    (RAMI, 'scorte non lette', archivio('if "/scorta-" in r]', 'if "/niente-" in r]'), 'non è nell\'archivio del ramo', ('chat chiusa',)),
    (RAMI, 'conti dei token lasciati lì', in_file(YML, 'python3 -I tools/pulisci-scorte.py --consumo', 'true'), 'i conti dei token', ('chat chiusa',)),
    (RAMI, 'robot che tocca altri file', in_file(YML, 'git add archivio/messaggi-mario', 'echo x >> docs/CHI-FA-COSA.md; git add docs archivio/messaggi-mario'),
     'il robot ha cambiato file fuori dall\'archivio', ('chat chiusa',)),
    (RAMI, 'chat aperte credute chiuse', pulitore('if v[3] and v[3] not in attive and v[3] != mia]', 'if v[3] and v[3] != mia]'), 'doveva restare ed è sparita', ('chat aperta',)),
    (RAMI, 'lavoro buttato', pulitore('            tenute.append(v)', '            via.append(v)'), 'sparito da GitHub', ('lavoro non nel ramo',)),
    (RAMI, 'elenco tagliato', in_file(YML, '$UNITE --elenco --cancella', '$UNITE --cancella'), 'il riassunto non dice «tenuta: ', ('lavoro non nel ramo',)),
    (RAMI, 'parole mai arrivate non guardate', pulitore('elif unite and solo_automatica(v, ramo, visti):', 'elif unite:'), 'sparito da GitHub', ('archivio rifiutato',)),
    (RAMI, 'archivio rifiutato e notte verde', in_file(YML, '"$GITHUB_STEP_SUMMARY"; exit 1', '"$GITHUB_STEP_SUMMARY"; exit 0'), 'la notte riesce', ('archivio rifiutato',)),
    (RAMI, 'archivio caduto, parole non guardate', pulitore('elif unite and solo_automatica(v, ramo, visti):', 'elif unite:'), 'sparito da GitHub', ('archivio caduto',)),
    (RAMI, 'ultimo commit non guardato', pulitore('"--is-ancestor", v[1], f"origin/{ramo}"', '"--is-ancestor", v[1] + "~1", f"origin/{ramo}"'),
     'sparito da GitHub', ('messaggio fra i due passi',)),
    (RAMI, 'un tentativo solo', in_file(YML, 'for giro in 1 2 3 4 5 6; do', 'for giro in 1; do'), 'la notte non riesce', ('ramo che si muove',)),
    (RAMI, 'riprova sul ramo vecchio', in_file(YML, '; git checkout -q -B lavoro "origin/$RAMO"; }', '; }'), 'non è nell\'archivio del ramo', ('ramo che si muove',)),
    (RAMI, 'voci che raddoppiano', in_file(SCORTA, 'return v[0], v[1], testo_chiave(v[2])', 'return v[0], v[1], id(v)'), 'doppio nell\'archivio', ('due notti',)),
    (RAMI, 'scorte senza sessione tolte', pulitore('if v[3] and v[3] not in attive and v[3] != mia]', 'if v[3] not in attive]'), 'è sparito', ('altri rami',)),
    (RAMI, 'prova a secco che cancella', in_file(YML, 'if [ "${{ inputs.prova }}" = "true" ]; then', 'if false; then'), 'la prova a secco ha cambiato dei rami', ('altri rami',)),
    (RAMI, 'filtro delle chiavi spento', in_file(SCORTA, 'testo = senza_testate(togli_segreti(testo))', 'testo = senza_testate(testo)'), 'è in chiaro su GitHub', ('chiavi nei messaggi',)),
    (RAMI, 'ultimi messaggi vecchi in chiaro', archivio('(m := di_mario(v, segreti=True))', '(m := di_mario(v))'), 'prima del filtro arriva in chiaro', ('chiavi nei messaggi',)),
    (RAMI, 'età al contrario', pulitore('v[2] < limite]', 'v[2] > limite]'), 'doveva restare ed è sparita', ('oltre 30 giorni',)),
]
if not os.path.isfile(os.path.join(m.RADICE, *YML.split('/'))) or not importlib.util.find_spec('yaml'):
    print('salto: qui non c\'è la pulizia di notte, o manca PyYAML')
else:
    m.lancia(CASI)
m.fine('giro-rami')
