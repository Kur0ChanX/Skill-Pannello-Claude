#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/spreco-token.py (C433): muto se va tutto bene, una riga sola con un'anomalia;
# totale della sessione in archivio/consumo/; somma per account all'avvio.
# Uso: python3 -I tools/test-spreco-token.py
import json, os, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "spreco-token.py")
TMP = tempfile.mkdtemp()
NEGOZIO = tempfile.mkdtemp()  # C6 voce 5: archivio finto delle mod (vuoto = nessun limite letto)
os.environ["SPRECO_STORE"] = NEGOZIO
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
# Avvio pesante.
c, out = lancia("fine", [utente("[AVVIO]"), claude("a", 150_000)], sessione="s2")
c, out = lancia("inizio", sessione="s2")
controlla("avvio pesante" in out, "primo turno oltre il tetto: avvio pesante", out)
# C469 A10: sessione che lavora tutta in un turno: avvio leggero (12 chiamate a 90k), poi lavoro fino a 175k → niente allarme
lungo = [utente("[AVVIO]")] + [claude(f"l{i}", 90_000) for i in range(12)] + [claude(f"w{i}", 100_000 + i * 15_000) for i in range(6)]
lancia("fine", lungo, sessione="s2b")
out = lancia("inizio", sessione="s2b")[1]
controlla("avvio pesante" not in out and "aggiunto" not in out, "A10: lavoro tutto nel primo turno, avvio leggero: muto", out)
# Ripetuto dal vivo: al 4° uguale una riga, poi silenzio.
lancia("inizio", sessione="s3")
uscite = [lancia("tool", sessione="s3", tool_name="Bash", tool_input={"command": "git log"})[1] for _ in range(5)]
controlla(uscite[:3] == ["", "", ""] and "4 volte" in uscite[3] and uscite[4] == "", "tool: avviso al 4° comando uguale, una volta", uscite)
controlla(lancia("tool", sessione="s3", tool_name="Bash", tool_input={"command": "git diff"})[1] == "", "tool: comando diverso muto")
lancia("inizio", sessione="s3")
controlla(lancia("tool", sessione="s3", tool_name="Bash", tool_input={"command": "git log"})[1] == "", "tool: turno nuovo, conti azzerati")
# C469 fase 2 (rapporto 13 M6): 4 aiutanti lanciati insieme fanno lo stesso primo Glob: non è un comando ripetuto.
lancia("inizio", sessione="s4")
uscite = [lancia("tool", sessione="s4", tool_name="Glob", tool_input={"pattern": "**/*.md"}, agent_id=f"ag{i}")[1] for i in range(4)]
controlla(uscite == ["", "", "", ""], "tool: stesso comando in 4 aiutanti diversi = muto", uscite)
uscite = [lancia("tool", sessione="s4", tool_name="Glob", tool_input={"pattern": "**/*.md"}, agent_id="ag9")[1] for _ in range(4)]
controlla("4 volte" in uscite[3], "tool: 4 volte nello stesso aiutante = avviso", uscite)
# C560: il pannello «Sessioni» (mod) rilegge le sessioni sempre uguale, ogni 15 s: non è spreco del modello.
lancia("inizio", sessione="s5")
uscite = [lancia("tool", sessione="s5", tool_name="mcp__claude-code-remote__list_sessions", tool_input={"limit": 100, "mine": True},
                 tool_use_id=f"toolu_plugin_{i}")[1] for i in range(6)]
controlla(uscite == [""] * 6, "C560: 6 letture uguali di un mod = muto", uscite)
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

# C454 Motore giusto. Fable per una domanda: al primo turno leggero muto, al secondo di fila una riga (una volta sola).
F, O, S = "claude-fable-5-1", "claude-opus-5-5", "claude-sonnet-5-5"


def turno(*voci_claude, sessione="m1"):
    lancia("inizio", sessione=sessione)
    lancia("fine", [utente("domanda")] + list(voci_claude), sessione=sessione)
    return lancia("inizio", sessione=sessione)[1]


controlla(turno(claude("f1", 50_000, motore=F)) == "", "Fable leggero, primo turno: muto")
out = turno(claude("f2", 52_000, motore=F))
controlla("MOTORE (C454)" in out and "⬇️ 2 turni" in out and "Ho capito" in out and "SPRECO" not in out, "Fable leggero 2 di fila: ⬇️ una riga", out)
controlla("anche adesso" in out, "contesto piccolo: si può cambiare subito", out)
lancia("fine", [utente("d")] + [claude("q1", 180_000, motore=F)], sessione="m6")
lancia("inizio", sessione="m6")
lancia("fine", [utente("d")] + [claude("q2", 181_000, motore=F)], sessione="m6")
out = lancia("inizio", sessione="m6")[1]
controlla("dalla prossima chat" in out and "181k" in out, "contesto grande: cambiare dalla prossima chat", out)
turno(claude("f3", 53_000, motore=F))
controlla(turno(claude("f4", 54_000, motore=F)) == "", "⬇️ detto una volta per sessione")
# Fable che ragiona (molto pensiero) o scrive un file: giusto, muto.
controlla(turno(claude("g1", 50_000, out=9_000, motore=F), sessione="m2") == "" and
          turno(claude("g2", 50_000, out=9_000, motore=F), sessione="m2") == "", "Fable che ragiona: muto")
controlla(turno(claude("h1", 50_000, motore=F, strumento="Write", ingresso={"file_path": "docs/piano.md"}), sessione="m3") == "" and
          turno(claude("h2", 50_000, motore=F, strumento="Write", ingresso={"file_path": "docs/piano.md"}), sessione="m3") == "",
          "Fable che scrive la specifica: muto")
# Sonnet che scrive codice: ⬆️; Sonnet che scrive un testo: muto.
controlla(turno(claude("s1", 50_000, motore=S, strumento="Write", ingresso={"file_path": "docs/note.md"}), sessione="m4") == "",
          "Sonnet scrive un testo: muto")
out = turno(claude("s2", 50_000, motore=S, strumento="Edit", ingresso={"file_path": "app/src/ui/x.js"}), sessione="m4")
controlla("⬆️ codice scritto con Sonnet" in out, "Sonnet scrive codice: ⬆️ Opus", out)


# Opus con 5 errori di strumenti nel turno: ⬆️ Fable; con 2: muto.
def errori(n, base):
    v = []
    for i in range(n):
        v += [claude(f"{base}{i}", 50_000 + i, motore=O, strumento="Bash", ingresso={"command": f"npm test {i}"}),
              {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t", "content": "FAIL", "is_error": True}]}}]
    return v


controlla(turno(*errori(2, "e"), sessione="m5") == "", "Opus con 2 errori: muto")
out = turno(*errori(5, "k"), sessione="m5")
controlla("⬆️ Opus in difficoltà (5 errori" in out, "Opus con 5 errori: ⬆️ Fable", out)
# Pagella: turni Fable leggeri nella settimana → una riga all'avvio, una volta al giorno; peso per motore.
with open(os.path.join(cons, "2026-10-31-p.json"), "w") as f:
    json.dump({"account": "bbb222", "peso": 1000, "fable_leggeri": 6, "motori": {"fable": 600, "opus": 400}}, f)
c, out = lancia("avvio")
controlla("PAGELLA MOTORI (C454)" in out and "6 turni" in out and "Fable 60%" in out and "Opus 40%" in out, "pagella all'avvio", out)
controlla(lancia("avvio")[1] == "", "pagella una volta al giorno")
with open(os.path.join(TMP, ".git", "consumo", "2026-11-03-m1.json"), encoding="utf-8") as f:
    tot = json.load(f)
controlla(tot.get("fable_leggeri") == 4 and "fable" in tot.get("motori", {}), "totale: turni Fable leggeri e peso per motore", tot)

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

# C497 A3: riga del lunedì sulle ripartenze a freddo e pagella in dollari (il 09/11/2026 è lunedì).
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
controlla("spesa a listino per motore: Fable 66%, Opus 33%" in out, "A3 caso 6: pagella in dollari", out)
out = avvio_in(settimana([PAG] * 6 + [{k: v for k, v in PAG.items() if k != "bilancia"}]))
controlla("token per motore: Opus 75%, Fable 25%" in out, "A3 caso 7: un totale senza bilancia → pagella in token", out)

# Mario 12/12: stesso blocco di un hook ripetuto nella settimana → una riga all'avvio (numeri dentro il nome uniti).
RIP = [{"blocchi": {"Stop 11 · 📮 2 righe di oggi": 2}}, {"blocchi": {"Stop 11 · 📮 1 righe di oggi": 2}}] + [{}] * 5
cart = settimana(RIP)
out = avvio_in(cart, "2026-11-10")
controlla("ERRORI CHE SI RIPETONO" in out and "«Stop 11 · 📮 N righe di oggi» 4 volte in 2 sessioni" in out,
          "ripetuti: 2+2 dello stesso blocco → una riga", out)
controlla("ERRORI CHE SI RIPETONO" not in avvio_in(cart, "2026-11-10"), "ripetuti: seconda accensione del giorno → muta")
controlla("ERRORI CHE SI RIPETONO" not in avvio_in(settimana(RIP[1:] + [{}]), "2026-11-10"), "ripetuti: 2 volte → muta")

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

# C458: motore e impegno, una riga solo quando cambiano (zero token se no).
MI = [utente("ciao"), claude("a", 60_000, motore="claude-opus-5-5"), utente("fai x")]
out = lancia("inizio", MI, sessione="mi1", effort={"level": "medium"})[1]
controlla("MOTORE E IMPEGNO (C458)" in out and "🧠 Opus · Medio" in out, "C458: prima volta, la riga c'è", out)
out = lancia("inizio", MI, sessione="mi1", effort={"level": "medium"})[1]
controlla("C458" not in out, "C458: niente cambiato, muto", out)
out = lancia("inizio", MI, sessione="mi1", effort={"level": "high"})[1]
controlla("🧠 Opus · Alto" in out, "C458: impegno cambiato, di nuovo la riga", out)
MI2 = MI[:2] + [claude("b", 61_000, motore="claude-fable-5-1"), utente("y")]
out = lancia("inizio", MI2, sessione="mi1", effort={"level": "high"})[1]
controlla("🧠 Fable · Alto" in out, "C458: motore cambiato, di nuovo la riga", out)
os.makedirs(os.path.join(TMP, ".claude"), exist_ok=True)
with open(os.path.join(TMP, ".claude", "settings.json"), "w", encoding="utf-8") as f:
    json.dump({"effortLevel": "medium"}, f)
out = lancia("inizio", MI, sessione="mi3")[1]
controlla("🧠 Opus · Medio" in out, "C458: senza impegno nell'hook, quello del progetto", out)
# E332 (Risparmio 17): la sessione aperta con create_session ha il SUO impegno (Extra), il file comune dice Medio: vale il
# registro della sessione («effort» delle risposte), il file solo se il registro non lo dice
MIx = [utente("ciao"), dict(claude("a", 60_000, motore="claude-opus-5-5"), effort="xhigh"), utente("fai x")]
out = lancia("inizio", MIx, sessione="mi4")[1]
controlla("🧠 Opus · Extra" in out, "E332: senza impegno nell'hook, quello vero del registro (non il file comune)", out)
out = lancia("inizio", [utente("ciao")], sessione="mi2", effort={"level": "medium"})[1]
controlla("C458" not in out, "C458: motore ancora ignoto (primo messaggio), muto", out)
# C6 01-4: con la mod Sforzo in prova (.claude/progetto.json › "mod_in_prova") la riga «🧠» non si chiede: la mod dice «non
# scriverle mai» (sforzo/hooks/register.tsx), due ordini opposti nello stesso turno. La regola dei due tempi resta.
PJ = os.path.join(TMP, ".claude", "progetto.json")
with open(PJ, "w", encoding="utf-8") as f:
    json.dump({"mod_in_prova": ["sforzo"]}, f)
out = lancia("inizio", MI, sessione="mi5", effort={"level": "medium"})[1]
controlla("MOTORE E IMPEGNO" not in out and "🧠" not in out, "01-4: mod Sforzo in prova → niente «MOTORE E IMPEGNO»", out)
out = lancia("inizio", MI2, sessione="mi5", effort={"level": "medium"})[1]
controlla("FABLE PENSA, OPUS ESEGUE" in out and "MOTORE E IMPEGNO" not in out, "01-4: con Sforzo, al passaggio a Fable resta la riga dei due tempi", out)
with open(PJ, "w", encoding="utf-8") as f:
    json.dump({"mod_in_prova": ["altra"]}, f)
out = lancia("inizio", MI, sessione="mi6", effort={"level": "medium"})[1]
controlla("MOTORE E IMPEGNO (C458)" in out, "01-4: un'altra mod in prova → la riga C458 resta", out)
os.remove(PJ)

# Regola «Fable pensa, Opus esegue» (kit 36.0): riga dei due tempi al cambio di motore, muta negli altri casi.
MF = [utente("ciao"), claude("a", 60_000, motore=F), utente("fai x")]
out = lancia("inizio", MF, sessione="ft1", effort={"level": "high"})[1]
controlla("FABLE PENSA, OPUS ESEGUE" in out and "tempo 1" in out and "skill fable-opus" in out, "Fable: riga del tempo 1", out)
controlla("💎" in out and "resta a Fable" in out, "Fable: la riga del tempo 1 dice dei 💎 e di «resta a Fable» (C487 R4)", out)
out = lancia("inizio", MF, sessione="ft1", effort={"level": "xhigh"})[1]
controlla("🧠 Fable · Extra" in out and "FABLE PENSA" not in out, "Fable, cambia solo l'impegno: niente seconda riga", out)
MF2 = MF[:2] + [claude("b", 61_000, motore=O), utente("y")]
out = lancia("inizio", MF2, sessione="ft1", effort={"level": "xhigh"})[1]
controlla("tempo 2" in out and "primo passo aperto" in out, "da Fable a Opus: riga del tempo 2", out)
controlla("saltali" in out and "se c'è un piano di Fable" in out, "da Fable a Opus: salta i 💎 (C487 R4)", out)
out = lancia("inizio", MI, sessione="ft2", effort={"level": "medium"})[1]
controlla("🧠 Opus · Medio" in out and "FABLE PENSA" not in out, "solo Opus: niente riga dei due tempi", out)

# Aiutanti: 5 con Fable (tempo 1) muti, 5 con Opus avviso (tetto 6 e 3).
for mot, sess, atteso in (("claude-fable-5-1", "ag1", False), ("claude-opus-5-5", "ag2", True)):
    v = [utente("pensa")] + [claude(f"g{i}", 60_000 + i, strumento="Agent", motore=mot) for i in range(5)]
    lancia("fine", v, sessione=sess)
    out = lancia("inizio", sessione=sess)[1]
    controlla(("5 aiutanti" in out) == atteso, f"aiutanti: 5 con {mot.split('-')[1]} " + ("avviso" if atteso else "muti"), out)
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
controlla("USCITA ENORME" in lancia("tool", sessione="u3", tool_name="Read", tool_input={"file_path": "g.jpg"}, tool_response=senza)[1],
          "E454: immagine senza misure = conto in byte come prima")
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
# C575 F6: costo vero delle consegne, misurato da solo. Casa finta: lo stato dell'avviso di handoff-check sta in ~/.claude/handoff-check/.
CASA = tempfile.mkdtemp()


def fine_f6(sess, voci, avvisato=None):
    stato = os.path.join(CASA, ".claude", "handoff-check")
    os.makedirs(stato, exist_ok=True)
    if avvisato is not None:
        with open(os.path.join(stato, sess + ".json"), "w") as f:
            json.dump({"n": 3, "avvisato": avvisato}, f)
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
          "F6: secondo turno → avvio scritto una volta, niente passaggio senza avviso", t2)
TURNO_A = [utente("ciao"), claude("q1", 360_000, motore="claude-opus-5-5"), utente("consegne"), claude("q2", 361_000, motore="claude-opus-5-5")]
t3 = fine_f6("f6b", TURNO_A, avvisato=1)
t4 = fine_f6("f6b", TURNO_A + [utente("chiudi"), claude("q3", 362_000, motore="claude-opus-5-5"), claude("q4", 363_000, motore="claude-opus-5-5")], avvisato=1)
pa = t4.get("passaggio") or {}
controlla(pa.get("turni") == 2 and pa.get("peso") == t4.get("peso") - t3.get("peso") + (t3.get("passaggio") or {}).get("peso", -1)
          and pa.get("peso", 0) > 0 and "costo" in pa and pa.get("grezzi", [0, 0])[1] == 361_000 + 362_000 + 363_000 - 30, "F6: avviso dato → passaggio sommato turno per turno", t4)
t5 = fine_f6("f6c", TURNO_A, avvisato=0)
controlla("passaggio" not in t5, "F6: avvisato 0 (dopo un riassunto) → niente passaggio", t5)
# C575 F6: lo script della misura su 3 file finti di consumo → medie attese; --escludi toglie una sessione. Lo script sta solo nel progetto della prova (docs/misure/), non nel kit: altrove si salta.
MISURA = os.path.join(QUI, "..", "docs", "misure", "c575-misura-passaggio.py")
if os.path.exists(MISURA):
    FINTI = tempfile.mkdtemp()
    for nome, av, pa in [("a", (1.0, 50_000), (3.0, 1000)), ("b", (2.0, 70_000), None), ("c", (6.0, 90_000), (5.0, 3000))]:
        tt = {"sessione": nome, "avvio": {"peso": 10, "costo": av[0], "chiamate": 5, "contesto": av[1], "grezzi": [0] * 5}}
        if pa:
            tt["passaggio"] = {"peso": 20, "costo": pa[0], "turni": 2, "grezzi": [pa[1], 0, 0, 0, 0]}
        with open(os.path.join(FINTI, nome + ".json"), "w") as f:
            json.dump(tt, f)
    r = subprocess.run([sys.executable, "-I", MISURA, "--cartella", FINTI], capture_output=True, text=True, timeout=30)
    controlla("avvio: 3 · $ media 3.00 mediana 2.00" in r.stdout and "passaggio: 2 · $ media 4.00 mediana 4.00" in r.stdout
              and "--consegne 4.00 2.00 70000 2000 0" in r.stdout, "F6: misura su 3 file finti → medie e mediane attese", r.stdout + r.stderr)
    r = subprocess.run([sys.executable, "-I", MISURA, "--cartella", FINTI, "--escludi", "c"], capture_output=True, text=True, timeout=30)
    controlla("avvio: 2 · $ media 1.50" in r.stdout and "passaggio: 1 · $ media 3.00" in r.stdout, "F6: --escludi toglie la sessione", r.stdout)
# C6 voce 5 (14/12): i limiti dell'account li salva la mod Sforzo (`costi.limiti`, dal motore) → avviso della settimana a
# gradini (80, 90, 95 %), una volta per gradino e per sessione; settimana già ripartita o niente mod: muto.
def limiti(pct, riparte="2099-01-05T13:00:00.000Z"):
    with open(os.path.join(NEGOZIO, "sforzo_inline-x.json"), "w") as f:
        json.dump({"values": {"costi": {"limiti": [{"kind": "five_hour", "percentUsed": 99},
                                                   {"kind": "seven_day", "percentUsed": pct, "resetsAt": riparte}]}}}, f)
limiti(50)
c, out = lancia("inizio", sessione="lim")
controlla(c == 0 and "LIMITE SETTIMANALE" not in out, "limiti: settimana al 50 % → muto (anche col 99 % delle 5 ore)", out)
limiti(83)
c, out = lancia("inizio", sessione="lim")
controlla("LIMITE SETTIMANALE" in out and "83 %" in out and "cambio-account" not in out, "limiti: 83 % → una riga, senza cambio account", out)
c, out = lancia("inizio", sessione="lim")
controlla("LIMITE SETTIMANALE" not in out, "limiti: stesso gradino → muto", out)
limiti(91)
c, out = lancia("inizio", sessione="lim")
controlla("91 %" in out and "cambio-account" in out, "limiti: 91 % → di nuovo, con la skill cambio-account", out)
limiti(97, riparte="2020-01-01T00:00:00.000Z")
c, out = lancia("inizio", sessione="lim2")
controlla("LIMITE SETTIMANALE" not in out, "limiti: dato vecchio (settimana già ripartita) → muto", out)
os.remove(os.path.join(NEGOZIO, "sforzo_inline-x.json"))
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
FRASE_MECC = ("⚠️ 5 letture o comandi di fila con Fable: mettili in UN comando, oppure passali a un `cercatore` "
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


def riga_aspetta(percorso):
    with open(percorso, encoding="utf-8") as f:
        return next((r.strip() for r in f if r.startswith("ASPETTA = ")), None)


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
controlla(riga_aspetta(HOOK) and riga_aspetta(HOOK) == riga_aspetta(os.path.join(QUI, "..", ".claude", "hooks", "da-solo.py")),
          "B4: «blocco che aspetta Mario» scritto uguale in spreco-token.py e in da-solo.py", riga_aspetta(HOOK))
with open(PJ, "w", encoding="utf-8") as f:
    json.dump({"avviso_meccanica": True}, f)
controlla(telefono("b4g", FATTO900 + DOMANDA) == "", "B4 caso 4: interruttore assente → niente")
os.remove(PJ)
print(f"ok {ok_n} controlli · ERRORI: 0")
