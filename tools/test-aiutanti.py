#!/usr/bin/env python3
# Prova di .claude/hooks/aiutanti.py (14/12, C8): aiutante generico senza motore scelto → fermato; il resto passa.
# Uso: python3 -I tools/test-aiutanti.py
import json, os, subprocess, sys

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "aiutanti.py")
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def lancia(dati):
    r = subprocess.run([sys.executable, "-I", HOOK], input=dati if isinstance(dati, str) else json.dumps(dati),
                       capture_output=True, text=True, timeout=20)
    return r.returncode, r.stdout


def agente(**i):
    return {"tool_name": "Agent", "tool_input": dict({"description": "x", "prompt": "y"}, **i)}


def negato(out):
    try:
        return json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "deny"
    except Exception:
        return False


c, out = lancia(agente(subagent_type="general-purpose"))
controlla(c == 0 and negato(out) and "cercatore" in out and "analista" in out, "generico senza motore → fermato, dice cosa usare", out)
c, out = lancia(agente())
controlla(negato(out), "senza tipo (= generico) e senza motore → fermato", out)
c, out = lancia(agente(subagent_type="claude"))
controlla(negato(out), "«claude» senza motore → fermato", out)
for i, nome in [(dict(subagent_type="general-purpose", model="sonnet"), "generico col motore scritto"),
                (dict(model="fable"), "Fable scritto apposta"), (dict(subagent_type="cercatore"), "cercatore"),
                (dict(subagent_type="analista"), "analista"), (dict(subagent_type="fork"), "fork"),
                (dict(subagent_type="Explore"), "Explore")]:
    c, out = lancia(agente(**i))
    controlla(c == 0 and out.strip() == "", f"{nome} → passa", out)
c, out = lancia({"tool_name": "Bash", "tool_input": {"command": "ls"}})
controlla(c == 0 and out.strip() == "", "altro strumento → muto", out)
c, out = lancia("non json")
controlla(c == 0 and out.strip() == "", "ingresso rotto → passa, uscita 0", out)
# C9 (09-P2, 14/12): i due aiutanti senza CLAUDE.md (~8k token in meno a ogni passo); l'analista porta nel suo file le
# regole che rendono i suoi rapporti affidabili (giudizio di Mario: «prova o non è successo», stime, fonti con la data)
for nome, regole in (("cercatore", []), ("analista", ["REGOLE.md", "italiano semplice", "Prova o non è successo", "stime",
                                                     "ipotesi", "fonte e la data", "date", "rm -rf", "chiavi"])):
    with open(os.path.join(QUI, "..", ".claude", "agents", nome + ".md"), encoding="utf-8") as f:
        testo = f.read()
    testa = testo.split("---")[1] if testo.startswith("---") else ""
    controlla("omitClaudeMd: true" in testa, f"{nome}: omitClaudeMd: true nell'intestazione", testa)
    manca = [r for r in regole if r not in testo.split("---", 2)[-1]]
    controlla(not manca, f"{nome}: le regole che gli servono sono nel suo testo", manca)
print(f"OK: {ok_n} controlli")
