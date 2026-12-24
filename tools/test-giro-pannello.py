#!/usr/bin/env python3
# Prova del momento «pannello Sessioni» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-pannello.py · 0 = verde, 1 = rosso.
import importlib.util
import os
import shutil

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
PANNELLO, storto = m.giro.MOMENTI['pannello Sessioni'], m.hook_storto
# Guasti veri ancora aperti. 24/12 11:19: una versione vecchia rimessa sul negozio copre la nuova nel repo pubblico. La cura è pronta
# (archivio/C24/rapporti/68-pannello-mai-indietro.patch): quando entra, qui si svuota.
APERTI = ('mai indietro di là',)
ACCESI = ('si carica', 'dati dei progetti', 'mai indietro qui', 'rete guasta')  # vogliono il programma `claude`
TUTTI = ('copia pubblicata', 'arriva e si aggiorna', 'mai indietro di là', 'avviso pannello vecchio', 'mod arrivate dopo', *ACCESI)


def in_file(rel, da, a):
    def rompi(copia):
        f = os.path.join(copia, rel)
        x = open(f, encoding='utf-8').read()
        m.controlla(x.count(da) >= 1, f'guasto finto: «{da}» non c\'è più in {rel}')
        open(f, 'w', encoding='utf-8').write(x.replace(da, a, 1))
    return rompi


def robot(da, a):
    return in_file('.github/workflows/manda-pannello.yml', da, a)


def codice(da, a):
    return in_file('sessioni/hooks/register.tsx', da, a)


def hook(da, a):
    return storto('riquadro-sessioni.py', da, a)


def credulone(copia):
    """L'hook senza i suoi due controlli sul contenuto (uno copre l'altro): scrive quello che arriva."""
    hook('if versione_di(testi[MANIFESTO]) != j["versione"]:', 'if False:')(copia)
    hook('if "export const register" not in testi[MODULO] or', 'if False and')(copia)


CASI = [
    *((PANNELLO, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((PANNELLO, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (PANNELLO, 'puntatore su un commit che non c\'è', in_file('sessioni/pubblicata.json', '"commit": "', '"commit": "0'), 'test-pubblicata.py esce 1', ('copia pubblicata',)),
    (PANNELLO, 'hook staccato', m.senza(r'riquadro-sessioni\.py'), 'nessuno porta il pannello a SessionStart', ('arriva e si aggiorna',)),
    (PANNELLO, 'hook in rete a ogni fine turno', hook('OGNI = 1800', 'OGNI = 0'), 'a ogni fine turno va in rete', ('arriva e si aggiorna',)),
    (PANNELLO, 'robot che manda prima del tempo', robot('if [ "$V" != "$P" ]', 'if false'), 'versione non ancora pubblicata', ('arriva e si aggiorna',)),
    (PANNELLO, 'robot che lascia il commit di qui', robot('j["commit"] = sys.argv[1]; ', ''), 'chat nuova: la chat ha la copia che manca', ('arriva e si aggiorna',)),
    (PANNELLO, 'hook che torna indietro', hook('not piu_nuova(j["versione"], locale)', 'j["versione"] == locale'), 'la chat torna dalla', ('mai indietro qui',)),
    (PANNELLO, 'pannello che torna indietro', codice('!piuNuova(j.versione, locale)', 'j.versione === locale'), 'claude plugin test: esce 1', ('mai indietro qui',)),
    (PANNELLO, 'codice che non si carica', codice('export const VERSIONE', 'const const VERSIONE'), 'claude plugin', ('si carica',)),
    (PANNELLO, 'progetto non chiesto al server', codice("chiama($, 'get_session'", "chiama($, 'get_sessione'"), 'claude plugin test: esce 1', ('dati dei progetti',)),
    (PANNELLO, 'avviso subito', storto('avvio-check.py', 'if ora - dal < 3600:', 'if False:'), 'avviso fuori posto, dopo mezz\'ora', ('avviso pannello vecchio',)),
    (PANNELLO, 'avviso che non arriva alla chat', storto('avvio-check.py', 'avvisi.append(pannello_vecchio())', 'pannello_vecchio()'), 'l\'avvio non lo dice', ('avviso pannello vecchio',)),
    (PANNELLO, 'mod ricopiate ogni volta', storto('avvio-check.py', 'if not copiati:', 'if False:'), 'la seconda volta lo ridice', ('mod arrivate dopo',)),
    (PANNELLO, 'hook che scrive quello che arriva', credulone, 'pagina al posto dei file: la copia della chat è cambiata', ('rete guasta',)),
    (PANNELLO, 'nessuna pausa dopo un guasto', hook('PAUSA = 300', 'PAUSA = 0'), 'riprova subito', ('rete guasta',)),
]
if os.path.isfile(os.path.join(m.RADICE, 'sessioni', 'pubblicata.json')):
    if not shutil.which('claude'):
        print('NOTA: qui manca il programma `claude`: i casi che accendono il pannello NON sono provati:', ', '.join(ACCESI))
        CASI = [c for c in CASI if c[4][0] not in ACCESI]
    m.lancia(CASI)
m.fine('giro-pannello')
