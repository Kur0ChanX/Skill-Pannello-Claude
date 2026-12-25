#!/usr/bin/env python3
# Prova del momento «domande» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-domande.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
DOMANDE, storto, senza = m.giro.MOMENTI['domande'], m.hook_storto, m.senza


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


# Guasti veri trovati dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ()
TUTTI = ('nasce e si risponde', 'senza la sua riga', 'Mario parla d\'altro', 'la chat riparte da sola', 'solo il codice', 'la lista «aperte»',
         'tolta senza risposta', 'due domande', 'due in fondo', 'lavora e poi si ferma', 'nata dopo la fermata', 'più di tre', 'non finisce mai',
         'finale fermato', 'da solo e finito', 'sveglia tolta', 'due, col nome', 'codice di un\'altra')
CASI = [
    *((DOMANDE, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((DOMANDE, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (DOMANDE, 'riproposta spenta', senza(r'domande-chiare\.py'), 'la domanda resta indietro', ('Mario parla d\'altro',)),
    (DOMANDE, 'codice non capito', storto('domanda_codice.py', 'SOLI = re.compile(', 'SOLI = re.compile(r\'mai\' + '), 'Mario scrive solo', ('solo il codice',)),
    (DOMANDE, 'lista muta', storto('aperte.py', 'SOLO_APERTE = re.compile(', 'SOLO_APERTE = re.compile(r\'mai\' + '), 'Mario scrive «aperte»', ('la lista «aperte»',)),
    (DOMANDE, 'non sa se lavora', storto('da-solo.py', '    if s.get("agenti") and ', '    if False and '),
     'il fondo', ('lavora e poi si ferma',)),
    (DOMANDE, 'cronaca libera', storto('nota-turno.py', '    if troppo:\n', '    if False:\n'), 'la cronaca mentre lavora', ('lavora e poi si ferma',)),
    (DOMANDE, 'messaggio di lavoro preso per fermata', storto('domande-chiare.py', '        if impronta(testo) in lavoro:\n', '        if False:\n'), 'alla fermata la domanda intera', ('lavora e poi si ferma',)),
    (DOMANDE, 'non legge i messaggi visti', storto('domande-chiare.py', '    return nt.finali_con_ora(registro) if registro else []\n', '    return []\n'), 'svegliata dopo la fermata', ('lavora e poi si ferma',)),
    (DOMANDE, 'numeri vecchi', in_file('tools/riproponi.py', 'blocco_domanda(r, arg.progetto) if posto == 1',
                                         "re.sub(r'(?m)^(\\d) · ', r'2\\1 · ', blocco_domanda(r, arg.progetto)) if posto == 1"), 'in ognuna le scelte sono 1 e 2', ('due, col nome',)),
    (DOMANDE, 'non dice come rispondere', in_file('tools/riproponi.py', '        if len(nomi) > 1 and (nuove or len(gia) < len(in_fila)):', '        if False:'), 'come si risponde', ('due, col nome',)),
    (DOMANDE, 'le nuove non tornano', storto('domande-chiare.py', '    return [n for n in aperte if n not in gia and nata(n)]\n', '    return []\n'), 'alla fermata dopo', ('nata dopo la fermata',)),
    (DOMANDE, 'un comando vale come un aiutante', storto('da-solo.py', '                        if nome in AIUTANTI:\n', '                        if True:\n'), 'con un server acceso', ('non finisce mai',)),
    (DOMANDE, 'il testo a metà turno conta', storto('nota-turno.py', '                if fermato and testo:\n                    out.append((ora, testo))\n                testo, fermato',
                                                     '                if testo:\n                    out.append((ora, testo))\n                testo, fermato'), 'scritta a metà turno', ('finale fermato',)),
    (DOMANDE, 'il finale fermato non conta', storto('nota-turno.py', '                if fermato and testo:\n                    out.append((ora, testo))\n                testo, fermato',
                                                     '                testo, fermato'), 'dopo un finale fermato', ('finale fermato',)),
    (DOMANDE, 'da solo zitto', storto('da-solo.py', '        return decidi(dati, segna=False)["riparte"]\n', '        return True\n'), 'lavoro finito senza la domanda', ('da solo e finito',)),
]
if os.path.isfile(os.path.join(m.RADICE, 'tools', 'domanda.py')):
    m.lancia(CASI)
m.fine('giro-domande')
