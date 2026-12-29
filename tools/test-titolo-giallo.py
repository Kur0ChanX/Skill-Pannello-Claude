#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/titolo-giallo.py (C368, C369, E245): con domande o passi a mano un titolo dato nel turno
# (🟡 se la sessione si ferma, 🟢 se continua) e la riga di oggi in «## 0. Aspetta Mario»; «inizio»: promemoria del verde.
# Uso: python3 -I tools/test-titolo-giallo.py
import json, os, subprocess, sys, tempfile

os.environ["FORMA_FERMA"] = "1"  # C17: qui il difetto si deve vedere; allo Stop vero è una nota (tools/test-nota-turno.py)

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "titolo-giallo.py")
TMP = tempfile.mkdtemp()
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def utente(testo):
    return {"type": "user", "message": {"role": "user", "content": testo}}


def esito():
    return {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t", "content": "ok"}]}}


def titolo(t, nome="mcp__claude-code-remote__set_session_title", sessione="s"):
    return {"type": "assistant", "message": {"role": "assistant", "content": [
        {"type": "tool_use", "id": "t", "name": nome, "input": {"session_id": sessione, "title": t}}]}}


OGGI = "01/11"
CON_RIGA = os.path.join(TMP, "con-riga")
SENZA_RIGA = os.path.join(TMP, "senza-riga")
SENZA_SEZIONE = os.path.join(TMP, "senza-sezione")
SENZA_DA_FARE = os.path.join(TMP, "senza-da-fare")
for cartella, testo in ((CON_RIGA, "# Da fare\n\n## 0. Aspetta Mario\n- 31/10 · 🧪 · Principale 1 · vecchia\n- 01/11 · 🧪 · #1 · scegli i colori\n\n| N. | Cosa |\n## 1. Claude da solo\n"),
                        (SENZA_RIGA, "# Da fare\n\n## 0. Aspetta Mario\n- 31/10 · 🧪 · #463 · vecchia\n\n## 1. Claude da solo\n- 01/11 fuori dalla sezione\n"),
                        (SENZA_SEZIONE, "# Da fare\n\n## 1. Claude da solo\n- 01/11 · 🧪 · #464 · nella sezione sbagliata\n"),
                        (SENZA_DA_FARE, None)):
    os.makedirs(os.path.join(cartella, "docs"), exist_ok=True)
    if testo:
        with open(os.path.join(cartella, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
            f.write(testo)


def stop(messaggio, voci, attivo=False, percorso=None, progetto=CON_RIGA):
    if percorso is None:
        percorso = os.path.join(TMP, "trascrizione.jsonl")
        with open(percorso, "w", encoding="utf-8") as f:
            for v in voci:
                f.write(json.dumps(v, ensure_ascii=False) + "\n")
            f.write("non è json\n")
    dati = json.dumps({"session_id": "prova", "stop_hook_active": attivo, "transcript_path": percorso,
                       "last_assistant_message": messaggio})
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=progetto, TITOLO_GIALLO_OGGI=OGGI)
    r = subprocess.run([sys.executable, "-I", HOOK], input=dati, capture_output=True, text=True, timeout=30, env=amb)
    return r.returncode, r.stderr


DOMANDA = "✅ FATTO\n- cosa\n───\n❓ DOMANDE\n1. 📌 Di cosa parliamo: x\n   - 1 · a · 2 · b"
PASSI = "✅ FATTO\n- cosa\n───\n👉 DA FARE TU\n1. Apri il link"
SOLO = "✅ FATTO\n- cosa fatta, niente per Mario"


def detto(testo):
    return {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": testo}]}}


CHIESTA = detto(DOMANDA)  # C536: in un turno prima questa sessione ha chiesto qualcosa a Mario in chat

c, err = stop(DOMANDA, [utente("ciao"), titolo("🟢 ⭐ Lavoro · #1"), esito()])
controlla(c == 0, "domanda col titolo 🟢 dato nel turno (continua a lavorare, E245): passa", err)
c, err = stop(DOMANDA, [utente("ciao"), esito()])
controlla(c == 2 and "🟡" in err and "PushNotification" in err and "verde" in err, "domanda senza titolo nel turno: blocca, giallo o verde", err)
c, _ = stop(PASSI, [utente("ciao"), esito()])
controlla(c == 2, "passi a mano senza titolo nel turno: blocca")
c, _ = stop(DOMANDA, [utente("ciao"), titolo("🟢 ⭐ Lavoro · #1"), esito(), titolo("🟡 ⭐ Planner: colori · #1"), esito()])
controlla(c == 0, "ultimo titolo 🟡 nel turno: passa")
c, _ = stop(DOMANDA, [utente("ciao"), titolo("🟡 ⭐ Planner · #1", nome="set_session_title"), esito()])
controlla(c == 0, "nome dello strumento senza prefisso: passa")
c, err = stop(DOMANDA, [titolo("🟡 ⭐ Vecchio · #1"), esito(), utente("1"), esito()])
controlla(c == 2, "🟡 del turno PRIMA (Mario ha risposto dopo): blocca")
# Risparmio 41 (C455): il titolo di adesso nei primi 200 caratteri del blocco, per il riconto
controlla("(titolo adesso «🟡 ⭐ Vecchio · #1»)" in err[:200], "blocco col titolo di adesso all'inizio", err[:200])
c, _ = stop(DOMANDA, [utente("x"), titolo("🟡 ⭐ A · #1"), esito(), titolo("🟢 ⭐ B · #1"), esito()])
controlla(c == 0, "🟡 poi di nuovo 🟢 nel turno (riparte a lavorare): passa")
c, _ = stop(SOLO, [utente("ciao"), esito()])
controlla(c == 0, "niente domande né passi: passa")
c, _ = stop("Ecco:\n```\n❓ DOMANDE dentro il codice\n```\nfine", [utente("ciao")])
controlla(c == 0, "❓ dentro un blocco di codice: non conta")
c, _ = stop(DOMANDA, [utente("ciao")], attivo=True)
controlla(c == 0, "secondo giro (stop_hook_active): passa")
c, _ = stop(DOMANDA, [], percorso=os.path.join(TMP, "manca.jsonl"))
controlla(c == 0, "trascrizione assente: silenzio")
r = subprocess.run([sys.executable, "-I", HOOK], input="non json", capture_output=True, text=True, timeout=30)
controlla(r.returncode == 0, "ingresso rotto: silenzio")
# E255 (Mario 1/11 ~09:10 «3 messaggi di fila uguali»): sessione chiusa = silenzio; mai «riscrivi il messaggio».
for r_ in ("🔴 🧪 Principale 480 · desk corretto", "❤️ 🧪 Scorte 67 · v118 online", "❌ 🧪 Atlante 60 · fatto", "🟥 🧪 Dov'è 8 · fatto"):
    c, err = stop(PASSI, [titolo(r_), esito(), utente("mandami il testo"), esito()], progetto=SENZA_RIGA)
    controlla(c == 0, f"sessione chiusa ({r_[0]}), passo a mano nel turno dopo: silenzio, non si rinomina", err)
c, err = stop(PASSI, [titolo("🔴 🧪 Principale 480 · fatto"), esito(), titolo("🟢 🧪 Principale 480 · riaperta"), esito(), utente("x"), esito()])
controlla(c == 2, "rossa poi di nuovo verde (riaperta): torna a bloccare", err)
c, err = stop(DOMANDA, [utente("ciao"), esito()])
controlla(c == 2 and "RISCRIVI" not in err and "NON riscrivere" in err and "solo quella" in err, "il blocco non chiede mai di riscrivere il messaggio", err)
c, _ = stop(DOMANDA, [{"type": "user", "message": {"content": [{"type": "text", "text": "avviso"}]}}, esito()])
controlla(c == 2, "turno aperto da un avviso (blocco di testo): conta come inizio")

GIALLO = [utente("ciao"), titolo("🟡 🧪 Principale 1 ❓1 · Planner colori"), esito()]
c, err = stop(DOMANDA, GIALLO, progetto=SENZA_RIGA)
controlla(c == 2 and "Aspetta Mario" in err and "01/11" in err and "rinomina" not in err, "🟡 ma nessuna riga di oggi nella sezione 0: blocca solo per la riga", err)
c, err = stop(PASSI, GIALLO, progetto=SENZA_SEZIONE)
controlla(c == 2 and "Aspetta Mario" in err, "sezione 0 assente (riga di oggi altrove): blocca", err)
c, _ = stop(DOMANDA, GIALLO, progetto=SENZA_DA_FARE)
controlla(c == 0, "progetto senza Da fare: controllo della riga saltato")
c, err = stop(DOMANDA, [utente("ciao"), esito()], progetto=SENZA_RIGA)
controlla(c == 2 and "rinomina" in err and "Aspetta Mario" in err, "manca tutto: un solo avviso con le due cose", err)
c, _ = stop(SOLO, [utente("ciao"), esito()], progetto=SENZA_RIGA)
controlla(c == 0, "niente per Mario: la riga non serve")
for g in ("🟨 🧪 Dov'è 8 · foto", "💛 🧪 Scorte 68 · foto", "✴️ 🧪 Atlante 57 · foto", "📒 🧪 Cantina 1 · foto"):
    c, _ = stop(DOMANDA, [utente("ciao"), titolo(g), esito()])
    controlla(c == 0, f"giallo della parallela {g[0]}: passa (kit 30.7)")
c, err = stop(SOLO, GIALLO, progetto=SENZA_SEZIONE)
controlla(c == 2 and "Titolo giallo" in err and "Aspetta Mario" in err and "rinomina" not in err, "titolo giallo senza domande e senza nessuna riga: blocca per la riga (kit 30.6)", err)
c, err = stop(SOLO, GIALLO, progetto=SENZA_RIGA)
controlla("Aspetta Mario" not in err, "G2-12: titolo giallo senza domande, una riga di un altro giorno ancora aperta: basta quella", err)
# G2-12 (23/12): una cosa di ieri ancora aperta non si ridata, la riga si riconosce dal numero B scritto nel messaggio
DI_IERI = os.path.join(TMP, "di-ieri")
os.makedirs(os.path.join(DI_IERI, "docs"))
for segno, testo in (("", DOMANDA), ("🛑 · ", DOMANDA + "\n🛑 decisiva")):
    with open(os.path.join(DI_IERI, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write(f"# Da fare\n\n## 0. Aspetta Mario\n- 31/10 · {segno}🟡 Principale 1 · 📮 B77 · ❓ i colori\n\n## 1. Claude da solo\n")
    c, err = stop(testo + "\nDOMANDA B77", GIALLO, progetto=DI_IERI)
    controlla("Aspetta Mario" not in err, f"G2-12: domanda di ieri col suo numero {segno}: passa senza cambiare la data", err)
    c, err = stop(testo + "\nDOMANDA B78", GIALLO, progetto=DI_IERI)
    controlla(c == 2 and "Aspetta Mario" in err, f"G2-12: numero che non ha una riga {segno}: ferma ancora", err)
# G2-13 (23/12): una domanda NUOVA senza la sua riga non passa perché il messaggio nomina una cosa vecchia che la riga ce l'ha
FONDO_VECCHIO = "\n\n───\n⚠️ Aspettano te: 1\n- Principale 1 · B77 · i colori · rispondi qui"
for nome, testo in (("la vecchia è nel fondo", DOMANDA + "\nDOMANDA B78" + FONDO_VECCHIO),
                    ("nuova senza numero, la vecchia nel fondo", DOMANDA + FONDO_VECCHIO),
                    ("la vecchia torna sotto con «🔁»", DOMANDA + "\nDOMANDA B78\n\nDOMANDA B77 · 🔁 te la ripropongo\n1 · sì"),
                    ("la vecchia nominata nel testo", "Come la B77.\n\n" + DOMANDA + "\nDOMANDA B78")):
    c, err = stop(testo, GIALLO, progetto=DI_IERI)
    controlla(c == 2 and "Aspetta Mario" in err, f"G2-13: domanda nuova senza riga, {nome}: ferma", err)
# C24 F1g (23/12, caso vero del 22/12 11:37): la domanda nuova HA la sua riga e il testo cita un'altra «DOMANDA B<n>»
# che non ce l'ha: prima fermava. Una domanda è la riga che APRE con «DOMANDA B<n>», anche con un segno davanti.
c, err = stop("Il controllo di oggi non legge le domande scritte come «DOMANDA B7».\n\n" + DOMANDA + "\n**DOMANDA B77 🛑 · i colori?**", GIALLO, progetto=DI_IERI)
controlla("Aspetta Mario" not in err, "F1g: la nuova ha la riga, una «DOMANDA B7» citata nel testo non conta: passa", err)
c, err = stop("Come dicevo nella DOMANDA B77 di ieri.\n\n" + DOMANDA + "\n🛑 **DOMANDA B78**", GIALLO, progetto=DI_IERI)
controlla(c == 2 and "Aspetta Mario" in err, "F1g: titolo con «🛑» davanti e senza riga, la vecchia citata nel testo: ferma", err)
c, err = stop("**🔁 ANCORA APERTA · B77 · i colori**\n- 1 · sì\n\n" + DOMANDA + "\nDOMANDA B78", GIALLO, progetto=DI_IERI)
controlla(c == 2 and "Aspetta Mario" in err, "F1g: domanda nuova scritta SOTTO una riproposta, senza riga: ferma", err)
c, err = stop("Resta aperta la DOMANDA B77, i colori: le foto sono qui sopra.", GIALLO, progetto=DI_IERI)
controlla("Aspetta Mario" not in err, "F1g: solo un richiamo nel testo a una domanda che ha la riga: passa", err)
# Giro del kit 23/12: la riga di oggi di un'altra domanda (o di un'altra chat) non vale per una domanda nuova col suo numero
c, err = stop(DOMANDA + "\nDOMANDA B78", GIALLO)
controlla(c == 2 and "Aspetta Mario" in err, "domanda numerata senza la sua riga, ma con una riga di oggi di un'altra: ferma", err)
c, err = stop(DOMANDA, GIALLO)
controlla("Aspetta Mario" not in err, "domanda senza numero con la riga di oggi: passa come prima", err)
c, err = stop("✅ FATTO\n- cosa\n\n❓ DOMANDE\nDOMANDA B77 · 🔁 te la ripropongo\n🛑 decisiva\n1 · sì\n2 · no", GIALLO, progetto=DI_IERI)
controlla("Aspetta Mario" not in err, "G2-13: solo la vecchia riproposta: passa", err)
c, _ = stop(SOLO, [CHIESTA, utente("ciao"), titolo("🟡 🧪 Principale 1 ❓2 · Planner colori"), esito()])
controlla(c == 0, "titolo giallo senza domande con la riga di oggi (2 righe → ❓2): passa")
c, _ = stop(DOMANDA, GIALLO, attivo=True, progetto=SENZA_RIGA)
controlla(c == 0, "secondo giro senza riga: passa (blocca una volta sola)")
amb = dict(os.environ, CLAUDE_PROJECT_DIR=CON_RIGA)
amb.pop("TITOLO_GIALLO_OGGI", None)
r = subprocess.run([sys.executable, "-I", "-c", "import importlib.util as u, sys; s = u.spec_from_file_location('h', sys.argv[1]); m = u.module_from_spec(s); s.loader.exec_module(m); print(m.oggi())", HOOK],
                   capture_output=True, text=True, timeout=30, env=amb)
controlla(r.returncode == 0 and len(r.stdout.strip()) == 5 and r.stdout.strip()[2] == "/", "data di oggi «gg/mm» in ora italiana", r.stdout + r.stderr)



def inizio(voci, percorso=None, prompt=None):
    if percorso is None:
        percorso = os.path.join(TMP, "trascrizione-inizio.jsonl")
        with open(percorso, "w", encoding="utf-8") as f:
            for v in voci:
                f.write(json.dumps(v, ensure_ascii=False) + "\n")
    r = subprocess.run([sys.executable, "-I", HOOK, "inizio"], input=json.dumps({"transcript_path": percorso, "prompt": prompt}),
                       capture_output=True, text=True, timeout=30)
    return r.returncode, r.stdout


c, out = inizio([utente("a"), titolo("🟢 🧪 Principale 1 · lavoro"), esito(), titolo("🟡 🧪 Principale 1 · scegli foto"), esito(), utente("1")])
controlla(c == 0 and "TITOLO GIALLO" in out and "verde" in out and "scegli foto" in out, "inizio: ultimo titolo giallo (turni prima) → promemoria", out)
for che, p in (("notifica", "<task-notification>\n<status>pending</status>"), ("Mario", "la 1")):
    c, out = inizio([utente("a"), titolo("🟡 🧪 Principale 1 · scegli foto"), esito()], prompt=p)
    controlla(c == 0 and "TITOLO GIALLO" in out, f"turno aperto da {che}, verde automatico spento: promemoria", out)
c, out = inizio([utente("a"), titolo("🟡 🧪 Principale 1 · foto"), esito(), titolo("🟢 🧪 Principale 1 · lavoro"), esito(), utente("1")])
controlla(c == 0 and out == "", "inizio: ultimo titolo verde → silenzio", out)
c, out = inizio([utente("a"), esito()])
controlla(c == 0 and out == "", "inizio: nessun titolo → silenzio", out)
c, out = inizio([], percorso=os.path.join(TMP, "manca.jsonl"))
controlla(c == 0 and out == "", "inizio: trascrizione assente → silenzio", out)
c, out = inizio([utente("a"), titolo("💛 🧪 Scorte 70 · guarda"), esito()])
controlla(c == 0 and "TITOLO GIALLO" in out, "inizio: giallo di una parallela → promemoria", out)

# C422: domanda decisiva (🛑) → la riga di oggi in «Aspetta Mario» deve avere 🛑.
CON_STOP = os.path.join(TMP, "con-stop")
os.makedirs(os.path.join(CON_STOP, "docs"), exist_ok=True)
with open(os.path.join(CON_STOP, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("# Da fare\n\n## 0. Aspetta Mario\n- 01/11 · 🛑 · 🟡 Principale 1 · cancello i doppioni?\n\n## 1. Claude da solo\n")
DECISA = "❓ DOMANDE\n1. 🛑 Cancello i 40 doppioni dai dati veri? 1 · sì · 2 · no"
c, err = stop(DECISA, [utente("ciao"), titolo("🟡 🧪 Principale 1 · decidi"), esito()])
controlla(c == 2 and "🛑" in err and "C422" in err, "domanda 🛑 senza 🛑 nella riga di oggi: blocca", err)
c, err = stop(DECISA, [utente("ciao"), titolo("🟡 🧪 Principale 1 ❓1 · decidi"), esito()], progetto=CON_STOP)
controlla(c == 0, "domanda 🛑 con 🛑 nella riga di oggi: passa", err)
c, err = stop("❓ DOMANDE\n```\n🛑\n```\n1. colore? 1 · blu", [utente("ciao"), titolo("🟡 🧪 Principale 1 ❓2 · decidi"), esito()])
controlla(c == 0, "🛑 dentro un blocco di codice: non conta", err)
# C527: le «🛑» del blocco «⚠️ Aspettano te» sono domande di altre chat: non chiedono la riga 🛑 di oggi.
ALTRE = ("❓ DOMANDE\n1. colore? 1 · blu\n───\n⚠️ **ASPETTANO TE** (le prime 3)\n- 🛑 Concierge 37: pagina degli ospiti")
c, err = stop(ALTRE, [utente("ciao"), titolo("🟡 🧪 Principale 1 · decidi"), esito()])
controlla("C422" not in err, "C527: 🛑 solo nel blocco «⚠️ Aspettano te»: non chiede la riga 🛑", err)
c, err = stop(ALTRE.replace("1. colore?", "1. 🛑 colore?"), [utente("ciao"), titolo("🟡 🧪 Principale 1 · decidi"), esito()])
controlla(c == 2 and "C422" in err, "C527: 🛑 nella mia domanda, prima del blocco: chiede ancora la riga 🛑", err)
c, err = stop("⚠️ Aspettano te: 3\n- Principale 1 · B77 · i colori\n\n❓ DOMANDE\n1. 🛑 colore? 1 · blu · 2 · rosso", [utente("ciao"), titolo("🟡 🧪 Principale 1 · decidi"), esito()])
controlla(c == 2 and "C422" in err, "C24-zg: la domanda sta dopo la lista, anche senza «───» in mezzo: si vede", err)

# C454 (prima C423): « ❓N» nel titolo, N dalle righe della catena in «Aspetta Mario» (CON_RIGA: 2 righe).
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("🟢 🧪 Principale 1 · lavoro"), esito()])
controlla(c == 2 and "Principale 1 ❓2 · lavoro" in err, "verde senza ❓N con 2 domande della catena: blocca col titolo giusto", err)
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("🟢 🧪 Principale 1 ❔ · lavoro"), esito()])
controlla(c == 2 and "Principale 1 ❓2 · lavoro" in err, "verde col vecchio ❔: blocca col titolo nuovo", err)
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("🟢 🧪 Principale 1 ❓2 · lavoro"), esito()])
controlla(c == 2 and "«🟡 🧪 Principale 1 ❓2 · lavoro»" in err, "B363: verde con ❓2 a fine turno: blocca per il giallo", err)
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("🟢 🧪 Principale 1 ❓1 · lavoro"), esito()])
controlla(c == 2 and "Principale 1 ❓2 · lavoro" in err, "numero sbagliato (❓1 con 2 righe): blocca col numero giusto", err)
c, err = stop(SOLO, [titolo("🟢 🧪 Principale 1 ❓2 · lavoro"), esito(), utente("1"), esito()], progetto=SENZA_SEZIONE)
controlla(c == 2 and "«🟢 🧪 Principale 1 · lavoro»" in err, "Mario ha risposto (nessuna riga): blocca per togliere ❓N", err)
TRE = os.path.join(TMP, "tre-domande")
os.makedirs(os.path.join(TRE, "docs"), exist_ok=True)
with open(os.path.join(TRE, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("# Da fare\n\n## 0. Aspetta Mario\n- 04/11 · 🛑 · 🟡 Principale 1 · Planning (C444): 3 domande (colonne, dove)\n- 04/11 · 🟡 Principale 1 · linguette\n- 04/11 · 💛 Scorte 2 · altro\n\n## 1. Claude da solo\n")
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("🟢 🧪 Principale 1 · lavoro"), esito()], progetto=TRE)
controlla(c == 2 and "Principale 1 ❓4 · lavoro" in err, "una riga con «3 domande» conta 3 (3 + 1 = 4), le altre catene no", err)
# Caso vero (Kit 141): «3600 domande» dentro una notizia non è un conto, il titolo giusto diventava «❓3602»
NOTIZIA = os.path.join(TMP, "notizia")
os.makedirs(os.path.join(NOTIZIA, "docs"), exist_ok=True)
with open(os.path.join(NOTIZIA, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("# Da fare\n\n## 0. Aspetta Mario\n- 04/11 · 🛑 · 🟡 Principale 1 · gioca un livello (1200 parole, 3600 domande)\n- 04/11 · 🟡 Principale 1 · 2 domande: colonne, dove\n\n## 1. Claude da solo\n")
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("🟢 🧪 Principale 1 · lavoro"), esito()], progetto=NOTIZIA)
controlla(c == 2 and "Principale 1 ❓3 · lavoro" in err, "«3600 domande» in una notizia conta 1, «2 domande» conta 2 (1 + 2 = 3)", err)
c, err = stop(SOLO, [titolo("🟢 🧪 Scorte 3 · lavoro"), esito(), utente("1"), esito()])
controlla(c == 0, "altra catena senza righe sue: niente segno, passa", err)
# B311 (Mario 10/12): dopo il riassunto il titolo ha la versione «r<N>» al posto del numero; contano le righe «Nome r<N>».
VERS = os.path.join(TMP, "versione")
os.makedirs(os.path.join(VERS, "docs"), exist_ok=True)
with open(os.path.join(VERS, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("# Da fare\n\n## 0. Aspetta Mario\n- 10/12 · 💛 Concierge r3 · 📮 B9 · colore\n- 10/12 · 💛 Concierge 157 · 📮 B8 · vecchia\n- 10/12 · 💛 Concierge r13 · 📮 B7 · altra versione\n\n## 1. Claude da solo\n")
# C19 T1 D3: «r<N>» = versioni della STESSA chat: senza contatore contano le righe da r1 a r3; la r13 (una versione più
# nuova, di un'altra chat) e il numero semplice (157) no.
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("💚 🧪 Concierge r3 · lavoro"), esito()], progetto=VERS)
controlla(c == 2 and "Concierge r3 ❓1 · lavoro" in err, "B311: versione r3, una riga sua (non la 157 né la r13): blocca con ❓1", err)
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("💚 🧪 Concierge r3 ❓1 · lavoro"), esito()], progetto=VERS)
controlla(c == 2 and "«💛 🧪 Concierge r3 ❓1 · lavoro»" in err, "B311+B363: versione r3 con ❓1 giusto ma verde: giallo", err)
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("💚 🧪 Concierge r13 · lavoro"), esito()], progetto=VERS)
controlla(c == 2 and "Concierge r13 ❓2 · lavoro" in err, "D3: versione r13 senza contatore: righe r3 e r13 (non la 157): ❓2", err)
# C19 T1 D3 (19/12, casi 2, 4, 5 e 6 del registro 02fc): dopo il riassunto r7 → r8 le righe scritte da «r7» contano ancora.
RIASS = os.path.join(TMP, "riassunto")
os.makedirs(os.path.join(RIASS, "docs"), exist_ok=True)
with open(os.path.join(RIASS, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("# Da fare\n\n## 0. Aspetta Mario\n"
            "- 19/12 · 📒 Casa del Kit r7 · 📮 B350 · scegli la strada\n"
            "- 19/12 · 📒 Casa del Kit r8 · 👉 apri il link e incolla la chiave\n"
            "- 19/12 · 🔎 · 📒 Casa del Kit r8 · guarda la pagina\n"
            "- 19/12 · 📒 Officina r8 · altra catena\n"
            "- 19/12 · 📒 Casa del Kit 12 · sessione a numero semplice\n"
            "- 19/12 · 🟡 Principale 467 · domanda della 467\n"
            "- 19/12 · 🟡 Principale 466 · domanda della 466\n"
            "- 19/12 · 🟡 Principale r2 · versione di un'altra chat\n\n## 1. Claude da solo\n")
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("📗 🧪 Casa del Kit r8 · lavoro"), esito()], progetto=RIASS)
controlla(c == 2 and "Casa del Kit r8 ❓2 · lavoro" in err,
          "D3: titolo r8, righe r7 e r8 (👉 conta; 🔎, altra catena e numero semplice no): blocca con ❓2", err)
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("📗 🧪 Casa del Kit r8 ❓2 · lavoro"), esito()], progetto=RIASS)
controlla(c == 2 and "«📒 🧪 Casa del Kit r8 ❓2 · lavoro»" in err, "B363: D3: titolo r8 con ❓2 giusto ma verde: giallo", err)
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("📗 🧪 Casa del Kit r8 ❓1 · lavoro"), esito()], progetto=RIASS)
controlla(c == 2 and "Casa del Kit r8 ❓2 · lavoro" in err, "D3: titolo r8 con ❓1 (solo la riga r8): blocca col ❓2", err)
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("🟢 🧪 Principale 467 · lavoro"), esito()], progetto=RIASS)
controlla(c == 2 and "Principale 467 ❓1 · lavoro" in err, "D3: numero semplice 467: solo la sua riga (non 466 né r2): ❓1", err)
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("📗 🧪 Casa del Kit 12 · lavoro"), esito()], progetto=RIASS)
controlla(c == 2 and "Casa del Kit 12 ❓1 · lavoro" in err, "D3: numero semplice 12: le righe r7 e r8 non contano: ❓1", err)
c, err = stop(SOLO, [CHIESTA, utente("x"), titolo("🟢 🧪 Principale r5 · lavoro"), esito()], progetto=RIASS)
controlla(c == 2 and "Principale r5 ❓1 · lavoro" in err, "D3: Principale r5: la riga r2 conta, le 466 e 467 no: ❓1", err)
c, err = stop(SOLO, [titolo("📗 🧪 Casa del Kit r8 · lavoro"), esito(), utente("1"), esito()], progetto=RIASS)
controlla(c == 2 and "📒 🧪 Casa del Kit r8 ❓" in err, "B363: righe r7/r8 senza domande in chat: contano lo stesso, giallo", err)
# C19 T1 D3, dubbio 1 dell'aiutante: due chat della stessa catena non si contano le righe. Il contatore delle versioni
# (.claude/riassunti/<Nome>.json) dice da quale «r» parte ogni chat: la vecchia (base 1, r 8) conta r7 e r8, la nuova
# (base 9) solo le sue; una chat che il contatore non conosce conta da r1 al suo numero.
os.makedirs(os.path.join(RIASS, ".claude", "riassunti"), exist_ok=True)
with open(os.path.join(RIASS, ".claude", "riassunti", "Casa-del-Kit.json"), "w", encoding="utf-8") as f:
    f.write('{"r": 9, "prossima": null, "sessioni": {"VECCHIA": {"base": 1, "r": 8}, "NUOVA": {"base": 9, "r": 9}, "ROTTA": {"base": "x"}}}')


def stop_di(sid, t):
    vecchio = os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID")
    os.environ["CLAUDE_CODE_REMOTE_SESSION_ID"] = sid
    try:
        return stop(SOLO, [CHIESTA, utente("x"), titolo(t), esito()], progetto=RIASS)
    finally:
        if vecchio is None:
            del os.environ["CLAUDE_CODE_REMOTE_SESSION_ID"]
        else:
            os.environ["CLAUDE_CODE_REMOTE_SESSION_ID"] = vecchio


c, err = stop_di("cse_VECCHIA", "📗 🧪 Casa del Kit r8 · lavoro")
controlla(c == 2 and "Casa del Kit r8 ❓2 · lavoro" in err, "D3: chat vecchia (base 1, r 8): conta r7 e r8: ❓2", err)
c, err = stop_di("cse_NUOVA", "📗 🧪 Casa del Kit r9 · lavoro")
controlla(c == 0, "D3: chat nuova della catena (base 9): le righe r7 e r8 della vecchia non contano, passa senza ❓", err)
c, err = stop_di("cse_NUOVA", "📗 🧪 Casa del Kit r9 ❓2 · lavoro")
controlla(c == 2 and "Casa del Kit r9 · lavoro" in err, "D3: chat nuova con ❓2 ereditato: blocca e toglie il segno", err)
CONTATORE = os.path.join(RIASS, ".claude", "riassunti", "Casa-del-Kit.json")
prima_ = open(CONTATORE, encoding="utf-8").read()
with open(CONTATORE, "w", encoding="utf-8") as f:
    f.write(prima_.replace('{"base": 9, "r": 9}', '{"base": 9, "r": 9, "erede": true}'))
c, err = stop_di("cse_NUOVA", "📗 🧪 Casa del Kit r9 · lavoro")
controlla(c == 2 and "Casa del Kit r9 ❓2 · lavoro" in err, "C24-z: chi continua una chat morta (erede) ne mostra le domande: ❓2", err)
with open(CONTATORE, "w", encoding="utf-8") as f:
    f.write(prima_)
c, err = stop_di("cse_VECCHIA", "📗 🧪 Casa del Kit r7 · lavoro")
controlla(c == 2 and "Casa del Kit r7 ❓2 · lavoro" in err, "D3: titolo rimasto a r7 dopo il riassunto (contatore a r8): conta r7 e r8: ❓2", err)
c, err = stop_di("cse_SCONOSCIUTA", "📗 🧪 Casa del Kit r7 · lavoro")
controlla(c == 2 and "Casa del Kit r7 ❓1 · lavoro" in err, "D3: chat che il contatore non conosce, titolo r7: da r1 a r7, la r8 no: ❓1", err)
c, err = stop_di("cse_ROTTA", "📗 🧪 Casa del Kit r8 · lavoro")
controlla(c == 2 and "Casa del Kit r8 ❓2 · lavoro" in err, "D3: contatore con dati rotti: come senza contatore (da r1 a r8): ❓2", err)
with open(os.path.join(RIASS, ".claude", "riassunti", "Casa-del-Kit.json"), "w", encoding="utf-8") as f:
    f.write('{"r": 8, "prossima": null, "sessioni": {"VECCHIA": {"base": 6, "r": 8, "salti": [7]}, "EREDE": {"base": 7, "r": 7}}}')
c, err = stop_di("cse_VECCHIA", "📗 🧪 Casa del Kit r8 · lavoro")
controlla(c == 2 and "Casa del Kit r8 ❓1 · lavoro" in err, "giro 23/12: la r7 è dell'erede («salti»): alla vecchia conta solo la r8: ❓1", err)
c, err = stop_di("cse_EREDE", "📗 🧪 Casa del Kit r7 · lavoro")
controlla(c == 2 and "Casa del Kit r7 ❓1 · lavoro" in err, "giro 23/12: all'erede conta solo la sua r7: ❓1", err)
# B48 (Mario 20/11 00:22, Codice 33): contano solo le righe di QUESTA sessione (nome E numero), mai quelle ereditate.
EREDI = os.path.join(TMP, "ereditate")
os.makedirs(os.path.join(EREDI, "docs"), exist_ok=True)
with open(os.path.join(EREDI, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("# Da fare\n\n## 0. Aspetta Mario\n- 18/11 · 📗 Giri 91 · prova adesso?\n- 17/11 · 📗 Giri 88 · nome?\n- 19/11 · 📒 Risparmio 33 → 34 · apri la 34\n- 19/11 · 📗 Giri 92 · ordine?\n\n## 1. Claude da solo\n")
c, err = stop(SOLO, [CHIESTA, titolo("📗 🧪 Giri 92 · lavoro"), esito(), utente("1"), esito()], progetto=EREDI)
controlla(c == 2 and "Giri 92 ❓1 · lavoro" in err, "solo la riga della Giri 92 conta (le 2 della 91 e della 88 no)", err)
# C536 (Mario 22/11, la Controllo 12 appena aperta con «❓1»): la riga conta solo se QUESTA sessione ha chiesto in chat.
c, err = stop(SOLO, [titolo("📗 🧪 Giri 92 · lavoro"), esito(), utente("1"), esito()], progetto=EREDI)
controlla(c == 2 and "«📒 🧪 Giri 92 ❓1 · lavoro»" in err, "B363: riga a suo nome senza domande in chat: conta, giallo", err)
c, err = stop(SOLO, [titolo("📗 🧪 Giri 92 ❓1 · lavoro"), esito(), utente("1"), esito()], progetto=EREDI)
controlla(c == 2 and "«📒 🧪 Giri 92 ❓1 · lavoro»" in err, "B363: verde col ❓1 a fine turno: blocca per il giallo", err)
# C16 (20/12): i blocchi «🔁 te la ripropongo» non sono richieste nuove (niente riga di oggi)
import importlib.util as _U
_s = _U.spec_from_file_location("tg", HOOK); tg = _U.module_from_spec(_s); _s.loader.exec_module(tg)
controlla(not tg.messaggio.chiede("Fatto.\n───\n❓ DOMANDE\n**DOMANDA B14** · 🔁 te la ripropongo · x?\n1 · sì\n2 · no"),
          "C16: sola domanda 🔁: non chiede la riga di oggi")
controlla(not tg.messaggio.chiede("Fatto.\n───\n👉 DA FARE TU\n🔁 Te la ripropongo · B15 · incollare"), "C16: sola cosa 🔁: idem")
controlla(tg.messaggio.chiede("❓ DOMANDE\n**DOMANDA B16** 🛑 · nuova?\n1 · sì\n2 · no"), "C16: domanda nuova: chiede ancora")
# C24-zj: se la chat riparte lo dice un posto solo (da-solo.py `decidi`), lo stesso che decide sveglia e domande. Prima qui bastava un send_later
# qualunque nel turno: verde con un promemoria fra 2 giorni, giallo con un aiutante al lavoro o con la sveglia messa nel turno prima
import datetime as _D
ADESSO = _D.datetime.now(_D.timezone.utc)
MODO = os.path.join(EREDI, ".git", "da-solo", "prova.json")
os.makedirs(os.path.dirname(MODO))


def lancio(nome, **inp):
    return dict(titolo("x", nome), timestamp=ADESSO.isoformat(), message={"role": "assistant", "content": [{"type": "tool_use", "id": "s1", "name": nome, "input": inp}]})


VERDE = [titolo("📗 🧪 Giri 92 ❓1 · lavoro"), esito(), utente("1"), esito()]
c, err = stop(SOLO, [*VERDE, lancio("mcp__claude-code-remote__send_later", delay_minutes=2880), esito()], progetto=EREDI)
controlla(c == 2 and "«📒 🧪 Giri 92 ❓1 · lavoro»" in err, "promemoria fra 2 giorni: la chat è ferma, giallo", err)
c, err = stop(SOLO, [*VERDE, lancio("Agent", prompt="x", run_in_background=True), esito()], progetto=EREDI)
controlla(c == 0, "un aiutante al lavoro: la chat riparte, resta verde (Mario 1/11: verde finché lavora)", err)
json.dump({"attivo": True, "fino": (ADESSO + _D.timedelta(hours=5)).isoformat(), "ultimo_mario": (ADESSO - _D.timedelta(hours=1)).isoformat(), "giri": 0,
           "sveglia_fino": (ADESSO + _D.timedelta(minutes=30)).isoformat()}, open(MODO, "w"))
c, err = stop(SOLO, VERDE, progetto=EREDI)
controlla(c == 0, "sveglia messa nel turno prima, suona fra 30 minuti: resta verde", err)
json.dump({"attivo": True, "fino": (ADESSO + _D.timedelta(hours=5)).isoformat(), "ultimo_mario": (ADESSO - _D.timedelta(hours=1)).isoformat(), "giri": 0},
          open(MODO, "w"))
# C16 (20/12 23:07): col modo «da solo» la sveglia nel turno fa ripartire la chat: il verde col ❓ resta verde
c, err = stop(SOLO, [titolo("📗 🧪 Giri 92 ❓1 · lavoro"), esito(), utente("1"), esito(), {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": "s1", "name": "mcp__claude-code-remote__send_later", "input": {"delay_minutes": 1, "message": "da solo"}}]}}, esito()], progetto=EREDI)
controlla(c == 0, "C16: sveglia (send_later) nel turno: il verde col ❓1 resta verde", err)
c, err = stop(SOLO, [titolo("📗 🧪 Giri 92 · lavoro"), esito(), utente("1"), esito(), {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "tool_use", "id": "s1", "name": "mcp__claude-code-remote__send_later", "input": {"delay_minutes": 1, "message": "da solo"}}]}}, esito()], progetto=EREDI)
controlla(c == 2 and "«📗 🧪 Giri 92 ❓1 · lavoro»" in err, "C16: con la sveglia il ❓ mancante si chiede lo stesso, in verde", err)
os.remove(MODO)
c, err = stop(SOLO, [detto("Esempio:\n```\n❓ DOMANDE\n```"), titolo("📗 🧪 Giri 92 · lavoro"), esito(), utente("1"), esito()], progetto=EREDI)
controlla(c == 2 and "«📒 🧪 Giri 92 ❓1 · lavoro»" in err, "B363: ❓ nel codice non serve più: la riga conta, giallo", err)
c, err = stop(SOLO, [detto(PASSI), titolo("📗 🧪 Giri 92 · lavoro"), esito(), utente("1"), esito()], progetto=EREDI)
controlla(c == 2 and "Giri 92 ❓1 · lavoro" in err, "passo a mano chiesto in un turno prima: conta, vuole ❓1", err)
c, err = stop(DOMANDA, [utente("x"), titolo("📒 🧪 Giri 92 ❓1 · rispondi"), esito()], progetto=EREDI)
controlla(c == 2 and "rinomina" not in err, "domanda nel messaggio di adesso: la riga conta, ❓1 resta (blocca solo per la riga di oggi)", err)
c, err = stop(SOLO, [titolo("📗 🧪 Giri 93 · lavoro"), esito(), utente("1"), esito()], progetto=EREDI)
controlla(c == 0, "sessione appena aperta con righe ereditate: niente ❓, passa", err)
c, err = stop(SOLO, [titolo("📗 🧪 Giri 93 ❓3 · lavoro"), esito(), utente("1"), esito()], progetto=EREDI)
controlla(c == 2 and "«📗 🧪 Giri 93 · lavoro»" in err, "❓ falso ereditato: blocca per toglierlo", err)
c, err = stop(SOLO, [titolo("📗 🧪 Risparmio 34 · lavoro"), esito(), utente("1"), esito()], progetto=EREDI)
controlla(c == 0, "«Risparmio 33 → 34»: la 34 non l'ha fatta, niente ❓", err)
# C561 (Mario 30/11 13:44, B170 = 1): un controllo 🔎 non è una domanda: fuori dal « ❓N» (righe vere del 30/11).
CTL = os.path.join(TMP, "controlli")
os.makedirs(os.path.join(CTL, "docs"), exist_ok=True)
with open(os.path.join(CTL, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("# Da fare\n\n## 0. Aspetta Mario\n"
            "- 30/11 · 🔎 · 📒 Bacheca 24 · 📌 Di cosa parliamo: le domande della Bacheca ora hanno la storia. Apri la Bacheca, tocca 🔄: si capiscono? 1 · Sì · 2 · No\n"
            "- 30/11 · 🔴 · 🔎 · 📒 Bacheca 24 · v169 online: apri l'app e guarda se c'è. 1 · sì · 2 · no\n"
            "- 30/11 · 📒 Bacheca 24 · Disegno nuovo (foto): va bene così? 1 · Sì · 2 · No\n"
            "- 30/11 · 📒 Bacheca 24 · Nella foto 🔎 la lente: va bene? 1 · Sì · 2 · No\n\n## 1. Claude da solo\n")
c, err = stop(SOLO, [CHIESTA, titolo("📗 🧪 Bacheca 24 · lavoro"), esito(), utente("1"), esito()], progetto=CTL)
controlla(c == 2 and "Bacheca 24 ❓2 · lavoro" in err, "2 controlli 🔎 (anche dopo 🔴) e 2 domande: ❓2, i controlli non contano", err)
c, err = stop(SOLO, [CHIESTA, titolo("📗 🧪 Bacheca 24 ❓4 · lavoro"), esito(), utente("1"), esito()], progetto=CTL)
controlla(c == 2 and "Bacheca 24 ❓2 · lavoro" in err, "❓4 coi controlli contati: blocca col ❓2", err)
c, err = stop(SOLO, [CHIESTA, titolo("📗 🧪 Bacheca 24 ❓2 · lavoro"), esito(), utente("1"), esito()], progetto=CTL)
controlla(c == 2 and "«📒 🧪 Bacheca 24 ❓2 · lavoro»" in err, "B363: ❓2 giusto (🔎 nel testo dopo la chat non fa controllo) ma verde: giallo", err)
PROVA = "✅ FATTO\n- cosa\n───\n🔎 DA PROVARE\n1. Apri l'app e guarda se c'è · 1 · sì · 2 · no"
c, err = stop(PROVA, [utente("x"), esito()], progetto=SENZA_RIGA)
controlla(c == 2 and "rinomina" in err and "Aspetta Mario" in err, "blocco «🔎 DA PROVARE»: vuole titolo e riga di oggi come una domanda", err)
c, err = stop(SOLO, [detto(PROVA), titolo("📗 🧪 Giri 92 · lavoro"), esito(), utente("1"), esito()], progetto=EREDI)
controlla(c == 2 and "Giri 92 ❓1 · lavoro" in err, "controllo chiesto prima e una domanda vera aperta: ❓1", err)
c, err = stop(SOLO, [titolo("Regola nuova"), esito(), utente("1"), esito()])
controlla(c == 0, "titolo senza catena: silenzio", err)
c, err = stop(SOLO, [titolo("🟢 🧪 Principale 1 · lavoro"), esito(), utente("1"), esito()], attivo=True)
controlla(c == 0, "secondo giro: non blocca mai due volte", err)

# C6 01-2 (in prova): con .claude/progetto.json › "titolo_auto": {"verde": true} a inizio turno il verde lo mette l'hook
# (sessionTitle) invece del promemoria «TITOLO GIALLO». Interruttore spento (di serie): il promemoria di oggi.
AUTO = os.path.join(TMP, "auto-verde")
STATO = os.path.join(TMP, "stato")
os.makedirs(os.path.join(AUTO, ".claude"))
os.makedirs(os.path.join(AUTO, "docs"))
os.makedirs(STATO)
with open(os.path.join(AUTO, ".claude", "progetto.json"), "w", encoding="utf-8") as f:
    json.dump({"giro": "locale", "titolo_auto": {"segno": False, "verde": True}}, f)
with open(os.path.join(AUTO, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("# Da fare\n\n## 0. Aspetta Mario\n- 13/12 · 🟡 Principale r3 · scegli migliorie\n\n## 1. Claude da solo\n")
REG = os.path.join(TMP, "trascrizione-auto.jsonl")


def scrivi(voci, modo="w"):
    with open(REG, modo, encoding="utf-8") as f:
        for v in voci:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")


def inizio_auto(prompt=None, progetto=AUTO, sid="cse_s", stato=STATO):
    """→ (uscita, hookSpecificOutput). I titoli di `titolo()` sono dati alla sessione «s»: `sid` «cse_s» = questa sessione."""
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=progetto, TITOLO_GIALLO_STATO=stato, CLAUDE_CODE_REMOTE_SESSION_ID=sid)
    r = subprocess.run([sys.executable, "-I", HOOK, "inizio"], input=json.dumps({"session_id": "prova-auto", "transcript_path": REG, "prompt": prompt}),
                       capture_output=True, text=True, timeout=30, env=amb)
    try:
        return r.stdout, json.loads(r.stdout)["hookSpecificOutput"]
    except Exception:
        return r.stdout, {}


def stop_auto(messaggio):
    dati = json.dumps({"session_id": "prova-auto", "stop_hook_active": False, "transcript_path": REG, "last_assistant_message": messaggio})
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=AUTO, TITOLO_GIALLO_STATO=STATO, TITOLO_GIALLO_OGGI="13/12", CLAUDE_CODE_REMOTE_SESSION_ID="cse_s")
    r = subprocess.run([sys.executable, "-I", HOOK], input=dati, capture_output=True, text=True, timeout=30, env=amb)
    return r.returncode, r.stderr


G1, V1 = "🟡 🧩 Principale r3 ❓1 · scegli migliorie", "🧩 🟢 Principale r3 ❓1 · scegli migliorie"
G0, V0 = "🟡 🧩 Principale r3 · scegli migliorie", "🧩 🟢 Principale r3 · scegli migliorie"
scrivi([CHIESTA, utente("a"), titolo(G1), esito(), utente("1")])
out, fuori = inizio_auto()
controlla(fuori.get("sessionTitle") == V1 and fuori.get("hookEventName") == "UserPromptSubmit" and "additionalContext" not in fuori
          and "TITOLO GIALLO" not in out, "01-2: ultimo titolo giallo → sessionTitle col verde della catena, senza promemoria", out)
out, fuori = inizio_auto()
controlla(out == "", "01-2: altro inizio senza titoli nuovi: è già verde, silenzio", out)
# G2-12: una notifica non è la risposta di Mario (la domanda è ancora aperta): niente verde da solo, solo il promemoria
out, fuori = inizio_auto("<task-notification>\n<status>completed</status>")
controlla(out == "", "G2-13: notifica col verde già messo dall'hook: silenzio", out)
for che, p, suo in (("notifica", "<task-notification>\n<status>completed</status>", False), ("avviso del sistema", "<system-reminder>\n[SYSTEM NOTIFICATION", False),
                    ("rapporto di un aiutante", "Another Claude session sent a message:\n<agent-message from=\"a\">", False),
                    ("testo incollato da Mario", "<pasted_content id=\"1\">ciao</pasted_content>", True), ("Mario", "la 1", True)):
    os.remove(os.path.join(STATO, "titolo-verde-prova-auto.json")) if os.path.exists(os.path.join(STATO, "titolo-verde-prova-auto.json")) else None
    out, fuori = inizio_auto(p)
    controlla(("sessionTitle" in fuori) is suo and ("TITOLO GIALLO" in out) is not suo, f"G2-12: turno aperto da {che}: " + ("verde" if suo else "il giallo resta, col promemoria"), out)
scrivi([CHIESTA, utente("a"), titolo(G1), esito(), utente("1")])
inizio_auto()
scrivi([detto("lavoro fatto")], "a")
c, err = stop_auto(SOLO)
controlla(c == 2 and "«🧩 🟡 Principale r3 ❓1 · scegli migliorie»" in err, "B363: 01-2: verde dell'hook col segno giusto, niente per Mario ma verde: giallo", err)
c, err = stop_auto(DOMANDA)
controlla(c == 2 and "rinomina la sessione" in err and "(titolo adesso «🧩 🟢 Principale r3" in err,
          "01-2: il verde dell'hook non vale come titolo dato nel turno: con una domanda blocca e dice il titolo vero", err)
scrivi([titolo(G1), esito(), utente("2")], "a")
out, fuori = inizio_auto()
controlla(fuori.get("sessionTitle") == V1, "01-2: la chat ha rimesso lo stesso giallo: al turno dopo l'hook rimette il verde", out)
scrivi([CHIESTA, utente("a"), titolo(G0), esito(), utente("1")])
out, fuori = inizio_auto()
controlla(fuori.get("sessionTitle") == V0, "01-2: stesse parole e stesso segno delle domande del giallo", out)
scrivi([detto("lavoro fatto")], "a")
c, err = stop_auto(SOLO)
controlla(c == 2 and "rinomina SOLO col titolo «🧩 🟡 Principale r3 ❓1 · scegli migliorie»" in err and f"(era «{V0}»" in err,
          "01-2: allo Stop l'ultimo titolo è il verde dell'hook: segno delle domande corretto e giallo (B363)", err)
scrivi([titolo("🟢 🧩 Principale r3 ❓1 · altro lavoro"), esito()], "a")
c, err = stop_auto(SOLO)
controlla(c == 2 and "«🟡 🧩 Principale r3 ❓1 · altro lavoro»" in err, "01-2+B363: titolo dato dalla chat dopo il verde dell'hook: vale quello del registro, e giallo", err)
for giallo, verde in (("💛 🧪 Scorte 70 · guarda", "🧪 🟢 Scorte 70 · guarda"), ("✴️ 🧪 Atlante 57 · scegli foto", "🧪 🟢 Atlante 57 · scegli foto"),
                      ("🟨 🧪 Dov'è 8 ❓2 · foto da ridare", "🧪 🟢 Dov'è 8 ❓2 · foto da ridare"), ("📒 🧪 Giri 92 · rispondi", "🧪 🟢 Giri 92 · rispondi")):
    scrivi([utente("a"), titolo(giallo), esito(), utente("1")])
    out, fuori = inizio_auto()
    controlla(fuori.get("sessionTitle") == verde, f"01-2: il verde nella forma del progetto (era {giallo[0]})", out)
scrivi([utente("a"), titolo(G1), esito(), utente("1")])
for nome, argomenti in (("interruttore assente", {"progetto": CON_RIGA}), ("titolo dato a un'altra sessione", {"sid": "cse_altra"}),
                        ("sessione senza nome nell'ambiente", {"sid": ""}), ("stato che non si salva", {"stato": os.path.join(TMP, "manca")})):
    out, fuori = inizio_auto(**argomenti)
    controlla("TITOLO GIALLO" in fuori.get("additionalContext", "") and "sessionTitle" not in fuori, f"01-2: {nome} → il promemoria di oggi", out)
scrivi([utente("a"), titolo("🧪 🟢 Principale r3 · lavoro"), esito(), utente("1")])
out, fuori = inizio_auto()
controlla(out == "", "01-2: ultimo titolo verde → silenzio", out)
# 22/12: rinominata un'altra chat (gialla) dopo il mio verde → a inizio turno niente verde messo a me col nome di quella
scrivi([utente("a"), titolo("🧪 🟢 Principale r3 · lavoro", sessione="session_QUESTA123456"),
        titolo("🧪 🟡 Skill r6 ❓1 · chiave", sessione="session_ALTRA7654321"), esito(), utente("1")])
out, fuori = inizio_auto(sid="cse_QUESTA123456")
controlla(out == "", "titolo giallo dato a un'altra chat: non è il mio, silenzio", out)
# Forma nuova (Mario 22/12/2026)
scrivi([utente("a"), titolo("🟢 🧪 Principale r3 · lavoro"), esito(), utente("1")])
out, fuori = inizio_auto()
controlla(fuori.get("sessionTitle") == "🧪 🟢 Principale r3 · lavoro", "titolo verde nella forma di prima: a inizio turno lo gira l'hook", out)
out, fuori = inizio_auto()
controlla(out == "", "già girato: silenzio", out)
with open(os.path.join(AUTO, ".claude", "progetto.json"), "w", encoding="utf-8") as f:
    json.dump({"titolo_auto": {"verde": True}, "titoli": {"forma": "cuori", "sigla": "ABC"}}, f)
scrivi([utente("a"), titolo("🟡 🧪 Main r3 ❓1 · scegli foto"), esito(), utente("1")])
out, fuori = inizio_auto()
controlla(fuori.get("sessionTitle") == "🧪 💚 ABC Main r3 ❓1 · scegli foto", "forma e sigla del progetto anche nel verde dell'hook", out)

# C18 (Mario 18/12 «Casa del Kit»): il nome della catena può avere più parole; «r2» resta la versione
r = subprocess.run([sys.executable, "-I", "-c", "import importlib.util as u, sys; s = u.spec_from_file_location('h', sys.argv[1]); m = u.module_from_spec(s); s.loader.exec_module(m); "
                    "print([(x.group(1), x.group(2)) if x else None for x in map(m.CATENA.match, sys.argv[2:])])", HOOK,
                    "📗 🧪 Casa del Kit r2 ❓1 · piano", "🟢 🧪 Principale 466 · kit"], capture_output=True, text=True, timeout=30)
controlla(r.stdout.strip() == "[('Casa del Kit', 'r2'), ('Principale', '466')]", "C18: catena di più parole letta col numero giusto", r.stdout + r.stderr)

print(f"ok {ok_n} controlli · ERRORI: 0")
