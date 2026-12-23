#!/usr/bin/env python3
# Prova del momento «lavoro» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-lavoro.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
LAVORO, storto, senza = m.giro.MOMENTI['lavoro'], m.hook_storto, m.senza
TUTTI = ('comandi di ogni giorno', 'divieti travestiti', 'file nuovo in docs', 'ora futura', 'programma rotto', 'file di un\'altra chat',
         'voce troppo lunga', 'risposta lunga')
CASI = [
    *((LAVORO, f'com\'è: {x}', None, None, (x,)) for x in TUTTI),
    (LAVORO, 'guardia che legge anche il testo', storto('guardia.py', '(INIZIO + r"git\\s+reset', '(r"git\\s+reset'), 'è giusto, fermato da', ('comandi di ogni giorno',)),
    (LAVORO, 'guardia tolta', senza(r'guardia\.py'), 'doveva essere fermato, passa', ('divieti travestiti',)),
    (LAVORO, 'file nuovi non guardati', senza(r'file-nuovi\.py'), 'non chiede se c\'è già', ('file nuovo in docs',)),
    (LAVORO, 'ora futura non guardata', senza(r'ora-futura\.py'), 'nessun avviso', ('ora futura',)),
    (LAVORO, 'programmi non guardati', senza(r'controlla-js\.py'), 'non è detto subito', ('programma rotto',)),
    (LAVORO, 'copia vecchia non guardata', senza(r'file-vecchi\.py'), 'non è fermato', ('file di un\'altra chat',)),
    (LAVORO, 'file gonfi non guardati', senza(r'file-snelli\.py'), 'nessuno lo dice', ('voce troppo lunga',)),
    (LAVORO, 'risposte lunghe non accorciate', senza(r'uscite-corte\.py'), 'non è accorciata', ('risposta lunga',)),
]
if os.path.isfile(os.path.join(m.RADICE, 'tools', 'lavoro.py')):
    m.lancia(CASI)
m.fine('giro-lavoro')
