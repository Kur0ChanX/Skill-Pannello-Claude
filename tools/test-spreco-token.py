#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/spreco-token.py (C433): muto se va tutto bene, una riga sola con un'anomalia;
# totale della sessione in archivio/consumo/; somma per account all'avvio.
# Uso: python3 -I tools/test-spreco-token.py
import json, os, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "spreco-token.py")
TMP = tempfile.mkdtemp()
os.makedirs(os.path.join(TMP, ".git"))
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def utente(t):
    return {"type": "user", "message": {"role": "user", "content": t}}


def esito(testo="ok"):
    return {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t", "content": testo}]}}


def claude(mid, ctx, out=500, strumento=None, ingresso=None, motore=None):
    c = [{"type": "tool_use", "id": "t", "name": strumento, "input": ingresso or {}}] if strumento else [{"type": "text", "text": "x"}]
    v = {"type": "assistant", "message": {"id": mid, "content": c, "usage": {
        "input_tokens": 10, "cache_read_input_tokens": ctx - 10, "cache_creation_input_tokens": 0, "output_tokens": out}}}
    if motore:
        v["message"]["model"] = motore
    return v


def lancia(modo, voci=None, sessione="s1", acc="conto-A", oggi="2026-11-03", **extra):
    percorso = os.path.join(TMP, "t.jsonl")
    with open(percorso, "w", encoding="utf-8") as f:
        for v in voci or []:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    stato = os.path.join(TMP, ".git", "spreco-" + "".join(c for c in sessione if c.isalnum())[:12] + ".json")
    if voci is not None and os.path.exists(stato):  # qui il registro si riscrive da capo (dal vivo cresce e basta): segno di prima via
        with open(stato, encoding="utf-8") as f:
            st = json.load(f)
        st.pop("contato", None)
        with open(stato, "w", encoding="utf-8") as f:
            json.dump(st, f, ensure_ascii=False)
    dati = dict({"session_id": sessione, "transcript_path": percorso}, **extra)
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=TMP, CLAUDE_CODE_ACCOUNT_UUID=acc, SPRECO_OGGI=oggi, SPRECO_NO_GIT="1")
    r = subprocess.run([sys.executable, "-I", HOOK, modo], input=json.dumps(dati), capture_output=True, text=True, timeout=30, env=amb)
    return r.returncode, r.stdout


BASE = [utente("ciao"), claude("a", 60_000), utente("fai x")]
# Turno normale: muto.
c, out = lancia("fine", BASE + [claude("b", 70_000, strumento="Bash", ingresso={"command": "ls"}), esito(), claude("c", 72_000)])
controlla(c == 0 and out == "", "fine, turno normale: muto", out)
c, out = lancia("inizio")
controlla(c == 0 and out == "", "inizio dopo un turno normale: muto", out)
# C25 (29/12): il turno va da un salvataggio all'altro, non dall'ultimo messaggio. Un messaggio o una notifica a lavoro in
# corso, e il pezzo dopo un blocco dello Stop, non fanno perdere token: il 28/12 ne mancavano 390 mila su 1,16 milioni.
REG = os.path.join(TMP, "intero.jsonl")


def in_coda(*nuove):
    with open(REG, "a", encoding="utf-8") as f:
        for v in nuove:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")


def intero(modo, sess="sint", **extra):
    out = lancia(modo, sessione=sess, transcript_path=REG, **extra)[1]
    p = os.path.join(TMP, ".git", "consumo", f"2026-11-03-{sess}.json")
    if not os.path.exists(p):
        return out, 0, 0
    with open(p, encoding="utf-8") as f:
        t = json.load(f)
    return out, t["uscita"], t["turni"]


in_coda(utente("[AVVIO]"), claude("v1", 50_000, out=7_000))  # storia di prima: la chat riparte in un contenitore nuovo
intero("inizio")
in_coda(utente("fai x"), claude("i1", 60_000, out=1_000), utente("<task-notification>finito</task-notification>"), claude("i2", 61_000, out=200))
intero("inizio")  # il messaggio a lavoro in corso fa partire anche l'aggancio d'inizio
in_coda(claude("i3", 62_000, out=30))
controlla(intero("fine")[1:] == (1_230, 1), "un messaggio a lavoro in corso: contato anche ciò che c'era prima, la storia vecchia no", intero("inizio"))
in_coda({"type": "user", "isMeta": True, "message": {"content": "Stop hook feedback:\n[command hook 5]: manca"}}, claude("i4", 63_000, out=4))
controlla(intero("fine", stop_hook_active=True)[1:] == (1_230, 1), "secondo Stop: non è un turno in più")
intero("inizio")
in_coda(utente("ancora"), claude("i5", 64_000, out=500))
controlla(intero("fine")[1:] == (1_734, 2), "il pezzo dopo un blocco dello Stop entra nel conto dopo")
intero("inizio")
controlla(intero("fine")[1:] == (1_734, 3), "niente di nuovo: niente contato due volte")
in_coda(claude("i5", 64_000, out=500))
controlla(intero("fine")[1] == 1_734, "la coda di un messaggio già contato, scritta tardi: non si riconta")
os.remove(REG)
in_coda(utente("[AVVIO]"), claude("k1", 60_000, out=10))
intero("inizio", "slungo")
in_coda(utente("vai"), *[claude(f"k{i}", 60_000 + i, out=10, strumento="Bash", ingresso={"command": "x" * 60_000}) for i in range(2, 102)])
controlla(intero("fine", "slungo")[1] == 1_000, "un turno di oltre 4 MB si conta tutto", intero("inizio", "slungo"))
os.remove(REG)
# Uscita enorme + giro a vuoto + contesto cresciuto: detto al messaggio dopo, una volta sola.
grande = "x" * 50 * 1024
giro = [claude(f"g{i}", 80_000 + i, strumento="Bash", ingresso={"command": "git status"}) for i in range(4)]
voci = BASE + [claude("b", 70_000, strumento="Read", ingresso={"file_path": "/a"}), esito(grande)]
for g in giro:
    voci += [g, esito()]
voci += [claude("z", 190_000)]
c, out = lancia("fine", voci)
controlla(c == 0 and out == "", "fine: non parla mai da sé (zero token)", out)
c, out = lancia("inizio")
controlla("SPRECO TOKEN" in out and "50 KB" in out and "giro a vuoto" in out and "130k" in out and "UNA riga" in out,
          "inizio: anomalie del turno prima in una riga", out)
c, out = lancia("inizio")
controlla(out == "", "dette una volta sola", out)
# Messaggi divisi in più righe con lo stesso id: contati una volta.
doppio = claude("d", 75_000, out=20_000)
c, out = lancia("fine", BASE + [doppio, doppio])
c, out = lancia("inizio")
controlla(out == "", "stesso id due volte: 20k scritti, non 40k (sotto il tetto)", out)
# C19 (Mario 22/12): col modo «da solo» acceso i turni lunghi li ha chiesti lui: niente avviso a 40k scritti o +130k di
# contesto; oltre 100k scritti sì; un comando a vuoto si dice sempre. Modo spento, scaduto o di un'altra chat: come prima.
SOLO = os.path.join(TMP, ".git", "da-solo")
os.makedirs(SOLO)


def da_solo(sessione="s-solo", **stato):
    with open(os.path.join(SOLO, sessione + ".json"), "w", encoding="utf-8") as f:
        json.dump(stato, f)


lungo = BASE + [claude("w1", 75_000, out=40_000), claude("w2", 200_000)]
ACCESO = {"attivo": True, "fino": "2099-01-01T00:00:00+00:00"}
for nome, stato, parla in (("acceso", ACCESO, False), ("spento", {**ACCESO, "attivo": False}, True),
                           ("scaduto", {**ACCESO, "fino": "2020-01-01T00:00:00+00:00"}, True)):
    da_solo(**stato)
    lancia("fine", lungo, sessione="s-solo")
    out = lancia("inizio", sessione="s-solo")[1]
    controlla(("40k token scritti" in out) == parla and ("un turno ha aggiunto" in out) == parla, f"«da solo» {nome}: turno lungo " + ("detto" if parla else "muto"), out)
da_solo(**ACCESO)
lancia("fine", BASE + [claude("w3", 75_000, out=120_000)], sessione="s-solo")
out = lancia("inizio", sessione="s-solo")[1]
controlla("120k token scritti" in out, "«da solo» acceso, oltre 100k scritti: detto", out)
lancia("fine", voci, sessione="s-solo")
out = lancia("inizio", sessione="s-solo")[1]
controlla("giro a vuoto" in out and "50 KB" in out, "«da solo» acceso: comando a vuoto e uscita enorme detti lo stesso", out)
lancia("fine", lungo, sessione="s-altra")
out = lancia("inizio", sessione="s-altra")[1]
controlla("40k token scritti" in out, "«da solo» acceso in un'altra chat: qui come prima", out)
os.remove(os.path.join(SOLO, "s-solo.json"))
# Avvio pesante.
c, out = lancia("fine", [utente("[AVVIO]"), claude("a", 150_000)], sessione="s2")
c, out = lancia("inizio", sessione="s2")
controlla("avvio pesante" in out, "primo turno oltre il tetto: avvio pesante", out)
# C469 A10: sessione che lavora tutta in un turno: avvio leggero (12 chiamate a 90k), poi lavoro fino a 175k → niente allarme
lungo = [utente("[AVVIO]")] + [claude(f"l{i}", 90_000) for i in range(12)] + [claude(f"w{i}", 100_000 + i * 15_000) for i in range(6)]
lancia("fine", lungo, sessione="s2b")
out = lancia("inizio", sessione="s2b")[1]
controlla("avvio pesante" not in out and "aggiunto" not in out, "A10: lavoro tutto nel primo turno, avvio leggero: muto", out)
# Ripetuto dal vivo: al 3° uguale una riga, poi silenzio. Uguale = stesso comando E stesso esito (C25, 29/12).


def dal_vivo(comando, esito_vivo, sessione="s3", descrizione="", **extra):
    risposta = {} if esito_vivo is None else {"tool_response": {"stdout": esito_vivo, "stderr": ""}}
    return lancia("tool", sessione=sessione, tool_name="Bash", tool_input={"command": comando, "description": descrizione}, **{**risposta, **extra})[1]


lancia("inizio", sessione="s3")
uscite = [dal_vivo("git log", "a1") for _ in range(4)]
controlla(uscite[:2] == ["", ""] and "3 volte" in uscite[2] and uscite[3] == "", "tool: avviso al 3° giro uguale, una volta", uscite)
controlla(dal_vivo("git diff", "a1") == "", "tool: comando diverso muto")
lancia("inizio", sessione="s3")
controlla(dal_vivo("git log", "a1") == "", "tool: turno nuovo, conti azzerati")
lancia("inizio", sessione="s3")
uscite = [dal_vivo("git push -u origin r", f"{i}aa..{i}bb  r -> r") for i in range(6)]
controlla(uscite == [""] * 6, "tool: 6 push riusciti, ognuno col suo commit = lavoro, muto (28/12: 7 in un turno)", uscite)
uscite = [dal_vivo("git add -A", "") for _ in range(5)]
controlla(uscite == [""] * 5, "tool: un comando che non risponde niente non prova un giro a vuoto", uscite)
uscite = [dal_vivo("ls", "a b", descrizione=f"Guarda {i}") for i in range(3)]
controlla("3 volte" in uscite[2], "tool: cambia solo la descrizione = stesso comando", uscite)
lancia("inizio", sessione="s3")
uscite = [dal_vivo("npm test", None, hook_event_name="PostToolUseFailure", error=f"Exit code 1\nmanca express ({i}.31 s, 05:1{i})") for i in range(3)]
controlla("3 volte" in uscite[2] and json.loads(uscite[2])["hookSpecificOutput"]["hookEventName"] == "PostToolUseFailure",
          "tool: stesso errore 3 volte, cambia solo il tempo = avviso nel formato dei falliti", uscite)
uscite = [dal_vivo("npm run x", None, hook_event_name="PostToolUseFailure", error=f"Exit code 1\n{9 - i} prove rosse") for i in range(4)]
controlla(uscite == [""] * 4, "tool: le prove rosse calano = si va avanti, muto", uscite)
# Lo stesso conto a fine turno, dal registro: lì ci sono anche le chiamate negate, che non fanno partire nessun aggancio.
for nome, esiti, parla in (("3 volte negato", ["Permission denied"] * 3, True), ("3 push riusciti", ["1a..2b", "2b..3c", "3c..4d"], False)):
    voci_g = list(BASE)
    for i, e in enumerate(esiti):
        voci_g += [claude(f"n{i}", 70_000 + i, strumento="Bash", ingresso={"command": "git push", "description": f"d{i}"}), esito(e)]
    lancia("fine", voci_g, sessione="s3g")
    out = lancia("inizio", sessione="s3g")[1]
    controlla(("giro a vuoto" in out) == parla, f"fine: {nome} → " + ("detto" if parla else "muto"), out)
for posto in ("casa/modelli/.claude/settings.json.modello", ".claude/settings.json"):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", posto)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            falliti = json.load(f)["hooks"].get("PostToolUseFailure", [])
        controlla(any("spreco-token.py" in h["command"] and " tool" in h["command"] for g in falliti for h in g["hooks"]),
                  f"{posto}: i comandi falliti arrivano al conto")
# C469 fase 2 (rapporto 13 M6): 4 aiutanti lanciati insieme fanno lo stesso primo Glob: non è un comando ripetuto.
lancia("inizio", sessione="s4")
uscite = [lancia("tool", sessione="s4", tool_name="Glob", tool_input={"pattern": "**/*.md"}, tool_response="a.md", agent_id=f"ag{i}")[1] for i in range(4)]
controlla(uscite == ["", "", "", ""], "tool: stesso comando in 4 aiutanti diversi = muto", uscite)
uscite = [lancia("tool", sessione="s4", tool_name="Glob", tool_input={"pattern": "**/*.md"}, tool_response="a.md", agent_id="ag9")[1] for _ in range(3)]
controlla("3 volte" in uscite[2], "tool: 3 volte nello stesso aiutante = avviso", uscite)
# Mario 25/12: motore e pensiero li sceglie lui; il kit li fissava su «medium» e vinceva sul pulsante dell'app.
modello = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "casa", "modelli", ".claude", "settings.json.modello")
if os.path.exists(modello):  # solo nella casa del kit
    with open(modello, encoding="utf-8") as f:
        chiavi = json.load(f)
    controlla("effortLevel" not in chiavi and "model" not in chiavi, "il modello non fissa né il pensiero né il motore", list(chiavi))
# Totale del giorno della sessione.
# C434: il totale sta in .git/consumo (la scorta lo copia nel ramo), mai fra i file del progetto.
with open(os.path.join(TMP, ".git", "consumo", "2026-11-03-s1.json"), encoding="utf-8") as f:
    tot = json.load(f)
controlla(tot["turni"] == 3 and tot["account"] != "conto-A" and len(tot["account"]) == 6 and tot["anomalie"], "totale in .git/consumo, account coperto", tot)
controlla(not os.path.exists(os.path.join(TMP, "archivio", "consumo")), "niente file nuovi fra quelli del progetto (C434)")
controlla("aiutanti" in tot and tot.get("strumenti", 0) >= 0, "A10: aiutanti e strumenti del giorno nel totale", tot)
# Avvio: account con ieri 2 volte la media → una riga; account normale → muto. I giorni vecchi arrivano dal ramo
# (archivio/consumo), quello di ieri di questo contenitore da .git/consumo.
cons = os.path.join(TMP, "archivio", "consumo")
os.makedirs(cons)
for nome in os.listdir(os.path.join(TMP, ".git", "consumo")):
    os.remove(os.path.join(TMP, ".git", "consumo", nome))
for giorno, peso in (("2026-10-28", 100_000), ("2026-10-29", 120_000), ("2026-10-30", 80_000)):
    with open(os.path.join(cons, f"{giorno}-x.json"), "w") as f:
        json.dump({"account": "aaa111", "peso": peso}, f)
with open(os.path.join(TMP, ".git", "consumo", "2026-11-02-x.json"), "w") as f:
    json.dump({"account": "aaa111", "peso": 300_000}, f)
c, out = lancia("avvio")
controlla("account aaa111" in out and "3.0 volte" in out, "avvio: account oltre la media → una riga", out)
controlla("1 sessioni (prima 1 al giorno), 300k a sessione (prima 100k), 0 avvii pesanti" in out and "niente letture" in out,
          "avvio: sessioni e peso a sessione già nella riga (C455, Risparmio 19)", out)
# C455 (Risparmio 19): nel ramo c'è già un totale di oggi di un'altra sessione → l'avviso l'ha già avuto lei: muto.
with open(os.path.join(cons, "2026-11-03-altra.json"), "w") as f:
    json.dump({"account": "aaa111", "peso": 10}, f)
controlla(lancia("avvio")[1] == "", "avvio: già detto oggi da un'altra sessione → muto")
os.remove(os.path.join(cons, "2026-11-03-altra.json"))
# Sessione nata ieri e accesa dopo mezzanotte: il suo totale di oggi non zittisce l'avviso (lei non l'ha avuto).
for g in ("2026-11-02", "2026-11-03"):
    with open(os.path.join(cons, f"{g}-notte.json"), "w") as f:
        json.dump({"account": "aaa111", "peso": 0, "sessione": "notte"}, f)
controlla("account aaa111" in lancia("avvio")[1], "avvio: totale di oggi di una sessione di ieri → non zittisce")
for g in ("2026-11-02", "2026-11-03"):
    os.remove(os.path.join(cons, f"{g}-notte.json"))
with open(os.path.join(cons, "2026-11-02-x.json"), "w") as f:  # stesso file nel ramo e in .git: vale quello di .git
    json.dump({"account": "aaa111", "peso": 300_000}, f)
with open(os.path.join(TMP, ".git", "consumo", "2026-11-02-x.json"), "w") as f:
    json.dump({"account": "aaa111", "peso": 110_000}, f)
c, out = lancia("avvio")
controlla(out == "", "avvio: account nella media → muto", out)
# Errori: silenzio.
r = subprocess.run([sys.executable, "-I", HOOK, "fine"], input="non json", capture_output=True, text=True, timeout=30)
controlla(r.returncode == 0 and r.stdout == "", "ingresso rotto: silenzio")
c, out = lancia("fine", BASE, stop_hook_active=True)
controlla(c == 0 and out == "", "secondo giro dello Stop: muto")

F, O, S = "claude-fable-5-1", "claude-opus-5-5", "claude-sonnet-5-5"


# Motore e pensiero li sceglie Mario (25/12): nessun consiglio, nessuna riga sul motore, con nessun motore.
for i, mot in enumerate((F, F, O, S, F)):
    lancia("fine", [utente("domanda"), claude(f"f{i}", 50_000 + i, motore=mot, strumento="Edit", ingresso={"file_path": "app/src/ui/x.js"})], sessione="m1")
    out = lancia("inizio", [utente("x"), claude(f"z{i}", 50_000, motore=mot)], sessione="m1", effort={"level": "medium"})[1]
    controlla(out == "", f"motore {mot}: nessuna riga sul motore", out)
with open(os.path.join(TMP, ".git", "consumo", "2026-11-03-m1.json"), encoding="utf-8") as f:
    tot = json.load(f)
controlla("fable_leggeri" not in tot and "fable" in tot.get("motori", {}), "totale: peso per motore, niente voti sui motori", tot)

# C455: memoria veloce scaduta (chiamata che riscrive oltre 50k) contata nel totale, mai detta.
scad = claude("s2", 200_000); scad["message"]["usage"]["cache_creation_input_tokens"] = 190_000
c, out = lancia("fine", [utente("ciao"), claude("s0", 90_000), utente("dopo due ore"), scad], sessione="sc1")
with open(os.path.join(TMP, ".git", "consumo", "2026-11-03-sc1.json"), encoding="utf-8") as f:
    tot = json.load(f)
controlla(out == "" and tot.get("memoria_scaduta") == 1 and tot.get("ricreati") == 190_000, "memoria scaduta nel totale", tot)
prima = claude("p0", 90_000); prima["message"]["usage"]["cache_creation_input_tokens"] = 80_000
lancia("fine", [utente("ciao"), prima], sessione="sc2")
with open(os.path.join(TMP, ".git", "consumo", "2026-11-03-sc2.json"), encoding="utf-8") as f:
    tot = json.load(f)
controlla("memoria_scaduta" not in tot, "la prima chiamata della sessione non conta", tot)

# C497 A1: token veri e dollari di listino nel totale (un turno con UNA risposta; `peso` resta com'era).
def bilancia(sess, letti=0, scritti=0, uscita=0, ingresso=0, modello="claude-opus-5-5", dettaglio=None):
    u = {"input_tokens": ingresso, "cache_read_input_tokens": letti, "cache_creation_input_tokens": scritti, "output_tokens": uscita}
    if dettaglio is not None:
        u["cache_creation"] = dettaglio
    lancia("fine", [utente("ciao"), {"type": "assistant", "message": {"id": sess, "model": modello, "content": [{"type": "text", "text": "x"}], "usage": u}}], sessione=sess)
    with open(os.path.join(TMP, ".git", "consumo", f"2026-11-03-{sess}.json"), encoding="utf-8") as f:
        return json.load(f)


tot = bilancia("pa1", 34_125_305, 1_103_279, 88_011, 2_348)
controlla("grezzi" in tot and tot.get("bilancia") == 2, "A1: il totale porta i token veri (controprova rossa prima del cambio)", tot)
controlla(abs(tot.get("costo", 0) - 17.42) <= 0.02, "A1 caso 1: Opus → 17,42 $", tot)
tot = bilancia("pa2", 16_568_107, 198_005, 66_849, 1_683)
controlla(abs(tot.get("costo", 0) - 6.24) <= 0.02, "A1 caso 2: Opus → 6,24 $", tot)
tot = bilancia("pa3", 1_183_868, 159_967, 43_050, 1_252, modello="claude-fable-5-2")
controlla(abs(tot.get("costo", 0) - 4.53) <= 0.02, "A1 caso 3: Fable → 4,53 $", tot)
tot = bilancia("pa4", scritti=100_000, dettaglio={"ephemeral_5m_input_tokens": 100_000, "ephemeral_1h_input_tokens": 0})
controlla(abs(tot.get("costo", 0) - 0.50) <= 0.005, "A1 caso 4: scritti a 5 minuti → 0,50 $", tot)
tot = bilancia("pa5", scritti=100_000)
controlla(abs(tot.get("costo", 0) - 0.80) <= 0.005, "A1 caso 5: scritti senza dettaglio = a 1 ora → 0,80 $", tot)
tot = bilancia("pa6", 1_000, 1_000, 1_000, 10, modello="claude-haiku-5-5")
# C10 A1: Haiku adesso ha un prezzo (tabella del gemello, voluto): letti 1000×0,01 + scritti 1000×0,20 + uscita 1000×0,50
# + ingresso 10×0,10 = 0,000711 $. Il motore senza prezzo (→ costo None) si prova più sotto, nei casi C10 A1.
controlla("haiku" in tot.get("grezzi", {}) and abs(tot.get("costo", -1) - 0.0007) < 0.00005, "A1 caso 6: Haiku → grezzi e costo", tot)
tot = bilancia("pa7", scritti=100_000, ingresso=10)
controlla(tot.get("peso") == 125_010, "A1 caso 7: `peso` come prima", tot)

# C497 A2: ripartenze a freddo = [contesto in migliaia, minuti dalla risposta prima, 0 inizio turno · 1 dentro il turno].
def fredda(mid, letti, scritti, ora=None):
    v = {"type": "assistant", "message": {"id": mid, "model": "claude-opus-5-5", "content": [{"type": "text", "text": "x"}], "usage": {
        "input_tokens": 0, "cache_read_input_tokens": letti, "cache_creation_input_tokens": scritti, "output_tokens": 100}}}
    if ora:
        v["timestamp"] = f"2026-11-13T{ora}:00.000Z"
    return v


def fredde(sess, voci):
    lancia("fine", voci, sessione=sess)
    with open(os.path.join(TMP, ".git", "consumo", f"2026-11-03-{sess}.json"), encoding="utf-8") as f:
        return json.load(f).get("fredde")


f = fredde("fr1", [utente("ciao"), fredda("f0", 90_000, 0, "10:00"), utente("dopo"), fredda("f1", 10_000, 190_000, "12:05")])
controlla(f == [[200, 125, 0]], "A2 caso 1: ripartenza a inizio turno dopo 125 minuti", f)
f = fredde("fr2", [utente("ciao"), fredda("f0", 90_000, 0), utente("dopo"), fredda("f1", 10_000, 190_000)])
controlla(f == [[200, None, 0]], "A2 caso 2: senza ore → minuti null", f)
f = fredde("fr3", [utente("ciao"), fredda("f0", 90_000, 0, "10:00"), utente("dopo"), fredda("f1", 10_000, 190_000, "12:05"),
                   fredda("f2", 200_000, 60_000, "12:10")])
controlla(f == [[200, 125, 0], [260, 5, 1]], "A2 caso 3: seconda ripartenza dentro il turno", f)

# C497 A3: riga del lunedì sulle ripartenze a freddo (il 09/11/2026 è lunedì).
def settimana(totali, cart=None):
    cart = cart or tempfile.mkdtemp()
    os.makedirs(os.path.join(cart, ".git"), exist_ok=True)
    os.makedirs(os.path.join(cart, "archivio", "consumo"), exist_ok=True)
    for d, t in zip(range(2, 9), totali):
        with open(os.path.join(cart, "archivio", "consumo", f"2026-11-0{d}-s{d}.json"), "w") as f:
            json.dump(dict({"account": "aaa111", "peso": 1000, "sessione": f"s{d}"}, **t), f)
    return cart


def avvio_in(cart, giorno="2026-11-09"):
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=cart, CLAUDE_CODE_ACCOUNT_UUID="conto-A", SPRECO_OGGI=giorno, SPRECO_NO_GIT="1")
    r = subprocess.run([sys.executable, "-I", HOOK, "avvio"], input=json.dumps({"session_id": "x"}), capture_output=True, text=True, timeout=30, env=amb)
    return r.stdout


FREDDA = {"bilancia": 2, "costo": 10, "costo_fredde": 1, "memoria_scaduta": 2}
cart = settimana([FREDDA] * 7)
out = avvio_in(cart)
controlla("RIPARTENZE A FREDDO (C497)" in out and "14 volte" in out and "10 %" in out, "A3 caso 1: lunedì, riga delle ripartenze", out)
controlla("RIPARTENZE A FREDDO" not in avvio_in(cart), "A3 caso 5: seconda accensione del lunedì → muta")
controlla("RIPARTENZE A FREDDO" not in avvio_in(settimana([FREDDA] * 7), "2026-11-10"), "A3 caso 2: martedì → muta")
controlla("RIPARTENZE A FREDDO" not in avvio_in(settimana([dict(FREDDA, costo_fredde=0.2)] * 7)), "A3 caso 3: sotto il 5 % → muta")
senza = {k: v for k, v in FREDDA.items() if k != "bilancia"}
controlla("RIPARTENZE A FREDDO" not in avvio_in(settimana([senza] * 7)), "A3 caso 4: totali senza bilancia → muta")
PAG = {"fable_leggeri": 1, "bilancia": 2, "motori": {"fable": 1000, "opus": 3000},
       "grezzi": {"fable": [0, 0, 100000, 0, 0], "opus": [0, 0, 100000, 0, 0]}}
out = avvio_in(settimana([PAG] * 7))
controlla("PAGELLA MOTORI" not in out and "per motore" not in out, "niente pagella dei motori: li sceglie Mario (25/12)", out)

# Mario 12/12: stesso blocco di un hook ripetuto nella settimana → una riga all'avvio (numeri dentro il nome uniti).
# C24 24/12: il numero dell'hook cambia da un kit all'altro (7, 8…) → stesso motivo, una voce sola; con la data dell'ultima.
RIP = [{}] * 5 + [{"blocchi": {"Stop 11 · 📮 2 righe di oggi": 2}}, {"blocchi": {"Stop 12 · 📮 1 righe di oggi": 2}}]
cart = settimana(RIP)
out = avvio_in(cart, "2026-11-10")
controlla("ERRORI CHE SI RIPETONO" in out and "«Stop · 📮 N righe di oggi» 4 volte in 2 sessioni, l'ultima l'08/11" in out,
          "ripetuti: 2+2 dello stesso blocco, hook 11 e 12 → una riga", out)
controlla("ERRORI CHE SI RIPETONO" not in avvio_in(cart, "2026-11-10"), "ripetuti: seconda accensione del giorno → muta")
controlla("ERRORI CHE SI RIPETONO" not in avvio_in(settimana([{}] + RIP[:6]), "2026-11-10"), "ripetuti: 2 volte → muta")
# C24 24/12: 21 fermate «Segno delle domande nel titolo», l'ultima tre giorni prima e la causa già tolta: segnalate lo stesso.
FERMO = {"blocchi": {"Stop 8 · Segno delle domande nel titolo": 9}}
controlla("ERRORI CHE SI RIPETONO" not in avvio_in(settimana([{}] * 4 + [FERMO] + [{}] * 2), "2026-11-10"),
          "ripetuti: 9 volte, l'ultima il 06/11 (tre giorni prima di ieri) → muta")
controlla("l'ultima il 07/11" in avvio_in(settimana([{}] * 5 + [FERMO] + [{}]), "2026-11-10"),
          "ripetuti: l'ultima il 07/11 → si dice ancora, con la data")
# C24-yh (25/12): 119 fermate in 7 giorni (21, 26, 12, 24, 23, 9, 4), già in calo da sole: segnalate lo stesso.
SERIE = lambda numeri, nome="Stop 8 · prove mancanti": [{"blocchi": {nome: n}} if n else {} for n in numeri]  # noqa: E731
controlla("ERRORI CHE SI RIPETONO" not in avvio_in(settimana(SERIE([21, 26, 12, 24, 23, 9, 4])), "2026-11-09"), "ripetuti: in calo negli ultimi 2 giorni → muta")
controlla("«Stop · prove mancanti» 119 volte" in avvio_in(settimana(SERIE([4, 9, 12, 24, 21, 26, 23])), "2026-11-09"), "ripetuti: stesse volte ma in salita → si dice")
controlla("ERRORI CHE SI RIPETONO" not in avvio_in(settimana(SERIE([0, 9, 9, 9, 9, 9, 9], "PostToolUse:Edit · file da correggere")), "2026-11-10"),
          "ripetuti: controllo del file appena scritto → muta (è il lavoro)")
out = avvio_in(settimana([{}] * 6 + [{"blocchi": {"SessionStart 7 · tempo scaduto": 4, "SessionStart 8 · tempo scaduto": 5}}]), "2026-11-10")
controlla("«SessionStart 7 · tempo scaduto» 4 volte" in out and "«SessionStart 8 · tempo scaduto» 5 volte" in out,
          "ripetuti: nel tempo scaduto il numero dice quale hook → resta", out)

# C497 B2: guardiano degli strumenti nuovi (elenco in .claude/strumenti-noti.txt; senza elenco tace).
def hook_in(cart, modo, voci=None, giorno="2026-11-03", sess="g1"):
    percorso = os.path.join(cart, "t.jsonl")
    with open(percorso, "w", encoding="utf-8") as f:
        for v in voci or []:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=cart, CLAUDE_CODE_ACCOUNT_UUID="conto-A", SPRECO_OGGI=giorno, SPRECO_NO_GIT="1")
    r = subprocess.run([sys.executable, "-I", HOOK, modo], input=json.dumps({"session_id": sess, "transcript_path": percorso}),
                       capture_output=True, text=True, timeout=30, env=amb)
    return r.stdout


def guardiano(nomi_noti, avvio_nomi, emersi, sess):
    cart = tempfile.mkdtemp()
    os.makedirs(os.path.join(cart, ".git"))
    if nomi_noti is not None:
        os.makedirs(os.path.join(cart, ".claude"))
        with open(os.path.join(cart, ".claude", "strumenti-noti.txt"), "w", encoding="utf-8") as f:
            f.write("# commento\n" + "\n".join(nomi_noti) + "\n")
    voci = [{"type": "attachment", "attachment": {"type": "prompt_snapshot", "tools": [{"name": n} for n in avvio_nomi]}},
            utente("ciao"), {"type": "attachment", "attachment": {"type": "deferred_tools_delta", "surfacedNames": emersi}},
            claude("b1", 60_000)]
    hook_in(cart, "fine", voci, sess=sess)
    with open(os.path.join(cart, ".git", "consumo", f"2026-11-03-{sess}.json"), encoding="utf-8") as f:
        return cart, json.load(f)


NOTI = ["Bash", "mcp__github__*"]
EMERSI = ["mcp__github__x", "mcp__server-nuovo__a", "mcp__server-nuovo__b", "mcp__2de344a9-2c1b-4cdb-80b7-57ff11e49321__y"]
cart, tot = guardiano(NOTI, ["Bash", "StrumentoNuovo"], EMERSI, "gu1")
controlla(tot.get("strumenti_nuovi") == ["StrumentoNuovo", "mcp__server-nuovo__*"], "B2 caso 1: strumenti nuovi nel totale", tot)
out = hook_in(cart, "avvio", giorno="2026-11-04", sess="gu9")
controlla("STRUMENTI NUOVI (C497)" in out and "StrumentoNuovo" in out and "mcp__server-nuovo__*" in out, "B2 caso 4: detti all'avvio del giorno dopo", out)
with open(os.path.join(cart, ".claude", "strumenti-noti.txt"), "a", encoding="utf-8") as f:
    f.write("StrumentoNuovo\nmcp__server-nuovo__*\n")
controlla("STRUMENTI NUOVI" not in hook_in(cart, "avvio", giorno="2026-11-04", sess="gu9"), "B2 caso 4: aggiunti all'elenco → muto")
_, tot = guardiano(NOTI, ["Bash"], ["mcp__github__x"], "gu2")
controlla("strumenti_nuovi" not in tot, "B2 caso 2: solo nomi noti → niente chiave", tot)
_, tot = guardiano(None, ["Bash", "StrumentoNuovo"], EMERSI, "gu3")
controlla("strumenti_nuovi" not in tot, "B2 caso 3: senza elenco → il guardiano tace", tot)

PJ = os.path.join(TMP, ".claude", "progetto.json")
os.makedirs(os.path.join(TMP, ".claude"), exist_ok=True)

# Aiutanti: 5 in un turno = avviso con ogni motore; 3 muti (il tetto più largo per Fable è via con «tempo 1», Mario 25/12).
for mot, sess, quanti, atteso in (("claude-fable-5-2", "ag1", 5, True), ("claude-opus-5-6", "ag2", 5, True),
                                  ("claude-fable-5-2", "ag3", 3, False)):
    v = [utente("pensa")] + [claude(f"g{i}", 60_000 + i, strumento="Agent", motore=mot) for i in range(quanti)]
    lancia("fine", v, sessione=sess)
    out = lancia("inizio", sessione=sess)[1]
    controlla((f"{quanti} aiutanti" in out) == atteso, f"aiutanti: {quanti} con {mot.split('-')[1]} " + ("avviso" if atteso else "muti"), out)
# C469 B3: uscita enorme detta subito (al massimo 2 per turno), piccola muta.
lancia("inizio", sessione="u1")
grande = {"stdout": "x" * 50_000, "stderr": ""}
o1 = lancia("tool", sessione="u1", tool_name="Bash", tool_input={"command": "cat a"}, tool_response=grande)[1]
controlla("USCITA ENORME" in o1 and "48 KB" in o1, "B3: uscita di 48 KB detta subito", o1)
controlla(lancia("tool", sessione="u1", tool_name="Bash", tool_input={"command": "ls"}, tool_response={"stdout": "poco"})[1] == "",
          "B3: uscita piccola muta")
lancia("tool", sessione="u1", tool_name="Bash", tool_input={"command": "cat b"}, tool_response=grande)
o3 = lancia("tool", sessione="u1", tool_name="Read", tool_input={"file_path": "c"}, tool_response=[{"text": "y" * 60_000}])[1]
controlla(o3 == "", "B3: la terza del turno muta", o3)
lancia("inizio", sessione="u1")
controlla("USCITA ENORME" in lancia("tool", sessione="u1", tool_name="Bash", tool_input={"command": "cat d"}, tool_response=grande)[1],
          "B3: turno nuovo, di nuovo detta")
# E454 (Giri 70): un'immagine letta conta per i pixel (520×533 = ~380 token), non per il base64 di 60 KB: muta.
lancia("inizio", sessione="u3")
img = {"type": "image", "file": {"base64": "A" * 60_000, "type": "image/jpeg", "originalSize": 45_000,
                                 "dimensions": {"originalWidth": 520, "originalHeight": 533, "displayWidth": 520, "displayHeight": 533}}}
controlla(lancia("tool", sessione="u3", tool_name="Read", tool_input={"file_path": "f.jpg"}, tool_response=img)[1] == "",
          "E454: immagine piccola di pixel = niente «uscita enorme»")
senza = {"type": "image", "file": {"base64": "A" * 60_000}}
controlla(lancia("tool", sessione="u3", tool_name="Read", tool_input={"file_path": "g.jpg"}, tool_response=senza)[1] == "",
          "E454: immagine senza misure = il tetto di un'immagine (4784 token), mai il base64")
# RVC 23/12 (stessa causa di E454, nell'avviso di fine turno): nel registro la foto è {type: image, source: {data: base64}},
# senza misure: 407 KB di PNG davano «530 KB»; qui 19 uscite «enormi» su 19 erano foto.
foto = {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "A" * 543_000}}
for sess, dentro, voluto, nome in (
        ("u4", [foto], False, "una foto letta nel turno non è un'uscita enorme"),
        ("u5", [{"type": "text", "text": "x" * 60_000}, foto], True, "testo da 60 KB accanto a una foto resta un'uscita enorme")):
    lancia("fine", BASE + [claude("i1", 60_000, strumento="Read"), esito(dentro), claude("i2", 61_000)], sessione=sess)
    f1 = lancia("inizio", sessione=sess)[1]  # l'avviso di fine turno esce al messaggio dopo
    controlla(("enormi" in f1) is voluto, "RVC 23/12: " + nome, f1)
# C469: «bashEditDiff» (differenze dei file cambiati da sed -i o git rm) non lo legge Claude: niente falso allarme.
lancia("inizio", sessione="u2")
o5 = lancia("tool", sessione="u2", tool_name="Bash", tool_input={"command": "git rm x"},
            tool_response={"stdout": "ok", "bashEditDiff": "d" * 70_000})[1]
controlla(o5 == "", "C469: bashEditDiff di 68 KB non è un'uscita enorme", o5)
# C469 fase 2: Edit di un file grosso (originalFile, structuredPatch): Claude non legge l'esito, niente falso allarme
lancia("inizio", sessione="u3")
o6 = lancia("tool", sessione="u3", tool_name="Edit", tool_input={"file_path": "docs/DA-FARE.md"},
            tool_response={"originalFile": "x" * 45_000, "structuredPatch": [{"lines": ["y" * 3_000]}]})[1]
controlla(o6 == "", "C469 fase 2: Edit di un file di 44 KB non è un'uscita enorme", o6)

# C469 fase 2 (rapporto 14 voce 2): blocchi degli hook e tempi scaduti contati nel totale del giorno, mai detti.
def allegato(uid, a):
    return {"type": "attachment", "uuid": uid, "attachment": a}
bl1 = allegato("b1", {"type": "hook_blocking_error", "hookName": "Stop", "hookEvent": "Stop", "blockingError": {
    "blockingError": "Promessa a Mario senza voce", "command": 'python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/promesse.py"'}})
bl2 = allegato("b2", {"type": "hook_blocking_error", "hookName": "PostToolUse:Bash", "hookEvent": "PostToolUse",
                      "blockingError": "testo senza comando"})
sc = allegato("c1", {"type": "hook_cancelled", "hookName": "UserPromptSubmit", "hookEvent": "UserPromptSubmit",
                     "command": "command hook 2", "timedOut": True, "timeoutMs": 10000})
annullato = allegato("c2", {"type": "hook_cancelled", "hookName": "Stop", "hookEvent": "Stop", "command": "command hook 1"})
v = [utente("ciao"), sc, claude("k1", 60_000), bl1]
c, out = lancia("fine", v, sessione="bk1")
controlla(c == 0 and out == "", "blocchi: fine muta", out)
c, out = lancia("fine", v + [claude("k2", 61_000), bl2, annullato], sessione="bk1", stop_hook_active=True)
controlla(c == 0 and out == "", "blocchi: secondo giro dello Stop muto", out)
lancia("fine", v + [claude("k2", 61_000), bl2, annullato, utente("altro"), claude("k3", 62_000)], sessione="bk1")
with open(os.path.join(TMP, ".git", "consumo", "2026-11-03-bk1.json"), encoding="utf-8") as f:
    tot = json.load(f)
b = tot.get("blocchi") or {}
controlla(b.get("promesse.py") == 1 and b.get("PostToolUse:Bash") == 1 and b.get("UserPromptSubmit 2 · tempo scaduto") == 1
          and len(b) == 3, "blocchi contati una volta sola, anche col secondo giro (per hook; tempo scaduto a parte)", b)
es = tot.get("esempi_blocchi") or {}
controlla(any("testo senza comando" in x for x in es.get("PostToolUse:Bash", []))
          and any("Promessa a Mario senza voce" in x for x in es.get("promesse.py", [])),
          "esempi dei blocchi in allegato col loro testo (Risparmio 41, C455)", es)
# C24 24/12: dal 21/12 la piattaforma non scrive più il file dell'hook, solo «command hook 15»: 23 fermate finite sotto il
# nome nudo «Stop», senza motivo. Ora numero e prime parole, come nei messaggi «Stop hook feedback».
nudi = [allegato(f"n{i}", {"type": "hook_blocking_error", "hookName": "Stop", "hookEvent": "Stop", "blockingError": {
    "blockingError": t, "command": "command hook 15"}}) for i, t in enumerate((
        "Modo «da solo»: la domanda va PER ULTIMA", "Modo «da solo»: la domanda va per ultima", "Modo «da solo» al tetto (ora"))]
lancia("fine", [utente("ciao")] + nudi + [claude("k9", 60_000)], sessione="bk9")
with open(os.path.join(TMP, ".git", "consumo", "2026-11-03-bk9.json"), encoding="utf-8") as f:
    b9 = json.load(f).get("blocchi") or {}
controlla(b9 == {"Stop 15 · Modo «da solo»: la domanda": 2, "Stop 15 · Modo «da solo» al tetto": 1},
          "blocco senza file dell'hook: numero e motivo, mai «Stop» nudo", b9)
# C469 fase 2 (rapporto 14 voce 8): hook andato in errore (uscita 1, Traceback) contato a parte
er = allegato("e1", {"type": "hook_non_blocking_error", "hookName": "Stop", "hookEvent": "Stop", "exitCode": 1,
                     "stderr": "Traceback ...", "command": 'python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/lingua-check.py"'})
lancia("fine", [utente("ciao"), claude("e1", 60_000), er], sessione="bk2")
with open(os.path.join(TMP, ".git", "consumo", "2026-11-03-bk2.json"), encoding="utf-8") as f:
    b = json.load(f).get("blocchi") or {}
controlla(b == {"lingua-check.py · errore": 1}, "hook in errore contato col suo nome", b)
# Rodato dal vivo (10/11, Risparmio 11): i blocchi dello Stop arrivano come messaggio di sistema «Stop hook feedback»
# (non come allegato): prima non si contavano e il rodaggio di domande-chiare.py era cieco
fb = {"type": "user", "isMeta": True, "uuid": "m1", "timestamp": "2026-11-03T11:05:09.000Z", "message": {"role": "user", "content":
      "Stop hook feedback:\n[command hook 8]: Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «…»."}}
fb2 = {"type": "user", "isMeta": True, "uuid": "m2", "message": {"role": "user", "content":
       "Stop hook feedback:\n[command hook 5]: Domanda a Mario poco chiara (C233, E145): manca la riga"}}
finto = {"type": "user", "uuid": "m3", "message": {"role": "user", "content": "Stop hook feedback: [command hook 1]: scritto da Mario"}}
lancia("fine", [utente("ciao"), claude("f1", 60_000), fb, claude("f2", 61_000), fb2, finto], sessione="bk3")
lancia("fine", [utente("ciao"), claude("f1", 60_000), fb, claude("f2", 61_000), fb2, finto, claude("f3", 62_000)],
       sessione="bk3")
with open(os.path.join(TMP, ".git", "consumo", "2026-11-03-bk3.json"), encoding="utf-8") as f:
    b = json.load(f).get("blocchi") or {}
controlla(b == {"Stop 8 · Promessa a Mario senza voce": 1, "Stop 5 · Domanda a Mario poco chiara": 1},
          "blocchi dello Stop («Stop hook feedback») contati una volta, col numero e le prime parole; non i messaggi di Mario", b)

# Risparmio 17 (10/11): per trovare i blocchi falsi servono ora (italiana) e frase che ha fatto scattare il blocco
with open(os.path.join(TMP, ".git", "consumo", "2026-11-03-bk3.json"), encoding="utf-8") as f:
    es = json.load(f).get("esempi_blocchi") or {}
controlla(es.get("Stop 8 · Promessa a Mario senza voce") == ["12:05 · Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «…»."]
          and es.get("Stop 5 · Domanda a Mario poco chiara") == ["?? · Domanda a Mario poco chiara (C233, E145): manca la riga"],
          "esempi dei blocchi: ora italiana e testo, una volta sola", es)
# Risparmio 18 (10/11): il messaggio dopo (inizio) azzerava la memoria dei blocchi già contati: a ogni turno nuovo lo
# stesso blocco si ricontava (dal vivo lo stesso «Promessa…» 3 volte nello stesso minuto, totali del giorno gonfiati)
vb = [utente("ciao"), claude("g1", 60_000), fb]
lancia("fine", vb, sessione="bk4")
for i in range(3):
    vb = vb + [utente(f"messaggio {i}")]
    lancia("inizio", vb, sessione="bk4")
    vb = vb + [claude(f"g{i + 2}", 61_000 + i)]
    lancia("fine", vb, sessione="bk4")
with open(os.path.join(TMP, ".git", "consumo", "2026-11-03-bk4.json"), encoding="utf-8") as f:
    b = json.load(f).get("blocchi") or {}
controlla(b == {"Stop 8 · Promessa a Mario senza voce": 1}, "blocco contato una volta anche dopo 3 messaggi nuovi", b)
# E345 bis (Risparmio 22): l'11/11 l'avviso è arrivato due volte con numeri diversi (67 contro 49 sessioni del 10/11):
# la chat risvegliata dalla sveglia leggeva la SUA copia del ramo, ferma al giorno prima. Ora legge anche il ramo su
# GitHub (fetch in un riferimento suo, mai quello di avvio-check): il totale di oggi di un'altra chat zittisce e
# i totali di ieri arrivati dopo entrano nei conti.
def git(*a, cwd):
    subprocess.run(["git", "-c", "user.name=p", "-c", "user.email=p@p", *a], cwd=cwd, check=True, capture_output=True)


G = tempfile.mkdtemp()
ORIG, PROG = os.path.join(G, "origine.git"), os.path.join(G, "prog")
git("init", "-q", "--bare", ORIG, cwd=G)
git("clone", "-q", ORIG, PROG, cwd=G)
git("checkout", "-q", "-b", "claude/rvc-ramo-definitivo", cwd=PROG)
os.makedirs(os.path.join(PROG, ".claude"))
os.makedirs(os.path.join(PROG, "archivio", "consumo"))
with open(os.path.join(PROG, ".claude", "ramo-di-lavoro.txt"), "w") as f:
    f.write("claude/rvc-ramo-definitivo\n")
for giorno, peso in (("2026-10-28", 100_000), ("2026-10-29", 120_000), ("2026-10-30", 80_000), ("2026-11-02", 300_000)):
    with open(os.path.join(PROG, "archivio", "consumo", f"{giorno}-x.json"), "w") as f:
        json.dump({"account": "aaa111", "peso": peso, "sessione": "x"}, f)
git("add", "-A", cwd=PROG)
git("commit", "-q", "-m", "base", cwd=PROG)
git("push", "-q", "origin", "claude/rvc-ramo-definitivo", cwd=PROG)
ALTRO = os.path.join(G, "altro")
git("clone", "-q", "-b", "claude/rvc-ramo-definitivo", ORIG, ALTRO, cwd=G)
with open(os.path.join(ALTRO, "archivio", "consumo", "2026-11-02-y.json"), "w") as f:  # arrivato dopo: 2 sessioni ieri
    json.dump({"account": "aaa111", "peso": 100_000, "sessione": "y"}, f)
git("add", "-A", cwd=ALTRO)
git("commit", "-q", "-m", "ieri, dopo", cwd=ALTRO)
git("push", "-q", "origin", "claude/rvc-ramo-definitivo", cwd=ALTRO)


def avvio_git():
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=PROG, CLAUDE_CODE_ACCOUNT_UUID="conto-A", SPRECO_OGGI="2026-11-03")
    amb.pop("SPRECO_NO_GIT", None)
    r = subprocess.run([sys.executable, "-I", HOOK, "avvio"], input=json.dumps({"session_id": "s9"}), capture_output=True,
                       text=True, timeout=30, env=amb)
    return r.stdout


out = avvio_git()
controlla("4.0 volte" in out and "2 sessioni" in out, "E345 bis: totali di ieri arrivati nel ramo dopo → nei conti", out)
with open(os.path.join(ALTRO, "archivio", "consumo", "2026-11-03-altra.json"), "w") as f:
    json.dump({"account": "aaa111", "peso": 10, "sessione": "altra"}, f)
git("add", "-A", cwd=ALTRO)
git("commit", "-q", "-m", "oggi, altra chat", cwd=ALTRO)
git("push", "-q", "origin", "claude/rvc-ramo-definitivo", cwd=ALTRO)
controlla(avvio_git() == "", "E345 bis: oggi già detto da un'altra chat, solo nel ramo su GitHub → muto")
# C511 p.10: lanciato a mano da Bash (niente CLAUDE_PROJECT_DIR) → niente stato né totali nel registro vero.
MANO = tempfile.mkdtemp()
os.makedirs(os.path.join(MANO, ".git"))
with open(os.path.join(MANO, "t.jsonl"), "w", encoding="utf-8") as f:
    for v in BASE + [claude("b", 70_000), claude("c", 72_000)]:
        f.write(json.dumps(v) + "\n")
amb = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
amb.update(CLAUDE_CODE_ACCOUNT_UUID="conto-A", SPRECO_OGGI="2026-11-03", SPRECO_NO_GIT="1")
r = subprocess.run([sys.executable, "-I", HOOK, "fine"], input=json.dumps({"session_id": "m1", "transcript_path": os.path.join(MANO, "t.jsonl")}),
                   capture_output=True, text=True, timeout=30, env=amb, cwd=MANO)
scritti = [os.path.relpath(os.path.join(d, n), MANO) for d, _, ff in os.walk(MANO) for n in ff if n != "t.jsonl"]
controlla(r.returncode == 0 and scritti == [], "C511 p.10: a mano (senza CLAUDE_PROJECT_DIR) non scrive nel registro", scritti)
# C575 F6: costo dell'avvio, misurato da solo. Casa finta.
CASA = tempfile.mkdtemp()


def fine_f6(sess, voci):
    with open(os.path.join(TMP, "f6.jsonl"), "w", encoding="utf-8") as f:
        for v in voci:
            f.write(json.dumps(v) + "\n")
    amb = dict(os.environ, HOME=CASA, CLAUDE_PROJECT_DIR=TMP, CLAUDE_CODE_ACCOUNT_UUID="conto-A", SPRECO_OGGI="2026-11-03", SPRECO_NO_GIT="1")
    subprocess.run([sys.executable, "-I", HOOK, "fine"], input=json.dumps({"session_id": sess, "transcript_path": os.path.join(TMP, "f6.jsonl")}),
                   capture_output=True, text=True, timeout=30, env=amb)
    with open(os.path.join(TMP, ".git", "consumo", f"2026-11-03-{sess}.json"), encoding="utf-8") as f:
        return json.load(f)


PRIMO = [utente("avvio"), claude("p1", 60_000, motore="claude-opus-5-5"), claude("p2", 61_000, motore="claude-opus-5-5"), claude("p3", 62_000, motore="claude-opus-5-5")]
t1 = fine_f6("f6a", PRIMO)
av = t1.get("avvio") or {}
controlla(av.get("chiamate") == 3 and av.get("peso") == t1.get("peso") and av.get("peso", 0) > 0 and "costo" in av and av.get("grezzi", [0])[1] == 3 * 60_000 + 3_000 - 30 and av.get("contesto") == 62_000,
          "F6: primo turno → avvio con peso, costo e 3 chiamate", t1)
t2 = fine_f6("f6a", PRIMO + [utente("fai x"), claude("p4", 90_000, motore="claude-opus-5-5")])
controlla(t2.get("avvio") == av and t2.get("turni") == 2 and "passaggio" not in t2,
          "F6: secondo turno → avvio scritto una volta, niente passaggio", t2)
# C10 A1: una sola tabella dei prezzi, quella di tools/gemello-token.py. Con il gemello: gli stessi numeri di prima al
# centesimo per Fable, Opus e Sonnet; Haiku adesso ha un prezzo. Senza: costo None e UNA riga all'avvio per sessione.
import importlib.util, shutil


def modulo(percorso, nome):
    s = importlib.util.spec_from_file_location(nome, percorso)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


VERO = modulo(HOOK, "spreco_vero")
G5 = [1000, 50000, 2000, 300, 700]  # ingresso, letti, scritti a 1 ora, scritti a 5 minuti, uscita
for mot, p_in, p_rd, p_out in (("fable", 8.0, 0.20, 40.0), ("opus", 4.0, 0.20, 20.0), ("sonnet", 2.0, 0.10, 10.0)):
    prima = (G5[0] * p_in + G5[1] * p_rd + G5[2] * 2 * p_in + G5[3] * 1.25 * p_in + G5[4] * p_out) / 1e6
    controlla(round(VERO.costo_usd(G5, mot), 2) == round(prima, 2) and abs(VERO.costo_usd(G5, mot) - prima) < 1e-9,
              f"A1: {mot} uguale alla tabella di prima", (VERO.costo_usd(G5, mot), prima))
controlla(VERO.costo_usd(G5, "haiku") is not None and VERO.costo_usd(G5, "") is None, "A1: Haiku ha un prezzo, motore ignoto → None")
SENZA = tempfile.mkdtemp()
os.makedirs(os.path.join(SENZA, ".claude", "hooks"))
os.makedirs(os.path.join(SENZA, ".git"))
COPIA = os.path.join(SENZA, ".claude", "hooks", "spreco-token.py")
shutil.copy(HOOK, COPIA)
shutil.copy(os.path.join(os.path.dirname(HOOK), "messaggio.py"), os.path.dirname(COPIA))  # Kit 146: il lettore del messaggio
controlla(modulo(COPIA, "spreco_senza").costo_usd(G5, "opus") is None, "A1: gemello assente → costo_usd None")


def senza(modo, sess, voci=None):
    percorso = os.path.join(SENZA, "t.jsonl")
    with open(percorso, "w", encoding="utf-8") as f:
        for v in voci or []:
            f.write(json.dumps(v) + "\n")
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=SENZA, CLAUDE_CODE_ACCOUNT_UUID="conto-A", SPRECO_OGGI="2026-11-03", SPRECO_NO_GIT="1")
    return subprocess.run([sys.executable, "-I", COPIA, modo], input=json.dumps({"session_id": sess, "transcript_path": percorso}),
                          capture_output=True, text=True, timeout=30, env=amb)


r1, r2 = senza("avvio", "g1"), senza("avvio", "g1")
controlla(r1.returncode == 0 and "stima dei costi spenta, manca tools/gemello-token.py" in r1.stdout, "A1: gemello assente → riga all'avvio", r1.stdout)
controlla(r2.returncode == 0 and "gemello" not in r2.stdout, "A1: la riga una volta per sessione", r2.stdout)
rf = senza("fine", "g1", BASE + [claude("z", 70_000, motore="claude-opus-5-5")])
with open(os.path.join(SENZA, ".git", "consumo", "2026-11-03-g1.json"), encoding="utf-8") as f:
    tot = json.load(f)
controlla(rf.returncode == 0 and "costo" not in tot and tot.get("peso"), "A1: gemello assente → fine turno senza costo, uscita 0", tot)
controlla("gemello" not in lancia("avvio", sessione="g2")[1], "A1: con il gemello nessuna riga")
# C10 B2: «mai meccanica su Fable» lo dice il codice: 5 letture o comandi di fila con Fable → una riga, una volta nel turno.
FABLE, OPUS = "claude-fable-5-2", "claude-opus-5-5"
FRASE_MECC = ("⚠️ 5 letture o comandi di fila con Fable: mettili in UN comando "
              "(qui costano 6 volte di più che su Opus, misura del 14/12).")


def mecc(sess, nome, i, motore=FABLE, **extra):
    """Una chiamata di strumento, con l'ultima risposta del registro fatta da `motore` (ingressi tutti diversi)."""
    ingresso = {"command": f"ls {i}"} if nome == "Bash" else {"file_path": f"/f{i}"}
    voci = [utente("fai"), claude(f"m{i}", 60_000, strumento=nome, ingresso=ingresso, motore=motore)]
    return lancia("tool", voci, sessione=sess, tool_name=nome, tool_input=ingresso, **extra)[1]


with open(PJ, "w", encoding="utf-8") as f:
    json.dump({"avviso_meccanica": True}, f)
lancia("inizio", sessione="b2a")
u = [mecc("b2a", "Bash", i) for i in range(7)]
controlla(u[:4] == [""] * 4 and FRASE_MECC in u[4], "B2 caso 1: 5 Bash di fila con Fable → l'avviso alla quinta", u)
controlla(json.loads(u[4])["hookSpecificOutput"]["additionalContext"] == FRASE_MECC, "B2 caso 1: la frase, parola per parola", u[4])
controlla(u[5:] == ["", ""], "B2 caso 2: la sesta e la settima → niente", u)
lancia("inizio", sessione="b2b")
u = [mecc("b2b", "Bash", i, motore=OPUS) for i in range(7)]
controlla(u == [""] * 7, "B2 caso 3: le stesse con Opus → niente", u)
lancia("inizio", sessione="b2c")
u = [mecc("b2c", n, i) for i, n in enumerate(["Read"] * 4 + ["Edit"] + ["Read"] * 4)]
controlla(u == [""] * 9, "B2 caso 4: 4 Read, una Edit, 4 Read → niente (fila rotta)", u)
lancia("inizio", sessione="b2d")
u = [mecc("b2d", "Edit", i) for i in range(6)]
controlla(u == [""] * 6, "B2 caso 5: 5 Edit di fila → niente", u)
# In più del piano: strumenti diversi contano insieme; le chiamate di un aiutante sono fuori (né contano né rompono:
# ha il suo motore); un turno nuovo riparte da zero.
lancia("inizio", sessione="b2e")
u = [mecc("b2e", n, i) for i, n in enumerate(["Read", "Grep", "Glob", "Bash", "Read"])]
controlla(u[:4] == [""] * 4 and FRASE_MECC in u[4], "B2: Read, Grep, Glob e Bash contano insieme", u)
lancia("inizio", sessione="b2f")
u = [mecc("b2f", "Bash", i, agent_id="ag1") for i in range(6)]
controlla(u == [""] * 6, "B2: 6 Bash di un aiutante → niente", u)
u = [mecc("b2f", "Bash", 10 + i) for i in range(4)] + [mecc("b2f", "Bash", 20, agent_id="ag1")] + [mecc("b2f", "Bash", 30)]
controlla(u[:5] == [""] * 5 and FRASE_MECC in u[5], "B2: l'aiutante in mezzo non rompe la fila della chat", u)
lancia("inizio", sessione="b2g")
u = [mecc("b2g", "Bash", i) for i in range(4)]
lancia("inizio", sessione="b2g")
u += [mecc("b2g", "Bash", 10 + i) for i in range(4)]
controlla(u == [""] * 8, "B2: turno nuovo, la fila riparte", u)
controlla(FRASE_MECC in mecc("b2g", "Bash", 20), "B2: nel turno nuovo l'avviso può tornare")
with open(PJ, "w", encoding="utf-8") as f:
    json.dump({"mod_in_prova": []}, f)
lancia("inizio", sessione="b2h")
u = [mecc("b2h", "Bash", i) for i in range(7)]
controlla(u == [""] * 7, "B2 caso 6: interruttore assente → niente", u)
os.remove(PJ)


# C10 B4: risposte a misura di telefono. Solo il richiamo al turno dopo, una volta al giorno, nessun blocco.
def dice(testo, mid="d1"):
    return {"type": "assistant", "message": {"id": mid, "content": [{"type": "text", "text": testo}], "usage": {
        "input_tokens": 10, "cache_read_input_tokens": 60_000, "cache_creation_input_tokens": 0, "output_tokens": 500}}}


def telefono(sess, testo, giorno="2026-11-03", prima=()):
    """L'uscita di `inizio` quando l'ultimo messaggio della chat è `testo`."""
    return lancia("inizio", [utente("fai")] + list(prima) + [dice(testo)], sessione=sess, oggi=giorno)[1]


FATTO900 = "✅ FATTO\n" + "a" * 892  # 900 caratteri giusti prima del blocco
DOMANDA = "\n\n❓ DOMANDE\n1. Sì\n2. No\n"
controlla(len(FATTO900) == 900, "B4: il finto FATTO è di 900 caratteri", len(FATTO900))
with open(PJ, "w", encoding="utf-8") as f:
    json.dump({"avviso_telefono": True}, f)
o = telefono("b4a", FATTO900 + DOMANDA)
controlla("domanda dopo 900 caratteri" in o, "B4 caso 1: ❓ dopo 900 caratteri → il richiamo al turno dopo", o)
controlla(set(json.loads(o)) == {"hookSpecificOutput"} and json.loads(o)["hookSpecificOutput"]["hookEventName"]
          == "UserPromptSubmit", "B4 caso 1: nessun blocco, solo una riga di contesto", o)
controlla(telefono("b4a", FATTO900 + DOMANDA) == "", "B4 caso 1: una volta al giorno (stesso messaggio)")
controlla(telefono("b4a", "b" * 2000 + DOMANDA) == "", "B4 caso 1: una volta al giorno (un altro messaggio lungo)")
controlla("domanda dopo 2000 caratteri" in telefono("b4a", "b" * 2000 + DOMANDA, giorno="2026-11-04"),
          "B4: il giorno dopo può tornare")
studio = "## Studio\n" + "| voce | numero |\n" * 12 + "c" * 2100
controlla(len(studio) >= 2300 and telefono("b4b", studio) == "", "B4 caso 2: studio di 2.300 caratteri con tabella → niente")
controlla(telefono("b4c", "a" * 400 + DOMANDA) == "", "B4: 400 caratteri giusti → niente")
controlla("domanda dopo 401 caratteri" in telefono("b4c", "a" * 401 + DOMANDA), "B4: 401 caratteri → il richiamo")
controlla("domanda dopo 900 caratteri" in telefono("b4d", FATTO900 + "\n\n───\n**👉 DA FARE TU**\n1. Apri la pagina\n"),
          "B4: 👉 DA FARE TU vale come ❓ DOMANDE (la riga «───» non si conta)")
controlla(telefono("b4e", FATTO900 + " con ❓ DOMANDE niente sveglia, lo dice la regola.") == "",
          "B4: il blocco citato in una frase → niente")
prima = [dice("b" * 1500, mid="p1"), claude("p2", 61_000, strumento="Bash", ingresso={"command": "ls"}), esito()]
controlla(telefono("b4f", "Fatto." + DOMANDA, prima=prima) == "", "B4: il testo fra gli strumenti non conta")
with open(PJ, "w", encoding="utf-8") as f:
    json.dump({"avviso_meccanica": True}, f)
controlla(telefono("b4g", FATTO900 + DOMANDA) == "", "B4 caso 4: interruttore assente → niente")
os.remove(PJ)
print(f"ok {ok_n} controlli · ERRORI: 0")
