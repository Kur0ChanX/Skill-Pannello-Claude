#!/usr/bin/env python3
# Prova del momento «arrivo nei progetti» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-arrivo.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
ARRIVO, storto = m.giro.MOMENTI['arrivo nei progetti'], m.hook_storto
# Guasti veri trovati dal giro e ancora aperti: quando entra la correzione, la scena esce da questa riga (i cinque del 24/12: C24-t).
APERTI = ()
TUTTI = ('stesso kit', 'kit nuovo', 'prova rossa', 'morto a metà', 'morto mentre rimette', 'morto a metà e salvato', 'cambiato a mano',
         'lavoro non salvato', 'chat che scrive, kit rosso', 'chat che scrive, kit verde', 'chat che scrive, lavoro morto',
         'chat che salva, kit rosso', 'fonte rotta', 'molto indietro', 'due chat', 'difetto del progetto', 'computer lento', 'ritorno al kit di prima')


def in_file(rel, da, a, quante=1):
    def rompi(copia):
        f = os.path.join(copia, rel)
        x = open(f, encoding='utf-8').read()
        m.controlla(x.count(da) >= quante, f'guasto finto: «{da}» non c\'è più in {rel}')
        open(f, 'w', encoding='utf-8').write(x.replace(da, a, quante))
    return rompi


def installa(da, a, quante=1):
    return in_file('tools/installa-kit.py', da, a, quante)


def aggiorna(da, a):
    return storto('kit-aggiorna.py', da, a)


def insieme(*guasti):
    def rompi(copia):
        for g in guasti:
            g(copia)
    return rompi


CASI = [
    *((ARRIVO, f'com\'è: {x}', None, None, (x,)) for x in TUTTI if x not in APERTI),
    *((ARRIVO, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (ARRIVO, 'riga tolta dalle impostazioni', in_file('casa/modelli/.claude/settings.json.modello', 'kit-aggiorna.py\\" --lavora', 'altro.py\\" --lavora'),
     'manca la riga di kit-aggiorna.py per Stop', ('stesso kit',)),
    # quattro difese una dietro l'altra: con una sola spenta il progetto non se ne accorge
    (ARRIVO, 'lo stesso kit entra ancora', insieme(installa('(n == qn and imp == qimp)', 'False', 2), aggiorna('== (n, imp):', '== ():'),
                                                   aggiorna('if chiave in detti:', 'if False:')),
     'stesso kit: l\'hook parla lo stesso', ('stesso kit',)),
    (ARRIVO, 'riga detta due volte', aggiorna('os.replace(p, p + ".letto")', 'shutil.copy2(p, p + ".letto")'), 'arriva alla chat due volte', ('kit nuovo',)),
    (ARRIVO, 'file tolti fuori dal commit', aggiorna('if r[:2] in ("S ", "T ")]', 'if r[:2] == "S "]'), 'cambiati e non salvati', ('kit nuovo',)),
    (ARRIVO, 'rossa presa per verde', aggiorna('if uscita != 0:\n                        rosse', 'if uscita < 0:\n                        rosse'),
     'prova rossa: Kit 901 tolto: file cambiati', ('prova rossa',)),
    (ARRIVO, 'rossa che non rimette', aggiorna('if self.annulla(preciso):', 'if False:'), 'prova rossa: Kit 901 tolto: file cambiati', ('prova rossa',)),
    (ARRIVO, 'file nuovi che restano', installa('            if prima is None:\n                togli(base, rel)', '            if prima is None:\n                pass'),
     'file cambiati: .claude/skills/finta', ('prova rossa',)),
    (ARRIVO, 'kit rosso riprovato', installa('if r.startswith(testa):', 'if False:'), 'kit rosso, turno dopo: ', ('prova rossa',)),
    (ARRIVO, 'morto a metà e nessuno guarda', aggiorna('self.interrotto(vecchio.strip() or "?")', 'pass'),
     'morto a metà: Kit 901', ('morto a metà',)),
    (ARRIVO, 'morto a metà preso per rosso', aggiorna('if volte < LENTE_MAX and (not a_metà', 'if False and (not a_metà'), 'morto a metà: Kit 901: alla chat arriva', ('morto a metà',)),
    (ARRIVO, 'copie buttate prima di rimettere', aggiorna('if a_metà and self.annulla(', 'if False and self.annulla('), 'morto a metà: Kit 903 tolto: file cambiati',
     ('morto a metà',)),
    (ARRIVO, 'riga della chat coperta', installa('unito = senza_kit(kp, ora, dopo, prima)', 'unito = prima'), 'persa la riga che la chat ha scritto',
     ('chat che scrive, kit rosso',)),
    (ARRIVO, 'kit tolto ma ancora nel commit', aggiorna('            if finiti:\n', '            if False:\n'), 'nell\'ultimo commit c\'è ancora lui',
     ('chat che salva, kit rosso',)),
    (ARRIVO, 'file scritto a pezzi', installa('intero = cartella_prima(base) + "-scrive"', 'intero = p'), 'morto a metà: Kit 901',
     ('morto a metà',)),
    # due difese: le copie spariscono in un colpo, e una copia che manca non vuol dire «file nuovo»
    (ARRIVO, 'copie buttate una alla volta', insieme(installa('        os.replace(kp, via)\n', '        via = kp\n'), installa('vecchie = nuovi is None', 'vecchie = True')),
     'morto mentre rimette: Kit 902 tolto: file cambiati', ('morto mentre rimette',)),
    (ARRIVO, 'lucchetto di un morto', aggiorna(' and not self.morto():', ':'), 'mezzo kit nel progetto', ('morto a metà e salvato',)),
    (ARRIVO, 'righe del progetto coperte', installa('return s in storico or', 'return True or'), 'la riga del progetto, unita a mano, non c\'è più',
     ('cambiato a mano',)),
    (ARRIVO, 'domanda per un file che il kit non cambia', installa('annunciato = rel in inst and inst[rel][0] == sK', 'annunciato = False'),
     'cambiato a mano: Kit 901: alla chat arriva', ('cambiato a mano',)),
    (ARRIVO, 'commit che prende tutto', aggiorna('"--only", "-m", messaggio, "--", *percorsi', '"-m", messaggio'), 'salvati e non suoi: [\'src/prezzi.js\']',
     ('lavoro non salvato',)),
    (ARRIVO, 'verde presa per rossa', aggiorna('        if rosse:\n', '        if True:\n'), 'chat che scrive, kit verde: kit non intero', ('chat che scrive, kit verde',)),
    (ARRIVO, 'unione a metà non vista', aggiorna('A_METÀ = ("MERGE_HEAD"', 'A_METÀ = ("ALTRO"'), 'lavoro non salvato: unione a metà', ('lavoro non salvato',)),
    (ARRIVO, 'impronta non guardata', in_file('tools/scarica-kit.py', 'if sha(dati) != atteso:', 'if False:'), 'file storto: ', ('fonte rotta',)),
    (ARRIVO, 'avanzi mai tolti', installa('g["togliere"].append(rel)', 'pass'), 'non è stato tolto', ('molto indietro',)),
    (ARRIVO, 'avanzi taciuti', aggiorna('if avvisi else ""', 'if False else ""'), 'la chat non lo sa', ('molto indietro',)),
    (ARRIVO, 'lucchetto non guardato', aggiorna('< LUCCHETTO_VIVO and', '< 0 and'), 'la seconda chat lavora', ('due chat',)),
    (ARRIVO, 'kit già spinto dall\'altra', aggiorna('== (n, imp):', '== ():'), 'l\'altra chat l\'ha già spinto: ', ('due chat',)),
    (ARRIVO, 'difetto del progetto taciuto', aggiorna('DEL_PROGETTO = "AVVISO', 'DEL_PROGETTO = "ALTRO'),
     'difetto nel CLAUDE.md del progetto', ('difetto del progetto',)),
    (ARRIVO, 'lento preso per rosso', aggiorna('if volte < LENTE_MAX and self.annulla(', 'if False and self.annulla('), 'computer lento, volta 1: ', ('computer lento',)),
    (ARRIVO, 'kit fermato a mano che torna', installa('if r.startswith(testa):', 'if False:'), 'kit fermato a mano: ', ('ritorno al kit di prima',)),
]
if os.path.isfile(os.path.join(m.RADICE, 'casa', 'elenco.txt')):
    m.lancia(CASI)
m.fine('giro-arrivo')
