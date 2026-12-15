#!/usr/bin/env python3
# Prova di tools/registro.py (C10 A1): misura unica, soli numeri. Registro FINTO costruito qui (mai un registro vero
# nel repo: dentro ci sono le parole di Mario). Uso: python3 -I tools/test-registro.py
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
REG = os.path.join(QUI, "registro.py")
SPIA = "SPIAQX7Z"
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", str(extra)[:600])
        sys.exit(1)
    ok_n += 1


def ass(mid, modello, uso, t, strumenti=(), testo=None, n=0):
    c = [{"type": "tool_use", "id": f"tu-{mid}-{n}-{i}", "name": s, "input": inp} for i, (s, inp) in enumerate(strumenti)]
    if testo:
        c.append({"type": "text", "text": testo})
    inp, w1, rd, out = uso
    return {"type": "assistant", "timestamp": t, "uuid": f"a-{mid}-{n}", "message": {
        "id": mid, "model": modello, "content": c, "usage": {
            "input_tokens": inp, "cache_creation_input_tokens": w1, "cache_read_input_tokens": rd, "output_tokens": out,
            "cache_creation": {"ephemeral_1h_input_tokens": w1, "ephemeral_5m_input_tokens": 0}}}}


def mario(testo, t, n):
    return {"type": "user", "timestamp": t, "uuid": f"m-{n}", "origin": {"kind": "human"},
            "message": {"role": "user", "content": testo}}


def esito_strumento(t, n, lungo=0):
    return {"type": "user", "timestamp": t, "uuid": f"r-{n}", "message": {"content": [
        {"type": "tool_result", "tool_use_id": f"x{n}", "content": "ok" + "x" * lungo}]}}


def stop(t, n, errori=()):
    return {"type": "system", "subtype": "stop_hook_summary", "timestamp": t, "uuid": f"s-{n}", "hookErrors": list(errori)}


def finto(base="2026-12-14T09:", rotta=True, pref=""):
    """Registro finto: 2 chiamate della chat (Opus su due righe con lo stesso message.id, Fable), 3 messaggi di Mario,
    una frase-spia, un fine turno respinto e uno accettato, una riga rotta."""
    t = lambda m: f"{base}{m:02d}:00.000Z"
    righe = [
        mario("continua da solo", t(0), pref + "1"),
        ass(pref + "m1", "claude-opus-5-5", (1000, 2000, 10000, 200), t(1), [("Bash", {"command": "python3 -I tools/test-x.py"})], n=0),
        ass(pref + "m1", "claude-opus-5-5", (1000, 2000, 10000, 500), t(1), testo=f"risposta con {SPIA}", n=1),
        esito_strumento(t(2), pref + "1"),
        ass(pref + "m2", "claude-fable-5-2", (100, 0, 50000, 1000), t(3), [("Edit", {"file_path": "docs/DA-FARE.md"})]),
        stop(t(4), pref + "1", ["[command hook 1] blocco"]),
        mario(f"la parola segreta è {SPIA}", t(5), pref + "2"),
        mario("vai avanti con la B24 e poi spiegami il titolo", t(6), pref + "3"),
        stop(t(7), pref + "2"),
    ]
    testo = [json.dumps(r, ensure_ascii=False) for r in righe]
    if rotta:
        testo.insert(3, '{"rotta": ')
    return "\n".join(testo) + "\n"


def progetto_finto(sessioni=("AAA", "AAA", "BBB")):
    p = tempfile.mkdtemp()
    g = ["git", "-C", p, "-c", "user.name=prova", "-c", "user.email=prova@example.invalid"]
    subprocess.run(["git", "init", "-q", p], check=True)
    for i, s in enumerate(sessioni):
        open(os.path.join(p, f"f{i}.txt"), "w").write(str(i))
        subprocess.run(g + ["add", "-A"], check=True)
        subprocess.run(g + ["commit", "-q", "-m", f"passo {i}\n\nClaude-Session: https://claude.ai/code/session_{s}"], check=True)
    return p


def misura(proj, reg, *altro, script=REG, hook=False):
    amb = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
    if hook:
        amb["CLAUDE_PROJECT_DIR"] = proj
    r = subprocess.run([sys.executable, "-I", script, "misura", "--registro", reg, "--progetto", proj, *altro],
                       capture_output=True, text=True, timeout=120, env=amb)
    return r


def file_misura(proj):
    with open(os.path.join(proj, ".git", "misure", "riti.json"), encoding="utf-8") as f:
        return f.read()


PROJ = progetto_finto()
CART = tempfile.mkdtemp()
FINTO = os.path.join(CART, "finto.jsonl")
open(FINTO, "w", encoding="utf-8").write(finto())

r = misura(PROJ, FINTO, "--json")
controlla(r.returncode == 0, "misura sul finto: uscita 0", r.stderr)
J = json.loads(r.stdout)
V = J["voci"]
# 1 · due righe con lo stesso message.id → una chiamata
controlla(V["chiamate_chat"] == 2, "caso 1: stesso message.id su due righe → una chiamata", V)
# 2 · riga rotta → saltata e contata
controlla(V["righe_rotte"] == 1, "caso 2: riga rotta saltata e contata", V)
# 3 · costo fatto a mano (listino del 15/12 per milione: Opus 4 / 20 / scritti 1 ora 8 / letti 0,20; Fable 8 / 40 / letti 0,20)
a_mano = (1000 * 4 + 500 * 20 + 2000 * 8 + 10000 * 0.20) / 1e6 + (100 * 8 + 1000 * 40 + 50000 * 0.20) / 1e6
controlla(round(V["spesa_chat_usd"], 2) == round(a_mano, 2) and abs(V["spesa_chat_usd"] - a_mano) < 1e-6,
          "caso 3: costo del finto = conto a mano al centesimo", (V["spesa_chat_usd"], a_mano))
controlla(V["riti_pct"]["carta"] == round(100 * 0.0508 / a_mano, 1) and V["codice_e_prove_pct"] == round(100 * 0.032 / a_mano, 1),
          "caso 3: classi dei passi (carta e codice) come passi-sonnet", V["classi_pct"])
controlla(V["da_fare_pct"] == V["riti_pct"]["carta"], "caso 3: «Da fare» da solo", V)
controlla(V["fine_turno"]["respinti"] == 1 and V["fine_turno"]["accettati"] == 1, "fine turno: 1 respinto, 1 accettato", V["fine_turno"])
# 4 · frase-spia: mai a schermo né nel file
tab = misura(PROJ, FINTO)
controlla(tab.returncode == 0 and "riti" in tab.stdout, "tabella: uscita 0", tab.stdout + tab.stderr)
controlla(SPIA not in r.stdout and SPIA not in tab.stdout and SPIA not in file_misura(PROJ), "caso 4: frase-spia assente da schermo e file")
# 5 · «vai avanti»: brevi (fino a 6 parole) con una parola-spinta
controlla(V["vai_avanti"] == 1 and V["messaggi_di_mario"] == 3, "caso 5: «continua da solo» conta, la frase di 10 parole no", V)
# 6 · chat diverse che hanno salvato in 7 giorni
controlla(J["chat_diverse_che_hanno_salvato_in_7_giorni"] == 2, "caso 6: 3 commit di 2 sessioni → 2", J["chat_diverse_che_hanno_salvato_in_7_giorni"])
# 7 · registro assente
r7 = misura(PROJ, os.path.join(CART, "manca.jsonl"), "--json")
J7 = json.loads(r7.stdout or "{}")
controlla(r7.returncode == 0 and "registro" in J7 and J7["registro"] is None and J7["voci"] is None, "caso 7: registro assente → null, uscita 0", r7.stdout[:300])
controlla(json.loads(file_misura(PROJ))["registro"] is None, "caso 7: nel file «registro»: null")
# finestra: fuori dalla finestra non si conta niente
rf = json.loads(misura(PROJ, FINTO, "--json", "--da", "2026-12-14T10:00", "--a", "2026-12-14T11:00").stdout)
controlla(rf["voci"]["chiamate_chat"] == 0 and rf["voci"]["vai_avanti"] == 0, "finestra vuota → zero", rf["voci"])
# lanciato da un hook → muto (il file si scrive lo stesso)
rh = misura(PROJ, FINTO, hook=True)
controlla(rh.returncode == 0 and rh.stdout == "", "lanciato da un hook: niente a schermo", rh.stdout)
# 8 · registro da 50 MB sotto 10 secondi
GROSSO = os.path.join(CART, "grosso.jsonl")
with open(GROSSO, "w", encoding="utf-8") as f:
    k = 0
    while f.tell() < 50 * 1024 * 1024:
        g = f"2026-12-{10 + k % 5:02d}T{k // 600 % 24:02d}:"
        riga = finto(g, rotta=False, pref=f"k{k}-").replace('"ok"', '"ok' + "y" * 6000 + '"')
        f.write(riga)
        k += 1
t0 = time.time()
r8 = misura(PROJ, GROSSO, "--json")
dt = time.time() - t0
J8 = json.loads(r8.stdout or "{}")
controlla(r8.returncode == 0 and dt < 10 and J8.get("secondi", 99) < 10, "caso 8: 50 MB sotto 10 secondi", f"{dt:.1f} s")
controlla(J8["voci"]["chiamate_chat"] == 2 * k, "caso 8: tutte le chiamate contate", (J8["voci"]["chiamate_chat"], 2 * k))


# 9 · controprova rossa: una sola tabella dei prezzi. Cambio un prezzo nella COPIA del gemello → cambiano insieme
# registro.py, il gemello e la stima di spreco-token.py (se uno resta fermo, c'è ancora una seconda tabella).
def modulo(percorso, nome):
    s = importlib.util.spec_from_file_location(nome, percorso)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


COPIA = tempfile.mkdtemp()
for rel in (".claude/hooks/spreco-token.py", "tools/gemello-token.py", "tools/registro.py", "tools/cerca-chat.py"):
    os.makedirs(os.path.join(COPIA, os.path.dirname(rel)), exist_ok=True)
    shutil.copy(os.path.join(RADICE, rel), os.path.join(COPIA, rel))
subprocess.run(["git", "init", "-q", COPIA], check=True)
NEGOZIO = tempfile.mkdtemp()
TURNO = os.path.join(CART, "turno.jsonl")
with open(TURNO, "w", encoding="utf-8") as f:
    for v in (mario("ciao", "2026-11-03T09:00:00.000Z", "t1"), ass("h1", "claude-opus-5-5", (100000, 0, 0, 100), "2026-11-03T09:01:00.000Z"),
              mario("fai x", "2026-11-03T09:02:00.000Z", "t2"), ass("h2", "claude-opus-5-5", (100000, 0, 0, 100), "2026-11-03T09:03:00.000Z")):
        f.write(json.dumps(v) + "\n")


def tre(sess):
    reg = json.loads(misura(COPIA, FINTO, "--json", script=os.path.join(COPIA, "tools", "registro.py")).stdout)["voci"]["spesa_chat_usd"]
    gem = modulo(os.path.join(COPIA, "tools", "gemello-token.py"), "gemello_" + sess).costo("claude-opus-5-5", inp=1_000_000)
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=COPIA, CLAUDE_CODE_ACCOUNT_UUID="conto-A", SPRECO_OGGI="2026-11-03",
               SPRECO_NO_GIT="1", SPRECO_STORE=NEGOZIO)
    subprocess.run([sys.executable, "-I", os.path.join(COPIA, ".claude", "hooks", "spreco-token.py"), "fine"],
                   input=json.dumps({"session_id": sess, "transcript_path": TURNO}), capture_output=True, text=True, timeout=30, env=amb)
    with open(os.path.join(COPIA, ".git", "consumo", f"2026-11-03-{sess}.json"), encoding="utf-8") as f:
        hook = json.load(f).get("costo")
    return reg, gem, hook


prima = tre("n1")
gem_file = os.path.join(COPIA, "tools", "gemello-token.py")
testo = open(gem_file, encoding="utf-8").read()
controlla("'claude-opus-5-5': (4.0," in testo, "caso 9: prezzo di Opus trovato nella copia del gemello")
open(gem_file, "w", encoding="utf-8").write(testo.replace("'claude-opus-5-5': (4.0,", "'claude-opus-5-5': (40.0,"))
dopo = tre("n2")
controlla(all(x is not None for x in prima + dopo), "caso 9: i tre costi ci sono", (prima, dopo))
controlla(dopo[0] > prima[0] and dopo[1] > prima[1] and dopo[2] > prima[2],
          "caso 9: prezzo cambiato nel gemello → cambiano registro.py, gemello e spreco-token.py", (prima, dopo))

# A2 · blocchi per hook e costo del rifare
LUNGO = "\n".join(f"riga {i} del resoconto, con qualche parola in più per farla lunga" for i in range(12))


def blocchi_json(righe):
    p = os.path.join(CART, "blocchi.jsonl")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps(r, ensure_ascii=False) for r in righe) + "\n")
    r = subprocess.run([sys.executable, "-I", REG, "blocchi", "--json", "--registro", p, "--progetto", PROJ],
                       capture_output=True, text=True, timeout=60, env={k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"})
    controlla(r.returncode == 0, "blocchi: uscita 0", r.stderr)
    return json.loads(r.stdout)


T = lambda m: f"2026-12-14T10:{m:02d}:00.000Z"
U = (100, 0, 1000, 50)
V = lambda k: (100, 0, 1000 + 1000 * k, 50)  # il contesto cresce a ogni chiamata, come nei registri veri
testa = [mario("fai x", T(0), "b1"), ass("p1", "claude-opus-5-5", U, T(1), testo=LUNGO), stop(T(2), "b1", ["[command hook 1] x"])]
B1 = blocchi_json(testa + [ass("c1", "claude-opus-5-5", V(1), T(3), [("Bash", {"command": "ls"})]), esito_strumento(T(4), "b1"),
                           ass("c2", "claude-opus-5-5", V(2), T(5), [("Bash", {"command": "ls"})]), esito_strumento(T(6), "b2"),
                           ass("c3", "claude-opus-5-5", V(3), T(7), testo=LUNGO + "\nuna riga in più"), stop(T(8), "b2")])
h = B1["fine_turno"].get("hook 1") or {}
controlla(B1["totale"]["fine_turno_respinti"] == 1 and h.get("volte") == 1 and h.get("chiamate_dopo") == 3,
          "A2 caso 1: un blocco seguito da 3 chiamate → 1 blocco, 3 chiamate", B1)
controlla(abs(h.get("spesa_dopo_usd", 0) - sum((100 * 4 + 50 * 20 + (1000 + 1000 * k) * 0.20) / 1e6 for k in (1, 2, 3))) < 1e-6, "A2: costo del rifare = 3 chiamate", h)
controlla(h.get("riscritture_quasi_uguali") == 1, "A2 caso 2: rifatto con una riga in più → 1 riscrittura quasi uguale", h)
B2 = blocchi_json(testa + [ass("c4", "claude-opus-5-5", V(1), T(3), testo="Tutt'altro messaggio, scritto da capo."), stop(T(4), "b2")])
controlla(B2["fine_turno"]["hook 1"]["riscritture_quasi_uguali"] == 0, "A2 caso 3: rifatto da capo → 0", B2)
negato = {"type": "user", "timestamp": T(4), "uuid": "n1", "permissionDecision": {"reasonCode": "hook:PreToolUse", "decision": "reject"},
          "message": {"content": [{"type": "tool_result", "tool_use_id": "tu-c5-0-0", "is_error": True,
                                   "content": "PreToolUse:Bash hook error: Guardia: comando vietato"}]}}
B3 = blocchi_json([mario("fai y", T(0), "b3"), ass("c5", "claude-opus-5-5", V(1), T(3), [("Bash", {"command": "rm x"})]), negato,
                   ass("c6", "claude-opus-5-5", V(2), T(5), [("Bash", {"command": "ls"})]), esito_strumento(T(6), "b3"),
                   ass("c7", "claude-opus-5-5", V(3), T(7), testo="fatto"), stop(T(8), "b3")])
controlla(B3["strumenti"].get("guardia", {}).get("volte") == 1 and B3["totale"]["fine_turno_respinti"] == 0 and not B3["fine_turno"],
          "A2 caso 4: strumento negato dalla guardia → «guardia», a parte dai fine turno", B3)
print(f"ok {ok_n} controlli · ERRORI: 0")
