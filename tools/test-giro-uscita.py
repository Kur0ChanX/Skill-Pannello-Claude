#!/usr/bin/env python3
# Prova del momento «uscita del kit» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-uscita.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
USCITA, storto = m.giro.MOMENTI['uscita del kit'], m.hook_storto
# Guasti veri ancora aperti: vuoto. Il primo, trovato dal giro il 24/12 (kit-push.py guardava solo ciò che era già in un commit), è corretto (C21-e).
APERTI = ()
TUTTI = ('solo documenti', 'senza sì', 'commit e push insieme', 'col sì', 'sì vecchio', 'sì storto', 'numero e impronte', 'cambiato a mano',
         'copia pubblica', 'cose riservate')


def in_file(rel, da, a):
    def rompi(copia):
        f = os.path.join(copia, rel)
        x = open(f, encoding='utf-8').read()
        m.controlla(x.count(da) >= 1, f'guasto finto: «{da}» non c\'è più in {rel}')
        open(f, 'w', encoding='utf-8').write(x.replace(da, a, 1))
    return rompi


def kit(da, a):
    return in_file('tools/pubblica-kit.py', da, a)


def copia_pubblico(da, a):
    return in_file('tools/copia-pubblico.py', da, a)


CASI = [
    *((USCITA, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((USCITA, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (USCITA, 'documenti presi per kit', kit("if righe[-1] == 'niente del kit':", 'if False:'), 'solo documenti: esce 0 «da pubblicare', ('solo documenti',)),
    (USCITA, 'cancello spento', m.senza(r'kit-push\.py'), 'nastro-check.py senza sì: il push passa', ('senza sì',)),
    (USCITA, 'cancello che non ferma', storto('kit-push.py', "FERMA = ('ferma: rossa senza sì',", "FERMA = ('ferma: mai',"), 'nastro-check.py senza sì: il push passa', ('senza sì',)),
    (USCITA, 'cancello cieco su commit e push insieme', storto('kit-push.py', "if 'commit' in verbi:", 'if False:'),
     'commit e push nello stesso comando, senza sì: il push passa lo stesso', ('commit e push insieme',)),
    (USCITA, 'cancello che non dice cosa manca', storto('kit-push.py', 'formato in proposte/LEGGIMI.md', 'formato solito'), 'non dice «proposte/LEGGIMI.md»', ('senza sì',)),
    (USCITA, 'cancello che ferma tutto', storto('kit-push.py', 'if riga.startswith(f):', 'if True:'), 'cambio col suo sì: il cancello lo ferma', ('col sì',)),
    (USCITA, 'archivio non guardato', kit('if nell_archivio(quando, frase):', 'if True:'), 'sì non ancora nell\'archivio: esce 0', ('col sì',)),
    (USCITA, 'sì usato due volte', storto('kit-push.py', "'merge-base', f'origin/{ramo}', 'HEAD'", "'rev-parse', 'HEAD~2'"), 'col sì di prima: il push passa', ('sì vecchio',)),
    (USCITA, 'sì che non scade', kit('.days > 30:', '.days > 3000:'), 'sì di 32 giorni fa: il push passa', ('sì vecchio',)),
    (USCITA, 'sì che copre tutto', kit('if p == file or', 'if True or'), 'sì con un altro file: il push passa', ('sì storto',)),
    (USCITA, 'sì scritto male accettato', kit('if t is None or difetti(t):', 'if t is None:'), 'sì con percorso fuori dal progetto: il push passa', ('sì storto',)),
    (USCITA, 'numero saltato', kit("['numero'] + 1", "['numero'] + 2"), 'numero e impronte: numero: esce 0', ('numero e impronte',)),
    (USCITA, 'impronta sbagliata', kit("impronta {kit.impronta()}\\n'", "impronta 00000000\\n'"), 'VERSIONE dice', ('numero e impronte',)),
    (USCITA, 'REGOLE col numero vecchio', kit("f'Kit {numero} · {data}', prima", "f'Kit {numero - 1} · {data}', prima"), 'la prima riga di REGOLE.md', ('numero e impronte',)),
    (USCITA, 'impronte vecchie perse', kit('storico |= {', 'storico = {'), 'IMPRONTE.txt: mancano [], perse', ('numero e impronte',)),
    (USCITA, 'il robot dimentica un file', in_file('.github/workflows/pubblica-kit.yml', ' docs/kit-progetto/IMPRONTE.txt\n', '\n'), 'il robot lascia fuori', ('numero e impronte',)),
    (USCITA, 'impronta sempre uguale', in_file('tools/manifesto-kit.py', "return sha(''.join(sorted(righe)).encode('utf-8'))[:8]", "return '00000000'"),
     'l\'impronta del kit resta uguale', ('cambiato a mano',)),
    (USCITA, 'uscita non chiesta che esce', in_file('tools/uscita-kit.py', "nessuna uscita chiesta', 3", "nessuna uscita chiesta', 0"), 'uscita non chiesta: esce 0', ('copia pubblica',)),
    (USCITA, 'file vecchi lasciati di là', copia_pubblico('if p not in percorsi and p not in DI_LA', 'if False and p not in DI_LA'), 'doveva restare in casa: [\'vecchio.txt\']', ('copia pubblica',)),
    (USCITA, 'diario aggiunto alla copia', copia_pubblico("set(ROBOT)) - set(DI_LA)", "set(ROBOT) | {'docs/DA-FARE.md'}) - set(DI_LA)"), 'prima copia: esce 1', ('copia pubblica',)),
    (USCITA, 'nomi privati non cercati', copia_pubblico('problemi = problemi or nomi_trovati(qui, percorsi)', 'problemi = problemi'), 'nome privato: la copia esce 0', ('cose riservate',)),
    (USCITA, 'elenco dei nomi vuoto accettato', copia_pubblico('    if not nomi:\n', '    if False:\n'), 'elenco dei nomi vuoto: la copia esce 1', ('cose riservate',)),
]
if os.path.isfile(os.path.join(m.RADICE, 'casa', 'elenco.txt')):
    m.lancia(CASI)
m.fine('giro-uscita')
