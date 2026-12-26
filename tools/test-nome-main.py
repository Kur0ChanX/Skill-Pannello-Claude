#!/usr/bin/env python3
# Prova del nome «Main» (B378, Mario 21/12: la chat capo di ogni progetto si chiama «Main», prima «Principale»): i due nomi
# sono la stessa catena, così un progetto non perde versione «r<N>», domande aperte e storia. Uso: python3 -I tools/test-nome-main.py
import json, os, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks")
SID = "S9ABCDEFGHIJKL"
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def progetto(nome_in_tabella, contatore):
    p = tempfile.mkdtemp(prefix="main-")
    subprocess.run(["git", "init", "-q", p], check=True)
    os.makedirs(os.path.join(p, "docs"))
    os.makedirs(os.path.join(p, ".claude", "riassunti"))
    with open(os.path.join(p, "docs", "CHI-FA-COSA.md"), "w", encoding="utf-8") as f:
        f.write("## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n|---|---|---|---|---|---|\n"
                f"| {nome_in_tabella} | cerchi | 🟢 🟡 🔴 ⚫ | r7 | `session_{SID}` | — |\n| Dov'è | quadrati | 🟩 🟨 🟥 ⬛ | r3 | `session_altra000000` | — |\n")
    with open(os.path.join(p, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n- 20/12 · 🟡 Principale r6 · 📮 B5 · ❓ il colore dei pulsanti: 1 · Blu · 2 · Rosso\n"
                "- 21/12 · 🟩 Dov'è r3 · 📮 B6 · ❓ la foto del pacco: 1 · Sì · 2 · No\n\n## 1. Altro\n")
    with open(os.path.join(p, ".claude", "riassunti", contatore), "w", encoding="utf-8") as f:
        json.dump({"r": 7, "prossima": None, "sessioni": {SID: {"base": 5, "r": 7}}}, f)
    return p


def ambiente(p):
    return dict(os.environ, CLAUDE_PROJECT_DIR=p, CLAUDE_CODE_REMOTE_SESSION_ID="cse_" + SID)


def titolo(p, t, strumento="set_session_title"):
    dati = {"tool_name": "mcp__claude-code-remote__" + strumento, "tool_input": {"title": t, "session_id": "session_" + SID}, "cwd": p}
    return subprocess.run([sys.executable, "-I", os.path.join(HOOK, "titolo-forma.py")], input=json.dumps(dati), capture_output=True,
                          text=True, timeout=30, env=ambiente(p)).stdout


def dentro(p, file, codice):
    testa = ("import importlib.util as u, sys; s = u.spec_from_file_location('m', sys.argv[1]); m = u.module_from_spec(s); "
             "s.loader.exec_module(m); ")
    r = subprocess.run([sys.executable, "-I", "-c", testa + codice, os.path.join(HOOK, file)], capture_output=True, text=True, timeout=30,
                       env=ambiente(p), cwd=p)
    return (r.stdout + r.stderr[-300:]).strip()


# un progetto che riceve il kit: tabella e contatore hanno ancora «Principale»
P = progetto("Principale", "Principale.json")
out = titolo(P, "🟢 🧪 Main r7 · colori")
controlla('"deny"' not in out, "«Main» coi cerchi e la versione che aveva «Principale»: passa", out)
out = titolo(P, "🟢 🧪 Principale r7 · colori")
controlla('"deny"' in out and "Main r7" in out and "Catene" in out, "«Principale» nella mia chat: fermato, dice il titolo giusto e la riga da cambiare", out)
out = titolo(P, "🟢 🧪 Main r1 · colori")
controlla('"deny"' in out and "Main r7" in out, "la versione non riparte da 1", out)
out = titolo(P, "🟩 🧪 Main r7 · colori")
controlla('"deny"' not in out and "🧪 🟢 Main r7 · colori" in out, "la forma è del progetto: la gira l'hook (Mario 22/12)", out)
out = titolo(P, "🟢 🧪 Main r7 ❓1 · colori")
controlla('"deny"' not in out, "col segno delle domande passa", out)
out = dentro(P, "titolo-giallo.py", "r = m.righe_aspetta(sys.argv[1] and '.'); print(m.segno_domande('🟡 🧪 Main r7 · colori', r, progetto='.'))")
controlla(out == "🟡 🧪 Main r7 ❓1 · colori", "la domanda aperta fatta da «Principale r6» resta di questa chat", out)
out = subprocess.run([sys.executable, "-I", os.path.join(HOOK, "avvio-check.py"), "--aspettano", "🟢 🧪 Main r7 · colori"], cwd=P,
                     capture_output=True, text=True, timeout=30, env=ambiente(P)).stdout.split("\n")
out = [r for r in out if r.startswith("- ")]
controlla(len(out) == 2 and "colore dei pulsanti" in out[0] and "Dov'è" in out[1], "«Aspettano te»: prima le righe della mia catena, anche col nome vecchio", out)
out = dentro(P, "ponte-riassunto.py", "print(m.catena([]), m.versione_r(m.catena([]), 3), m.catena_vera('Main')[1], m.catena_vera('principale')[1])")
controlla(out == f"Main (8, '.claude/riassunti/Main.json') ['{SID[:12]}'] ['{SID[:12]}']",
          "riassunto dopo: la versione sale da 7 a 8 nel file nuovo, e la chat si ritrova con tutti e due i nomi", out)
out = titolo(P, "🟢 🧪 Main r8 · colori")
controlla('"deny"' not in out, "… e il titolo dopo è Main r8", out)

# progetto già passato a «Main»
N = progetto("Main", "Main.json")
controlla('"deny"' not in titolo(N, "🟢 🧪 Main r7 · colori"), "tabella e contatore già «Main»: passa")
out = subprocess.run([sys.executable, "-I", os.path.join(HOOK, "avvio-check.py"), "--aspettano", "Main"], cwd=N, capture_output=True,
                     text=True, timeout=30, env=ambiente(N)).stdout.split("\n")
out = [r for r in out if r.startswith("- ")]
controlla(len(out) == 2 and "colore dei pulsanti" in out[0], "… le righe vecchie «Principale» restano sue", out)
print(f"OK nome Main: {ok_n} controlli")
