#!/usr/bin/env python3
# Prova dei tetti (C17, 21/12): il Kit 91 è uscito con REGOLE.md a 7365 token stimati su 7320 e nessuna prova l'ha visto;
# ogni progetto all'avvio aveva l'avviso «ATTENZIONE kit». Conto e tetti sono quelli di .claude/hooks/kit-check.py.
# Uso: python3 -I tools/test-tetti.py
import importlib.util, os, sys

RADICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
s = importlib.util.spec_from_file_location("kit_check", os.path.join(RADICE, ".claude", "hooks", "kit-check.py"))
kc = importlib.util.module_from_spec(s)
s.loader.exec_module(kc)
visti = 0
for rel, tetto in kc.TETTI:
    file = os.path.join(RADICE, rel)
    if not os.path.isfile(file):
        continue  # progetto appena nato, senza quel file
    with open(file, encoding="utf-8") as f:
        ora = round(len(f.read()) / kc.CARATTERI_PER_TOKEN)
    if ora > tetto and rel == "CLAUDE.md" and not os.path.isfile(os.path.join(RADICE, "casa", "elenco.txt")):
        # B455: in un progetto che ospita il kit CLAUDE.md è suo: una riga per la chat (kit-aggiorna.py), il kit resta
        print(f"AVVISO (file del progetto, non del kit) · {rel}: ~{ora} token stimati, tetto {tetto}: accorcia o sposta il «come» in una skill")
        continue
    if ora > tetto:
        print(f"FALLITA: {rel} ha ~{ora} token stimati, tetto {tetto}: accorcia o sposta il «come» in una skill (nuova-regola)")
        sys.exit(1)
    visti += 1
print(f"OK tetti: {visti} file sotto il tetto")
