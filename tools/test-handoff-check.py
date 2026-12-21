#!/usr/bin/env python3
# Prova dell'hook della soglia (.claude/hooks/handoff-check.py). Uso: python3 -I tools/test-handoff-check.py
import json, os, subprocess, sys, tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "hooks", "handoff-check.py")
casa = tempfile.mkdtemp()
esiti = []


def trascrizione(token, riassunto=False):
    p = os.path.join(casa, f"t{token}{'r' if riassunto else ''}.jsonl")
    with open(p, "w") as f:
        f.write(json.dumps({"message": {"usage": {"input_tokens": 10, "cache_read_input_tokens": token}}}) + "\n")
        if riassunto:  # confine del riassunto, come lo scrive Claude Code (08/12: preTokens 395979, postTokens 14512)
            f.write(json.dumps({"type": "system", "subtype": "compact_boundary",
                                "compactMetadata": {"trigger": "manual", "preTokens": token, "postTokens": 14512}}) + "\n")
    return p


# Progetto finto per la prova C396: riga della catena e file della prova (soglia, fine). Di base nessuna sessione remota.
progetto = tempfile.mkdtemp()
os.makedirs(os.path.join(progetto, "docs", "misure"))


def scrivi_prova(prova_json, sessione="session_01ABCDEFGHIJKL"):
    with open(os.path.join(progetto, "docs", "CHI-FA-COSA.md"), "w", encoding="utf-8") as f:
        f.write(f"| Principale | cerchi | 🟢 🟡 🔴 ⚫ | 500 | `{sessione}` (dalla 499) | — |\n")
    p = os.path.join(progetto, "docs", "misure", "prova-soglia.json")
    if prova_json is None:
        if os.path.exists(p):
            os.remove(p)
    else:
        with open(p, "w", encoding="utf-8") as f:
            json.dump(prova_json, f)


def lancia(sid, token, arg=None, remota="", riassunto=False, percorso=None, **extra):
    dati = {"session_id": sid, "transcript_path": percorso or trascrizione(token, riassunto), **extra}
    amb = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_REMOTE_SESSION_ID", "CTX_SOGLIA")}
    amb.update(HOME=casa, CLAUDE_PROJECT_DIR=progetto)
    if remota:
        amb["CLAUDE_CODE_REMOTE_SESSION_ID"] = remota
    r = subprocess.run([sys.executable, "-I", HOOK] + ([arg] if arg else []), input=json.dumps(dati),
                       capture_output=True, text=True, env=amb, timeout=10)
    return json.loads(r.stdout) if r.stdout.strip() else None


def prova(nome, ok):
    esiti.append(ok)
    print(("OK  " if ok else "NO  ") + nome)


def testo(o):
    return o["hookSpecificOutput"]["additionalContext"] if o else ""


# C455: sessione chiusa (ultimo titolo rosso) → il messaggio di Mario va passato alla nuova, non «rifai le consegne».
def chiusa_t(titolo, nuova=True):
    p = os.path.join(casa, "chiusa.jsonl")
    v = [{"message": {"content": [{"type": "tool_use", "id": "c1", "name": "mcp__claude-code-remote__create_session", "input": {}}]}},
         {"message": {"content": [{"type": "tool_result", "tool_use_id": "c1", "content": '{"id":"session_01NUOVANUOVANUOVANUOVA"}'}]}}] if nuova else []
    v += [{"message": {"content": [{"type": "tool_use", "id": "t1", "name": "mcp__claude-code-remote__set_session_title", "input": {"title": titolo}}]}},
          {"message": {"usage": {"input_tokens": 10, "cache_read_input_tokens": 370_000}}}]
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps(x, ensure_ascii=False) for x in v) + "\n")
    return p
def lancia_t(p, arg=None, sid="ch"):
    amb = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_REMOTE_SESSION_ID", "CTX_SOGLIA")}
    amb.update(HOME=casa, CLAUDE_PROJECT_DIR=progetto)
    r = subprocess.run([sys.executable, "-I", HOOK] + ([arg] if arg else []), input=json.dumps({"session_id": sid, "transcript_path": p}),
                       capture_output=True, text=True, env=amb)
    return r.stdout
o = lancia_t(chiusa_t("🔴 Principale 9 · fatto"))
prova("C455: chiusa → passa il messaggio alla nuova", "MESSAGGIO DOPO L'HANDOFF" in o and "session_01NUOVANUOVANUOVANUOVA" in o and "OBBLIGATORIO" not in o)
o = lancia_t(chiusa_t("📕 Magazzini 6 · fatto", nuova=False))
prova("C455: chiusa senza create_session → la apre Mario", "MESSAGGIO DOPO L'HANDOFF" in o and "la apre Mario" in o)
o = lancia_t(chiusa_t("🟢 Principale 9 · lavora"))
prova("C455: titolo verde oltre soglia → avviso normale", "OBBLIGATORIO" in o and "DOPO L'HANDOFF" not in o)
prova("C455: strumento in una chiusa: avviso della soglia come prima", "OBBLIGATORIO" in lancia_t(chiusa_t("🔴 x"), "tool", sid="ch2"))

# C455: preavviso a soglia-30k (una volta) e consegne prima di fermarsi in giallo oltre 180k (Stop, una volta).
o = lancia("pv", 325_000, "tool")
prova("C455: preavviso a 325k (soglia 350k − 30k)", "PREAVVISO" in testo(o))
prova("C455: preavviso una volta sola", lancia("pv", 326_000, "tool") is None)
def stop_t(titolo, token, sid, attivo=False, remota=""):
    p = os.path.join(casa, f"s{sid}.jsonl")
    v = [{"message": {"content": [{"type": "tool_use", "id": "t1", "name": "mcp__claude-code-remote__set_session_title", "input": {"title": titolo}}]}},
         {"message": {"usage": {"input_tokens": 10, "cache_read_input_tokens": token}}}]
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps(x, ensure_ascii=False) for x in v) + "\n")
    amb = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_REMOTE_SESSION_ID", "CTX_SOGLIA")}
    amb.update(HOME=casa, CLAUDE_PROJECT_DIR=progetto, **({"CLAUDE_CODE_REMOTE_SESSION_ID": remota} if remota else {}))
    return subprocess.run([sys.executable, "-I", HOOK, "stop"], input=json.dumps({"session_id": sid, "transcript_path": p,
                                                                                   "stop_hook_active": attivo}),
                          capture_output=True, text=True, env=amb)
r = stop_t("🟡 Principale 9 ❓1 · scegli", 190_000, "st1")
prova("C455: giallo a 190k → consegne prima di fermarsi", r.returncode == 2 and "consegne" in r.stderr)
prova("C455: giallo, seconda volta → muto", stop_t("🟡 Principale 9 ❓1 · scegli", 191_000, "st1").returncode == 0)
prova("C455: verde a 190k → muto", stop_t("🟢 Principale 9 · lavora", 190_000, "st2").returncode == 0)
prova("C455: giallo a 150k → muto", stop_t("🟡 Principale 9 · scegli", 150_000, "st3").returncode == 0)
# C469 fase 2 (rapporto 14 voce 3): giallo messo dopo il blocco di un altro hook (secondo giro dello Stop) → consegne lo stesso
r = stop_t("🟡 Principale 9 ❓1 · scegli", 190_000, "st4", attivo=True)
prova("C469: giallo al secondo giro dello Stop → consegne prima di fermarsi", r.returncode == 2 and "consegne" in r.stderr)
prova("C469: e poi una volta sola", stop_t("🟡 Principale 9 ❓1 · scegli", 191_000, "st4", attivo=True).returncode == 0)

prova("sotto soglia: messaggio muto", lancia("a", 50_000) is None)
prova("sotto soglia: strumento muto", lancia("a", 50_000, "tool") is None)
o = lancia("a", 360_000, "tool")
prova("oltre soglia dopo uno strumento: avviso completo", "OBBLIGATORIO" in testo(o)
      and o["hookSpecificOutput"]["hookEventName"] == "PostToolUse" and o["systemMessage"].startswith("Soglia 350k"))
prova("secondo strumento oltre soglia: muto", lancia("a", 361_000, "tool") is None)
prova("messaggio dopo l'avviso: riga corta", "ancora da fare" in testo(lancia("a", 362_000)))
prova("dentro un aiutante: muto", lancia("b", 360_000, "tool", agent_id="x") is None)
prova("messaggio oltre soglia la prima volta: avviso completo", "OBBLIGATORIO" in testo(lancia("c", 355_000)))
# C6 15-1 (mutazione H3 sopravvissuta): dopo una pausa oltre l'ora tutto il contesto sta in cache_creation: deve contare.
pu = os.path.join(casa, "u151.jsonl")
with open(pu, "w") as f:
    f.write(json.dumps({"message": {"usage": {"input_tokens": 10, "cache_read_input_tokens": 0,
                                              "cache_creation_input_tokens": 360_000}}}) + "\n")
prova("C6 15-1: contesto tutto in cache_creation (dopo una pausa) → avviso completo", "OBBLIGATORIO" in testo(lancia("u151", 0, percorso=pu)))
# C6 15-2 (mutazione H2 sopravvissuta): muta solo la chiamata di un mod («toolu_plugin_»), mai quella del modello («toolu_01…»).
prova("C6 15-2: strumento del modello oltre soglia → avviso completo",
      "OBBLIGATORIO" in testo(lancia("g152", 360_000, "tool", tool_use_id="toolu_01abc")))
prova("C6 15-2: strumento di un mod oltre soglia → muto", lancia("g152b", 360_000, "tool", tool_use_id="toolu_plugin_x") is None)
prova("dopo una compressione: avviso completo", "OBBLIGATORIO" in testo(lancia("d", 10_000, "compact")))
prova("messaggio dopo la compressione: di nuovo completo", "OBBLIGATORIO" in testo(lancia("d", 10_000)))
prova("dopo una compressione: rileggere i messaggi di Mario interi (C469 rapporto 12 voce 11)",
      "tools/consegne.py miei" in testo(lancia("d9", 10_000, "compact")))
for _ in range(60):
    ultimo = lancia("e", 1_000)
prova("60 messaggi sotto soglia: muto (niente regola dei 40)", ultimo is None)
prova("messaggio oltre soglia: avviso col numero dei messaggi", "61 messaggi" in testo(lancia("e", 351_000)))
prova("gli strumenti non contano come messaggi", lancia("f", 1_000, "tool") is None
      and not os.path.exists(os.path.join(casa, ".claude", "handoff-check", "f.json")))

# C396: prova della soglia solo per la sessione della catena Principale, con fine e tetto.
DOMANI = __import__("datetime").date.fromordinal(__import__("datetime").date.today().toordinal() + 1).isoformat()
IERI = __import__("datetime").date.fromordinal(__import__("datetime").date.today().toordinal() - 1).isoformat()
scrivi_prova({"catena": "Principale", "soglia": 350000, "fino_al": DOMANI})
prova("C396: la sessione Principale a 300k lavora ancora", lancia("p1", 300_000, remota="cse_01ABCDEFGHIJKL") is None)
o = lancia("p2", 351_000, remota="cse_01ABCDEFGHIJKL")
prova("C396: la sessione Principale a 351k ha l'avviso «soglia 350k»", "soglia 350k" in testo(o))
prova("C469 C1: un'altra chat alla soglia di base 350k", "OBBLIGATORIO" in testo(lancia("p3", 360_000, remota="cse_01ALTRASESSIONE")))
prova("C469 C1: senza numero della sessione: 350k", "OBBLIGATORIO" in testo(lancia("p4", 360_000)))
scrivi_prova({"catena": "Principale", "soglia": 900000, "fino_al": DOMANI})
prova("C396: soglia oltre il tetto → 350k", "soglia 350k" in testo(lancia("p5", 351_000, remota="cse_01ABCDEFGHIJKL")))
scrivi_prova({"catena": "Principale", "soglia": 350000, "fino_al": IERI})
prova("C396: prova finita (data passata) → 350k di base", "OBBLIGATORIO" in testo(lancia("p6", 360_000, remota="cse_01ABCDEFGHIJKL")))
scrivi_prova({"catena": "Principale", "soglia": 300000, "fino_al": DOMANI})
prova("catena con soglia sua più bassa (300k): avviso a 310k", "soglia 300k" in testo(lancia("p8", 310_000, remota="cse_01ABCDEFGHIJKL")))
prova("C469 C1: a 310k una chat qualunque lavora ancora", lancia("p9", 310_000, remota="cse_01ALTRASESSIONE") is None)
scrivi_prova(None)
prova("C396: senza il file della prova → 350k di base", "OBBLIGATORIO" in testo(lancia("p7", 360_000, remota="cse_01ABCDEFGHIJKL")))

# C528 (Mario 20/11 «1 si»): sveglia (send_later) di 60 minuti o più con la chat oltre 250k → prima le consegne, una volta.
def sveglia(sid, token, agente=None, **inp):
    fuori = {"agent_id": agente} if agente else {}
    return lancia(sid, token, "sveglia", tool_name="mcp__claude-code-remote__send_later", tool_input=inp, **fuori)


def negata(o):
    h = (o or {}).get("hookSpecificOutput") or {}
    return h.get("permissionDecision") == "deny" and "C528" in h.get("permissionDecisionReason", "")


_ora = __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
_roma = _ora.astimezone(__import__("zoneinfo").ZoneInfo("Europe/Rome"))
prova("C528: 260k, sveglia fra 90 minuti → negata, prima le consegne", negata(sveglia("s1", 260_000, delay_minutes=90)))
prova("C528: la stessa sveglia rifatta passa (una volta per sessione: 8 di 8, cambio account)",
      sveglia("s1", 260_000, delay_minutes=90) is None)
prova("C528: 260k, sveglia fra 60 minuti (memoria veloce già scaduta) → negata", negata(sveglia("s2", 260_000, delay_minutes=60)))
prova("C528: 260k, sveglia fra 30 minuti → passa", sveglia("s3", 260_000, delay_minutes=30) is None)
prova("C528: 240k, sveglia fra 3 ore → passa (sotto 250k)", sveglia("s4", 240_000, delay_minutes=180) is None)
prova("C528: 260k, «at» ora locale [Europe/Rome] fra 3 ore → negata", negata(sveglia(
    "s5", 260_000, at=(_roma + __import__("datetime").timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%S") + "[Europe/Rome]")))
prova("C528: 260k, «at» RFC3339 fra 20 minuti → passa", sveglia(
    "s6", 260_000, at=(_ora + __import__("datetime").timedelta(minutes=20)).strftime("%Y-%m-%dT%H:%M:%SZ")) is None)
prova("C528: 260k, «at» RFC3339 con offset fra 2 ore → negata", negata(sveglia(
    "s7", 260_000, at=(_roma + __import__("datetime").timedelta(hours=2)).isoformat(timespec="seconds"))))
prova("C528: «at» illeggibile → passa (mai bloccare per sbaglio)", sveglia("s8", 260_000, at="domani mattina") is None)
prova("C528: dentro un aiutante (agent_id) → passa", sveglia("s9", 260_000, agente="a1", delay_minutes=90) is None)

# C575 D1: interruttore unico .claude/riassunto.json (metodo per catena); prova-soglia.json dà solo la soglia (G3).
RJ = os.path.join(progetto, ".claude", "riassunto.json")
locale = os.path.join(progetto, ".claude", "settings.local.json")
os.makedirs(os.path.dirname(locale), exist_ok=True)
VECCHIA = "senza" + "_consegne"  # chiave della prova di prima in prova-soglia.json: dal G3 nessuno la legge più


def scrivi_rj(catene, **cima):
    with open(RJ, "w", encoding="utf-8") as f:
        json.dump({"metodo": "consegne", "finestra": 395000, "da_fermo": True, "preavvisi": [200000, 270000],
                   "catene": catene, **cima}, f)


def scrivi_locale(d):
    with open(locale, "w") as f:
        json.dump(d, f)


# C575: catena col metodo «riassunto» (finestra 395000 → «/compact» da 325k; preavvisi spenti qui): mai consegne.
R = "cse_01ABCDEFGHIJKL"
scrivi_prova({"catena": "Principale", "soglia": 350000})
scrivi_rj({"Principale": {"metodo": "riassunto", "fino_al": "2099-12-31"}}, da_fermo=False, preavvisi=[])
if os.path.exists(locale):
    os.remove(locale)
prova("C575: 290k sotto la soglia → muto", lancia("z1", 290_000, remota=R) is None)
prova("C575: file locale scritto se manca (finestra 395000, riassunto da fermo spento)",
      os.path.exists(locale) and json.load(open(locale)) == {"autoCompactWindow": 395000, "idleCompaction": False})
# C575 (08/12): il file della prova di prima ha solo la finestra → si aggiunge la chiave, le altre restano.
with open(locale, "w") as f:
    json.dump({"autoCompactWindow": 395000, "altra": 1}, f)
lancia("z1", 290_000, remota=R)
prova("C575: file locale vecchio → «idleCompaction» aggiunto, le altre chiavi restano",
      json.load(open(locale)) == {"autoCompactWindow": 395000, "altra": 1, "idleCompaction": False})
with open(locale, "w") as f:
    f.write("{rotto")
lancia("z1", 290_000, remota=R)
prova("C575: file locale illeggibile → lasciato com'è", open(locale).read() == "{rotto")
os.remove(locale)
t = testo(lancia("z2", 330_000, remota=R))
prova("C575: 330k → chiede «/compact» a Mario, niente consegne", "/compact" in t and "HANDOFF" not in t)
t = testo(lancia("z2", 340_000, remota=R))
prova("C575: messaggio dopo → solo la riga corta", "ricorda a Mario" in t and "HANDOFF" not in t)
prova("C575: durante il turno, dopo la richiesta → muto", lancia("z2", 345_000, "tool", remota=R) is None)
t = testo(lancia("z2", 120_000, "compact", remota=R))
prova("C575: dopo il riassunto → rileggi e continua, niente consegne", "RIASSUNTO FATTO" in t and "HANDOFF" not in t)
prova("C575: primo messaggio dopo il riassunto, nel registro ancora 396k prima del confine → muto",
      lancia("z2", 396_000, remota=R, riassunto=True) is None)
prova("C575: dopo il riassunto, 150k → muto (nessuna consegna)", lancia("z2", 150_000, remota=R) is None)
t = testo(lancia("z2", 330_000, remota=R))
prova("C575: giro dopo, di nuovo a 330k → chiede di nuovo «/compact»", "/compact" in t and "HANDOFF" not in t)
prova("C575: sveglia lunga a 330k → passa (niente consegne da fare prima)",
      lancia("z3", 330_000, "sveglia", remota=R, tool_name="mcp__claude-code-remote__send_later",
             tool_input={"delay_minutes": 90}) is None)
prova("C575: un'altra chat a 360k → consegne come sempre",
      "OBBLIGATORIO" in testo(lancia("z4", 360_000, remota="cse_01ALTRASESSIONE")))
scrivi_rj({"Principale": {"metodo": "riassunto", "fino_al": "2020-01-01"}}, da_fermo=False, preavvisi=[])
prova("C575: prova finita (fino_al passato) → consegne a 350k come sempre",
      "OBBLIGATORIO" in testo(lancia("z5", 360_000, remota=R)))

scrivi_prova({"catena": "Principale", "soglia": 350000})
scrivi_rj({"Principale": {"metodo": "riassunto", "fino_al": "2099-12-31"}})
scrivi_locale({"autoCompactWindow": 395000, "idleCompaction": False, "altra": 1})
t = testo(lancia("d1", 351_000, remota=R))
prova("D1 caso 1: catena col metodo riassunto a 351k → nessun handoff (chiede «/compact»)", "HANDOFF" not in t and "/compact" in t)
prova("D1 caso 5: da_fermo vero → «idleCompaction» tolta, finestra 395000, le altre chiavi restano",
      json.load(open(locale)) == {"autoCompactWindow": 395000, "altra": 1})
prova("D1 caso 6: rete a 324k → niente richiesta di «/compact» (D2: lì arriva solo il 2° preavviso)",
      "/compact" not in testo(lancia("d6", 324_000, remota=R)))
prova("D1 caso 6: rete a 326k → chiede «/compact»", "/compact" in testo(lancia("d6b", 326_000, remota=R)))
scrivi_rj({"Principale": {"metodo": "riassunto", "fino_al": "2099-12-31"}}, da_fermo=False)
lancia("d5", 100_000, remota=R)
prova("D1: da_fermo falso → «idleCompaction»: false scritta", json.load(open(locale)).get("idleCompaction") is False)
scrivi_rj({"Altra": {"metodo": "riassunto", "fino_al": "2099-12-31"}})
prova("D1 caso 2: catena non scritta a 351k → handoff come oggi", "OBBLIGATORIO" in testo(lancia("d2", 351_000, remota=R)))
scrivi_rj({"Principale": {"metodo": "riassunto", "fino_al": "2020-01-01"}})
scrivi_locale({"autoCompactWindow": 395000, "idleCompaction": False, "altra": 1})
prova("D1 caso 3: fino_al passato → handoff", "OBBLIGATORIO" in testo(lancia("d3", 351_000, remota=R)))
prova("D1 caso 7: metodo tornato a consegne → chiavi tolte dal file locale (torna il 600000 del progetto)",
      json.load(open(locale)) == {"altra": 1})
scrivi_rj({"Principale": {"metodo": "riassunto", "fino_al": "2099-12-31"}})  # C575 D2: due preavvisi (200k, 270k)
prova("D2: 199k → muto", lancia("p", 199_000, remota=R) is None)
t = testo(lancia("p", 201_000, remota=R))
prova("C6 13-4a (era D2): 201k → 1° avviso (T-P1) senza la promessa non provata del riassunto «da fermo»",
      "1° avviso" in t and "PRIMA di chiudere ogni turno" in t and "fa partire" not in t and "da fermo" not in t)
prova("D2: 230k dopo il 1° avviso → muto", lancia("p", 230_000, "tool", remota=R) is None)
t = testo(lancia("p", 271_000, "tool", remota=R))
prova("D2: 271k → 2° avviso (T-P2)", "2° avviso" in t and "commit e push" in t)
lancia("p", 15_000, "compact", remota=R)
prova("D2: dopo il riassunto, di nuovo 201k → 1° avviso", "1° avviso" in testo(lancia("p", 201_000, remota=R)))
t = testo(lancia("p2", 275_000, remota=R))
prova("D2: primo controllo a 275k → solo il 2° avviso, poi 280k muto",
      "2° avviso" in t and "1° avviso" not in t and lancia("p2", 280_000, remota=R) is None)
T_DOPO = ("RIASSUNTO FATTO: NIENTE consegne, si continua qui. Leggi il PONTE DEL RIASSUNTO qui accanto (parti A e B) e "
          "riprendi dal punto in cui eri. Se il ponte non c'è: python3 -I .claude/hooks/ponte-riassunto.py dopo --a-mano")
prova("D3: dopo il riassunto col metodo riassunto → esattamente T-DOPO (niente numero)", testo(lancia("p4", 15_000, "compact", remota=R)) == T_DOPO)
scrivi_prova(None)
prova("D1: riassunto.json senza prova-soglia.json → vale lo stesso (T-DOPO dopo il riassunto)", testo(lancia("p5", 15_000, "compact", remota=R)) == T_DOPO)
scrivi_prova({"catena": "Principale", "soglia": 350000})
o = lancia("p3", 201_000, remota=R)
prova("D2: i preavvisi vanno nel contesto, niente systemMessage", o is not None and "systemMessage" not in o)
# C575 B301 (Mario 10/12 «non voglio rompere nulla»): catena col riassunto e «rete»: «consegne» → mai «/compact» a mano;
# se il riassunto non parte, dai 355k il metodo di prima (consegne subito; C3: prima partiva a 320k, prima del riassunto a 345k).
scrivi_rj({"Principale": {"metodo": "riassunto", "fino_al": "2099-12-31", "quiz": "giorno", "rete": "consegne"}})
scrivi_locale({"altra": 1})
prova("B301: 201k → 1° avviso del riassunto e finestra 395000 scritta",
      "1° avviso" in testo(lancia("b1", 201_000, remota=R)) and json.load(open(locale)).get("autoCompactWindow") == 395000)
prova("B301: 326k → niente «/compact», niente consegne", (lambda t: "/compact" not in t and "OBBLIGATORIO" not in t)(testo(lancia("b2", 326_000, remota=R))))
prova("C3: 344k (riassunto della r2 a 345k) → niente preavviso né consegne", (lambda t: "PREAVVISO" not in t and "OBBLIGATORIO" not in t)(testo(lancia("b3", 344_000, remota=R))))
t = testo(lancia("b4", 356_000, remota=R))
prova("B301: 356k → consegne come prima, niente «/compact»", "OBBLIGATORIO" in t and "/compact" not in t)
prova("B301: dopo il riassunto → T-DOPO (niente consegne)", testo(lancia("b5", 15_000, "compact", remota=R)) == T_DOPO)
# C575 P2 (Mario 10/12 «tutte le sessioni con compattazione ottimizzata»): riassunto e «rete» in cima valgono per tutte
scrivi_rj({}, metodo="riassunto", quiz="giorno", rete="consegne")
prova("P2: rete in cima, 326k → niente «/compact», niente consegne", (lambda t: "/compact" not in t and "OBBLIGATORIO" not in t)(testo(lancia("c1", 326_000, remota=R))))
t = testo(lancia("c2", 356_000, remota=R))
prova("P2: rete in cima, 356k → consegne come prima", "OBBLIGATORIO" in t and "/compact" not in t)
prova("C3: rete in cima, ferma in giallo a 340k → niente consegne (il riassunto può essere a 345k)",
      stop_t("🟡 Principale 9 ❓1 · scegli", 340_000, "c3", remota=R).returncode == 0)
prova("C3: rete in cima, ferma in giallo a 356k → consegne prima di fermarsi (riassunto davvero non partito)",
      stop_t("🟡 Principale 9 ❓1 · scegli", 356_000, "c4", remota=R).returncode == 2)
# Catena tornata alle consegne con la finestra corta di settings.json (395000 → riassunto a 300k): mano passata a 200k
imp = os.path.join(progetto, ".claude", "settings.json")
with open(imp, "w", encoding="utf-8") as f:
    json.dump({"autoCompactWindow": 395000}, f)
scrivi_rj({"Principale": {"metodo": "consegne", "fermata": "x"}}, metodo="riassunto", quiz="giorno", rete="consegne")
prova("P2: alle consegne con finestra 395000, 201k → consegne prima del riassunto", "OBBLIGATORIO" in testo(lancia("c3", 201_000, remota=R)))
prova("P2: alle consegne con finestra 395000, 150k → niente consegne", "OBBLIGATORIO" not in testo(lancia("c4", 150_000, remota=R)))
with open(imp, "w", encoding="utf-8") as f:
    json.dump({"autoCompactWindow": 600000}, f)
prova("P2: alle consegne con finestra 600000, 201k → niente consegne (soglia 350k)", "OBBLIGATORIO" not in testo(lancia("c5", 201_000, remota=R)))
os.remove(imp)
os.remove(RJ)
scrivi_prova({"catene": [{"catena": "Principale", "soglia": 300000, VECCHIA: True, "finestra": 395000, "fino_al": "2099-12-31"}]})
scrivi_locale({"altra": 1})
t = testo(lancia("d4", 310_000, remota=R))
prova("G3: senza riassunto.json la chiave vecchia di prova-soglia.json non conta → consegne alla sua soglia (300k), niente «/compact»",
      "OBBLIGATORIO" in t and "/compact" not in t)
prova("G3: senza riassunto.json la «finestra» di prova-soglia.json non tocca il file locale", json.load(open(locale)) == {"altra": 1})
scrivi_prova(None)
os.remove(locale)

# C575 A1: un aiutante che si riassume fa partire l'hook «compact» col session_id del padre: deve tacere (contatore giusto).
prova("C575 A1: compressione di un aiutante → nessun testo, nessuno stato scritto",
      lancia("a1", 10_000, "compact", agent_id="a") is None
      and not os.path.exists(os.path.join(casa, ".claude", "handoff-check", "a1.json")))
prova("C575 A1: stessa compressione senza agent_id → testo come sempre", "OBBLIGATORIO" in testo(lancia("a1b", 10_000, "compact")))

prova("C575 A5: chat non in prova dopo una compressione → rimanda al PONTE, niente «INTERI»",
      "INTERI" not in testo(lancia("a5", 10_000, "compact")) and "PONTE" in testo(lancia("a5b", 10_000, "compact")))

print(f"{sum(esiti)}/{len(esiti)} prove dell'hook della soglia verdi")
sys.exit(0 if all(esiti) else 1)
