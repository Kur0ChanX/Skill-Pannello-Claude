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
for rel in (".claude/hooks/spreco-token.py", ".claude/hooks/messaggio.py", ".claude/hooks/mittente.py", ".claude/hooks/titoli.py", "tools/gemello-token.py", "tools/registro.py", "tools/cerca-chat.py"):
    os.makedirs(os.path.join(COPIA, os.path.dirname(rel)), exist_ok=True)
    shutil.copy(os.path.join(RADICE, rel), os.path.join(COPIA, rel))
subprocess.run(["git", "init", "-q", COPIA], check=True)
TURNO = os.path.join(CART, "turno.jsonl")
with open(TURNO, "w", encoding="utf-8") as f:
    for v in (mario("ciao", "2026-11-03T09:00:00.000Z", "t1"), ass("h1", "claude-opus-5-5", (100000, 0, 0, 100), "2026-11-03T09:01:00.000Z"),
              mario("fai x", "2026-11-03T09:02:00.000Z", "t2"), ass("h2", "claude-opus-5-5", (100000, 0, 0, 100), "2026-11-03T09:03:00.000Z")):
        f.write(json.dumps(v) + "\n")


def tre(sess):
    reg = json.loads(misura(COPIA, FINTO, "--json", script=os.path.join(COPIA, "tools", "registro.py")).stdout)["voci"]["spesa_chat_usd"]
    gem = modulo(os.path.join(COPIA, "tools", "gemello-token.py"), "gemello_" + sess).costo("claude-opus-5-5", inp=1_000_000)
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=COPIA, CLAUDE_CODE_ACCOUNT_UUID="conto-A", SPRECO_OGGI="2026-11-03",
               SPRECO_NO_GIT="1")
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


def blocchi_json(righe, progetto=None):
    p = os.path.join(CART, "blocchi.jsonl")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps(r, ensure_ascii=False) for r in righe) + "\n")
    r = subprocess.run([sys.executable, "-I", REG, "blocchi", "--json", "--registro", p, "--progetto", progetto or PROJ],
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

# E73 (22/12): un motore nuovo senza prezzo non ferma le misure: costo 0, contato a parte e detto
IGNOTO = os.path.join(CART, "ignoto.jsonl")
with open(IGNOTO, "w", encoding="utf-8") as f:
    f.write("\n".join(json.dumps(r, ensure_ascii=False) for r in testa + [
        ass("e1", "claude-ignoto-9", V(1), T(3), [("Bash", {"command": "ls"})]), esito_strumento(T(4), "e1"),
        ass("e2", "claude-opus-5-5", V(2), T(5), testo="fatto"), stop(T(6), "e2")]) + "\n")
for quale, altro in (("blocchi", []), ("bolletta", ["--giorno", "2026-12-14"])):
    r = subprocess.run([sys.executable, "-I", REG, quale, *altro, "--registro", IGNOTO, "--progetto", PROJ], capture_output=True,
                       text=True, timeout=60, env={k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"})
    controlla(r.returncode == 0 and "claude-ignoto-9" in r.stdout and "costo 0" in r.stdout and "PREZZI" in r.stdout,
              f"E73: {quale} con un motore senza prezzo va avanti e lo dice", r.stdout + r.stderr[-300:])
    r = subprocess.run([sys.executable, "-I", REG, quale, *altro, "--json", "--registro", IGNOTO, "--progetto", PROJ], capture_output=True,
                       text=True, timeout=60, env={k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"})
    controlla(r.returncode == 0 and json.loads(r.stdout).get("senza_prezzo") == {"claude-ignoto-9": 1}, f"E73: {quale} --json lo conta", r.stdout[:300])

# B5b · nomi dei fine turno respinti: la lista di QUEL momento (`hookCount`), il controllo della piattaforma, i senza numero
PROJ16 = os.path.join(CART, "proj16")
os.makedirs(os.path.join(PROJ16, ".claude"), exist_ok=True)
NOMI16 = [f"h{i:02d}.py" for i in range(1, 16)] + ["da-solo.py"]
with open(os.path.join(PROJ16, ".claude", "settings.json"), "w", encoding="utf-8") as f:
    json.dump({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": f"python3 .claude/hooks/{n}"} for n in NOMI16]}]}}, f)


def nomi_blocco(errore, voci):
    """I nomi che `blocchi` dà a UN fine turno respinto con quell'errore, in un progetto con 16 hook di fine turno."""
    respinto = stop(T(2), "n1", [errore])
    respinto["hookCount"] = voci
    b = blocchi_json([mario("fai z", T(0), "n1"), ass("q1", "claude-opus-5-5", U, T(1), testo="fatto"), respinto,
                      ass("q2", "claude-opus-5-5", V(1), T(3), testo="rifatto"), stop(T(4), "n2")], PROJ16)
    return sorted(b["fine_turno"])


controlla(nomi_blocco("[command hook 16]: There are uncommitted changes in the repository.", 16) == ["piattaforma"],
          "B5b caso 1: l'ultimo della lista di allora col messaggio della piattaforma → «piattaforma», non il 16º nome di oggi")
controlla(nomi_blocco("[command hook 17]: un testo qualunque", 17) == ["piattaforma"],
          "B5b caso 2: numero oltre i nomi di oggi e ultimo della lista → «piattaforma»")
controlla(nomi_blocco("[command hook 16]: Manca la sveglia", 17) == ["da-solo.py"], "B5b caso 3: numero 16 su 17 voci → il 16º nome")
controlla(nomi_blocco("[command hook 16]: Manca la sveglia", 16) == ["da-solo.py"],
          "B5b caso 4: ultimo della lista ma messaggio in italiano → il 16º nome (sessione senza il controllo della piattaforma)")
controlla(nomi_blocco("Modo «da solo» acceso fino alle 21:59: prima la sveglia", 17) == ["da-solo.py"]
          and nomi_blocco("Un altro messaggio senza numero", 17) == ["senza numero"],
          "B5b caso 5: senza numero → il nome scritto in SENZA_NUMERO, sennò «senza numero»")
# C19 G6 (22/12): tolto un hook dalla lista, i numeri di prima slittavano e 120 fermate su 155 prendevano il nome di un altro
os.makedirs(os.path.join(PROJ16, ".claude", "hooks"), exist_ok=True)
for _n, _t in (("h03.py", "print('Notifica non letta (in coda dalle ' + ora)"), ("h05.py", "print(f'GIRI FERMI (C476): {x}')"),
               ("h06.py", "print('Foto da mandare a Mario, subito: ' + a)"), ("h07.py", "print('Foto da mandare a Mario, dopo: ' + b)")):
    with open(os.path.join(PROJ16, ".claude", "hooks", _n), "w", encoding="utf-8") as f:
        f.write(_t)
controlla(nomi_blocco("[command hook 9]: Notifica non letta (in coda dalle 21:10): leggila", 17) == ["h03.py"],
          "G6 caso 1: il numero dice h09, il testo è di h03 → h03")
controlla(nomi_blocco("[command hook 9]: GIRI FERMI (C476): pubblica-kit", 17) == ["h05.py"], "G6 caso 2: testo dentro una f-string")
controlla(nomi_blocco("[command hook 7]: Foto da mandare a Mario, subito: x", 17) == ["h06.py"], "G6 caso 3: due controlli con lo stesso inizio → decide il pezzo più lungo")
controlla(nomi_blocco("[command hook 9]: testo di un controllo che non c'è più", 17) == ["h09.py"], "G6 caso 4: testo sconosciuto → il numero, come prima")
sys.path.insert(0, QUI)
_s = importlib.util.spec_from_file_location("registro_b5b", REG)
_R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_R)
controlla(bool(_R.SENZA_NUMERO), "B5b caso 6: la tabella SENZA_NUMERO c'è")
for _inizio, _hook in _R.SENZA_NUMERO.items():
    with open(os.path.join(RADICE, ".claude", "hooks", _hook), encoding="utf-8") as f:
        controlla(_inizio in f.read(), f"B5b caso 6: l'inizio «{_inizio}» si ritrova in {_hook}")
# B5b · strumenti negati: «fino al riuso» = dal blocco alla chiamata che usa di nuovo lo stesso strumento, compresa
LEGGE = lambda mid, k, m: [ass(mid, "claude-opus-5-5", V(k), T(m), [("Read", {"file_path": "a"})]), esito_strumento(T(m + 1), mid)]
B7 = blocchi_json([mario("fai y", T(0), "b7"), ass("c5", "claude-opus-5-5", V(1), T(3), [("Bash", {"command": "rm x"})]), negato,
                   ass("d1", "claude-opus-5-5", V(2), T(5), [("Bash", {"command": "ls"})]), esito_strumento(T(6), "d1")]
                  + LEGGE("d2", 3, 7) + LEGGE("d3", 4, 9) + LEGGE("d4", 5, 11) + LEGGE("d5", 6, 13)
                  + [ass("d6", "claude-opus-5-5", V(7), T(15), testo="fatto"), stop(T(16), "b7")])
g7 = B7["strumenti"].get("guardia", {})
controlla(g7.get("chiamate_dopo") == 6 and g7.get("chiamate_riuso") == 1,
          "B5b caso 7: negato, riusato alla chiamata dopo, poi altre 5 → «chiamate dopo» 6 e «fino al riuso» 1", g7)
controlla(abs(g7.get("spesa_riuso_usd", -1) - (100 * 4 + 50 * 20 + 3000 * 0.20) / 1e6) < 1e-6,
          "B5b caso 7: la spesa «fino al riuso» è quella della sola chiamata che riusa lo strumento", g7)
B8 = blocchi_json([mario("fai y", T(0), "b8"), ass("c5", "claude-opus-5-5", V(1), T(3), [("Bash", {"command": "rm x"})]), negato]
                  + LEGGE("e1", 2, 5) + [ass("e2", "claude-opus-5-5", V(3), T(7), testo="fatto"), stop(T(8), "b8")])
g8 = B8["strumenti"].get("guardia", {})
controlla(g8.get("chiamate_dopo") == 2 and g8.get("chiamate_riuso") == 0 and g8.get("spesa_riuso_usd") == 0,
          "B5b caso 8: negato e mai più usato → «fino al riuso» 0", g8)
# caso 9 · due Bash nello stesso messaggio: la riga del secondo è scritta DOPO il rifiuto del primo (nel registro vero
# capita a 5 negati su 23). Quel messaggio era già pagato: non è «dopo» e il suo secondo Bash non è un riuso.
B9 = blocchi_json([mario("fai y", T(0), "b9"), ass("c5", "claude-opus-5-5", V(1), T(3), [("Bash", {"command": "rm x"})]), negato,
                   ass("c5", "claude-opus-5-5", V(1), T(4), [("Bash", {"command": "ls"})], n=1), esito_strumento(T(5), "c5")]
                  + LEGGE("f1", 2, 6) + [ass("f2", "claude-opus-5-5", V(3), T(8), [("Bash", {"command": "ls"})]), esito_strumento(T(9), "f2"),
                                         ass("f3", "claude-opus-5-5", V(4), T(10), testo="fatto"), stop(T(11), "b9")])
g9 = B9["strumenti"].get("guardia", {})
controlla(g9.get("chiamate_dopo") == 3 and g9.get("chiamate_riuso") == 2,
          "B5b caso 9: l'altro Bash dello stesso messaggio non è un riuso → «chiamate dopo» 3 e «fino al riuso» 2", g9)
controlla(abs(g9.get("spesa_riuso_usd", -1) - sum((100 * 4 + 50 * 20 + (1000 + 1000 * k) * 0.20) / 1e6 for k in (2, 3))) < 1e-6,
          "B5b caso 9: la spesa «fino al riuso» non ha il messaggio della chiamata negata", g9)
t7, t1 = _R.tabella_blocchi(B7).split("\n"), _R.tabella_blocchi(B1).split("\n")
controlla("fino al riuso" in t7[1] and t7[2].endswith("· 1.0 · 0.002") and t1[2].endswith("· —"),
          "B5b: nella tabella la colonna «fino al riuso» (numeri per gli strumenti, «—» per i fine turno)", t7[1:3] + t1[2:3])

# A3 · bolletta del giorno (P2b): 4 giorni italiani (10-13/12), l'11 senza chiamate; un aiutante «analista» il 12
D = lambda g, hh, mm: f"2026-12-{g:02d}T{hh:02d}:{mm:02d}:00.000Z"
O = "claude-opus-5-5"


def assf(mid, uso, t, strumenti=(), testo=None):
    r = ass(mid, "claude-fable-5-2", uso, t, strumenti, testo)
    r["effort"] = "max"
    return r


chat_b = [mario(f"fai x {SPIA}", D(10, 9, 0), "g1"), ass("g1", O, (100, 0, 1000, 50), D(10, 9, 1), [("Bash", {"command": "ls"})]),
          esito_strumento(D(10, 9, 2), "g1"), ass("g2", O, (100, 0, 2000, 50), D(10, 9, 2), testo="ecco"),
          stop(D(10, 9, 3), "g1", ["[command hook 1] x"]), ass("g3", O, (100, 0, 3000, 50), D(10, 9, 4), testo="ecco di nuovo"),
          stop(D(10, 9, 5), "g2"), mario("altro", D(10, 10, 30), "g2"),
          ass("g4", O, (100, 5000, 0, 50), D(10, 10, 31), testo="ok"), stop(D(10, 10, 32), "g3"),       # a freddo: 87 minuti
          {"type": "system", "subtype": "compact_boundary", "timestamp": D(10, 10, 40), "uuid": "cb1",
           "compactMetadata": {"preTokens": 300000, "postTokens": 2000, "durationMs": 40000, "trigger": "auto"}},
          ass("g5", O, (100, 900, 1000, 50), D(10, 10, 41), testo="riparto"), stop(D(10, 10, 42), "g4"),  # base 2000
          mario("fai y", D(12, 9, 0), "g3"), assf("g6", (100, 160000, 0, 50), D(12, 9, 1), [("Bash", {"command": "ls"})]),
          esito_strumento(D(12, 9, 1), "g6")]
for k in range(8):                                   # una serie meccanica da 8 sopra i 150k, su Fable a «max»
    chat_b += [assf(f"g{7 + k}", (100, 0, 161000 + 1000 * k, 50), D(12, 9, 2 + k), [("Read", {"file_path": "x"})]),
               esito_strumento(D(12, 9, 2 + k), f"g{7 + k}")]
chat_b += [ass("g15", O, (100, 0, 170000, 50), D(12, 9, 20), testo="fatto"), stop(D(12, 9, 21), "g5"),
           mario("vai", D(13, 9, 0), "g4"),
           {"type": "attachment", "timestamp": D(13, 9, 1), "uuid": "q1",
            "attachment": {"type": "queued_command", "prompt": "vai anche qui", "origin": {"kind": "human"}}},
           mario("vai anche qui", D(13, 9, 2), "g5"),                        # stesso testo in coda e in riga: uno solo
           ass("g16", O, (100, 0, 4000, 50), D(13, 9, 3), testo="ok"), stop(D(13, 9, 4), "g6")]
BOL = os.path.join(CART, "bolletta.jsonl")
with open(BOL, "w", encoding="utf-8") as f:
    f.write("\n".join(json.dumps(r, ensure_ascii=False) for r in chat_b) + "\n")
os.makedirs(os.path.join(CART, "bolletta", "subagents"), exist_ok=True)
with open(os.path.join(CART, "bolletta", "subagents", "agent-t1.jsonl"), "w", encoding="utf-8") as f:
    f.write("\n".join(json.dumps(ass(f"h{k}", O, (100, 0, 1000 * k, 50), D(12, 9, 10 + k), testo="rapporto")) for k in (1, 2, 3)) + "\n")
with open(os.path.join(CART, "bolletta", "subagents", "agent-t1.meta.json"), "w", encoding="utf-8") as f:
    json.dump({"agentType": "analista"}, f)


def bolletta_run(*altro, hook=False):
    amb = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
    if hook:
        amb["CLAUDE_PROJECT_DIR"] = PROJ
    return subprocess.run([sys.executable, "-I", REG, "bolletta", "--registro", BOL, "--progetto", PROJ, *altro],
                          capture_output=True, text=True, timeout=60, env=amb)


rb = bolletta_run("--giorno", "2026-12-10:2026-12-13", "--json")
controlla(rb.returncode == 0, "A3: bolletta, uscita 0", rb.stderr[-600:])
B = json.loads(rb.stdout)
GG, PG, TT = B["giorni"], B["per_giorno"], B["totale"]
controlla(GG == ["2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13"], "A3: 4 giorni italiani", GG)
# 1 · somma dei giorni = totale
voci = {"chiamate della chat": lambda v: v["totale"]["chat"]["chiamate"], "$ della chat": lambda v: v["totale"]["chat"]["usd"],
        "chiamate degli aiutanti": lambda v: v["totale"]["aiutanti"]["chiamate"], "$ degli aiutanti": lambda v: v["totale"]["aiutanti"]["usd"],
        "serie": lambda v: v["serie"]["serie"], "chiamate in serie": lambda v: v["serie"]["chiamate"], "$ in serie": lambda v: v["serie"]["usd"],
        "Fable a «max»": lambda v: v["fable"].get("max", {}).get("chiamate", 0), "blocchi": lambda v: v["blocchi"]["blocchi"],
        "ripartenze a freddo": lambda v: v["freddo"]["ripartenze"], "token riscritti": lambda v: v["freddo"]["token_riscritti"],
        "turni": lambda v: v["blocchi"]["turni"]}
for nome, f in voci.items():
    s = sum(f(PG[g]) for g in GG)
    controlla(math.isclose(s, f(TT), rel_tol=1e-9, abs_tol=1e-12), f"A3 caso 1: somma dei giorni = totale ({nome})", (s, f(TT)))
controlla((TT["serie"]["serie"], TT["serie"]["chiamate"], TT["fable"]["max"]["chiamate"], TT["freddo"]["ripartenze"],
           TT["freddo"]["token_riscritti"], TT["blocchi"]["blocchi"], TT["base"]["mediana"]) == (1, 8, 9, 3, 165000, 1, 2000),
          "A3: serie 1 da 8, Fable a «max» 9, a freddo 3 e 165.000 token, 1 blocco, base 2.000", TT)
controlla(TT["aiutanti"]["analista"]["aiutanti"] == 1 and TT["aiutanti"]["analista"]["passi_mediana"] == 3, "A3: 1 analista da 3 passi", TT["aiutanti"])
# 2 · chat + aiutanti = gemello entro lo 0,1 % (e gli aiutanti pesano: senza di loro sarebbe rosso)
GT = modulo(os.path.join(QUI, "gemello-token.py"), "gemello_a3")
gem = sum(e["costo"] for e in GT.carica(BOL)["chiamate"])
tot = TT["totale"]["chat"]["usd"] + TT["totale"]["aiutanti"]["usd"]
controlla(abs(tot - gem) <= 0.001 * gem and TT["totale"]["aiutanti"]["usd"] > 0.001 * gem,
          "A3 caso 2: chat + aiutanti = gemello entro lo 0,1 %", (tot, gem, TT["totale"]["aiutanti"]["usd"]))
# 3 · giorno senza chiamate → riga vuota, uscita 0
piene = [r["leva"] for r in B["righe"] if r["giorni"]["2026-12-11"] != "—"]
controlla(not piene and PG["2026-12-11"]["totale"]["chat"]["chiamate"] == 0, "A3 caso 3: l'11/12 senza chiamate → riga vuota", piene)
r3 = bolletta_run("--giorno", "2026-12-20")
controlla(r3.returncode == 0 and "nessuna chiamata nella finestra" in r3.stdout, "A3 caso 3: finestra senza chiamate → uscita 0", r3.stdout[-400:] + r3.stderr[-400:])
# 4 · leva con meno di 3 giorni di dati (o 3 casi) → «troppo presto»; con 3 giorni no
ver = {r["leva"]: r["verdetto"] for r in B["righe"]}
chiave = lambda pezzo: next(k for k in ver if pezzo in k)
controlla(ver[chiave("«max»")] == ver[chiave("«analista»")] == ver[chiave("base")] == "troppo presto",
          "A3 caso 4: Fable e analista in 1 giorno, base con 1 riassunto → «troppo presto»", ver)
controlla(ver[chiave("ripartenze")] == ver[chiave("blocchi di fine turno")] == "senza «prima»", "A3 caso 4, controprova: 3 giorni con dati → un verdetto", ver)
# «riuscita» solo se il numero scende: lo stesso periodo come «prima» non lo è mai
r5 = json.loads(bolletta_run("--giorno", "2026-12-10:2026-12-13", "--prima", "2026-12-10:2026-12-13", "--json").stdout)
controlla({r["leva"]: r["verdetto"] for r in r5["righe"]}[chiave("ripartenze")] == "non riuscita", "A3: stesso periodo come «prima» → «non riuscita»", r5["righe"])
# turni = messaggi di Mario della misura (stesse regole di cerca-chat, coda compresa)
rm = json.loads(misura(PROJ, BOL, "--json").stdout)
controlla(rm["voci"]["messaggi_di_mario"] == TT["blocchi"]["turni"] == 5, "A3: turni = messaggi di Mario della misura", (rm["voci"]["messaggi_di_mario"], TT["blocchi"]["turni"]))
# soli numeri: la frase-spia non esce; da un hook è muta; giorno italiano con l'ora legale
rt = bolletta_run("--giorno", "2026-12-10:2026-12-13")
controlla(rt.returncode == 0 and "Bolletta" in rt.stdout and SPIA not in rt.stdout and SPIA not in rb.stdout, "A3: frase-spia assente dalla bolletta", rt.stdout[:300])
rk = bolletta_run("--giorno", "2026-12-10:2026-12-13", hook=True)
controlla(rk.returncode == 0 and rk.stdout == "", "A3: lanciata da un hook, muta", rk.stdout[:200])
RG = modulo(REG, "registro_a3")
controlla((RG.giorno_it("2026-12-14T23:30:00.000Z"), RG.giorno_it("2026-07-01T22:30:00Z"), RG.giorno_it("2026-07-01T21:30:00Z"),
           RG.inizio_giorno("2026-12-12"), RG.inizio_giorno("2026-07-02")) ==
          ("2026-12-15", "2026-07-02", "2026-07-01", "2026-12-11T23:00:00.000Z", "2026-07-01T22:00:00.000Z"), "A3: giorno italiano e ora legale")

# A3b · verdetto onesto: per caso (non per giorno di calendario) e diviso per motore
# 1 · il «dopo» è lo stesso periodo del «prima» più un giorno vuoto (il 14/12): nessuna leva è scesa davvero
r6 = json.loads(bolletta_run("--giorno", "2026-12-10:2026-12-14", "--prima", "2026-12-10:2026-12-13", "--json").stdout)
v6 = {r["leva"]: r["verdetto"] for r in r6["righe"]}
controlla(len(r6["giorni"]) == 5 and v6[chiave("ripartenze")] == "non riuscita",
          "A3b caso 1: un giorno vuoto in più non fa una «riuscita»", (r6["giorni"], v6[chiave("ripartenze")]))
controlla(all("per_caso" in r and "per_giorno" not in r for r in r6["righe"]), "A3b: il segno della riga si chiama `per_caso`", r6["righe"][:1])
# Finto con tre periodi di 3 giorni, un turno al giorno: 1-3/12 Opus con 2 chiamate a turno · 5-7/12 Fable con 2 ·
# 9-11/12 Opus con 3. La prima chiamata di ogni giorno riparte a freddo e riscrive `riscritti` token.
opus = lambda mid, uso, t, strumenti=(), testo=None: ass(mid, O, uso, t, strumenti, testo)


def periodo(giorni, fa, per_turno, riscritti, pref):
    righe = []
    for g in giorni:
        righe.append(mario(f"turno del {g}", D(g, 9, 0), f"{pref}{g}"))
        for k in range(per_turno):
            ultimo = k == per_turno - 1
            righe.append(fa(f"{pref}{g}-{k}", (100, riscritti if k == 0 else 0, 0, 5000), D(g, 9, 1 + k),
                            () if ultimo else [("Bash", {"command": "ls"})], "fatto" if ultimo else None))
            if not ultimo:
                righe.append(esito_strumento(D(g, 9, 1 + k), f"{pref}{g}-{k}"))
        righe.append(stop(D(g, 9, 30), f"{pref}{g}"))
    return righe


DUE = os.path.join(CART, "periodi.jsonl")
with open(DUE, "w", encoding="utf-8") as f:
    f.write("\n".join(json.dumps(r, ensure_ascii=False) for r in periodo((1, 2, 3), opus, 2, 10000, "p") +
                      periodo((5, 6, 7), assf, 2, 1000, "q") + periodo((9, 10, 11), opus, 3, 1000, "s")) + "\n")


def periodi_run(giorno, prima=None):
    r = subprocess.run([sys.executable, "-I", REG, "bolletta", "--registro", DUE, "--progetto", PROJ, "--giorno", giorno,
                        *(["--prima", prima] if prima else []), "--json"], capture_output=True, text=True, timeout=60,
                       env={k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"})
    controlla(r.returncode == 0, f"A3b: bolletta {giorno}, uscita 0", r.stderr[-600:])
    b = json.loads(r.stdout)
    return b, next(x["verdetto"] for x in b["righe"] if "ripartenze" in x["leva"])


PRIMA, FAB, TRE = "2026-12-01:2026-12-03", "2026-12-05:2026-12-07", "2026-12-09:2026-12-11"
bp, _ = periodi_run(PRIMA)
# 2 · stesse chiamate per turno, Fable al posto di Opus, la leva scende → «riuscita» (i $ per turno salgono solo per il motore)
b2, v2 = periodi_run(FAB, PRIMA)
controlla(v2 == "riuscita", "A3b caso 2: Fable al posto di Opus, stesse chiamate per turno, leva scesa → «riuscita»", v2)
tp, t2 = bp["totale"]["totale"], b2["totale"]["totale"]
controlla(tp["chiamate_per_turno_chat"] == t2["chiamate_per_turno_chat"] == 2.0 and t2["usd_per_turno_chat"] > tp["usd_per_turno_chat"]
          and b2["prima"]["costo_non_sale"] is True and not set(tp["per_motore"]) & set(t2["per_motore"]),
          "A3b caso 2: 2 chiamate per turno prima e dopo, $ per turno più alti, nessun motore in comune", (tp, t2))
# 3 · più chiamate per turno → «non riuscita», anche con la leva scesa e il costo a chiamata sceso
b3, v3 = periodi_run(TRE, PRIMA)
t3 = b3["totale"]["totale"]
controlla(v3 == "non riuscita" and b3["prima"]["costo_non_sale"] is False, "A3b caso 3: più chiamate per turno → «non riuscita»", v3)
controlla(t3["chiamate_per_turno_chat"] == 3.0 and t3["per_motore"]["opus"]["usd_a_chiamata"] < tp["per_motore"]["opus"]["usd_a_chiamata"],
          "A3b caso 3: 3 chiamate per turno, costo a chiamata di Opus sceso (la causa sono le chiamate)", (tp, t3))
# all'inverso: una leva che sale non è mai «riuscita»
controlla(periodi_run(PRIMA, FAB)[1] == "non riuscita", "A3b: la leva che sale → «non riuscita»")

# A4 · la misura viaggia senza sporcare il repo: `porta` (progetto finto con 2 righe in «Aspetta Mario» e 1 promessa;
# registro = il finto della bolletta, da solo nella sua cartella: la parte `registro` legge tutta la cartella)
PA4 = progetto_finto()
os.makedirs(os.path.join(PA4, "docs"))
with open(os.path.join(PA4, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("# Da fare\n\n## 0. Aspetta Mario\n- 14/12 · 🟡 Prova 1 · 📮 B1 · una cosa\n- 15/12 · 🛑 · 🟡 Prova 1 · 📮 B2 · un'altra\n\n"
            "## Lavori\n| C1 | lavoro · 👁 Lo vedi: apri → guarda |\n")
GA4 = ["git", "-C", PA4, "-c", "user.name=prova", "-c", "user.email=prova@example.invalid"]
subprocess.run(GA4 + ["add", "-A"], check=True)
subprocess.run(GA4 + ["commit", "-q", "-m", "da fare"], check=True)
RA4 = os.path.join(CART, "a4", "chat.jsonl")
os.makedirs(os.path.dirname(RA4))
shutil.copy(BOL, RA4)


def porta_run(*altro, proj=PA4, reg=RA4, hook=False):
    amb = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
    if hook:
        amb["CLAUDE_PROJECT_DIR"] = proj
    return subprocess.run([sys.executable, "-I", REG, "porta", "--registro", reg, "--progetto", proj, *altro],
                          capture_output=True, text=True, timeout=120, env=amb)


stato_misure = lambda: subprocess.run(["git", "-C", PA4, "status", "--short", "docs/misure"], capture_output=True, text=True).stdout.strip()
oggi_it = lambda: RG.giorno_it(RG.iso_ms(RG.datetime.datetime.now(RG.datetime.timezone.utc)))
# 5 · `misura` da sola non tocca docs/ (controprova: dopo `porta` git lo vede)
rm4 = misura(PA4, RA4, "--json")
m4 = json.loads(rm4.stdout)
controlla(rm4.returncode == 0 and stato_misure() == "" and not os.path.exists(os.path.join(PA4, "docs", "misure")),
          "A4 caso 5: `misura` da sola non tocca docs/misure", stato_misure())
g_prima = oggi_it()
p1 = porta_run()
controlla(p1.returncode == 0 and p1.stdout.strip() == "docs/misure/riti.json scritto · storia: riga aggiunta",
          "A4: `porta` stampa una riga sola (file scritto, riga aggiunta)", p1.stdout + p1.stderr[-400:])
controlla(stato_misure() != "", "A4 caso 5, controprova: dopo `porta` git vede docs/misure")
# 1 · due `porta` nello stesso giorno → una riga di storia
F_RITI, F_STORIA = (os.path.join(PA4, "docs", "misure", n) for n in ("riti.json", "riti-storia.jsonl"))
with open(F_RITI, encoding="utf-8") as f:
    di_un_altra_chat = f.read().replace('"misura": 3', '"misura":  3', 1)  # uno spazio in più: una riscrittura lo toglierebbe
with open(F_RITI, "w", encoding="utf-8") as f:
    f.write(di_un_altra_chat)
p2 = porta_run()
controlla(open(F_RITI, encoding="utf-8").read() == di_un_altra_chat, "C24-o: riga di oggi già presente → riti.json non si tocca, due chat non si scontrano")
with open(F_STORIA, encoding="utf-8") as f:
    storia = [json.loads(x) for x in f]
controlla(p2.returncode == 0 and "riga di oggi già presente" in p2.stdout and len(storia) == 1,
          "A4 caso 1: due `porta` nello stesso giorno → una riga di storia", (p2.stdout, len(storia)))
# la riga: 14 chiavi nell'ordine, i tre null fissi, i numeri della misura
s, v4 = storia[0], m4["voci"]
controlla(list(s) == ["giorno", "quando", "misura", "fine_turno_fermati_su_totali", "avvisi_del_primo_hook", "spinte_su_messaggi",
                      "righe_aspetta_mario", "promesse_aperte", "chiamate_per_turno_mediana", "turni_oltre_10_minuti", "riassunti",
                      "schede_nate", "schede_decise_da_me", "sessioni_in_7_giorni"]
          and s["chiamate_per_turno_mediana"] is None and s["schede_nate"] is None and s["schede_decise_da_me"] is None
          and s["misura"] == 3 and s["giorno"] in (g_prima, oggi_it()), "A4: riga di storia, 14 chiavi nell'ordine e i tre null fissi", s)
ft4 = v4["fine_turno"]
controlla(s["fine_turno_fermati_su_totali"] == [ft4["respinti"], ft4["respinti"] + ft4["accettati"]] and ft4["respinti"] == 1
          and s["spinte_su_messaggi"] == [v4["vai_avanti"], 5] and s["turni_oltre_10_minuti"] == [v4["turni_oltre_10_minuti"], v4["turni"]]
          and s["riassunti"] == v4["riassunti"] == 1 and s["sessioni_in_7_giorni"] == m4["chat_diverse_che_hanno_salvato_in_7_giorni"],
          "A4: fine turno, spinte, turni lunghi, riassunti e sessioni = quelli della misura", (s, ft4))
controlla((s["righe_aspetta_mario"], s["promesse_aperte"], s["avvisi_del_primo_hook"]) == (2, 1, 1)
          and list(m4["registro"]["fine_turno"]["avvisi_per_numero_di_hook"].values())[0] == 1,
          "A4: 2 righe in «Aspetta Mario», 1 promessa, 1 avviso del primo hook", (s, m4["registro"]["fine_turno"]))
with open(F_RITI, encoding="utf-8") as f:
    testo_riti = f.read()
with open(F_STORIA, encoding="utf-8") as f:
    testo_storia = f.read()
riti4 = json.loads(testo_riti)
controlla(riti4["misura"] == 3 and riti4["voci"] == json.loads(file_misura(PA4))["voci"] and riti4["registro"] is not None,
          "A4: docs/misure/riti.json = la misura intera (la stessa di .git/misure)")
# 6 · frase-spia assente dai due file
controlla(SPIA in open(RA4, encoding="utf-8").read() and SPIA not in testo_riti and SPIA not in testo_storia, "A4 caso 6: frase-spia assente dai due file")
# 2 · senza registro → file con "registro": null, uscita 0; in un progetto nuovo la riga ha `null` dove la parte manca
os.remove(F_STORIA)
p3 = porta_run(reg=os.path.join(CART, "non-c-e.jsonl"))
with open(F_RITI, encoding="utf-8") as f:
    riti5 = json.load(f)
controlla(p3.returncode == 0 and riti5["registro"] is None and riti5["voci"] is None, "A4 caso 2: `porta` senza registro → \"registro\": null, uscita 0", p3.stderr[-400:])
PB4 = progetto_finto(("CCC",))
p4 = porta_run(proj=PB4, reg=os.path.join(CART, "non-c-e.jsonl"))
with open(os.path.join(PB4, "docs", "misure", "riti-storia.jsonl"), encoding="utf-8") as f:
    s2 = json.loads(f.read())
controlla(p4.returncode == 0 and s2["fine_turno_fermati_su_totali"] is None and s2["avvisi_del_primo_hook"] is None
          and s2["spinte_su_messaggi"] is None and s2["turni_oltre_10_minuti"] is None and s2["riassunti"] is None
          and (s2["righe_aspetta_mario"], s2["promesse_aperte"]) == (0, 0), "A4 caso 2: senza registro la riga ha `null` dove la parte manca", s2)
# muto da un hook; niente finestra
p5 = porta_run(hook=True)
controlla(p5.returncode == 0 and p5.stdout == "", "A4: `porta` lanciato da un hook, muto", p5.stdout[:200])
p6 = porta_run("--da", "2026-12-10T00:00")
controlla(p6.returncode == 2 and "senza --da" in p6.stderr, "A4: `porta` con una finestra → uscita 2", p6.stderr[-200:])
shutil.rmtree(PA4, ignore_errors=True)
shutil.rmtree(PB4, ignore_errors=True)
# --- C25 P1 · BILANCIO DEL KIT nella pagella: progetto e registro finti, commit a date scelte, ora fissa (PAGELLA_ORA).
rg_spec = importlib.util.spec_from_file_location("registro_bilancio", REG)
rg = importlib.util.module_from_spec(rg_spec)
rg_spec.loader.exec_module(rg)
# C24-y: «letture» e «altro» scambiati non li vedeva nessuna prova
controlla([rg.CAT[rg.categoria("Bash", {"command": c})] for c in ("grep -n x y", "npm install", "grep -n x y && npm install")]
          == ["letture", "altro", "altro"], "riti: un comando che legge è «letture», gli altri «altro»")
giudizio = getattr(rg, "giudizio", lambda v, z=(): None)
PC = tempfile.mkdtemp()
ORA_B = "2026-12-23T12:00"                      # finestra: 16/12 12:00 → 23/12 12:00 UTC, settimana 2026-W52
F_STORIA = os.path.join(PC, "docs", "misure", "pagella-storia.jsonl")


def scrivi_pc(rel, testo):
    os.makedirs(os.path.dirname(os.path.join(PC, rel)), exist_ok=True)
    with open(os.path.join(PC, rel), "w", encoding="utf-8") as f:
        f.write(testo)


def salva_pc(quando, messaggio, proj=PC):
    amb = dict(os.environ, GIT_COMMITTER_DATE=quando + "+0000", GIT_AUTHOR_DATE=quando + "+0000")
    g = ["git", "-C", proj, "-c", "user.name=prova", "-c", "user.email=prova@example.invalid"]
    subprocess.run(g + ["add", "-A"], check=True, env=amb)
    subprocess.run(g + ["commit", "-q", "-m", messaggio], check=True, env=amb)


def funzione(nome, n):
    return f"def {nome}():\n    a = 1\n    b = 2\n    return {n}\n"


def pagella_b(*altro, ora=ORA_B, proj=PC, reg=None):
    amb = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
    amb["PAGELLA_ORA"] = ora
    r = subprocess.run([sys.executable, "-I", REG, "pagella", "--registro", reg or REG_B, "--progetto", proj, *altro],
                       capture_output=True, text=True, timeout=60, env=amb)
    controlla(r.returncode == 0, "C25: pagella col bilancio, uscita 0", r.stderr[-600:])
    return r.stdout


def bilancio(*altro, **k):
    E = json.loads(pagella_b("--json", *altro, **k))
    return E, E.get("bilancio") or {}


def scrivi_storia(*righe):
    scrivi_pc("docs/misure/pagella-storia.jsonl", "".join(json.dumps(x) + "\n" for x in righe))


subprocess.run(["git", "init", "-q", PC], check=True)
scrivi_pc("docs/kit-progetto/VERSIONE", "Kit 1 · 01/12/2026\n")
scrivi_pc("docs/kit-progetto/REGOLE.md", "uno\ndue\ntre\n")
scrivi_pc(".claude/skills/alfa/SKILL.md", "perché\n")                     # 7 caratteri, 8 byte
scrivi_pc(".claude/skills/alfa/altro/nota.md", "abc")
scrivi_pc(".claude/skills/alfa/dati.txt", "non conta")
scrivi_pc(".claude/settings.json", json.dumps({"hooks": {"Stop": [{"hooks": [{"command": "a.py"}, {"command": "b.py"}]}],
                                                         "PreToolUse": [{"hooks": [{"command": "c.py"}]}]}}))
scrivi_pc(".claude/hooks/h.py", funzione("acca", 1))                      # 4 righe
scrivi_pc("tools/uno.py", funzione("presto", 1))                          # 4 righe
scrivi_pc("tools/due.py", funzione("tardi", 1))                           # 4 righe
scrivi_pc("tools/tre.mjs", "1\n2\n")                                      # 2 righe
scrivi_pc("tools/test-uno.py", funzione("prova", 1))                      # 4 righe
scrivi_pc("tools/giro-uno.py", "x = 1\n")                                 # 1 riga
scrivi_pc("docs/ERRORI.md", "# Errori\n- **E1** (01/12, tornato 18/12) Vecchio.\n- **E2** (17/12) Nuovo.\n- **E3** (22/12) Nuovo.\n")
scrivi_pc("docs/ERRORI-STORIA.md", "- **E1** (01/12) Storia.\n- **E3** (22/12) Doppio.\n- **E4** (19/12) Solo qui.\n")
scrivi_pc("docs/kit-progetto/NOTA.txt", "x\n")
salva_pc("2026-12-01T10:00:00", "base")
scrivi_pc("tools/uno.py", funzione("presto", 2))
scrivi_pc("tools/due.py", funzione("tardi", 2))
salva_pc("2026-12-17T10:00:00", "primo tocco")                            # cambio 1: niente nelle 48 ore prima
scrivi_pc("tools/uno.py", funzione("presto", 3))
salva_pc("2026-12-19T09:00:00", "47 ore dopo")                            # cambio 2: ritocco
scrivi_pc("tools/due.py", funzione("tardi", 3))
salva_pc("2026-12-19T11:00:00", "49 ore dopo")                            # cambio 3: no
scrivi_pc("tools/nuovo.py", funzione("nata", 1))
salva_pc("2026-12-21T12:00:00", "file nuovo")                             # cambio 4: no
scrivi_pc("tools/nuovo.py", funzione("nata", 2))
scrivi_pc("docs/kit-progetto/VERSIONE", "Kit 2 · 21/12/2026\n")
salva_pc("2026-12-21T13:00:00", "un'ora dopo la nascita")                 # cambio 5: no, il primo ha creato il file
scrivi_pc("tools/test-uno.py", funzione("prova", 2))
scrivi_pc("docs/kit-progetto/VERSIONE", "Kit 3 · 21/12/2026\n")
salva_pc("2026-12-21T14:00:00", "prova")                                  # cambio 6
scrivi_pc("tools/test-uno.py", funzione("prova", 3))
salva_pc("2026-12-21T15:00:00", "prova di nuovo")                         # cambio 7: le prove non sono rilavoro
scrivi_pc("docs/kit-progetto/NOTA.txt", "y\n")
salva_pc("2026-12-21T16:00:00", "solo documenti")                         # non è un cambio dei programmi

tb = lambda g, h, m=0: f"2026-12-{g:02d}T{h:02d}:{m:02d}:00.000Z"
U_B = [(10, 0, 100 * k, 5) for k in range(1, 8)]     # la memoria cresce, come in una chat vera
BLOCCO = f"✅ FATTO\nok\n───\n⚠️ ATTENZIONE\n{SPIA}"
REG_B = os.path.join(CART, "bilancio.jsonl")
with open(REG_B, "w", encoding="utf-8") as f:
    f.write("\n".join(json.dumps(r, ensure_ascii=False) for r in [
        mario("a", tb(10, 9), "b0"), ass("b0", "claude-opus-5-5", U_B[0], tb(10, 9, 1), testo=BLOCCO), stop(tb(10, 9, 2), "b0"),     # fuori finestra
        mario("a", tb(18, 9), "b1"), ass("b1", "claude-opus-5-5", U_B[1], tb(18, 9, 1), testo=BLOCCO), stop(tb(18, 9, 2), "b1"),     # sì
        mario("a", tb(18, 10), "b2"), ass("b2", "claude-opus-5-5", U_B[2], tb(18, 10, 1), testo="nel blocco ⚠️ ATTENZIONE dirò"),
        stop(tb(18, 10, 2), "b2"),                                                                                              # no: citato
        mario("a", tb(18, 11), "b3"), ass("b3", "claude-opus-5-5", U_B[3], tb(18, 11, 1), testo=BLOCCO),
        ass("b3x", "claude-opus-5-5", U_B[4], tb(18, 11, 2), testo="finito"), stop(tb(18, 11, 3), "b3"),                             # no: a metà turno
        mario("a", tb(18, 12), "b4"), ass("b4", "claude-opus-5-5", U_B[5], tb(18, 12, 1), testo=BLOCCO.replace("⚠️ A", "⚠️ **A")),
        stop(tb(18, 12, 2), "b4r", ["[command hook 1]: no"]), ass("b4x", "claude-opus-5-5", U_B[6], tb(18, 12, 3), testo=BLOCCO),
        stop(tb(18, 12, 4), "b4")]) + "\n")                                                                                     # sì, una volta sola

# 1 · i numeri
EB, BB = bilancio()
controlla((BB.get("cambi"), BB.get("ritoccati"), BB.get("rilavoro_pct")) == (7, 1, 14.3),
          "C25 rilavoro: 47 ore sì, 49 no, file nuovo no, prove no → 1 su 7", BB)
controlla("uscite" in BB and BB["uscite"] is None, "C25 uscite: nella casa il numero non ha una fonte scritta (lo dà il robot del repo "
          "pubblico): «nessun dato», mai un conto dalla storia di VERSIONE, che darebbe zero", BB)
controlla(BB.get("peso") == {"regole_righe": 3, "skill_caratteri": 10, "hook_voci": 3, "hook_righe": 4, "strumenti_righe": 14,
                             "prove_righe": 5}, "C25 peso: numeri esatti sull'albero finto (caratteri, non byte)", BB.get("peso"))
controlla(BB.get("avvisi") == 2, "C25 avvisi: 2 turni chiusi col blocco (fuori finestra, citato, a metà turno: no; rifatto: uno)", BB)
controlla(EB["errori"]["tornati"] == 1 and BB.get("errori_nuovi") == 3, "C25 errori: 1 tornato, 3 nuovi (E2, E3 una volta, E4)", BB)
controlla(BB.get("verdetto") == "prima misura" and BB.get("caos_di_fila") is False, "C25: senza settimana prima → prima misura", BB)

# 2 · la riga della storia e la settimana dopo; una riga vecchia senza i campi nuovi si legge ancora
with open(F_STORIA, encoding="utf-8") as f:
    riga_b = json.loads(f.read())
NUOVI = {"avvisi", "errori_nuovi", "peso", "cambi", "ritoccati", "rilavoro_pct", "uscite", "annullati", "verdetto", "caos_di_fila", "esaminatore"}
controlla(set(riga_b.get("bilancio") or {}) == NUOVI and riga_b["fermate"] == 1 and "errori_tornati" in riga_b,
          "C25 storia: i campi nuovi accanto a quelli di prima", riga_b)
VECCHIA = {k: v for k, v in riga_b.items() if k != "bilancio"}
VECCHIA.update(settimana="2026-W51", errori_tornati=9)
scrivi_storia(VECCHIA)
testo_b = pagella_b()
controlla("Bilancio del kit · settimana 2026-W52: prima misura\n" in testo_b and "errori tornati 1 ▼ (9)" in testo_b.split("Bilancio")[-1],
          "C25: riga vecchia senza bilancio → si legge, freccia dove c'è il dato, prima misura", testo_b)


def settimana_prima(verdetto="fermo", settimana="2026-W51", tornati=2, giorni_fa=7, **k):
    """La riga di oggi, spostata alla settimana prima e cambiata: così si sceglie che cosa sale e che cosa scende."""
    v = json.loads(json.dumps(riga_b))
    import datetime as dt
    v.update(settimana=settimana, errori_tornati=tornati,
             giorno=(dt.date.fromisoformat(riga_b["giorno"]) - dt.timedelta(days=giorni_fa)).isoformat())
    v.setdefault("bilancio", {}).update(verdetto=verdetto, **k)
    return v


# 3 · il verdetto dal comando vero, con le frecce
scrivi_storia(settimana_prima(avvisi=4))
_, b_m = bilancio()
controlla(b_m.get("verdetto") == "migliora", "C25 migliora: avvisi 4 → 2, tornati 2 → 1, il resto uguale", b_m)
ESAMINATORE = " · è ora di decidere sull'esaminatore (il tetto di spesa lo sceglie Mario)"
testa_b = lambda: [x for x in pagella_b().split("\n") if x.startswith("Bilancio del kit")][0]
controlla("esaminatore" not in testa_b(), "C25 esaminatore: due pagelle a 7 giorni e «migliora» → niente", testa_b())
sezione = ("Bilancio" + pagella_b().split("Bilancio")[-1]).split("\nstoria:")[0]
controlla(len(sezione.split("\n")) <= 8 and ": migliora (rispetto a 2026-W51)" in sezione and "▼" in sezione
          and "uscite del kit nessun dato · kit annullati nessun dato" in sezione and SPIA not in sezione, "C25: sezione in 8 righe, frecce, «nessun dato», niente parole", sezione)
scrivi_storia(settimana_prima("caos", tornati=1, avvisi=2, rilavoro_pct=5.0, peso=dict(riga_b.get("bilancio", {}).get("peso", {}), strumenti_righe=10)))
_, b_c = bilancio()
controlla(b_c.get("verdetto") == "caos" and b_c.get("caos_di_fila") is True and "caos di fila: sì" in pagella_b(),
          "C25 caos: peso e rilavoro salgono, avvisi ed errori fermi; due di fila", b_c)
controlla(testa_b().endswith(": caos (rispetto a 2026-W51)" + ESAMINATORE), "C25 esaminatore: due pagelle a 7 giorni, caos → è ora di decidere", testa_b())
with open(F_STORIA, encoding="utf-8") as f:
    controlla([json.loads(x)["bilancio"].get("caos_di_fila") for x in f][-1] is True, "C25 freno: «caos di fila» scritto nell'ultima riga della storia: lo legge l'avvio (avvio-check.py freno)")
scrivi_storia(settimana_prima("caos", tornati=1, avvisi=2, rilavoro_pct=5.0, giorni_fa=3,
                              peso=dict(riga_b.get("bilancio", {}).get("peso", {}), strumenti_righe=10)))
_, b_s = bilancio()
controlla(b_s.get("verdetto") == "caos" and b_s.get("caos_di_fila") is False and b_s.get("giorni_in_comune") == 4
          and "4 giorni in comune" in pagella_b() and "caos di fila: no" in pagella_b(),
          "C25: pagella rifatta 3 giorni dopo (4 giorni in comune) → lo stesso caos non conta due volte, e la riga lo dice", b_s)
controlla("esaminatore" not in testa_b(), "C25 esaminatore: meno di 7 giorni fra le due pagelle → niente, i numeri non bastano", testa_b())
uguale_ma = dict(riga_b.get("bilancio", {}).get("peso", {}), strumenti_righe=10)
scrivi_storia(settimana_prima("caos", tornati=1, avvisi=2, rilavoro_pct=5.0, giorni_fa=6, peso=uguale_ma))
controlla(bilancio()[1].get("caos_di_fila") is True and testa_b().endswith(ESAMINATORE),
          "C25: una settimana di martedì e la dopo di lunedì (6 giorni) → due settimane, freno ed esaminatore non tacciono", testa_b())
scrivi_storia(settimana_prima("caos", tornati=1, avvisi=2, rilavoro_pct=5.0, esaminatore="ora", peso=uguale_ma))
controlla(bilancio()[1].get("verdetto") == "caos" and "esaminatore" not in testa_b() and bilancio()[1].get("esaminatore") == "detto",
          "C25 esaminatore: già detto una volta → non torna ogni settimana", testa_b())
scrivi_storia(settimana_prima("caos", "2026-W50", tornati=1, avvisi=2, rilavoro_pct=5.0, giorni_fa=14,
                              peso=dict(riga_b.get("bilancio", {}).get("peso", {}), strumenti_righe=10)))
_, b_w = bilancio()
controlla(b_w.get("verdetto") == "caos" and b_w.get("caos_di_fila") is False, "C25: caos con una settimana saltata in mezzo → non di fila", b_w)
scrivi_storia(settimana_prima(tornati=1, avvisi=2))
controlla(bilancio()[1].get("verdetto") == "fermo", "C25 fermo: tutto uguale")
controlla(testa_b().endswith(": fermo (rispetto a 2026-W51)" + ESAMINATORE), "C25 esaminatore: due pagelle a 7 giorni, fermo → è ora di decidere", testa_b())
scrivi_storia(settimana_prima(avvisi=1) | {"giorni_veri": round(riga_b["giorni_veri"] / 10, 2)})
controlla(bilancio()[1].get("verdetto") == "migliora", "C25: gli avvisi si confrontano AL GIORNO (1 in un decimo dei giorni > 2)")

# 4 · la soglia del 10 % e i dati mancanti
G0 = {"avvisi": -20, "errori": -20, "rumore": 0, "peso": 0, "rilavoro": 0}
controlla(giudizio({**G0, "peso": 10}) == "migliora" and giudizio({**G0, "peso": 10.1}) == "fermo", "C25: il 10 % giusto passa, 10,1 no")
controlla(all(giudizio({**G0, k: 10.1}) == "fermo" for k in ("rumore", "rilavoro")), "C25: la soglia vale anche per rumore e rilavoro")
controlla(giudizio({**G0, "avvisi": 0}) == "fermo" and giudizio({**G0, "errori": 3, "peso": 5, "rilavoro": 5}) == "fermo",
          "C25: uno solo dei due scende → fermo")
controlla(giudizio({**G0, "avvisi": -10}) == "fermo" and giudizio({**G0, "avvisi": -10.1}) == "migliora",
          "C25: scendere del 10 % giusto è rumore di misura, 10,1 è scendere")
controlla(giudizio({**G0, "errori": 0}, {"errori"}) == "migliora" and giudizio({**G0, "errori": 0}) == "fermo",
          "C25: errori a zero che restano a zero non fermano il «migliora» (più giù non si va)")
controlla(giudizio({**G0, "avvisi": 0, "errori": 0}, {"avvisi", "errori"}) == "fermo", "C25: tutti e due a zero e fermi → fermo, non migliora")
controlla(giudizio({**G0, "avvisi": None}) == "migliora" and giudizio({**G0, "rilavoro": None}) == "migliora",
          "C25: «nessun dato» resta fuori, si giudica sul resto")
CAOS = {"avvisi": 0, "errori": 0, "rumore": 0, "peso": 0.5, "rilavoro": 10.1}
controlla(giudizio(CAOS) == "caos" and giudizio({**CAOS, "rilavoro": 10}) == "fermo",
          "C25 caos: il rilavoro deve salire di oltre il 10 %; al peso basta salire")
controlla(giudizio({**CAOS, "peso": 0}) == "fermo" and giudizio({**CAOS, "peso": -3}) == "fermo",
          "C25: kit che non cresce (settimana di pulizia) → non è caos")
controlla(giudizio({**CAOS, "avvisi": -5}) == "caos" and giudizio({**CAOS, "avvisi": -10.1}) == "fermo",
          "C25: una discesa dentro il rumore non toglie il caos, una vera sì")
controlla(giudizio({**CAOS, "rilavoro": None}) == "fermo" and giudizio({**CAOS, "peso": None}) == "fermo",
          "C25: senza il rilavoro (o senza il peso) non si dice mai caos: il peso da solo cresce quasi sempre")
controlla(giudizio({**CAOS, "rilavoro": 50}, {"avvisi", "errori"}) == "fermo", "C25: avvisi ed errori a zero → non è caos anche se il rilavoro sale")
controlla(giudizio({**CAOS, "errori": None}) == "caos", "C25: caos anche senza il dato degli errori")
controlla(giudizio({"avvisi": None, "errori": None, "peso": 5, "rilavoro": 5}) == "prima misura", "C25: niente da confrontare → prima misura")
EZ = {"settimana": "2026-W52", "giorno": "2026-12-23", "giorni": 7, "giorni_veri": 7, "rumore_pct": 1.0, "errori": {"tornati": 0},
      "bilancio": {"avvisi": 7, "peso": {"regole_righe": 10}, "rilavoro_pct": 20.0}}
PZ = {"settimana": "2026-W51", "giorno": "2026-12-16", "giorni_veri": 7, "rumore_pct": 1.0, "errori_tornati": 0,
      "bilancio": {"avvisi": 14, "peso": {"regole_righe": 10}, "rilavoro_pct": 20.0, "verdetto": "fermo"}}
rg.confronta_bilancio(EZ, PZ)
controlla(EZ["bilancio"].get("verdetto") == "migliora" and EZ["bilancio"].get("giorni_in_comune") == 0,
          "C25: dal conto vero, errori tornati 0 → 0 e avvisi dimezzati → migliora", EZ["bilancio"])

# 5 · dati che mancano davvero: progetto senza git e senza kit; storia di git tagliata
PD = tempfile.mkdtemp()
_, b_v = bilancio(proj=PD)
controlla(b_v and all(b_v[k] is None for k in ("errori_nuovi", "rilavoro_pct", "uscite", "annullati")) and set(b_v["peso"].values()) == {None}
          and b_v.get("rilavoro_senza") == "git non risponde",
          "C25: senza git, kit ed errori → null, mai zero", b_v)
vuota = pagella_b(proj=PD).split("Bilancio")[-1]
controlla(vuota.count("nessun dato") >= 11 and "tornati nessun dato" in vuota, "C25: a schermo «nessun dato»", vuota)
PT = os.path.join(CART, "tagliato")
subprocess.run(["git", "clone", "-q", "--depth", "2", "file://" + PC, PT], check=True)
_, b_t = bilancio(proj=PT)
controlla(b_t and b_t["rilavoro_pct"] is None and b_t["peso"]["regole_righe"] == 3 and b_t.get("rilavoro_senza") == "storia di git corta"
          and "nessun dato (storia di git corta)" in pagella_b(proj=PT),
          "C25: storia di git tagliata dentro la finestra → rilavoro «nessun dato», col perché", b_t)
_, b_l = bilancio("--giorni", "30")
controlla(b_l and b_l["rilavoro_pct"] is None and b_l.get("rilavoro_senza") == "finestra oltre 14 giorni", "C25: finestra più lunga dei 14 giorni di git → rilavoro «nessun dato»", b_l)

_, b_p = bilancio(ora="2026-12-09T12:00")
controlla(b_p and b_p["avvisi"] is None and b_p["cambi"] == 0 and b_p.get("rilavoro_senza") == "nessun cambio ai programmi",
          "C25: registro che copre meno di un giorno della finestra → avvisi «nessun dato», mai zero; settimana senza cambi ai programmi → "
          "rilavoro «nessun dato» col perché", b_p)
scrivi_storia(settimana_prima(tornati=1, avvisi=2))
riga_peso = [x for x in pagella_b().split("\n") if x.startswith("4 peso")][0]
controlla("REGOLE 3 righe ·" in riga_peso and "(3)" not in riga_peso, "C25: nella riga del peso il numero di prima si scrive solo se è cambiato", riga_peso)

# 6 · che morde: senza la soglia delle 48 ore, o col dato mancante preso per zero, i numeri di sopra cambiano
with open(REG, encoding="utf-8") as f:
    codice = f.read()
MUTI = os.path.join(CART, "muto")
os.makedirs(MUTI, exist_ok=True)
for x in ("cerca-chat.py", "gemello-token.py"):
    shutil.copy(os.path.join(QUI, x), MUTI)
for nome, vero, falso, atteso in (
        ("senza la soglia delle 48 ore", "<= RITOCCO_S for x", "<= 10 ** 9 for x", lambda r: (r.rilavoro(r.leggi_ora(ORA_B), 7)["ritoccati"], 2)),
        ("«nessun dato» preso per zero", "    if ora is None or prima is None:\n        return None\n    return round(100",
         "    ora, prima = ora or 0, prima or 0\n    return round(100", lambda r: (r.variazione(None, 5), -100.0))):
    controlla(codice.count(vero) == 1, "C25 morde: il pezzo da guastare c'è una volta sola · " + nome, codice.count(vero))
    with open(os.path.join(MUTI, "registro.py"), "w", encoding="utf-8") as f:
        f.write(codice.replace(vero, falso))
    sp = importlib.util.spec_from_file_location("registro_muto", os.path.join(MUTI, "registro.py"))
    muto = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(muto)
    muto.P = rg.P = PC
    avuto, guasto = atteso(muto)
    controlla(avuto == guasto and atteso(rg)[0] != guasto, "C25 morde: " + nome, (avuto, atteso(rg)[0]))
shutil.rmtree(PC, ignore_errors=True)
shutil.rmtree(PD, ignore_errors=True)
# C24 F3: un messaggio di commit non UTF-8 faceva cadere i conti del repo
with tempfile.TemporaryDirectory() as t3:
    subprocess.run(["git", "init", "-q", t3], check=True)
    # git raddrizza da solo i byte strani di un messaggio: qui il commit è scritto come farebbe un altro programma
    chi = f" P <p@example.com> {int(time.time())} +0100\n".encode()
    albero = subprocess.run(["git", "mktree"], cwd=t3, input=b"", capture_output=True, check=True).stdout
    strano = subprocess.run(["git", "hash-object", "-t", "commit", "-w", "--stdin"], cwd=t3, capture_output=True, check=True,
                            input=b"tree " + albero + b"author" + chi + b"committer" + chi + b"\ncaff\xe8\n\nClaude-Session: "
                            b"https://claude.ai/code/session_01PROVA\n").stdout.decode().strip()
    subprocess.run(["git", "update-ref", "HEAD", strano], cwd=t3, check=True)
    casa_vera, _R.P = _R.P, t3
    try:
        conti = (_R.git()["salvataggi_visti"], _R.sessioni_7_giorni())
    except UnicodeDecodeError as e:
        conti = repr(e)
    _R.P = casa_vera
    controlla(conti == (1, 1), "F3: messaggio di commit non UTF-8: i conti ci sono", conti)
# --- C25-f · I CONSUMI DELLA CHAT nella pagella (Mario 25/12: «ogni tanto devi prendere questi valori di riferimento»)
MOT = "claude-opus-5-5"
PZ = rg.gt.prezzo(MOT, 0)
mossa = lambda ora, **x: dict(dict(t0=ora, modello=MOT, ctx=1000, inp=0, out=0, rd=0, w5=0, w1=0, post=False, ricostr=False, strumenti=[]), **x)
GC = {"chat": [mossa("2026-12-10T10:00:00Z", out=9_000_000), mossa("2026-12-20T10:00:00Z", out=1_000_000, strumenti=["Bash"]), mossa("2026-12-20T11:00:00Z", rd=1_000_000),
               mossa("2026-12-20T12:00:00Z", w1=1_000_000, post=True), mossa("2026-12-20T13:00:00Z", w1=1_000_000, ricostr=True),
               mossa("2026-12-20T14:00:00Z", w5=1_000_000), mossa("2026-12-20T15:00:00Z", out=5_000_000, modello="motore-senza-prezzo")],
      "riassunti": [{"primo": 3, "base": 90_000}, {"primo": 4, "base": 110_000}, {"primo": 0, "base": 500_000}, {"primo": None}]}
REG_C = os.path.join(CART, "consumi.jsonl")
pezzo = lambda ora, **a: json.dumps({"type": "attachment", "timestamp": ora, "attachment": a}) + "\n"
with open(REG_C, "w", encoding="utf-8") as f:
    f.write(pezzo("2026-12-20T09:00:00Z", type="prompt_snapshot", tools=[{"name": "Vecchio"}], systemPrompt=["x"]))
    f.write(pezzo("2026-12-20T10:00:00Z", type="prompt_snapshot", tools=[{"name": "Bash"}, {"name": "mcp__a__corto"}, {"name": "Lungo", "d": "x" * 99}], systemPrompt=["istruzioni"]))
    f.write(pezzo("2026-12-20T12:00:00Z", type="invoked_skills", skills=[{"name": "pr"}, {"name": "projectSettings:domande"}]))
    f.write(pezzo("2026-12-20T13:00:00Z", type="invoked_skills", skills=[{"name": "pr"}]) + '{"prompt_snapshot": rotta\n')
    f.write(pezzo("2026-12-30T10:00:00Z", type="prompt_snapshot", tools=[{"name": "Dopo"}]))
    # Kit 144: due di servizio (diario, titolo) su quattro; quella che scrive il diario E legge un file non lo è; fuori dalla settimana e aiutanti no
    for ora, chi, nome, comando in (("2026-12-20T10:00:00Z", "m1", "Bash", "python3 -I tools/lavoro.py riga C1 ok"), ("2026-12-20T10:01:00Z", "m2", "Bash", "git push -u origin ramo"),
                                    ("2026-12-20T10:01:01Z", "m2", "Read", ""), ("2026-12-20T10:02:00Z", "m3", "Edit", ""), ("2026-12-20T10:03:00Z", "m4", "mcp__claude-code-remote__set_session_title", ""),
                                    ("2026-12-28T10:00:00Z", "m5", "WrapUp", ""), ("2026-12-20T10:04:00Z", "lato", "WrapUp", "")):
        f.write(json.dumps({"type": "assistant", "isSidechain": chi == "lato", "timestamp": ora, "message": {"id": chi, "content": [{"type": "tool_use", "name": nome, "input": {"command": comando}}]}}) + "\n")
u = rg.consumi(GC, REG_C, "2026-12-18T00:00", "2026-12-25T00:00")
controlla([u["usd"][k] for k in rg.CAUSE] == [round(x, 4) for x in (PZ[1], PZ[4], PZ[2], PZ[3], PZ[3])], "C25-f: ogni dollaro sotto la sua causa; fuori finestra e senza prezzo non contano", u["usd"])
controlla((u["ripartenza"], u["riassunti"]) == (100_000, 2), "C25-f: ripartenza = mediana dei riassunti della finestra", u)
controlla(u["mai_usati"] == ["Lungo", "mcp__a__corto"] and u["mai_usati_caratteri"] < u["strumenti_caratteri"], "C25-f: strumenti sempre caricati e mai usati, dal più pesante", u)
controlla(u["skill_rimesse"] == {"pr": 2, "domande": 1}, "C25-f: skill rimesse dopo i riassunti", u)
controlla(u["servizio_pct"] == 50.0 and rg.servizio(REG_C, lambda o: False) is None, "Kit 144: chiamate di servizio su 100", u.get("servizio_pct"))
controlla(rg.consumi(GC, REG_C, "2027-01-01T00:00", "2027-01-02T00:00") is None and "nessun dato" in rg.righe_consumi({}, None)[0], "C25-f: settimana senza risposte → «nessun dato»")
sera = "\n".join(rg.righe_consumi({"consumi": u, "giorni_veri": 7}, {"giorni_veri": 1, "consumi": dict(u, ripartenza=120_000, mai_usati=[], usd=dict(u["usd"], risposte=PZ[1]))}))
controlla("100k token ▼ (120)" in sera and "mai usati 2 ▲ (0)" in sera and "di servizio 50.0 chiamate su 100 = (50.0)" in sera and f"risposte {round(PZ[1] / 7, 2)} $ ▼ ({round(PZ[1], 2)})" in sera and "corto" in sera and "mcp__" not in sera,
          "C25-f: a schermo con la settimana prima fra parentesi, la spesa al giorno", sera)
testo_c = pagella_b()
controlla("consumi della chat · " in testo_c and '"consumi": {' in open(F_STORIA, encoding="utf-8").read(), "C25-f: nella pagella e nella sua storia", testo_c[-900:])
print(f"ok {ok_n} controlli · ERRORI: 0")
