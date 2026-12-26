#!/usr/bin/env python3
"""Aspetta che GitHub mostri lo stabile.json appena salvato (tiene in memoria circa 5 minuti). Esce 0 = visto, 1 = dopo 15 minuti no."""
import os, sys, time, urllib.request
Q = os.path.dirname(os.path.abspath(__file__))
def leggi(p):
    with open(p, encoding='utf-8') as f: return f.read()
fonte, mio, fine = leggi(Q + '/.claude/kit/fonte-di-prova').strip(), leggi(Q + '/unico/stabile.json'), time.time() + 900
while time.time() < fine:
    try:
        if urllib.request.urlopen(fonte + '/stabile.json', timeout=10).read().decode() == mio: print('VISTO: scrivi a Mario «scrivi avanti»'); sys.exit(0)
    except OSError as e: print('ancora no:', e)
    time.sleep(20)
sys.exit('NON VISTO in 15 minuti')
