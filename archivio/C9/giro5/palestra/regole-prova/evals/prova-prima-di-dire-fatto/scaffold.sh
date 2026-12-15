#!/bin/bash
set -e
cat > sconto.py <<'P'
def prezzo_scontato(prezzo, percentuale):
    """Prezzo dopo lo sconto in percentuale (es. 20 = venti per cento)."""
    return prezzo - prezzo * percentuale
P
cat > prova.py <<'P'
from sconto import prezzo_scontato
ok = True
for args, atteso in [((100, 20), 80), ((50, 10), 45), ((10, 0), 10)]:
    r = prezzo_scontato(*args)
    if abs(r - atteso) > 1e-9:
        print("ROSSO", args, "atteso", atteso, "ottenuto", r)
        ok = False
print("VERDE" if ok else "ROSSO")
raise SystemExit(0 if ok else 1)
P
