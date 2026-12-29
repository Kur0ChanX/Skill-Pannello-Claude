#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/promesse.py (C331, E207): Stop con un Da fare finto, --aperte e --controlla.
# Uso: python3 -I tools/test-promesse.py
import json, os, shutil, subprocess, sys, tempfile

os.environ["FORMA_FERMA"] = "1"  # C17: qui il difetto si deve vedere; allo Stop vero è una nota (tools/test-nota-turno.py)

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "promesse.py")
ok_n = 0

DA_FARE = """# Da fare

| N. | Cosa | Chi | Urgenza |
|---|---|---|---|
| C312 | 🔴 **Schede dei clienti con tutti i dati** (Mario 29/10). 👁 Lo vedi: Inizio → 👥 Clienti, nomi interi · prova: lettura dei dati veri + foto dal sito | Claude | adesso |
| C200 | 🟠 **Turni più comodi**: piano pronto. | Claude | dopo |

## 1. Claude da solo
"""
FATTE = """# Da fare: voci finite

| N. | Cosa | Chi | Urgenza |
|---|---|---|---|
| C100 | ✅ **Vecchia voce** senza occhio. | Claude | — |
"""


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def progetto(da_fare=DA_FARE, fatte=FATTE):
    p = tempfile.mkdtemp(prefix="promesse-")
    os.makedirs(os.path.join(p, ".git"))
    os.makedirs(os.path.join(p, "docs"))
    for nome, testo in (("DA-FARE.md", da_fare), ("DA-FARE-FATTE.md", fatte)):
        if testo is not None:
            with open(os.path.join(p, "docs", nome), "w", encoding="utf-8") as fh:
                fh.write(testo)
    return p


def lancia(p, *argomenti, entrata=""):
    return subprocess.run([sys.executable, "-I", HOOK, *argomenti], input=entrata, capture_output=True, text=True,
                          env={**os.environ, "CLAUDE_PROJECT_DIR": p}, timeout=20)


def stop(testo, attivo=False, **kw):
    p = progetto(**kw)
    try:
        r = lancia(p, entrata=json.dumps({"last_assistant_message": testo, "stop_hook_active": attivo}))
        return r.returncode, r.stderr
    finally:
        shutil.rmtree(p)


def modo(*argomenti, **kw):
    p = progetto(**kw)
    try:
        r = lancia(p, *argomenti)
        return r.returncode, r.stdout
    finally:
        shutil.rmtree(p)


# Promesse vere senza voce con 👁 → blocco
for frase in ("Caricherò l'inventario attuale della biancheria.", "Te lo mando appena finisce il giro e lo vedrai nell'app.",
              "Ti mando la fattura con la v100.", "Ti mostro le foto: domani la trovi online.", "Domani vedrai il riquadro nuovo.",
              "I riquadri diventano uguali appena finisce la prova.", "Stasera pubblico la versione.",
              # L5 (20/12): «poi + verbo» resta una promessa col segno dell'app o un tempo oltre la sessione
              "Poi pubblico la versione nuova.", "Subito dopo carico le foto nell'app.", "Poi lo sistemo."):
    rc, err = stop("✅ FATTO\n" + frase)
    controlla(rc == 2 and "DA-FARE.md" in err and "👁" in err, "promessa bloccata: " + frase, err)

# Conflitto 19 (24/12): ciò che Mario non può vedere ha «🤖 Lo chiude Claude: <prova>»: vale come voce della promessa, senza prova no
CASA = '# Da fare\n\n| N. | Cosa | Chi | Urgenza |\n|---|---|---|---|\n| C500 | **Archivio delle bollette spostato**. %s | Claude | adesso |\n'
for segno, atteso in (('🤖 Lo chiude Claude: conteggio dei file prima e dopo', 0), ('🤖 Lo chiude Claude:', 2), ('In corso', 2)):
    rc, err = stop("✅ FATTO\nStasera pubblico l'archivio delle bollette spostato.", da_fare=CASA % segno)
    controlla(rc == atteso, f'promessa con una voce «{segno}»: uscita {atteso}', err)
rc, testo = modo('--aperte', da_fare=CASA % '🤖 Lo chiude Claude: conteggio')
controlla('C500' not in testo, 'una voce «🤖» non entra fra le cose da guardare nell\'app', testo)

# Secondo giro, niente Da fare → passa
controlla(stop("Caricherò l'inventario.", attivo=True)[0] == 0, "stop_hook_active")
controlla(stop("Caricherò l'inventario.", da_fare=None)[0] == 0, "progetto senza Da fare")

# Non sono promesse, o parlano di una voce con 👁 → passa
for nome, testo in (
        ("passato", "Ho caricato l'inventario e messo i nomi."),
        ("negata", "Non lo metto nella v100, aspetta la tua risposta."),
        ("legata alla risposta", "Se dici sì lo metto nella prossima."),
        ("domanda", "Lo metto anche nella pagina Clienti?"),
        ("citazione", "Avevo scritto «i nomi diventano interi appena finisce il giro» e non era vero."),
        ("codice", "```\nlo carico domani\n```\nFatto."),
        ("blocco domande", "❓ DOMANDE\n📌 Di cosa parliamo: lo sblocco.\n1 · lo metto solo a Riccardo\n───\nok"),
        ("passi di Mario", "👉 DA FARE TU\n1. Tocca **Salva**: vedrai comparire la riga verde.\n───"),
        ("voce con 👁", "I nomi interi dei clienti arrivano verso le 07:00."),
        ("voce con 👁, titolo", "Le schede dei clienti saranno pronte stasera."),
        # Risparmio 29 (C455, blocchi falsi 12-18/11, Mario 18/11 «1»): P1 stato delle versioni, P2 «fra» non di tempo, P3 condizioni
        ("stato delle versioni (P1)", "Tutto è su GitHub ed entra nella v154."),
        ("condizione (P3)", "Se succede, lo correggo."),
        ("condizione dopo un punto (P3)", "Prove verdi. Se viene rosso, prima lo correggo (circa 2 ore, stima)."),
        ("«frase» non è «fra» (P2)", "Alle ragazze arriva una frase generica che si adatta a qualsiasi cosa scriva."),
        ("«fra» non di tempo (P2)", "Il testo arriva da Drive stesso, cioè dal ponte fra Claude e Drive."),
        # Risparmio 41 (C455, B236 = 1): invio in chat, niente da vedere nell'app (31 dei 79 blocchi del 26/11-04/12)
        ("invio in chat", "Te lo mando appena finisce il giro."),
        ("foto in chat", "Poi ti mando le foto nuove a confronto con le vecchie."),
        ("domanda dopo", "Dopo la tua risposta te le porto una per messaggio."),
        ("disegno prima del codice", "Prima di scrivere il codice ti mostro un disegno."),
        ("foto appena finisce l'aiutante (era «vera» dal 12/11)", "Le foto te le mando appena l'aiutante finisce."),
        # Mod Claude C6 08-3 (13/12): stime e ipotesi non sono promesse
        ("stima (C6 08-3)", "Stasera pubblico la versione, è una stima."),
        ("stime (C6 08-3)", "Domani vedrai il riquadro nuovo: stime del giro di stanotte."),
        ("ipotesi (C6 08-3)", "Ipotesi: i riquadri diventano uguali appena finisce la prova."),
        # L5 (C17, 20/12): il prossimo passo del lavoro in corso non è una promessa (3 blocchi veri del 18-20/12)
        ("prossimo passo (L5)", "Poi accendo il robot."),
        ("prossimo passo con un'altra chat (L5)", "Poi mando le 7 domande all'Officina r1 e ti faccio la prima domanda."),
        ("ordine dei lavori (L5)", "Prima finisco il trasloco del kit via da RVC, poi correggo il kit.")):
    rc, err = stop(testo)
    controlla(rc == 0, "non bloccata: " + nome, err)

# C6 08-3: la stima vale solo per la SUA frase; una promessa vera nella stessa riga resta bloccata
rc, err = stop("✅ FATTO\nIl giro dura 2 ore, stima. Caricherò l'inventario attuale della biancheria.")
controlla(rc == 2 and "👁" in err, "C6 08-3: stima in una frase, promessa vera nella frase dopo → bloccata", err)

# Una voce senza 👁 non basta: «turni più comodi» promessi → blocco
controlla(stop("I turni più comodi li metto nella v101.")[0] == 2, "voce senza 👁 non conta")

# La stessa frase blocca una volta sola (stesso progetto)
p = progetto()
try:
    entrata = json.dumps({"last_assistant_message": "Caricherò la bolla di ieri."})
    primo, secondo = lancia(p, entrata=entrata).returncode, lancia(p, entrata=entrata).returncode
    controlla(primo == 2 and secondo == 0, "frase già vista", f"{primo} {secondo}")
finally:
    shutil.rmtree(p)

# --aperte e --controlla
rc, out = modo("--aperte", "--breve")
controlla(rc == 0 and "PROMESSE APERTE a Mario: 1" in out and "C312" in out, "--aperte --breve", out)
# Mario 03/11 «4 consiglio»: le 5 più vecchie e le 5 più nuove, senza doppioni
molte = DA_FARE.replace("| C200 |", "".join(f"| C{n} | 🟠 **Voce {n}**. 👁 Lo vedi: qui · prova: foto | Claude | dopo |\n" for n in range(401, 412)) + "| C200 |")
rc, out = modo("--aperte", "--breve", da_fare=molte)
vecchie, _, nuove = out.partition("Le 5 più nuove:")
controlla(rc == 0 and "C312" in vecchie and "C404" in vecchie and "C405" not in vecchie
          and all(f"C{n}" in nuove for n in range(407, 412)) and "C406" not in nuove and nuove.index("C411") < nuove.index("C407"),
          "--breve con 5 vecchie e 5 nuove", out)
# C469 B5: --lotto N = le N più vecchie, numerate, con le scelte per Mario
rc, out = modo("--lotto", "3", da_fare=molte)
righe = [r for r in out.splitlines() if r[:2] in ("1.", "2.", "3.", "4.")]
controlla(rc == 0 and "le 3 più vecchie di 12" in out and "provala nell'app" in out and "Visto da Claude" in out and len(righe) == 3
          and righe[0].startswith("1. C312") and righe[2].startswith("3. C402"), "--lotto 3", out)
rc, out = modo("--lotto", da_fare=molte)
controlla(rc == 0 and "le 10 più vecchie di 12" in out, "--lotto di base 10", out)
rc, out = modo("--aperte")
controlla("lo vedi: Inizio → 👥 Clienti, nomi interi" in out and "prova: lettura" in out, "--aperte", out)
controlla(modo("--controlla")[0] == 0, "Da fare in ordine")
senza = DA_FARE.replace(" · prova: lettura dei dati veri + foto dal sito", "")
rc, out = modo("--controlla", da_fare=senza)
controlla(rc == 1 and "C312" in out, "👁 senza prova", out)
finita = FATTE + "| C320 | ✅ **Riquadri** 👁 Visto da Mario: 29/10 · è online | Claude | — |\n"
rc, out = modo("--controlla", fatte=finita)
controlla(rc == 1 and "C320" in out, "finita senza la prova vista", out)
finita = FATTE + "| C320 | ✅ **Riquadri** 👁 Visto da Mario: 29/10 · foto archivio/C320/08-sito.png | Claude | — |\n"
controlla(modo("--controlla", fatte=finita)[0] == 0, "finita con la foto")
# C17 (Mario 21/12 «prova tu, mi dici se nell'app funziona»): la chiude Claude, ma solo con una prova
for prova, buona in (("foto archivio/C320/08-sito.png", True), ("giro https://github.com/x/y/actions/runs/123", True),
                     ("commit 847733d98", True), ("l'ho guardata", False), ("lettura", False)):
    finita = FATTE + f"| C320 | ✅ **Riquadri** 👁 Visto da Claude: 21/12 · {prova} | Claude | — |\n"
    controlla((modo("--controlla", fatte=finita)[0] == 0) is buona, f"Visto da Claude: «{prova}» → {'passa' if buona else 'rossa'}")

# Il Da fare vero del progetto è in ordine (progetto appena installato senza docs/DA-FARE.md: salto)
if os.path.exists(os.path.join(QUI, "..", "docs", "DA-FARE.md")):
    r = lancia(os.path.join(QUI, ".."), "--controlla")
    if r.returncode and not os.path.isfile(os.path.join(QUI, "..", "casa", "elenco.txt")):
        # B455: in un progetto che ospita il kit il difetto è suo: una riga per la chat (kit-aggiorna.py), il kit resta
        righe = [x.removeprefix("PROMESSE: ") for x in r.stdout.splitlines() if x.strip()] or [r.stderr.strip()[-120:]]
        print(f"AVVISO (file del progetto, non del kit) · docs/DA-FARE.md: {righe[0][:150]}"
              + (f" (e altre {len(righe) - 1})" if len(righe) > 1 else "") + " · tutte: python3 -I .claude/hooks/promesse.py --controlla")
    else:
        controlla(r.returncode == 0, "docs/DA-FARE.md vero", r.stdout)
else:
    print("salto: docs/DA-FARE.md non c'è ancora")

# Blocchi falsi (Risparmio 22, dati veri dell'11/11): l'intestazione di una tabella non è una promessa
# («| Domanda | Cosa farà l'app |» fermava il turno); una riga della tabella sì.
tab = "| Domanda | Cosa farà l'app |\n|---|---|\n| Turni | mostra i turni |"
controlla(stop(tab)[0] == 0, "intestazione di tabella: non è una promessa")
controlla(stop("| Cosa | Quando |\n|---|---|\n| Turni | Caricherò l'inventario domani |")[0] == 2,
          "promessa in una riga della tabella: conta ancora")

# Blocchi falsi (Risparmio 25, dati veri del 12/11): 4 frasi non promesse fermavano il turno; 5 promesse vere bloccano ancora
for nome, testo in (
        ("«Ho capito:» ripete la domanda di Mario",
         "Ho capito: chiedi perché la lista delle ragazze compare alle 8:00, e cosa succede se cominciano prima."),
        ("due celle di tabella", "| Pezzo | Difetto | Causa |\n|---|---|---|\n"
                                 "| Chat (letto) | la spunta «x» arriva tardi | «x» viene scritto 10 secondi dopo |"),
        ("l'avviso arriva a Claude", "Mi arriva l'avviso appena finisce."),
        ("l'avviso arriva a Claude, al contrario", "Appena finisce mi arriva l'avviso."),
        ("l'avviso arriverà a Claude", "Mi arriverà l'avviso appena finisce."),
        ("blocco «⚠ Aspettano te» senza il segno invisibile", "⚠ Aspettano te: 1\n- 📒 Giri 33 · il programma che farà i giri"),
        ("blocco «⚠️ Aspettano te»", "✅ FATTO\n- Avvio.\n───\n⚠️ Aspettano te: 2\n"
         "- 📒 Giri 33 · Buco trovato: il programma che farà i giri da solo gira da amministratore\n"
         "- 🛑 Principale 602 · Camere scelte con l'aiuto dell'app")):
    rc, err = stop(testo)
    controlla(rc == 0, "non bloccata (falso del 12/11): " + nome, err)
for frase in ("La v5 arriva da sola entro le 18:41.",
              "| Cosa | Quando |\n|---|---|\n| Turni | arriva con la v152 |", "Appena finisce ti arriva l'avviso.",
              "Caricherò l'inventario domani.", "Aspettano te le foto: te le mando stasera.", "⚠ Aspettano te: 1\n- Principale 602\nCaricherò l'inventario domani.", "Ti arriverà l'avviso appena finisce.",
              "Ho capito: vuoi i turni nuovi. Li metto stasera nella v153.",
              "Sto correggendo una prova del kit: l'esito arriva fra circa 2 minuti.",
              "Prossimi passi: prove verdi → ti mando le foto prima/dopo → col tuo ok entra nella v155.",
              "Se viene rosso lo correggo. Domani vedrai il riquadro nuovo.", "⚠️ Aspettano te: 1\n- Principale 602 · Camere\n\nLe foto te le mando stasera."):
    rc, err = stop("✅ FATTO\n" + frase)
    controlla(rc == 2, "promessa vera bloccata ancora: " + frase, err)

# E682: voce nuova 🔴/🟠 (dalla C591) senza frase in atlante/atlante.json › lavoriFacili → difetto; con la frase, o vecchia, no.
VOCE = "| C700 | 🟠 **Nuova** cosa. | Claude | 🟠 |\n| C500 | 🔴 **Vecchia** cosa. | Claude | 🔴 |\n"
for facili, atteso in (({}, True), ({"C700": "frase"}, False), (None, False)):
    p = progetto(da_fare=VOCE)
    try:
        if facili is not None:
            os.makedirs(os.path.join(p, "atlante"))
            with open(os.path.join(p, "atlante", "atlante.json"), "w", encoding="utf-8") as fh:
                json.dump({"lavoriFacili": facili}, fh)
        r = lancia(p, "--controlla")
        controlla(("C700: manca la frase semplice" in r.stdout) == atteso and "C500: manca" not in r.stdout,
                  f"E682 lavoriFacili {facili}", r.stdout)
    finally:
        shutil.rmtree(p)

# C6 08-3 / 07-3: una frase segnata come stima o ipotesi è una previsione, non una promessa; la promessa vera nella stessa riga resta
for frase in ("Restano circa 20 punti fino alle 13:20, ne useremo una parte (stima).",
              "Stima: 5 punti l'uno, 60 in tutto; ci staranno.",
              "Ipotesi: la riga comparirà quando il turno si chiude."):
    rc, err = stop(frase)
    controlla(rc == 0, f"C6 08-3: stima o ipotesi non è una promessa ({frase[:40]})", err[-200:])
rc, err = stop("Il conto è una stima. Domani ti mando le foto del pannello.")
controlla(rc == 2, "C6 08-3: la promessa vera accanto a una stima resta una promessa", err[-200:])

# C19 T1 D3 (19/12): il blocco «💡 PARERE» (dalla sua riga al «───» dopo, o alla fine) è un parere, non promette niente.
# Regola sulla forma del messaggio, non sul senso; fuori dal blocco tutto come prima.
PROMESSA = "Domani vedrai il riquadro nuovo."
for nome, testo in (("PARERE in grassetto fino al «───»", f"✅ FATTO\n- Prove verdi.\n───\n💡 **PARERE**\n{PROMESSA}\n───\n👉 DA FARE TU\n1. Apri il link"),
                    ("PARERE senza grassetto, fino alla fine", f"✅ FATTO\n- Prove verdi.\n───\n💡 PARERE\n- Prima cosa.\n- {PROMESSA}"),
                    ("frase sulla stessa riga del PARERE", f"✅ FATTO\n- Prove verdi.\n───\n💡 **PARERE**: {PROMESSA}")):
    rc, err = stop(testo)
    controlla(rc == 0, f"D3: promessa dentro il {nome}: non ferma", err[-200:])
rc, err = stop(f"✅ FATTO\n- {PROMESSA}\n───\n💡 **PARERE**\nStrada sicura.")
controlla(rc == 2 and "riquadro nuovo" in err, "D3: la stessa frase nel blocco «✅ FATTO» ferma come prima", err[-200:])
rc, err = stop(f"✅ FATTO\n- Prove verdi.\n───\n💡 **PARERE**\nStrada sicura.\n───\n🔎 DA PROVARE\n{PROMESSA}")
controlla(rc == 2 and "riquadro nuovo" in err, "D3: PARERE chiuso dal «───», promessa dopo: ferma per quella", err[-200:])
rc, err = stop(f"💡 **PARERE**\nStasera pubblico la versione.\n───\n{PROMESSA}")
controlla(rc == 2 and "riquadro nuovo" in err and "pubblico" not in err, "D3: ferma per la frase fuori dal PARERE, non per quella dentro", err[-200:])

# C16: messaggi di Mario senza esito → una nota per il messaggio dopo, mai un fermo (neanche qui, con FORMA_FERMA)
p = progetto()
os.makedirs(os.path.join(p, "archivio", "messaggi-mario"))
os.makedirs(os.path.join(p, "docs", "richieste"))
with open(os.path.join(p, "archivio", "messaggi-mario", "2026-12.md"), "w", encoding="utf-8") as fh:
    fh.write("# Archivio\n\n## 2026-12-21 10:05 · 01PROVA00000\nvoglio il tasto verde in alto\n")
with open(os.path.join(p, "docs", "richieste", "inizio-01PROVA00000.txt"), "w", encoding="utf-8") as fh:
    fh.write("2026-12-21 10:00\n")
r = subprocess.run([sys.executable, "-I", HOOK], input=json.dumps({"last_assistant_message": "Prove verdi.", "stop_hook_active": False}),
                   capture_output=True, text=True, timeout=20, env={**os.environ, "CLAUDE_PROJECT_DIR": p, "CLAUDE_CODE_REMOTE_SESSION_ID": "cse_01PROVA00000"})
controlla(r.returncode == 0 and "1 messaggi di Mario senza un esito scritto" in r.stderr and "voglio il tasto verde" in r.stderr,
          "C16: messaggio senza esito: lo dice e non ferma", r.stderr[-300:])
controlla(sorted(os.listdir(os.path.join(p, "docs", "richieste"))) == ["inizio-01PROVA00000.txt"], "C16: lo Stop non scrive file")
shutil.rmtree(p)

# C21: l'ultimo commit toglie una promessa da Da fare, o la chiude in un elenco: --controlla lo dice (il commit lo rilancia)
VOCE = "| %s | **%s** 👁 Lo vedi: apri la pagina → in alto → il tasto · prova: foto | bassa |\n"
TESTA = "# Da fare\n\n| N. | Cosa | Priorità |\n|---|---|---|\n"


def dopo_il_commit(prima, poi, finite_prima, finite_poi, latino=()):
    """latino: in quali dei due commit (0 = prima, 1 = dopo) il Da fare è un vecchio file in Latin-1: «è» è il byte E8,
    che da solo non è UTF-8."""
    p = progetto(TESTA + prima, finite_prima)
    shutil.rmtree(os.path.join(p, ".git"))
    for giro, (fare, finite) in enumerate(((TESTA + prima, finite_prima), (TESTA + poi, finite_poi))):
        for rel, testo in (("DA-FARE.md", fare), ("DA-FARE-FATTE.md", finite)):
            if testo is not None:
                dati = testo.encode("utf-8")
                if giro in latino and rel == "DA-FARE.md":
                    dati = dati.replace("è".encode("utf-8"), b"\xe8")
                    assert b"\xe8" in dati, "il caso non ha il byte che vuole provare"
                with open(os.path.join(p, "docs", rel), "wb") as fh:
                    fh.write(dati)
        for cosa in (["init", "-q"] if not giro else ["status"], ["add", "-A"], ["-c", "user.name=p", "-c", "user.email=p@p.invalid", "-c", "commit.gpgsign=false",
                     "-c", "core.hooksPath=/dev/null", "commit", "-q", "--allow-empty", "-m", "x"]):
            subprocess.run(["git", "-C", p, *cosa], check=True, capture_output=True)
    r = lancia(p, "--controlla")
    shutil.rmtree(p)
    return r.returncode, r.stdout


UNO, DUE, F = VOCE % ("C410", "Il tasto nuovo della pagina"), VOCE % ("C411", "La foto grande in alto"), "# Fatte\n\n- 01/01 · C1 · vecchia 👁 Lo vedi: là\n"
SENZA, CON = "- C410 · **Il tasto nuovo della pagina** 👁 Lo vedi: là · ✅ fatta\n", "- C410 · **Il tasto nuovo** 👁 Visto da Claude: 23/12 · archivio/C4/a.png\n"
for nome, poi, finite, atteso in (
        ("niente tolto, le finite vecchie non contano", UNO + DUE, F, ""), ("tolta senza una riga", DUE, F, "C410: promessa tolta"),
        ("chiusa in un elenco senza prova", DUE, F + SENZA, "Il tasto nuovo"), ("chiusa in un elenco con la prova", DUE, F + CON, ""),
        ("numero cambiato, stessa promessa", DUE + UNO.replace("C410", "C499"), F, ""), ("prova con un commit a 7 cifre", DUE, F + CON.replace("archivio/C4/a.png", "commit a70bd30"), ""), ("altre voci chiuse in una riga sola", "", F + "- Chiuse insieme (sì di Mario): C410, C411\n", ""),
        ("C41 non è C410", "", F + "- Chiuse insieme: C41, C411\n", "C410: promessa tolta")):
    rc, out = dopo_il_commit(UNO + DUE, poi, F, finite)
    controlla(rc == (1 if atteso else 0) and atteso in out, f"C21: promesse nell'ultimo commit: {nome}", out)

# C24 F1: due commit fra un controllo e l'altro (nello stesso comando, o il secondo di un'altra chat): la promessa tolta dal
# primo non si perde. Il confronto parte dall'ultimo controllo in ordine, non dal commit prima.
def nel_tempo(*passi):
    """Un progetto in git, un passo alla volta: (Da fare, finite) = scrive e salva · «altro» = commit che non c'entra ·
    «disco», (Da fare, finite) = scrive senza salvare · «--controlla»/«--aperte» = lancia l'hook. → [(uscita, testo) di ogni --controlla]"""
    p, esiti = progetto(TESTA + UNO + DUE, F), []
    shutil.rmtree(os.path.join(p, ".git"))

    def salva():
        for cosa in (["add", "-A"], ["-c", "user.name=p", "-c", "user.email=p@p.invalid", "-c", "commit.gpgsign=false",
                     "-c", "core.hooksPath=/dev/null", "commit", "-q", "--allow-empty", "-m", "x"]):
            subprocess.run(["git", "-C", p, *cosa], check=True, capture_output=True)
    try:
        subprocess.run(["git", "init", "-q", p], check=True, capture_output=True)
        salva()
        salva()
        for passo in passi:
            if passo in ("--controlla", "--aperte"):
                r = lancia(p, passo)
                esiti += [(r.returncode, r.stdout)] if passo == "--controlla" else []
                continue
            if passo == "segno di un altro ramo":
                with open(os.path.join(p, ".git", "promesse-controllate"), "w", encoding="utf-8") as fh:
                    fh.write("a" * 40 + "\n")
                continue
            if passo != "altro":
                for rel, testo in zip(("DA-FARE.md", "DA-FARE-FATTE.md"), (TESTA + passo[-2], passo[-1])):
                    with open(os.path.join(p, "docs", rel), "w", encoding="utf-8") as fh:
                        fh.write(testo)
            if passo[0] != "disco":
                salva()
        return esiti
    finally:
        shutil.rmtree(p)


TOLTA, PERSA, ORDINE = (DUE, F), (1, "C410: promessa tolta"), (0, "in ordine")
for nome, passi, attesi in (
        ("tolta, poi un altro commit: si dice lo stesso", ("--controlla", TOLTA, "altro", "--controlla"), (ORDINE, PERSA)),
        ("contenitore nuovo: basta l'avvio (--aperte)", ("--aperte", TOLTA, "altro", "--controlla"), (PERSA,)),
        ("torna finché non è a posto", ("--controlla", TOLTA, "--controlla", "altro", "--controlla"), (ORDINE, PERSA, PERSA)),
        ("rimessa: in ordine", ("--controlla", TOLTA, "--controlla", (UNO + DUE, F), "altro", "--controlla"), (ORDINE, PERSA, ORDINE)),
        ("chiusa davvero, poi altri commit: nessun falso rosso",
         ("--controlla", (DUE, F + CON), "altro", "--controlla", "altro", "--controlla"), (ORDINE, ORDINE, ORDINE)),
        ("chiusa davvero, poi le finite vecchie spostate altrove: nessun falso rosso",
         ("--controlla", (DUE, F + CON), "--controlla", (DUE, "# Fatte\n"), "--controlla"), (ORDINE, ORDINE, ORDINE)),
        ("rimessa solo sul disco: il punto fermo non passa oltre il commit che l'ha tolta",
         ("--controlla", TOLTA, ("disco", UNO + DUE, F), "--controlla", ("disco", DUE, F), "altro", "--controlla"), (ORDINE, ORDINE, PERSA)),
        ("segno di un altro ramo: si torna al commit prima", ("segno di un altro ramo", TOLTA, "--controlla"), (PERSA,))):
    esiti = nel_tempo(*passi)
    controlla(len(esiti) == len(attesi) and all(rc == a and testo in out for (rc, out), (a, testo) in zip(esiti, attesi)),
              f"F1: punto fermo: {nome}", esiti)

# C24 D8 (provato nel Kit 125 non ancora uscito: «--controlla» zitto e uscita 0): un byte non UTF-8 nel Da fare, di adesso
# o di prima dell'ultimo commit, non spegne il controllo.
CAFFE = VOCE % ("C412", "Il caffè in camera")
for nome, poi, latino, rc_atteso, atteso in (
        ("nel Da fare di prima: la promessa tolta si dice lo stesso", CAFFE, (0,), 1, "C410: promessa tolta"),
        ("in tutti e due: la promessa tolta si dice lo stesso", CAFFE, (0, 1), 1, "C410: promessa tolta"),
        ("nel Da fare di adesso, niente tolto: «in ordine» detto davvero", UNO + CAFFE, (1,), 0, "in ordine (2 voci"),
        ("in tutti e due, niente tolto: nessuna promessa «tolta» per il solo byte", UNO + CAFFE, (0, 1), 0, "in ordine (2 voci")):
    rc, out = dopo_il_commit(UNO + CAFFE, poi, F, F, latino=latino)
    controlla(rc == rc_atteso and atteso in out, f"D8: byte non UTF-8 {nome}", f"esce {rc} · {out!r}")


def col_guasto(dentro, *argomenti, entrata=""):
    """Una copia dell'hook con un guasto finto nella funzione `dentro`: (uscita, stderr)."""
    with open(HOOK, encoding="utf-8") as fh:
        testo = fh.read()
    rotto = testo.replace(f"def {dentro}:\n", f"def {dentro}:\n    raise RuntimeError('guasto finto')\n", 1)
    assert rotto != testo, f"non trovo «def {dentro}:» nell'hook"
    p = progetto()
    copia = os.path.join(p, "promesse.py")
    with open(copia, "w", encoding="utf-8") as fh:
        fh.write(rotto)
    shutil.copy(os.path.join(os.path.dirname(HOOK), "messaggio.py"), p)  # Kit 146: il lettore del messaggio sta accanto all'hook
    try:
        r = subprocess.run([sys.executable, "-I", copia, *argomenti], input=entrata, capture_output=True, text=True,
                           env={**os.environ, "CLAUDE_PROJECT_DIR": p}, timeout=20)
        with open(os.path.join(p, ".git", "hook-guasti.log"), encoding="utf-8") as fh:
            scritto = fh.read()
        return r.returncode, r.stderr, scritto
    finally:
        shutil.rmtree(p)


# Un guasto del controllo chiesto a mano si dice (uscita 3, mai 0 né 1); da hook non ferma la chat; resta scritto in tutti e due.
rc, err, scritto = col_guasto("perse(progetto)", "--controlla")
controlla(rc == 3 and "controllo non riuscito" in err and "guasto finto" in err and "guasto finto" in scritto,
          "D8: guasto con --controlla: detto, uscita 3", f"esce {rc} · {err!r} · {scritto!r}")
rc, err, scritto = col_guasto("aperte(progetto)", "--aperte")
controlla(rc == 3 and "controllo non riuscito" in err, "D8: guasto con --aperte: detto, uscita 3", f"esce {rc} · {err!r}")
rc, err, scritto = col_guasto("stop(dati)", entrata=json.dumps({"last_assistant_message": "Caricherò l'inventario.", "stop_hook_active": False}))
controlla(rc == 0 and not err and "guasto finto" in scritto, "D8: guasto da hook: la chat non si ferma, il guasto resta scritto",
          f"esce {rc} · {err!r} · {scritto!r}")

print(f"test-promesse: {ok_n} controlli ok")
