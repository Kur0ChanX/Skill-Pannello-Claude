#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/turno-breve.py (avviso dei turni lunghi, C218), con l'orologio finto TURNO_ORA.
# Uso: python3 -I tools/test-turno-breve.py
import json, os, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "turno-breve.py")
ok_n = 0


def controlla(cond, nome):
    global ok_n
    if not cond:
        print("FALLITA:", nome)
        sys.exit(1)
    ok_n += 1


def hook(memoria, modo, minuto, soglia=None, dati=None, posto="TURNO_TMP"):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=memoria, TURNO_ORA=str(1_000_000 + minuto * 60))
    env.pop("TURNO_TMP", None)
    env[posto] = memoria
    env.pop("TURNO_MINUTI", None)
    if soglia is not None:
        env["TURNO_MINUTI"] = str(soglia)
    r = subprocess.run([sys.executable, "-I", HOOK, modo], input=json.dumps(dati or {"tool_name": "Bash"}),
                       capture_output=True, text=True, env=env)
    controlla(r.returncode == 0, "mai blocca (uscita 0)")
    if not r.stdout.strip():
        return ""
    dati = json.loads(r.stdout)
    controlla(dati["hookSpecificOutput"]["hookEventName"] == "PostToolUse", "avviso nel formato PostToolUse")
    return dati["hookSpecificOutput"]["additionalContext"]


mem = tempfile.mkdtemp(prefix="turno-breve-")
try:
    # C24-y: come gira davvero, senza la cartella finta TURNO_TMP: la memoria sta nella cartella temporanea del computer.
    with tempfile.TemporaryDirectory(prefix="turno-breve-vero-") as vero:
        avvisi = [m_ for m_ in range(0, 70, 10) if "Turno lungo" in hook(vero, "tool", m_, posto="TMPDIR")]
    controlla(avvisi == [60], f"senza TURNO_TMP: l'avviso esce lo stesso, a 60 min ({avvisi})")
    # Turno corto: niente avviso.
    controlla(hook(mem, "tool", 0) == "", "primo strumento: zitto")
    controlla(hook(mem, "tool", 10) == "", "10 min: zitto")
    # C19 (Mario 22/12): i suoi messaggi arrivano anche a turno aperto; il turno si chiude a pezzo finito, non ogni 20 minuti
    for m_ in (20, 30, 40, 50, 59):
        controlla(hook(mem, "tool", m_) == "", f"{m_} min: zitto")
    # Oltre 60 minuti: avviso con i minuti e come chiudere.
    a = hook(mem, "tool", 61)
    controlla("61 min" in a and "pezzo" in a and "C218" in a and "aspettano in coda" not in a, "61 min: avviso, senza la premessa falsa")
    controlla(hook(mem, "tool", 68) == "", "avviso non ripetuto prima di 10 min")
    b = hook(mem, "tool", 72)
    controlla("72 min" in b and "pezzo" not in b, "avviso ripetuto dopo 10 min, corto (C469: intero ogni 30 min)")
    controlla(hook(mem, "tool", 83, dati={"tool_name": "Bash", "agent_id": "a1"}) == "", "C469: a un aiutante niente avviso")
    controlla(hook(mem, "tool", 84, dati={"tool_name": "mcp__claude-code-remote__list_sessions", "tool_use_id": "toolu_plugin_x1"}) == "",
              "C560: chiamata di un mod (pannello) = niente avviso")
    controlla("pezzo" not in hook(mem, "tool", 85), "C469: 85 min, ancora corto")
    controlla("pezzo" in hook(mem, "tool", 96), "C469: 30 min dopo il primo intero, di nuovo intero")
    # Fine del turno: si riparte da zero.
    controlla(hook(mem, "stop", 128) == "", "stop: zitto")
    controlla(hook(mem, "tool", 130, soglia=20) == "", "turno nuovo: zitto")
    controlla(hook(mem, "tool", 145, soglia=20) == "", "turno nuovo 15 min: zitto")
    controlla("20 min" in hook(mem, "tool", 150, soglia=20), "turno nuovo: avviso a 20 min dall'inizio nuovo")
    # Stop perso (riavvio): dopo più di 15 min senza strumenti il turno è nuovo.
    controlla(hook(mem, "tool", 170, soglia=20) == "", "pausa lunga senza stop = turno nuovo")
    controlla(hook(mem, "tool", 185, soglia=20) == "", "15 min dopo la pausa: zitto")
    # Comando lungo in primo piano (10 min fra due strumenti): stesso turno.
    controlla("25 min" in hook(mem, "tool", 195, soglia=20), "10 min fra due strumenti: stesso turno")
    # Soglia scelta da fuori (TURNO_MINUTI) e soglia sbagliata.
    hook(mem, "stop", 196)
    controlla(hook(mem, "tool", 200, soglia=5) == "", "soglia 5: zitto all'inizio")
    controlla("6 min" in hook(mem, "tool", 206, soglia=5), "soglia 5: avviso a 6 min")
    hook(mem, "stop", 207)
    hook(mem, "tool", 210, soglia="x")
    controlla(hook(mem, "tool", 222, soglia="x") == "" and hook(mem, "tool", 234, soglia="x") == "", "soglia sbagliata = 60")
    # Memoria rotta: niente errore, riparte.
    for f in os.listdir(mem):
        open(os.path.join(mem, f), "w").write("{rotto")
    controlla(hook(mem, "tool", 300, soglia=20) == "", "memoria rotta: riparte zitto")
    controlla(hook(mem, "tool", 310, soglia=20) == "", "memoria rotta: 10 min dopo zitto")
    controlla("21 min" in hook(mem, "tool", 321, soglia=20), "memoria rotta: poi misura")

    # C9 (15/12): prova della riga scritta dal codice a fine turno: solo con l'interruttore, una volta sola.
    def fine_turno(minuto):
        env = dict(os.environ, CLAUDE_PROJECT_DIR=mem, TURNO_TMP=mem, TURNO_ORA=str(1_000_000 + minuto * 60))
        r = subprocess.run([sys.executable, "-I", HOOK, "stop"], input="{}", capture_output=True, text=True, env=env)
        controlla(r.returncode == 0, "fine turno: mai blocca")
        return r.stdout.strip()

    os.makedirs(os.path.join(mem, ".claude"))
    controlla(fine_turno(300) == "", "prova della riga: senza interruttore zitto")
    with open(os.path.join(mem, ".claude", "progetto.json"), "w") as f:
        f.write('{"prova_riga": true}')
    controlla(fine_turno(301) == "", "prova della riga: senza .git zitto (mai una riga a ogni turno)")
    os.makedirs(os.path.join(mem, ".git"))
    controlla("Prova della riga" in json.loads(fine_turno(302))["systemMessage"], "prova della riga: la prima volta la scrive")
    controlla(fine_turno(303) == "", "prova della riga: la seconda volta zitto")
finally:
    shutil.rmtree(mem, ignore_errors=True)

print(f"OK: {ok_n} controlli verdi")
