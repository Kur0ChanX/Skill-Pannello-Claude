#!/usr/bin/env python3
# Prova di `tools/registro.py pagella` (C19 T5, «il kit che impara», primo gradino, sola lettura). Tutto FINTO in una
# cartella temporanea (E43: mai una prova legata a un file vero): registro, aiutanti, progetto, `docs/ERRORI.md`.
# Ora fissa con PAGELLA_ORA (UTC). Uso: python3 -I tools/test-pagella.py
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(QUI, "registro.py")
SPIA = "SPIAQX7Z"
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", str(extra)[:900])
        sys.exit(1)
    ok_n += 1


spec = importlib.util.spec_from_file_location("gemello_token", os.path.join(QUI, "gemello-token.py"))
gt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gt)
O, S, VECCHIO = "claude-opus-5-5", "claude-sonnet-5-5", "claude-ignoto-9"   # VECCHIO: motore senza prezzo nel gemello


def ass(mid, modello, uso, t, strumenti=(), testo=None):
    c = [{"type": "tool_use", "id": f"tu-{mid}-{i}", "name": s, "input": inp} for i, (s, inp) in enumerate(strumenti)]
    if testo:
        c.append({"type": "text", "text": testo})
    inp, w1, rd, out = uso
    return {"type": "assistant", "timestamp": t, "uuid": f"a-{mid}", "message": {
        "id": mid, "model": modello, "content": c, "usage": {
            "input_tokens": inp, "cache_creation_input_tokens": w1, "cache_read_input_tokens": rd, "output_tokens": out,
            "cache_creation": {"ephemeral_1h_input_tokens": w1, "ephemeral_5m_input_tokens": 0}}}}


def mario(testo, t, n):
    return {"type": "user", "timestamp": t, "uuid": f"m-{n}", "origin": {"kind": "human"},
            "message": {"role": "user", "content": testo}}


def stop(t, n, errori=()):
    return {"type": "system", "subtype": "stop_hook_summary", "timestamp": t, "uuid": f"s-{n}", "hookErrors": list(errori),
            "hookCount": 2}


def negato(t, n, tuid):
    return {"type": "user", "timestamp": t, "uuid": f"n-{n}", "permissionDecision": {"reasonCode": "hook:PreToolUse"},
            "message": {"content": [{"type": "tool_result", "tool_use_id": tuid, "content": f"no {SPIA}"}]}}


def esito(t, n, tuid):
    return {"type": "user", "timestamp": t, "uuid": f"r-{n}", "message": {"content": [
        {"type": "tool_result", "tool_use_id": tuid, "content": "ok"}]}}


T = lambda g, hh, mm: f"2026-12-{g:02d}T{hh:02d}:{mm:02d}:00.000Z"
LUNGO = f"Resoconto lungo del lavoro con la parola {SPIA} e tante altre parole uguali per la prova del rumore. " * 3
U = (100, 0, 1000, 50)
righe = [
    # fuori finestra (05/12): un blocco di alfa che NON deve contare
    mario(f"vecchio {SPIA}", T(5, 9, 0), "v1"), ass("v1", O, U, T(5, 9, 1), testo="vecchio"),
    stop(T(5, 9, 2), "v1", ["[command hook 1] x"]), ass("v2", O, U, T(5, 9, 3), testo="altro"), stop(T(5, 9, 4), "v2"),
    # 15/12 turno 1: alfa ferma, la chat riscrive quasi uguale → rumore
    mario(f"fai {SPIA}", T(15, 9, 0), "1"), ass("c1", O, U, T(15, 9, 1), testo=LUNGO),
    stop(T(15, 9, 2), "1", ["[command hook 1] blocco"]), ass("c2", O, U, T(15, 9, 3), testo=LUNGO + " ok"),
    stop(T(15, 9, 4), "2"),
    # turno 2: alfa ferma, la chat cambia davvero
    mario("altro", T(15, 10, 0), "2"), ass("c3", O, U, T(15, 10, 1), testo="Primo testo breve."),
    stop(T(15, 10, 2), "3", ["[command hook 1] blocco"]),
    ass("c4", O, (100, 0, 2000, 50), T(15, 10, 3), testo="Tutt'altra cosa scritta dopo il blocco, molto diversa."),
    stop(T(15, 10, 4), "4"),
    # turno 3: beta ferma
    mario("ancora", T(16, 9, 0), "3"), ass("c5", O, U, T(16, 9, 1), testo="Un testo."),
    stop(T(16, 9, 2), "5", ["[command hook 2] blocco"]), ass("c6", O, U, T(16, 9, 3), testo="Un altro testo, diverso."),
    stop(T(16, 9, 4), "6"),
    # turno 4: strumento negato da un hook, poi rifatto
    mario("prova", T(17, 9, 0), "4"), ass("c7", O, U, T(17, 9, 1), [("Bash", {"command": "ls"})]),
    negato(T(17, 9, 2), "1", "tu-c7-0"), ass("c8", O, (100, 0, 3000, 50), T(17, 9, 3), [("Bash", {"command": "ls -a"})]),
    esito(T(17, 9, 4), "1", "tu-c8-0"), ass("c9", O, U, T(17, 9, 5), testo="fatto"), stop(T(17, 9, 6), "7"),
]

CART = tempfile.mkdtemp(prefix="test-pagella-")
try:
    REGF = os.path.join(CART, "sessione.jsonl")
    with open(REGF, "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps(r, ensure_ascii=False) for r in righe) + "\n")
    SUB = os.path.join(CART, "sessione", "subagents")
    os.makedirs(SUB)
    aiutanti = {"agent-a1": [(O, (100, 0, 5000, 80), T(16, 11, k)) for k in range(3)],
                "agent-a2": [(S, (200, 0, 4000, 60), T(16, 12, k)) for k in range(2)],
                "agent-a3": [(VECCHIO, (100, 0, 1000, 10), T(16, 13, k)) for k in range(4)],
                "agent-a4": [(O, (100, 0, 9000, 90), T(1, 9, k)) for k in range(2)]}       # fuori finestra
    for nome, chiamate in aiutanti.items():
        with open(os.path.join(SUB, nome + ".jsonl"), "w", encoding="utf-8") as f:
            f.write("\n".join(json.dumps(ass(f"{nome}-{k}", m, u, t, testo=f"rapporto {SPIA}"))
                              for k, (m, u, t) in enumerate(chiamate)) + "\n")
        with open(os.path.join(SUB, nome + ".meta.json"), "w", encoding="utf-8") as f:
            json.dump({"agentType": "cercatore"}, f)
    atteso_opus = sum(gt.costo(O, u[0], u[3], 0, u[1], u[2]) for _, u, _ in aiutanti["agent-a1"])
    atteso_sonnet = sum(gt.costo(S, u[0], u[3], 0, u[1], u[2]) for _, u, _ in aiutanti["agent-a2"])

    PROJ = os.path.join(CART, "progetto")
    os.makedirs(os.path.join(PROJ, ".claude"))
    os.makedirs(os.path.join(PROJ, "docs"))
    with open(os.path.join(PROJ, ".claude", "settings.json"), "w", encoding="utf-8") as f:
        json.dump({"hooks": {"Stop": [{"hooks": [{"command": "python3 -I .claude/hooks/alfa.py"},
                                                 {"command": "python3 -I .claude/hooks/beta.py"}]}]}}, f)
    with open(os.path.join(PROJ, "docs", "ERRORI.md"), "w", encoding="utf-8") as f:
        f.write(f"""# Diario degli errori
## Lezioni ereditate da RVC
- **RVC E20** Mai prove e commit nello stesso comando {SPIA}.
## Errori di questo progetto
- **E4** (02/12, tornato 14/12) Riga copiata {SPIA}. Difesa: la mod.
- **E20** (03/12; tornato il 14/12 e il 18/12, due volte) Ore a stima. Difesa: l'ora la mette un comando.
- **E33** (05/12, tornato 06/12) Fuori finestra.
- **E42** (17/12, C17) Commit col titolo non vero. Torna RVC E20 ed E36: le parole non bastano.
- **E43** (19/12, C19) Prova legata a un file vero. Torna E4. Difesa: progetti finti.
- **E50** (10/12, C1) Fuori finestra. Torna E20.
""")
    subprocess.run(["git", "init", "-q", PROJ], check=True)
    G = ["git", "-C", PROJ, "-c", "user.email=p@example.com", "-c", "user.name=p"]
    subprocess.run(G + ["add", "-A"], check=True)
    subprocess.run(G + ["commit", "-q", "-m", "base"], check=True)
    STORIA = os.path.join(PROJ, "docs", "misure", "pagella-storia.jsonl")

    def pagella(*altro, ora="2026-12-19T12:00", hook=False, reg=REGF):
        amb = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
        amb["PAGELLA_ORA"] = ora
        if hook:
            amb["CLAUDE_PROJECT_DIR"] = PROJ
        return subprocess.run([sys.executable, "-I", REG, "pagella", "--registro", reg, "--progetto", PROJ, *altro],
                              capture_output=True, text=True, timeout=60, env=amb)

    def storia():
        with open(STORIA, encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.strip()]

    # La settimana prima (W50), scritta a mano: serve alle frecce.
    os.makedirs(os.path.dirname(STORIA))
    with open(STORIA, "w", encoding="utf-8") as f:
        f.write(json.dumps({"settimana": "2026-W50", "giorno": "2026-12-12", "giorni": 7, "fermate": 1, "rumore_pct": 80.0,
                            "rifare_usd": 0.0, "controlli": {"fine turno alfa.py": 5}, "errori_tornati": 0,
                            "errori_da_alzare": [], "aiutanti_usd": 1.0, "aiutanti_per_motore": {"opus": 1.0},
                            "senza_prezzo": 0}) + "\n")

    # 1 · JSON: numeri giusti
    r = pagella("--json")
    controlla(r.returncode == 0, "pagella --json: uscita 0", r.stderr[-900:])
    J = json.loads(r.stdout)
    C = {c["controllo"]: c for c in J["controlli"]}
    controlla(list(C)[:3] == ["fine turno alfa.py", "fine turno beta.py", "strumento negato:Bash"]
              or list(C)[:3] == ["fine turno alfa.py", "strumento negato:Bash", "fine turno beta.py"],
              "controlli in ordine di fermate (alfa 2 per prima)", list(C))
    controlla(C["fine turno alfa.py"]["fermate"] == 2, "alfa: 2 fermate nella finestra (quella del 05/12 fuori)", C["fine turno alfa.py"])
    controlla(C["fine turno alfa.py"]["rumore_pct"] == 50.0, "alfa: rumore 50 % (1 riscrittura quasi uguale su 2)", C["fine turno alfa.py"])
    controlla(C["fine turno beta.py"]["fermate"] == 1 and C["fine turno beta.py"]["rumore_pct"] == 0.0, "beta: 1 fermata, rumore 0 %", C["fine turno beta.py"])
    controlla(C["strumento negato:Bash"]["fermate"] == 1 and C["strumento negato:Bash"]["rumore_pct"] is None
              and C["strumento negato:Bash"]["rifare_usd"] > 0, "strumento negato: fermata, costo del rifare (fino al riuso), rumore —",
              C["strumento negato:Bash"])
    controlla(J["fermate"] == 4 and J["rumore_pct"] == 33.3, "totale: 4 fermate, rumore 1 su 3 fine turno = 33.3 %", (J["fermate"], J["rumore_pct"]))
    E = J["errori"]
    controlla(E["tornati"] == 6, "errori tornati nella finestra: 6 (E4 14/12 e 19/12, E20 14/12 e 18/12, RVC E20, E36)", E)
    controlla(E["per_sigla"] == {"E4": 2, "E20": 2, "RVC E20": 1, "E36": 1}, "errori: conto per sigla nella finestra", E["per_sigla"])
    controlla(E["in_tutto"]["E20"] == 3 and E["in_tutto"]["E33"] == 1, "errori: conto in tutto il file (E20: 14/12, 18/12, E50)", E["in_tutto"])
    controlla(sorted(E["da_alzare"]) == ["E20", "E4"], "⬆ solo per chi è tornato 2 o più volte in tutto il file", E["da_alzare"])
    A = J["aiutanti"]
    controlla(abs(A["per_motore"]["opus"]["usd"] - atteso_opus) < 1e-9 and A["per_motore"]["opus"]["chiamate"] == 3,
              "aiutanti opus: 3 chiamate, $ del gemello (quello del 01/12 fuori)", (A, atteso_opus))
    controlla(abs(A["per_motore"]["sonnet"]["usd"] - atteso_sonnet) < 1e-9, "aiutanti sonnet: $ del gemello", (A, atteso_sonnet))
    controlla(A["senza_prezzo"] == {VECCHIO: 4} and abs(A["usd"] - atteso_opus - atteso_sonnet) < 1e-9,
              "motore senza prezzo: niente crash, 4 chiamate contate a parte, mai un prezzo inventato", A)
    controlla(J["settimana"] == "2026-W51" and J["prima"]["settimana"] == "2026-W50", "settimana ISO e riga di confronto", (J["settimana"], J.get("prima")))
    controlla(SPIA not in r.stdout, "JSON: nessuna parola dei messaggi (spia)")

    # 2 · tabella corta, frecce, storia
    r2 = pagella()
    L = r2.stdout.rstrip("\n").split("\n")
    controlla(r2.returncode == 0 and 6 <= len(L) <= 20, "tabella: al massimo 12 righe più le 8 del bilancio (C25)", r2.stdout + r2.stderr[-600:])
    controlla(SPIA not in r2.stdout, "tabella: nessuna parola dei messaggi (spia)")
    testo = r2.stdout
    controlla("rispetto a 2026-W50" in testo and "fermate 4 ▲ (1)" in testo and "rumore 33.3 % ▼ (80.0)" in testo,
              "frecce sulla settimana prima", testo)
    alfa = next((x for x in L if "alfa.py" in x), "")
    beta = next((x for x in L if "beta.py" in x), "")
    controlla("2 ▼ (5)" in alfa and "nuovo" in beta, "frecce per controllo: alfa ▼ da 5, beta nuovo", (alfa, beta))
    # C19 G6 (22/12): settimane con giorni diversi si confrontano AL GIORNO; se la prima non sa i suoi giorni, lo dice
    controlla("non dire meglio o peggio" in testo and "copre" in testo, "settimana prima senza giorni veri: niente giudizio", testo)
    STO = os.path.join(PROJ, "docs", "misure", "pagella-storia.jsonl")
    com_era = open(STO, encoding="utf-8").read()
    gv = json.loads(com_era.strip().split("\n")[-1])["giorni_veri"]
    with open(STO, "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps({**json.loads(x), "giorni_veri": gv / 10} if '"2026-W50"' in x else json.loads(x), ensure_ascii=False)
                          for x in com_era.strip().split("\n")) + "\n")
    rg = pagella().stdout
    controlla("al giorno (" in rg and "fermate 0" in rg and "▼" in rg.split("rispetto a")[1].split("·")[1],
              "stesso registro, settimana prima dieci volte più corta: al giorno le fermate SCENDONO (nei totali salivano)", rg)
    with open(STO, "w", encoding="utf-8") as f:
        f.write(com_era)
    err = next((x for x in L if x.startswith("errori tornati")), "")
    controlla("E20 ×2 ⬆ difesa da alzare (3 in tutto)" in err and "E4 ×2 ⬆" in err and "E36 ×1" in err and "RVC E20 ×1" in err
              and "E33" not in err, "riga degli errori tornati", err)
    aiu = next((x for x in L if x.startswith("aiutanti")), "")
    controlla("opus" in aiu and "sonnet" in aiu and VECCHIO in aiu and "senza prezzo" in aiu, "riga degli aiutanti per motore", aiu)
    S1 = storia()
    controlla([x["settimana"] for x in S1] == ["2026-W50", "2026-W51"], "storia: una riga per la settimana nuova", S1)
    controlla(SPIA not in open(STORIA, encoding="utf-8").read(), "storia: nessuna parola dei messaggi (spia)")

    # 3 · stessa settimana: la riga si aggiorna, non se ne aggiunge un'altra
    r3 = pagella(ora="2026-12-20T20:00")
    S2 = storia()
    controlla(r3.returncode == 0 and [x["settimana"] for x in S2] == ["2026-W50", "2026-W51"] and S2[1]["giorno"] == "2026-12-20",
              "stessa settimana ISO: riga aggiornata, non doppia", S2)
    controlla("rispetto a 2026-W50" in r3.stdout, "stessa settimana: il confronto resta con la settimana prima", r3.stdout)
    # 3b · 28/12: dopo un riavvio il registro copriva mezza giornata e la riga di 7 giorni veri è sparita: resta la lettura più completa
    PIENA = [dict(x, giorni_veri=(x["giorni_veri"] or 0) + 3) if x["settimana"] == "2026-W51" else x for x in S2]
    with open(STORIA, "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in PIENA))
    r3b = pagella(ora="2026-12-20T21:00")
    controlla(storia() == PIENA and "più completa" in r3b.stdout, "stessa settimana: una lettura che copre meno giorni non toglie quella piena", (storia(), r3b.stdout[-300:]))
    with open(STORIA, "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in S2))
    # 4 · settimana dopo: riga nuova e confronto con la W51
    r4 = pagella(ora="2026-12-22T08:00")
    S3 = storia()
    controlla([x["settimana"] for x in S3] == ["2026-W50", "2026-W51", "2026-W52"] and "rispetto a 2026-W51" in r4.stdout,
              "settimana nuova: riga nuova, confronto con la W51", (S3, r4.stdout))
    # 5 · lanciata da un hook: muta
    r5 = pagella(hook=True)
    controlla(r5.returncode == 0 and r5.stdout == "", "da un hook (CLAUDE_PROJECT_DIR): non stampa", r5.stdout[:300])
    # 6 · registro assente: gli errori ci sono lo stesso
    r6 = pagella(reg=os.path.join(CART, "non-c-e.jsonl"), ora="2026-12-19T13:00")
    controlla(r6.returncode == 0 and "registro assente" in r6.stdout and "E20 ×2" in r6.stdout, "registro assente: righe del registro «assente», errori sì",
              r6.stdout + r6.stderr[-400:])
    # 7 · opzioni sbagliate
    r7 = pagella("--giorni", "zero")
    controlla(r7.returncode == 2, "--giorni non numerico → uscita 2", r7.stderr[-200:])
    # 8 · niente commit, niente altri file
    n = subprocess.run(["git", "-C", PROJ, "rev-list", "--count", "HEAD"], capture_output=True, text=True).stdout.strip()
    st = subprocess.run(["git", "-C", PROJ, "status", "--short", "--untracked-files=all"], capture_output=True, text=True).stdout.split("\n")
    controlla(n == "1" and [x for x in st if x.strip()] == ["?? docs/misure/pagella-storia.jsonl"],
              "nessun commit; scrive solo docs/misure/pagella-storia.jsonl", (n, st))
    # 9 · l'aiuto nomina il sottocomando
    r9 = subprocess.run([sys.executable, "-I", REG], capture_output=True, text=True, timeout=30)
    controlla("registro.py pagella" in r9.stdout, "l'aiuto di registro.py spiega `pagella`", r9.stdout[-300:])
finally:
    shutil.rmtree(CART, ignore_errors=True)
print(f"ok {ok_n} controlli · ERRORI: 0")
