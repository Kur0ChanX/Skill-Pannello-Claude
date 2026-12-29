#!/usr/bin/env python3
# Prova dei momenti «arriva un messaggio» e «avvio» di tools/giro-notte.py (C21): verdi com'è, rossi con ogni guasto finto.
# Uso: python3 -I tools/test-giro-arrivi.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
ARRIVA, AVVIO, storto, senza = m.giro.arriva_un_messaggio, m.giro.avvio, m.hook_storto, m.senza
# Kit 146: chi ha scritto lo dice solo mittente.py; rotto lui, ogni parola passa per sua
TUTTO_SUO = storto('mittente.py', "return '' if INIZIO.match(resto) else resto", "return (testo or '').strip()")
# Guasti veri che aspettano ancora la loro correzione: qui il nome del messaggio, finché non entra.
APERTI = ()


def tipi(*nomi):
    return [x for x in m.giro.MESSAGGI if x[0] in nomi]


CASI = [
    (ARRIVA, 'com\'è', None, None, [x for x in m.giro.MESSAGGI if x[0] not in APERTI]),
    *((ARRIVA, f'guasto vero: {x}', None, f'messaggio {x}', tipi(x)) for x in APERTI),
    (ARRIVA, 'foto senza traccia', storto('scorta.py', 'if dati.get("prompt") == "":', 'if False:'), 'nell\'archivio non c\'è', tipi('sola foto')),
    (ARRIVA, 'permesso preso per Mario', TUTTO_SUO, 'passa per un messaggio di Mario',
     tipi('permesso dato col tasto')),
    (ARRIVA, 'archivio spento', senza(r'scorta\.py" msg'), 'nell\'archivio non c\'è', tipi('semplice')),
    (ARRIVA, 'notifica presa per Mario', TUTTO_SUO, 'passa per un messaggio di Mario', tipi('sveglia')),
    (ARRIVA, 'altra chat presa per Mario', TUTTO_SUO, 'accende il «da solo»', tipi('girato da un\'altra chat')),
    (ARRIVA, 'chiave scritta', storto('scorta.py', 'def togli_segreti(testo, lunghe=True):\n', 'def togli_segreti(testo, lunghe=True):\n    return testo\n'), 'la chiave finisce scritta', tipi('con una chiave dentro')),
    (ARRIVA, 'testo tagliato', storto('scorta.py', 'testo = senza_testate(togli_segreti(testo))', 'testo = senza_testate(togli_segreti(testo))[-9000:]'),
     'è tagliato', tipi('lungo')),
    (ARRIVA, 'niente su GitHub', storto('scorta.py', 'def spingi(nuovo, nome, *chiudi):\n', 'def spingi(nuovo, nome, *chiudi):\n    return\n'), 'non arrivano su GitHub', tipi('semplice')),
    (AVVIO, 'com\'è', None, None, None),
    (AVVIO, 'avvio spento', senza(r'avvio-check\.py'), 'contenitore nuovo: manca il lavoro nella scorta', ('contenitore nuovo',)),
    (AVVIO, 'ripresa che ripete', storto('avvio-check.py', 'riavvio = GIA_PARTITA["si"] or (', 'riavvio = False and ('), 'ripresa: manca la ripresa', ('ripresa',)),
    (AVVIO, 'ramo non allineato', storto('avvio-check.py', 'if not ok("merge", "-q", "--ff-only", remoto):', 'if False:'),
     'il lavoro dell\'altra chat non arriva', ('dopo giorni',)),
    (AVVIO, 'diario errori dimenticato', storto('avvio-check.py', '"Leggi docs/ERRORI.md (diario degli errori) prima di lavorare. ', '"'),
     'chat nuova: manca il diario degli errori', ('chat nuova',)),
    (AVVIO, 'chat nuova muta', storto('ponte-riassunto.py', "if modo == 'riprendi':", "if modo == 'mai':"), 'chat nuova: manca', ('chat nuova',)),
]
if os.path.isfile(os.path.join(m.RADICE, '.claude', 'hooks', 'avvio-check.py')):
    m.giro.ATTESA_SCORTA = 6
    m.lancia(CASI)
m.fine('giro-arrivi')
