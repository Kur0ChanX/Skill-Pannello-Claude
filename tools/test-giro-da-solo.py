#!/usr/bin/env python3
# Prova del momento «da solo» di tools/giro-notte.py (C21): verde com'è, rosso con ogni guasto finto.
# Uso: python3 -I tools/test-giro-da-solo.py · 0 = verde, 1 = rosso.
import importlib.util
import os

spec = importlib.util.spec_from_file_location('momenti', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test-giro-momenti.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
SOLO, storto, senza = m.giro.MOMENTI['da solo'], m.hook_storto, m.senza
# Guasto vero trovato dal giro il 23/12, con la correzione che aspetta il sì di Mario: quando entra, questa riga si svuota.
APERTI = ()
NOTTI = ('ordine e tre voci', 'senza ordine', 'domanda per ultima', 'ferma', 'tetto delle ore', 'tetto dei giri', 'lavoro in sottofondo',
         'riassunto a metà', 'contenitore nuovo')


def guasto(nome, da, a, atteso, *notti):
    return SOLO, nome, storto('da-solo.py', da, a), atteso, notti


CASI = [
    *((SOLO, f'com\'è: {x}', None, None, (x,)) for x in NOTTI if x not in APERTI),
    *((SOLO, f'guasto vero: {x}', None, f'{x}: ', (x,)) for x in APERTI),
    (SOLO, 'spento alla fine del turno', senza(r'da-solo\.py" stop|da-solo\.py"; '), 'fine senza sveglia', ('ordine e tre voci',)),
    guasto('piano ignorato', 'return r.stdout.strip() if r.returncode == 0 else None', 'return None', 'il piano accende da solo', 'senza ordine'),
    guasto('domanda subito', '    if voce or (voce is None and not basta):', '    if not basta and voce != "":', 'domanda con una voce libera', 'domanda per ultima'),
    guasto('si ferma senza cercare', 'FERMA if basta or sfondo else CERCA', 'FERMA', 'senza aver cercato altro', 'ordine e tre voci'),
    guasto('«ferma» non sentito', 's.update(attivo=False, spento=tipo, frase', 's.update(attivo=True, spento=tipo, frase', '«ferma»: manca', 'ferma'),
    guasto('tetto in silenzio', 'and not s.get("tetto_detto") and data', 'and False and data', 'dopo 12 ore, la fine', 'tetto delle ore'),
    guasto('tetto dei giri tolto', '        s["giri"], s["contato"] = s.get("giri", 0) + 1, chiave', '        pass', 'fine dell\'ultima', 'tetto dei giri'),
    guasto('sottofondo non visto', 'aperti.update(lanci)', 'pass', 'in sottofondo', 'lavoro in sottofondo'),
    guasto('nota ripetuta a ogni messaggio', 'detto = s.get("detto") or []', 'detto = []', 'non cambia niente: invece dice', 'ordine e tre voci'),
    guasto('riassunto non visto', 'b\'"compact_boundary"\' in h.read()', 'False', 'il primo messaggio dopo il riassunto', 'riassunto a metà'),
    guasto('ferma due volte', 'secondo = bool(dati.get("stop_hook_active"))', 'secondo = False', 'fermato due volte di fila', 'senza ordine'),
]
if os.path.isfile(os.path.join(m.RADICE, '.claude', 'hooks', 'da-solo.py')):
    m.lancia(CASI)
m.fine('giro-da-solo')
