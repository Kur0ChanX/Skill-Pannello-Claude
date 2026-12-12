#!/usr/bin/env python3
# Prova di .claude/hooks/chiave-ambiente.py (Kit 58): il primo modulo della chiave di una sessione si ferma una volta
# perché la sessione guardi l'ambiente; se l'ha già guardato (get_environment nella conversazione) passa; altri strumenti
# mai. Uso: python3 -I tools/test-chiave-ambiente.py
import json, os, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "chiave-ambiente.py")
ok_n = 0


def controlla(cond, nome, uscita=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", uscita)
        sys.exit(1)
    ok_n += 1


def esegui(stato, dati):
    env = dict(os.environ, CHIAVE_AMBIENTE_STATO=stato)
    r = subprocess.run([sys.executable, "-I", HOOK], input=dati if isinstance(dati, str) else json.dumps(dati),
                       capture_output=True, text=True, env=env)
    return r.returncode, r.stdout.strip()


def modulo(sessione, trascritto=""):
    return {"session_id": sessione, "tool_name": "mcp__claude-code-remote__request_credential",
            "tool_input": {"host": "raw.githubusercontent.com"}, "transcript_path": trascritto}


with tempfile.TemporaryDirectory() as stato:
    c, out = esegui(stato, modulo("s1"))
    d = json.loads(out)["hookSpecificOutput"]
    controlla(c == 0 and d["permissionDecision"] == "deny" and "guarda l'ambiente" in d["permissionDecisionReason"]
              and "«⚠️ ATTENZIONE»" in d["permissionDecisionReason"] and "una volta sola" in d["permissionDecisionReason"],
              "primo modulo: fermo una volta, col motivo", out)
    c, out = esegui(stato, modulo("s1"))
    controlla(c == 0 and out == "", "secondo modulo della stessa sessione: passa", out)
    c, out = esegui(stato, modulo("s2"))
    controlla("deny" in out, "un'altra sessione: di nuovo fermo una volta", out)

    trascritto = os.path.join(stato, "t.jsonl")
    with open(trascritto, "w", encoding="utf-8") as f:
        f.write(json.dumps({"message": {"content": [{"type": "tool_use", "name": "mcp__claude-code-remote__get_environment",
                                                     "input": {}}]}}) + "\n")
    c, out = esegui(stato, modulo("s3", trascritto))
    controlla(c == 0 and out == "", "ambiente già guardato nella conversazione: passa subito", out)

    c, out = esegui(stato, {"session_id": "s4", "tool_name": "Bash", "tool_input": {"command": "ls"}})
    controlla(c == 0 and out == "", "altri strumenti: mai", out)
    c, out = esegui(stato, "non è json")
    controlla(c == 0 and out == "", "ingresso rotto: silenzio, uscita 0", out)
    c, out = esegui(os.path.join(stato, "non-c-e"), modulo("s5"))
    controlla(c == 0 and out == "", "segno che non si scrive: silenzio (mai un blocco per sempre)", out)

print(f"OK: {ok_n} controlli di chiave-ambiente.py")
