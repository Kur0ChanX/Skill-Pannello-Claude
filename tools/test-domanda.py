#!/usr/bin/env python3
# Prova di tools/domanda.py (C19 T4 S4): una domanda a Mario nella forma giusta, con gli stessi controlli dello Stop
# (pre-volo), il numero da tools/numero-scheda.py, la riga di oggi in «## 0. Aspetta Mario» e il titolo da tools/titolo.py.
# Progetto finto in una cartella temporanea: hook e impostazioni copiati, niente stato vero.
# Uso: python3 -I tools/test-domanda.py
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
ATTREZZO = os.path.join(QUI, "domanda.py")
PREVOLO = os.path.join(QUI, "prevolo.py")
TMP = tempfile.mkdtemp()
CASA = os.path.join(TMP, "casa")
OGGI = "19/12"
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra[-1500:])
        sys.exit(1)
    ok_n += 1


def git(p, *a):
    return subprocess.run(["git", "-C", p, *a], capture_output=True, text=True).stdout.strip()


def progetto(nome):
    p = os.path.join(TMP, nome)
    shutil.copytree(os.path.join(RADICE, ".claude", "hooks"), os.path.join(p, ".claude", "hooks"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(os.path.join(RADICE, ".claude", "settings.json"), os.path.join(p, ".claude", "settings.json"))
    os.makedirs(os.path.join(p, "docs"))
    with open(os.path.join(p, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\nUna riga per ogni cosa che aspetta Mario (skill domande).\n"
                "- 18/12 · 🛑 · 🟡 Principale r27 · 📮 B346 · ❓ una domanda di un'altra catena: 1 · uno · 2 · due\n"
                "\n## 1. Claude da solo\n- niente\n")
    subprocess.run(["git", "init", "-q", p], check=True)
    git(p, "add", "-A")
    subprocess.run(["git", "-C", p, "-c", "user.name=prova", "-c", "user.email=prova@example.com", "commit", "-qm", "inizio"],
                   check=True)
    return p


def impronta(cartella):
    h = hashlib.sha256()
    for base, cartelle, file in os.walk(cartella):
        cartelle.sort()
        for n in sorted(file):
            p = os.path.join(base, n)
            h.update(p.encode())
            with open(p, "rb") as f:
                h.update(f.read())
    return h.hexdigest()


def registro(nome, voci):
    r = os.path.join(TMP, nome + ".jsonl")
    with open(r, "w", encoding="utf-8") as f:
        for v in voci:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    return r


def titolo(t):
    return {"type": "assistant", "message": {"role": "assistant", "content": [
        {"type": "tool_use", "id": "t", "name": "mcp__claude-code-remote__set_session_title", "input": {"session_id": "s", "title": t}}]}}


def utente(testo):
    return {"type": "user", "message": {"role": "user", "content": testo}}


def ambiente():
    amb = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", "CLAUDE_CODE_REMOTE_SESSION_ID")}
    amb.update(HOME=CASA, CLAUDE_CODE_REMOTE_SESSION_ID="cse_PROVA1234567", TITOLO_GIALLO_OGGI=OGGI)
    return amb


def lancia(*argomenti, bozza=None):
    r = subprocess.run([sys.executable, "-I", ATTREZZO, *argomenti], input=bozza, capture_output=True, text=True,
                       timeout=60, env=ambiente())
    return r.returncode, r.stdout, r.stderr


def file_blocco(nome, testo):
    p = os.path.join(TMP, nome + ".md")
    with open(p, "w", encoding="utf-8") as f:
        f.write(testo)
    return p


def righe_zero(p):
    with open(os.path.join(p, "docs", "DA-FARE.md"), encoding="utf-8") as f:
        testo = f.read()
    sez = testo.split("## 0. Aspetta Mario", 1)[1].split("\n## ", 1)[0]
    return [r for r in sez.splitlines() if r.startswith("- ")]


def numero_preso(p):
    try:
        with open(os.path.join(p, "docs", "misure", "numeri-scheda", "PROVA1234567.txt"), encoding="utf-8") as f:
            return (f.read().split() or [""])[-1]  # E53: il file della chat tiene tutti i numeri presi, l'ultimo in fondo
    except OSError:
        return ""


# La domanda fermata il 19/12 (B350): scelte «1. … 2. …» su righe separate. Qui senza numero: lo mette lo strumento.
FERMATA = """❓ DOMANDE

**DOMANDA**

📌 Di cosa parliamo: il testo delle regole del kit, unito fra le nostre e quelle dell'altro progetto. Cambiano 5 punti.

A cosa serve: senza questa risposta il trasloco non parte.

1. Sì: metti il testo unito com'è, col blocco dell'altro progetto.
2. Sì al resto, ma il blocco 🔒 resta il nostro.
3. Aspetta: voglio cambiare una frase (scrivimi quale).

💡 Consiglio: la 1. Qui lavoriamo già così.
"""
GIUSTA = FERMATA.replace("1. Sì: metti", "1 · Sì: metti").replace("2. Sì al resto", "2 · Sì al resto").replace(
    "3. Aspetta", "3 · Aspetta")
SENZA_PUNTINA = GIUSTA.replace("📌 Di cosa parliamo: ", "")
SENZA_CONSIGLIO = GIUSTA.replace("💡 Consiglio: la 1. Qui lavoriamo già così.\n", "")
DECISIVA = """❓ DOMANDE
DOMANDA: quale progetto prova per primo il kit nuovo?
📌 Di cosa parliamo: il kit che si aggiorna da solo; il primo progetto che lo prova rischia di più. A cosa serve: senza risposta il kit resta fermo.
1 · la guida del parco (consiglio) · 2 · un altro progetto, dimmi quale
"""

# G2-12 (23/12): una domanda vecchia ancora aperta non fa rifiutare la nuova (4 volte il 22/12); la forma si controlla lo stesso
V = progetto("vecchia")
shutil.copytree(os.path.join(RADICE, "tools"), os.path.join(V, "tools"), ignore=shutil.ignore_patterns("__pycache__", "test-*"))  # l'hook usa riproponi.py di lì
with open(os.path.join(V, "docs", "DA-FARE.md"), encoding="utf-8") as f:
    t = f.read()
with open(os.path.join(V, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write(t.replace("## 0. Aspetta Mario\n", "## 0. Aspetta Mario\n- 01/01 · 📒 Casa del Kit r9 · 📮 B5 · ❓ C17, la vecchia: 1 · Sì · 2 · No\n", 1))
MIO = titolo("📗 🧩 Casa del Kit r9 · regole unite")
MIO["message"]["content"][0]["input"]["session_id"] = "session_PROVA1234567"  # il titolo di QUESTA chat: sennò le righe non sono sue
RV = registro("regv", [utente("vai"), MIO])
for nome, blocco, atteso in (("giusta", GIUSTA, 0), ("senza puntina", SENZA_PUNTINA, 1), ("senza consiglio", SENZA_CONSIGLIO, 1), ("scelte 1.", FERMATA, 1),
                             ("secca", "❓ Vuoi il tasto blu oppure rosso?\n", 1), ("senza puntina né scelte", "❓ DOMANDE\n**DOMANDA · Che colore metto al tasto?**\nDimmi tu.\n", 1)):
    c, out, err = lancia(file_blocco("v-" + nome.replace(" ", "-"), blocco), "--guarda", "--progetto", V, "--registro", RV)
    controlla(c == atteso and "B5" not in out, f"G2-12: con una vecchia aperta, domanda nuova {nome}: esce {atteso}", out + err)

P = progetto("p")
REG = registro("reg", [utente("vai"), titolo("📗 🧩 Casa del Kit r9 · regole unite")])
BASE = ["--progetto", P, "--registro", REG]
PRIMA, TESTA = impronta(P), git(P, "rev-parse", "HEAD")

# 1. La domanda di oggi fermata: il controllo la prende, niente numero né scritture.
c, out, err = lancia(file_blocco("fermata", FERMATA), *BASE)
controlla(c == 1 and "scelte numerate" in out and "B347" not in out, "domanda con «1. …» su righe separate: ferma", out + err)
controlla(impronta(P) == PRIMA and numero_preso(P) == "", "forma sbagliata: nessun numero preso, niente scritto", out)

# 2. Senza «📌» e senza consiglio: ferma, niente scritto.
c, out, err = lancia(file_blocco("senza", SENZA_PUNTINA), *BASE)
controlla(c == 1 and "📌" in out, "blocco senza «📌»: ferma", out + err)
c, out, err = lancia(file_blocco("senza-consiglio", SENZA_CONSIGLIO), *BASE)
controlla(c == 1 and "consiglio" in out.lower(), "blocco senza consiglio: ferma", out + err)
controlla(impronta(P) == PRIMA, "forme sbagliate: niente scritto")

# 3. --guarda sulla forma giusta: passa, nessun numero preso, niente scritto.
c, out, err = lancia(file_blocco("giusta", GIUSTA), *BASE, "--guarda")
controlla(c == 0 and "forma giusta" in out, "--guarda sulla forma giusta: passa", out + err)
controlla(impronta(P) == PRIMA and numero_preso(P) == "", "--guarda: nessun numero, niente scritto", out)
# C24-yj (Mario 25/12: «sottolineandomi le parti più importanti»): senza grassetto avvisa e basta; il titolo in grassetto non conta
controlla("in **grassetto**" in out, "nessuna parola in grassetto fuori dal titolo: lo dice, senza rifiutare", out + err)
c, out, err = lancia(file_blocco("grassetto", GIUSTA.replace("1 · Sì: metti", "1 · **Sì**: metti")), *BASE, "--guarda")
controlla(c == 0 and "in **grassetto**" not in out, "la scelta in grassetto: niente avviso", out + err)

# 4. La stessa corretta: numero preso, riga di oggi, titolo giallo col « ❓1», blocco con «DOMANDA B347».
c, out, err = lancia(file_blocco("giusta", GIUSTA), *BASE, "--lavoro", "C17")
controlla(c == 0, "forma giusta: esce 0", out + err)
controlla("in **grassetto**" in out.split("--- blocco da incollare ---")[0], "l'avviso esce anche col numero preso, prima del blocco", out + err)
controlla(numero_preso(P) == "347", "numero B347 preso con numero-scheda.py", numero_preso(P))
mie = [r for r in righe_zero(P) if "B347" in r]
controlla(len(mie) == 1 and re.match(rf"^- {OGGI} · 📒 Casa del Kit r9 · 📮 B347 · ❓ C17, ", mie[0]),
          "riga di oggi: data, giallo e catena dal titolo, 📮 B347, lavoro", "\n".join(righe_zero(P)))
controlla("1 · Sì: metti il testo unito" in mie[0] and "(consiglio)" in mie[0] and "3 · Aspetta" in mie[0]
          and "\n" not in mie[0] and "🛑" not in mie[0], "scelte in una riga col consiglio, niente 🛑", mie[0])
controlla("🧩 🟡 Casa del Kit r9 ❓1 · " in out, "titolo giallo da titolo.py col « ❓1»", out)
controlla("DOMANDA B347" in out and "1 · Sì: metti" in out, "blocco pronto con «DOMANDA B347»", out)
controlla("scheda" in out and "commit" in out, "ricorda la scheda della pagina e il commit (non li fa)", out)
FILE_B = os.path.join(P, "docs", "domande", "B347.txt")  # C16: il blocco intero, per la riproposta
controlla(os.path.isfile(FILE_B) and "DOMANDA B347" in open(FILE_B, encoding="utf-8").read()
          and "1 · Sì: metti il testo unito" in open(FILE_B, encoding="utf-8").read(), "C16: blocco intero in docs/domande/B347.txt")
controlla(git(P, "rev-parse", "HEAD") == TESTA, "nessun commit fatto dallo strumento")
DOPO = impronta(P)

# 5. Rilanciato sullo stesso blocco: stesso numero, nessuna riga in più, nessun numero preso in più.
c, out, err = lancia(file_blocco("giusta", GIUSTA), *BASE, "--lavoro", "C17")
controlla(c == 0 and "B347" in out and "B348" not in out, "rilancio: stesso numero B347", out + err)
controlla(impronta(P) == DOPO and len([r for r in righe_zero(P) if "B347" in r]) == 1 and numero_preso(P) == "347",
          "rilancio: niente scritto, una riga sola", "\n".join(righe_zero(P)))
# Anche col blocco già numerato (incollato di nuovo dal messaggio): stesso numero, niente scritto.
c, out, err = lancia(file_blocco("numerata", GIUSTA.replace("**DOMANDA**", "**DOMANDA B347**")), *BASE, "--lavoro", "C17")
controlla(c == 0 and "B347" in out and impronta(P) == DOPO, "blocco già numerato: stesso numero, niente scritto", out + err)

# 6. --decisiva: «🛑» nella riga dopo la data e nel blocco; numero nuovo.
c, out, err = lancia(file_blocco("decisiva", DECISIVA), *BASE, "--decisiva")
mie = [r for r in righe_zero(P) if "B348" in r]
controlla(c == 0 and len(mie) == 1 and mie[0].startswith(f"- {OGGI} · 🛑 · 📒 Casa del Kit r9 · 📮 B348 · ❓ quale progetto"),
          "--decisiva: riga con «🛑» dopo la data", out + err + "\n".join(righe_zero(P)))
controlla("🛑" in out.split("DOMANDA B348", 1)[-1][:40] and "❓2" in out, "--decisiva: 🛑 nel blocco, titolo «❓2»", out)
# Rilancio senza --decisiva: la 🛑 già nella riga resta (mai tolta da un rilancio), nessun numero nuovo.
c, out2, err = lancia(file_blocco("decisiva", DECISIVA), *BASE)
controlla(c == 0 and "B348" in out2 and [r for r in righe_zero(P) if "B348" in r] == mie and numero_preso(P) == "348",
          "rilancio della decisiva: stessa riga", out2 + err)

# 7. Il messaggio col blocco pronto, dopo il titolo dato: il pre-volo dello Stop è tutto verde.
blocco = out.split("--- blocco da incollare ---\n", 1)[1]
nuovo_titolo = re.search(r"^Titolo: (.+)$", out, re.M).group(1)
REG2 = registro("reg2", [utente("vai"), titolo(nuovo_titolo)])
r = subprocess.run([sys.executable, "-I", PREVOLO, "--progetto", P, "--registro", REG2], input="✅ FATTO\n- pronto il piano.\n\n───\n" + blocco + "\n(non è nella pagina «Da fare»: rispondi qui in chat)\n",
                   capture_output=True, text=True, timeout=60, env=ambiente())
controlla(r.returncode == 0, "messaggio col blocco pronto + titolo dato: pre-volo verde", r.stdout + r.stderr)

# 8. Senza titolo nel registro né --titolo: errore prima di prendere il numero.
VUOTO = registro("vuoto", [utente("vai")])
prima = impronta(P)
c, out, err = lancia(file_blocco("giusta2", GIUSTA.replace("il trasloco", "la prova")), "--progetto", P, "--registro", VUOTO)
controlla(c == 1 and "--titolo" in (out + err) and impronta(P) == prima, "senza titolo: errore, niente numero", out + err)

# 9. F38: «❗» (importante per l'app) con --importante dopo la data (dopo «🛑» se c'è); una riga vecchia con «❗» rifatta
# tiene la data di quando è nata (G2-12: sennò una domanda vecchia sembra nuova e non si ricontrolla) e il «❗».
c, out, err = lancia(file_blocco("importante", GIUSTA.replace("il trasloco", "il menu")), *BASE, "--importante")
mie = [r for r in righe_zero(P) if "B349" in r]
controlla(c == 0 and len(mie) == 1 and re.match(rf"^- {OGGI} · ❗ · 📒 Casa del Kit r9 · 📮 B349 · ❓ ", mie[0]),
          "--importante: «❗» dopo la data", out + err + "\n".join(righe_zero(P)))
with open(os.path.join(P, "docs", "DA-FARE.md"), encoding="utf-8") as f:
    testo = f.read()
with open(os.path.join(P, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write(testo.replace(mie[0], mie[0].replace(f"- {OGGI} · ", "- 02/12 · ")))
c, out, err = lancia(file_blocco("importante", GIUSTA.replace("il trasloco", "il menu")), *BASE)
controlla(c == 0 and [r for r in righe_zero(P) if "B349" in r] == [mie[0].replace(f"- {OGGI} · ", "- 02/12 · ")] and "già scritta" in out,
          "rifatta senza --importante: la data resta quella di nascita, il «❗» pure", out + err + "\n".join(righe_zero(P)))

# «← consiglio» accanto a una scelta (segnalato da un progetto, 22/12): vale quella, mai il numero della scelta dopo.
import importlib.util


def modulo(nome, *percorso):
    s = importlib.util.spec_from_file_location(nome, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), *percorso))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


dom, dc = modulo("domanda", "tools", "domanda.py"), modulo("dc", ".claude", "hooks", "domande-chiare.py")
for nome, scelte_, atteso in (
        ("a capo", "1 · blu ← consiglio\n2 · verde\n", 1), ("in una riga", "1 · blu ← consiglio · 2 · verde\n", 1),
        ("la seconda di tre", "1 · blu\n2 · verde ← consiglio\n3 · rosso\n", 2),
        ("l'ultima", "1 · blu\n2 · verde ← consiglio\n", 2), ("in grassetto", "1 · blu **← consiglio**\n2 · verde\n", 1),
        ("numeri in grassetto", "**1** · blu **← consiglio**\n**2** · verde\n", (1, None)),
        ("con la riga 💡", "1 · blu ← consiglio\n2 · verde\n\n💡 Consiglio: la 1, si legge meglio\n", 1),
        ("solo la riga 💡", "1 · blu\n2 · verde\n\n💡 Consiglio: la 2, si legge meglio\n", 2)):
    blocco_ = "❓ DOMANDE\nDOMANDA B1: colore?\n" + scelte_
    elenco_ = dom.scelte(blocco_, dc)
    dato = dom.consiglio(blocco_, elenco_)
    controlla(dato in (atteso if isinstance(atteso, tuple) else (atteso,)), f"«← consiglio» {nome}", f"dà {dato}, attesa {atteso}")
    controlla(all("consiglio" not in dom.pulito(dom.CONSIGLIO_TRA.sub("", x)) for _, x in elenco_), f"«← consiglio» {nome}: tolto dal testo", str(elenco_))

# Video di Mario del 24/12 (RVC, B452 e B453): due domande nuove nello stesso messaggio con le stesse scelte «1 · 2 ·»: i numeri restano (B433 = 1),
# al massimo 3 per messaggio, ognuna con le sue (Mario 28/12)
# Kit 144 (Mario 28/12): la lettera del progetto, e quella della chat che ne ha una sua (Concierge nel repo di RVC), con lo stesso conto
DL = progetto("lettere")
os.makedirs(os.path.join(DL, ".claude"), exist_ok=True)
with open(os.path.join(DL, ".claude", "progetto.json"), "w", encoding="utf-8") as f:
    f.write('{"titoli": {"lettera": "R", "lettere": {"Concierge": "RC"}}}')
codici = []
for nome in ("RVC", "Concierge"):
    with open(os.path.join(DL, ".git", "scorta-msg.md"), "w", encoding="utf-8") as f:
        f.write("vai")
    os.utime(os.path.join(DL, ".git", "scorta-msg.md"), (time.time() - 60,) * 2)
    testo = GIUSTA.replace("il testo delle regole del kit", f"la pagina di {nome}")
    c, uscita, err = lancia(file_blocco(f"lettere-{nome}", testo), "--progetto", DL, "--registro", registro(f"regl-{nome}", [utente("vai"), titolo(f"📗 🧩 {nome} r9 · regole unite")]))
    m = re.search(r"(?m)^(R|RC)(\d+) preso", uscita)
    codici.append(m[0][:-6] if m else "")
    controlla(c == 0 and m and f"DOMANDA {codici[-1]}" in uscita.split("--- blocco da incollare ---")[-1] and f"📮 {codici[-1]} ·" in open(os.path.join(DL, "docs", "DA-FARE.md"), encoding="utf-8").read()
              and os.path.isfile(os.path.join(DL, "docs", "domande", codici[-1] + ".txt")), f"{nome}: lettera sua nel numero, nella riga, nel testo salvato e nel blocco", uscita + err)
controlla(codici[0].startswith("R") and codici[1].startswith("RC") and codici[1][2:].isdigit() and int(codici[1][2:]) == int(codici[0][1:]) + 1, f"R e RC: un conto solo · {codici}")
# Aiutante 28/12: un blocco «DOMANDA P1204» in un progetto con la R copriva la R1204 di qui, testo compreso
prima_p = open(os.path.join(DL, "docs", "DA-FARE.md"), encoding="utf-8").read()
c, uscita, err = lancia(file_blocco("altrui", GIUSTA.replace("**DOMANDA**", f"**DOMANDA P{codici[0][1:]}**").replace("il testo delle regole del kit", "cosa mangiamo stasera")), "--progetto", DL,
                        "--registro", registro("regp", [utente("vai"), titolo("📗 🧩 RVC r9 · regole unite")]))
controlla(c == 2 and "P" in err and open(os.path.join(DL, "docs", "DA-FARE.md"), encoding="utf-8").read() == prima_p, "codice con la lettera di un altro progetto: si ferma e non copre la domanda di qui", uscita + err)
D2 = progetto("due")
RD = registro("regd", [utente("vai"), titolo("📗 🧩 Casa del Kit r9 · regole unite")])
DUE = ["--progetto", D2, "--registro", RD]
with open(os.path.join(D2, ".git", "scorta-msg.md"), "w", encoding="utf-8") as f:
    f.write("vai")
os.utime(os.path.join(D2, ".git", "scorta-msg.md"), (time.time() - 60,) * 2)
c, uno, err = lancia(file_blocco("due-1", GIUSTA), *DUE)
controlla(c == 0 and "\n1 · Sì" in uno and "Domanda nuova n." not in uno, "la prima domanda resta 1 · 2 · 3", uno + err)
SECONDA = GIUSTA.replace("il testo delle regole del kit", "il nome della pagina delle regole")
c, due, err = lancia(file_blocco("due-2", SECONDA), *DUE)
blocco2 = due.split("--- blocco da incollare ---")[-1]
controlla(c == 0 and all(f"\n{x} · " in blocco2 for x in "123") and not re.search(r"(?m)^\d\d · ", blocco2) and "Domanda nuova n. 2" in due and "si incolla sotto" in due,
          "la seconda da quando Mario ha scritto: 1 · 2 · 3 anche lei, e si incolla sotto la prima", due + err)
prima_riga, (c, ancora, err) = righe_zero(D2), lancia(file_blocco("due-2b", blocco2), *DUE)
controlla(c == 0 and "già preso" in ancora and righe_zero(D2) == prima_riga and ancora.split("--- blocco da incollare ---")[-1] == blocco2,
          "il blocco pronto ridato a domanda.py: stesso numero, stessa riga, stesso blocco", ancora + err)
c, rifatta, err = lancia(file_blocco("due-1b", GIUSTA), *DUE)
controlla(c == 0 and "già preso" in rifatta and "\n1 · Sì" in rifatta and "Domanda nuova n." not in rifatta, "la prima, rilanciata dopo la seconda, resta la prima", rifatta + err)
con_due = sorted(os.listdir(os.path.join(D2, "docs", "domande")))
controlla(len(con_due) == 2 and all("\n1 · Sì" in open(os.path.join(D2, "docs", "domande", x), encoding="utf-8").read() for x in con_due),
          "nel file le stesse scelte")
os.utime(os.path.join(D2, ".git", "scorta-msg.md"))
time.sleep(0.05)
os.utime(os.path.join(D2, ".git", "scorta-msg.md"))
c, tre, err = lancia(file_blocco("due-3", GIUSTA.replace("il testo delle regole del kit", "il colore della pagina")), *DUE)
controlla(c == 0 and "\n1 · Sì" in tre.split("--- blocco da incollare ---")[-1], "Mario ha scritto in mezzo: si riparte da 1", tre + err)

# B361, 20/12: alle 19:53 «2» era «solo alcune», alle 20:39 con lo stesso numero «2» era «ragionamento in italiano». Letta oggi, le scelte non cambiano più
primo = re.search(r"DOMANDA (B\d+)", uno.split("--- blocco da incollare ---")[-1])[1]
ALTRE = re.sub(r"(?m)^(\d) · .*$", lambda m: m[1] + " · " + {"1": "Verde come il marchio", "2": "Blu scuro", "3": "Giallo"}[m[1]], uno.split("--- blocco da incollare ---")[-1])
c, prima_di, err = lancia(file_blocco("altre-1", ALTRE), "--guarda", *DUE)
controlla("con altre scelte" not in prima_di, "non ancora letta: si può riscrivere con lo stesso numero", prima_di + err)
import datetime, zoneinfo
with open(os.path.join(D2, ".git", "domande-lette.json"), "w", encoding="utf-8") as f:
    json.dump({"giorno": datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Rome")).strftime("%Y-%m-%d"), "lette": {primo[1:]: "intera"}}, f)
c, dopo_letta, err = lancia(file_blocco("altre-2", ALTRE), *DUE)
controlla(c == 1 and f"ha già letto la {primo} con altre scelte" in dopo_letta and "nessun numero preso" in dopo_letta, "già letta: altre scelte vogliono un numero nuovo", dopo_letta + err)
c, stessa, err = lancia(file_blocco("altre-3", uno.split("--- blocco da incollare ---")[-1].replace("1 · Sì", "1 · **Sì**")), *DUE)
controlla(c == 0 and "già preso" in stessa, "già letta, solo ritoccata: tiene il suo numero", stessa + err)

# «Prova r2» di RVC, 25/12 00:37: un numero doppio nel conto (o GitHub che non risponde) è un AVVISO di numero-scheda.py, il numero c'è lo stesso.
# Qui fermava ogni domanda nuova di quella chat, e a ogni tentativo un numero preso per niente.
for nome, guasto in (("doppio", "è anche nel conto di un'altra chat"), ("senza-rete", "senza rete")):
    D3 = progetto(nome)
    conto = os.path.join(D3, "docs", "misure", "numeri-scheda")
    os.makedirs(conto)
    for f, n in (("PROVA1234567.txt", 346), ("01AltraChat1.txt", 346 if nome == "doppio" else 340)):
        with open(os.path.join(conto, f), "w", encoding="utf-8") as g:
            g.write(f"{n}\n")
    if nome == "senza-rete":
        git(D3, "remote", "add", "origin", os.path.join(TMP, "github-che-non-c-e.git"))
    c, out, err = lancia(file_blocco(nome, GIUSTA), "--progetto", D3, "--registro", registro("reg-" + nome, [utente("vai"), titolo("📗 🧩 Casa del Kit r9 · regole unite")]))
    controlla(c == 0 and "DOMANDA B347" in out and sum("B347" in r for r in righe_zero(D3)) == 1, f"{nome}: la domanda si scrive lo stesso", out + err)
    controlla(guasto in out + err, f"{nome}: l'avviso si legge", out + err)

# C19-f (28/12, B518): scritta in chat a mano senza numero, il numero preso dopo → segnata letta oggi, non torna intera
for nome, testo, attesa in (("a-mano", GIUSTA, True), ("mai-scritta", "✅ FATTO\n- pronto il piano.", False)):
    D4 = progetto("letta-" + nome)
    detto = {"type": "assistant", "timestamp": "2026-12-28T02:56:54Z", "message": {"role": "assistant", "stop_reason": "end_turn", "content": [{"type": "text", "text": testo}]}}
    fermata = {"type": "user", "isMeta": True, "timestamp": "2026-12-28T02:56:54Z", "message": {"role": "user", "content": "Stop hook feedback:\nmanca il numero"}}
    reg = registro("reg-letta-" + nome, [utente("vai"), titolo("📗 🧩 Casa del Kit r9 · regole unite"), detto, fermata, titolo("📒 🧩 Casa del Kit r9 · regole unite")])
    c, out, err = lancia(file_blocco("letta-" + nome, GIUSTA), "--progetto", D4, "--registro", reg)
    preso = re.search(r"DOMANDA B(\d+)", out)
    file = os.path.join(D4, ".git", "domande-lette.json")
    lette = json.load(open(file, encoding="utf-8"))["lette"] if os.path.isfile(file) else {}
    controlla(c == 0 and preso and (lette.get(preso.group(1)) == "intera") is attesa and ("ce l'ha già davanti" in out) is attesa,
              f"C19-f, domanda {nome}: {'già letta oggi' if attesa else 'ancora da leggere'}", out + err + str(lette))

print(f"ok {ok_n} controlli · ERRORI: 0")
