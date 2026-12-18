#!/usr/bin/env python3
# Liste dell'avvio, chiamate da avvio-check.py: promesse aperte, risposte dell'Atlante, «Aspetta Mario», scrematura delle
# domande, difetti dei giri e blocco «⚠️ Aspettano te» (anche da solo: python3 -I .claude/hooks/avvio-check.py --aspettano).
# 15/12/2026 (punto 8 di Mod Claude, 01-3): stavano in avvio-check.py, arrivato a 63,9 KB, al tetto di una parte
# del pacchetto del kit (64 KiB, limite di send_message). Non è un hook: non sta in settings.json, lo importa avvio-check.py.
import datetime, os, re, subprocess, sys, time

CWD = os.environ.get("CLAUDE_PROJECT_DIR") or None  # come avvio-check.py



def promesse_aperte(riavvio=False):
    # C331 (Mario 29/10 «perché fai le cose a metà»): le promesse a Mario non chiuse con la prova, dal registro.
    hook = os.path.join(os.path.dirname(os.path.abspath(__file__)), "promesse.py")
    if not os.path.isfile(hook):
        return ""
    try:
        r = subprocess.run([sys.executable, "-I", hook, "--aperte", "--breve"], capture_output=True, text=True, timeout=10)
    except Exception:
        return ""
    n = re.search(r"PROMESSE APERTE a Mario: (\d+)", r.stdout)
    if riavvio and n:  # C469 fase 2: al riavvio solo il numero (l'elenco è già nel primo avvio)
        return f"PROMESSE APERTE a Mario: {n.group(1)}."
    return r.stdout.strip()


def risposte_atlante():
    # C518 (Bacheca 2, 19/11): le risposte che Mario tocca nell'Atlante (📌 Bacheca, 👁, idee) arrivano in
    # atlante/risposte.json, ma le leggeva solo la chat Atlante (chiusa il 18/11): nessuna chat le vedeva più.
    # Ora ogni avvio le stampa; restano finché la chat giusta non le accetta (risposte.mjs accetta).
    script = os.path.join(CWD or ".", "tools", "atlante", "risposte.mjs")
    if not os.path.isfile(script):
        return ""
    try:
        r = subprocess.run(["node", script, "nuove"], capture_output=True, text=True, timeout=10, cwd=CWD or ".")
    except subprocess.TimeoutExpired:  # Kit 57 (K1, rapporto 02 M4): una lettura fallita si dice, mai silenzio
        return "ATTENZIONE Atlante: risposte non lette (oltre 10 s): node tools/atlante/risposte.mjs nuove"
    except Exception as e:  # noqa: BLE001
        return f"ATTENZIONE Atlante: risposte non lette ({type(e).__name__}): node tools/atlante/risposte.mjs nuove"
    testo = r.stdout.strip()
    if r.returncode:
        motivo = (r.stderr.strip().splitlines() or [f"uscita {r.returncode}"])[-1][:200]
        return f"ATTENZIONE Atlante: risposte non lette ({motivo}): node tools/atlante/risposte.mjs nuove"
    if not testo or testo.startswith("Nessuna risposta"):
        return ""
    righe = testo.splitlines()
    corte = " | ".join(righe)[:1500]
    return (f"RISPOSTE DI MARIO DALL'ATLANTE ({len(righe)}, valgono come suoi messaggi): fai quelle della tua catena e "
            f"accettale; le altre restano per la loro chat. {corte}"
            + (" … (tutte: node tools/atlante/risposte.mjs nuove)" if len(" | ".join(righe)) > 1500 else ""))


def aspetta_mario(riavvio=False):
    # C369 (Mario 31/10 ~23:10): le righe di «## 0. Aspetta Mario» restano all'handoff; la sessione nuova parte SEMPRE
    # verde (E245, Mario 1/11 01:45: il colore dice cosa fa adesso), le ricorda a Mario e cancella le sveglie della
    # vecchia (solo quelle legate alla vecchia, mai delle altre chat).
    try:
        with open(os.path.join(CWD or ".", "docs", "DA-FARE.md"), encoding="utf-8") as f:
            testo = f.read()
    except OSError:
        return ""
    righe, dentro = [], False
    for riga in testo.split("\n"):
        if riga.startswith("## "):
            dentro = riga.startswith("## 0. Aspetta Mario")
        elif dentro and riga.lstrip().startswith("- "):
            righe.append(riga)
    principale = sum(1 for r in righe if re.search(r"(?:^|[\s·])(?:#|⭐|Principale )\d+\b", r))
    controlli = sum(1 for r in righe if CONTROLLO.match(r))
    vecchia = ""
    try:
        with open(os.path.join(CWD or ".", "docs", "PASSAGGIO-CONSEGNE.md"), encoding="utf-8") as f:
            m = re.search(r"^Sessione attuale: #\d+ \(dopo la #\d+ `(session_\w+)`", f.read(), re.M)
        vecchia = f" (principale: `{m.group(1)}`)" if m else ""
    except OSError:
        pass
    if riavvio:  # C469 fase 2: al riavvio le righe e basta (titolo e sveglie li hai già sistemati al primo avvio)
        testa = (f"ASPETTA MARIO: {len(righe)} righe: " + " | ".join(r.strip()[2:][:160] for r in righe[:8]) + ". "
                 if righe else "ASPETTA MARIO: nessuna riga. ")
        stop = [r.strip()[2:][:120] for r in righe if "🛑" in r]
        return (f"🛑 DECISIVE (C422): {len(stop)}: " + " | ".join(stop[:5]) + ". " if stop else "") + testa
    testa = (f"ASPETTA MARIO (C369, skill `domande`): {len(righe)} righe in «## 0. Aspetta Mario» di docs/DA-FARE.md "
             f"(Principale: {principale}; altre catene: {len(righe) - principale}"
             + (f"; 🔎 Da provare: {controlli}, controlli e non domande: fuori da « ❓N» e dalla lista, nel blocco solo il loro conto, C561"
                if controlli else "") + "): titolo VERDE della tua catena, « ❓N» solo per righe di domande con il TUO numero di sessione "
             "(appena aperta: niente «❓»; C454, B48, E245); in fondo a ogni messaggio il blocco «⚠️ Aspettano te: N» (tutte le righe della tua catena, poi le altre a turno fino a 3), stampato da `python3 -I .claude/hooks/avvio-check.py --aspettano <tua catena>` (skill `domande`) "
             "(C347, E179, C469); la domanda intera quando Mario scrive, una per messaggio con foto e video (E240, E247): "
             + " | ".join(r.strip()[2:][:160] for r in righe[:8]) + ". " if righe else
             "ASPETTA MARIO (C369): nessuna riga in «## 0. Aspetta Mario» di docs/DA-FARE.md: titolo verde della tua catena. ")
    stop = [r.strip()[2:][:120] for r in righe if "🛑" in r]
    if stop:
        # C422 (Mario 02/11): le domande decisive si ricordano PER PRIME e nessuno ci lavora sopra prima della risposta.
        testa = (f"🛑 DECISIVE (C422): {len(stop)} domande decisive aspettano Mario: ricordale PER PRIME nel blocco «⚠️ Aspettano te», una riga ciascuna (non nel «❓», E632); nel «❓» solo la prima, intera, con la foto; "
                 "niente codice che dipende dalla risposta, né sveglie che ci lavorano sopra (solo lavori indipendenti): "
                 + " | ".join(stop[:5]) + ". " + testa)
    return (testa + f"SVEGLIE (E248): prima rifai tue (send_later, una per lavoro) quelle che servono ancora, poi cancella solo "
            f"quelle con persistent_session_id = la sessione vecchia della tua chat{vecchia}; `send_later` bloccato (8 di 8) → non cancellarle.")


# La versione del kit e delle Preferenze la controlla kit-check.py (C250, kit v23), che parte subito dopo.
# C505 (Mario 14/11: i giri che lancia lui trovano i difetti anche a crediti di Claude finiti; chiesto dalla Giri 80): una
# riga coi difetti dei giri chiusi dopo l'ultima consegna, solo se ce ne sono. Parte in sottofondo all'inizio (una chiamata
# al server, al massimo 25 s) e si legge alla fine: l'avvio non si allunga. Solo nei progetti che hanno l'attrezzo.
DIFETTI = os.path.join("tools", "difetti-dei-giri.py")


def avvia_difetti():
    percorso = os.path.join(CWD or ".", DIFETTI)
    if not os.path.isfile(percorso):
        return None
    try:
        proc = subprocess.Popen([sys.executable, "-I", percorso, "--muto"], cwd=CWD or ".", text=True,
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        return None
    proc.partito = time.time()
    return proc


def riga_difetti(proc, tetto=25, resto=None):
    """resto = il tempo che resta all'avvio (avvio-check.py › resto); None = solo il tetto."""
    if proc is None:
        return ""
    limite = tetto - (time.time() - proc.partito)
    try:
        out = proc.communicate(timeout=max(0.1, min(limite, resto()) if resto else limite))[0]
    except subprocess.TimeoutExpired:
        proc.terminate()
        return ""
    righe = (out or "").strip().splitlines()
    if not righe:
        return ""
    return (f"{righe[0][:400]} Li prende la catena Giri; se non c'è una Giri aperta, la Principale: `leggi`, voci in "
            "docs/DA-FARE.md, commit, poi `consegnati <id>` (C505).")


def scrematura(riavvio=False):
    # C544 (Mario 26/11: «se siamo andati avanti col progetto e quella domanda non è più valida, non farmela … però devi
    # valutare bene»): una volta a settimana la chat principale rivaluta tutte le righe di «## 0. Aspetta Mario» (skill
    # `domande` «Domande scadute»). La data dell'ultima sta in un file suo (E540): docs/misure/scrematura-domande.txt.
    if riavvio:
        return ""
    try:
        with open(os.path.join(CWD or ".", "docs", "DA-FARE.md"), encoding="utf-8") as f:
            testo = f.read()
    except OSError:
        return ""
    righe, dentro = 0, False
    for riga in testo.split("\n"):
        if riga.startswith("## "):
            dentro = riga.startswith("## 0. Aspetta Mario")
        elif dentro and riga.lstrip().startswith("- "):
            righe += 1
    if not righe:
        return ""
    ultima = None
    try:
        with open(os.path.join(CWD or ".", "docs", "misure", "scrematura-domande.txt"), encoding="utf-8") as f:
            m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", f.read())
        ultima = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else None
    except (OSError, ValueError):
        ultima = None
    giorni = (datetime.date.today() - ultima).days if ultima else None
    if giorni is not None and giorni < 7:
        return ""
    quando = f"l'ultima il {ultima:%d/%m}, {giorni} giorni fa" if ultima else "mai fatta"
    return (f"SCREMATURA (C544): {righe} righe in «## 0. Aspetta Mario», {quando}: la chat principale le rivaluta adesso, "
            "una per una (skill `domande` «Domande scadute»: superata con prova → via, con la sua riga in "
            "docs/DA-FARE-FATTE.md e una riga a Mario; nel dubbio resta; righe di una catena ancora attiva → a lei), "
            "poi scrive la data di oggi (gg/mm/aaaa) in docs/misure/scrematura-domande.txt. ")


# C561 (Mario 30/11 13:44 «togliele da domande … mettili in un'altra … di kit»): controllo = «🔎» fra i segni dopo la
# data; uguale a CONTROLLO di titolo-giallo.py e SEGNI_INIZIO di bacheca.mjs (E158). C572: la pagina di tutti i progetti.
PAGINA_DA_FARE = "https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy"
CONTROLLO = re.compile(r"^\s*(?:-\s*)?(?:\d{1,2}/\d{1,2}\s*·\s*)?(?:(?:🛑|📨|🔴)\s*·\s*)*🔎")
# C572: «📮 B<n>» = scheda nella pagina «Da fare per Mario»; uguale a NELLA_PAGINA di bacheca.mjs (E158).
NELLA_PAGINA = re.compile(r"📮\s*B(\d+)\b")


def segni_conflitto():
    """15/12/2026 (E708): l'unione di una scorta del 04/12 aveva lasciato 4 segni di conflitto nell'archivio dei messaggi
    di Mario, trovati per caso 11 giorni dopo. Le prove li vedono nel codice (non si compila), non nei documenti: qui li
    cerco nei documenti del ramo (md, txt, json; circa 0,1 s). Ramo pulito = niente."""
    try:
        out = subprocess.run(["git", "-c", "core.quotepath=off", "grep", "-lE", "^(<{7}|>{7})( |$)", "HEAD", "--",
                              "*.md", "*.txt", "*.json"], cwd=CWD, capture_output=True, text=True, errors="replace",
                             timeout=15).stdout
    except Exception:  # noqa: BLE001  senza git o fuori tempo: l'avvio va avanti
        return ""
    file = [r.partition(":")[2] for r in out.splitlines() if r.strip()]
    if not file:
        return ""
    return (f"ATTENZIONE: segni di conflitto («<<<<<<<» o «>>>>>>>» a inizio riga) in {len(file)} file del ramo: "
            f"{', '.join(file[:5])}{' …' if len(file) > 5 else ''}. Un'unione finita male: togli i segni tenendo il testo "
            "giusto (nell'archivio dei messaggi: tutto il testo), poi commit e push (E708).")


def aspettano_te(catena="", quante=3):
    # Mario 12/11 12:3x (Giri 49): «meno righe una volta che ne faccio una però ritorna una nuova che non si vedeva o
    # nuova appena uscita in ordine di sessione catena corrente poi le altre e di urgenza». Il blocco in fondo a ogni
    # messaggio mostra le righe di «## 0. Aspetta Mario»: prima la mia catena (tutte, Kit 69), poi le altre a turno
    # fino a `quante` righe in tutto;
    # in ognuna prima le 🛑, poi le più vecchie. Risposta a una → sale la successiva. Il resto: solo il conto.
    try:
        with open(os.path.join(CWD or ".", "docs", "DA-FARE.md"), encoding="utf-8") as f:
            testo = f.read()
    except OSError:
        return ""
    try:  # C511 p.13: senza CHI-FA-COSA.md (progetto appena installato) le righe ci sono lo stesso, tutte «altre»
        with open(os.path.join(CWD or ".", "docs", "CHI-FA-COSA.md"), encoding="utf-8") as f:
            tabella = f.read()
    except OSError:
        tabella = ""
    righe, dentro = [], False
    for riga in testo.split("\n"):
        if riga.startswith("## "):
            dentro = riga.startswith("## 0. Aspetta Mario")
        elif dentro and riga.lstrip().startswith("- "):
            righe.append(riga.strip()[2:])
    # C561: i controlli 🔎 fuori dalla lista delle domande; in fondo solo il loro conto, una riga (non si perdono).
    controlli = sum(1 for r in righe if CONTROLLO.match(r))
    righe = [r for r in righe if not CONTROLLO.match(r)]
    # C572 (Mario 04/12 16:26 «non usiamo piú la bachecca … ora c'è cose da fare»): domande e controlli di tutti i progetti
    # sono schede della pagina «Da fare per Mario»; il link sempre (Mario 27/11: «mandami il collegamento sempre»).
    riga_controlli = ("- 🔎 Da provare: " + str(controlli) + " (prove nell'app, non sono domande): pagina «Da fare per Mario» ("
                      + PAGINA_DA_FARE + ")") if controlli else ""
    if not righe:
        return f"⚠️ Aspettano te: 0\n{riga_controlli}" if controlli else ""
    nomi = re.findall(r"^\| ([^|*`]+?) \| [^|]+ \| [^|]+ \| \d+ \|", tabella, re.M) or ["Principale"]

    def di_chi(r):
        primo = None
        for nome in nomi:
            m = re.search(r"(?:^|[\s·(«])" + re.escape(nome) + r"(?: (\d+(?:[–-]\d+)?|r[1-9]\d*)(?: → \d+)?)?(?=[\s·:)»,.]|$)", r)
            if m and (primo is None or m.start() < primo[0]):
                primo = (m.start(), nome, m.group(1) or "", m.end())
        if primo is None and re.search(r"(?:^|[\s·])[#⭐]\d+\b", r):
            m = re.search(r"[#⭐](\d+)\b", r)
            return "Principale", m.group(1), m.end()
        return (primo[1], primo[2], primo[3]) if primo else ("", "", 0)

    def corto(r, fine):
        resto = r[fine:].lstrip(" ·")
        if resto.startswith("📌") or not resto.strip():
            m = re.search(r"Di cosa parliamo:\s*", resto)
            resto = resto[m.end():] if m else resto
        else:  # Bacheca 2: solo «📌 Di cosa parliamo» (la riga «La «📌 Bacheca» vera…» diventava «La «»)
            resto = re.split(r"📌\s*Di cosa parliamo", resto)[0]
        resto = re.sub(r"\(C\d+[^)]*\)", "", resto.replace("`", ""))
        resto = re.sub(r"^\s*C\d+\s*:\s*", "", resto)
        for pezzo in re.split(r"[:(?]|\.\s", resto):
            if len(pezzo.split()) >= 3:
                resto = pezzo
                break
        parole = resto.replace("?", "").split()
        return " ".join(parole[:8]).rstrip(" .,;·") + ("…" if len(parole) > 8 else "")

    # C518: riga con scheda vecchia della 📌 Bacheca: B e titolo da bacheca.mjs --titoli (E158); senza, il testo corto.
    titoli = []
    script = os.path.join(CWD or ".", "tools", "atlante", "bacheca.mjs")
    if os.path.isfile(script):
        try:
            uscita = subprocess.run(["node", script, "--titoli"], capture_output=True, text=True, timeout=10,
                                    cwd=CWD or ".").stdout
            titoli = [p for p in (x.split("\t") for x in uscita.splitlines()) if len(p) == 3]
        except Exception:  # noqa: BLE001
            titoli = []

    def scheda(r):
        return next((f"{n} · {t}" for n, t, riga in titoli if r in riga), "")

    voci = []
    for i, r in enumerate(righe):
        pagina = NELLA_PAGINA.search(r)
        if pagina:  # C572: B<n> dalla riga, il titolo corto dal resto
            r = (r[:pagina.start()] + r[pagina.end():].lstrip(" ·")).strip()
        nome, numero, fine = di_chi(r)
        data = re.match(r"(\d{1,2})/(\d{1,2})", r)
        quando = (int(data.group(2)), int(data.group(1))) if data else (99, 99)
        mia = 0 if catena and nome == catena else 1
        titolo = f"B{pagina.group(1)} · {corto(r, fine)}" if pagina else (scheda(r) or corto(r, fine))
        voci.append(((mia, 0 if "🛑" in r else 1, quando, i), nome, numero, titolo, "🛑" in r))
    voci.sort(key=lambda v: v[0])
    # Kit 69 (Mario 02/12, «fai un follow up… sennò rimane nel dimenticatoio»): le cose aperte della MIA catena le ho
    # chieste io e non si nascondono mai dietro «poi altre N»: tutte le mie, poi le altre fino a `quante` righe in tutto.
    quante = max(quante, sum(1 for v in voci if v[0][0] == 0))
    fuori = [f"⚠️ Aspettano te: {len(voci)}"]
    for _, nome, numero, titolo, stop in voci[:quante]:
        fuori.append("- " + ("🛑 " if stop else "") + " ".join(x for x in (nome, numero) if x) + " · " + titolo)
    altre = voci[quante:]
    if altre:
        stop = sum(1 for v in altre if v[4])
        dove = ": tutte nella pagina «Da fare per Mario» (" + PAGINA_DA_FARE + ")"
        fuori.append(f"- poi altre {len(altre)}" + (f" ({stop} decisive 🛑)" if stop else "") + dove)
    if riga_controlli:
        fuori.append(riga_controlli)
    return "\n".join(fuori)
