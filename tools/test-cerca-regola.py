#!/usr/bin/env python3
"""Prova di tools/cerca-regola.py (E53, 20/12): il «c'è già?» vede anche i lavori aperti sullo stesso tema."""
import os
import subprocess
import sys
import tempfile

STRUMENTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cerca-regola.py")
errori = 0


def controlla(cond, nome):
    global errori
    print(("ok   " if cond else "ERR  ") + nome)
    errori += 0 if cond else 1


with tempfile.TemporaryDirectory() as radice:
    os.makedirs(os.path.join(radice, "docs", "lavori-in-corso"))
    with open(os.path.join(radice, "docs", "lavori-in-corso", "C16-niente-si-dimentica.md"), "w", encoding="utf-8") as f:
        f.write("# C16 · Niente si dimentica (16/12/2026)\n\n## Cosa deve fare (una frase)\nNiente resta indietro.\n"
                + "riga\n" * 30 + "dimenticatoio nel diario\n")

    def cerca(*parole):
        return subprocess.run([sys.executable, "-I", STRUMENTO, *parole], capture_output=True, text=True, timeout=20,
                              env=dict(os.environ, CLAUDE_PROJECT_DIR=radice)).stdout

    u = cerca("indietro")
    controlla("LAVORO APERTO sullo stesso tema: docs/lavori-in-corso/C16-niente-si-dimentica.md · C16 · Niente si dimentica "
              "(16/12/2026)" in u, "E53: lavoro aperto sullo stesso tema, in testa: " + u[:100])
    controlla("LAVORO APERTO" not in cerca("dimenticatoio"), "E53: solo la testa del lavoro, non il diario")
    controlla("LAVORO APERTO" not in cerca("zebra"), "E53: parola assente: nessun lavoro")
print("Tutto verde" if not errori else f"{errori} rosse")
sys.exit(1 if errori else 0)
