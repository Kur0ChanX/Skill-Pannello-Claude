#!/usr/bin/env python3
"""Prova: un hook che manca non blocca mai (Kit 79, B334 punto 21 di Mod Claude, C6 16-1).
Uso: python3 -I tools/test-hook-mancante.py

Ogni comando di .claude/settings.json gira in un progetto VUOTO (nessun file degli hook) con stop_hook_active vero:
l'uscita non deve mai essere 2, che per Claude Code vuol dire «blocca» (su Stop: giro senza fine). Il 13/12 in Mod
Claude 15 comandi su 57 uscivano con 2 (python3 esce con 2 quando non trova il file). Rimedio nei comandi senza «||»:
f="$CLAUDE_PROJECT_DIR/.claude/hooks/x.py"; [ -f "$f" ] || exit 1; python3 -I "$f"  (file mancante = uscita 1, si vede
e non blocca).
"""
import json, os, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
vuoto = tempfile.mkdtemp(prefix="hook-mancante-")
amb = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": vuoto, "CLAUDE_PROJECT_DIR": vuoto}
ingresso = json.dumps({"stop_hook_active": True, "session_id": "prova", "tool_name": "Bash", "tool_input": {}})
errori = n = 0
try:
    with open(os.path.join(QUI, ".claude", "settings.json"), encoding="utf-8") as f:
        impostazioni = json.load(f)
    for evento, gruppi in impostazioni["hooks"].items():
        for g in gruppi:
            for h in g.get("hooks", []):
                c = h.get("command", "")
                if "$CLAUDE_PROJECT_DIR/.claude/hooks/" not in c:
                    continue
                n += 1
                r = subprocess.run(["bash", "-c", c], input=ingresso, capture_output=True, text=True, env=amb,
                                   cwd=vuoto, timeout=20)
                if r.returncode == 2:
                    errori += 1
                    print(f"ERR  {evento}: uscita 2 col file mancante · {c[:110]}")
finally:
    shutil.rmtree(vuoto, ignore_errors=True)
print(f"{n} comandi provati · ERRORI: {errori}")
sys.exit(1 if errori or not n else 0)
