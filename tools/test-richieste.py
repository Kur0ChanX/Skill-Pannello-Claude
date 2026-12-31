#!/usr/bin/env python3
# Prova di tools/richieste.py (C16): ogni messaggio di Mario ha un esito, ogni «fatta» una prova che si ritrova.
# Progetto finto in una cartella temporanea. Uso: python3 -I tools/test-richieste.py
import importlib.util
import os, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
T = tempfile.mkdtemp(prefix="richieste-")
P = os.path.join(T, "p")
IO, ALTRA = "01AAAAAAAAAA", "01BBBBBBBBBB"
n = [0]


def controlla(cond, nome, extra=""):
    n[0] += 1
    if not cond:
        print("FALLITA:", nome, "·", str(extra)[:500])
        shutil.rmtree(T, ignore_errors=True)
        sys.exit(1)


def git(*cosa, data=None):
    amb = dict(os.environ, **({"GIT_AUTHOR_DATE": data, "GIT_COMMITTER_DATE": data} if data else {}))
    r = subprocess.run(["git", "-C", P, "-c", "user.name=p", "-c", "user.email=p@p.invalid", "-c", "commit.gpgsign=false",
                        "-c", "core.hooksPath=/dev/null", *cosa], capture_output=True, text=True, env=amb)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def scrivi(rel, testo):
    p = os.path.join(P, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(testo)


def r(*cosa, chi=IO, ora="2026-12-21 22:00", entrata=None):
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=P, CLAUDE_CODE_REMOTE_SESSION_ID="cse_" + chi + "xyz", RICHIESTE_ADESSO=ora)
    x = subprocess.run([sys.executable, "-I", os.path.join(QUI, "richieste.py"), *cosa], capture_output=True, text=True, env=amb, input=entrata)
    assert "Traceback" not in x.stderr, x.stderr
    return x.returncode, x.stdout.strip()


os.makedirs(P)
subprocess.run(["git", "init", "-q", "-b", "lavoro", P], check=True)
controlla(r("mancano") == (0, "") and r("conto")[1].endswith(": 0") and r("verifica")[0] == 0,
          "9 · progetto senza archivio: muto")

lungo = "vorrei " + "una cosa e poi un'altra " * 12
MESSAGGI = [("2026-12-19 09:00", IO, "messaggio di prima dell'inizio, non dovuto"),
            ("2026-12-21 10:00", IO, "1"), ("2026-12-21 10:01", IO, "Ok, 21"),
            ("2026-12-21 10:02", IO, "ok ma aggiungi il tasto"),
            ("2026-12-21 10:03", IO, "il pulsante deve essere blu"),
            ("2026-12-21 10:04", IO, lungo),
            ("2026-12-21 10:05", IO, "lascia perdere il pulsante blu"),
            ("2026-12-21 10:06", IO, "🎙️ chiamata a voce: niente"),
            ("2026-12-21 10:07", IO + " (girato alla Dov'è)", "roba di un'altra chat"),
            ("2026-12-21 10:08", IO + " (girato dalla Dov'è)", "RICHIESTA DI MARIO 21/12 10:00: metti il logo"),
            ("2026-12-21 10:09", ALTRA, "la foto va più grande"),
            ("2026-12-21 10:10", IO, "stesso minuto primo messaggio"), ("2026-12-21 10:10", IO, "stesso minuto secondo messaggio"),
            ("2026-12-21 10:11", IO, "questa nessuno l'ha ancora guardata")]
scrivi("archivio/messaggi-mario/2026-12.md", "# Archivio\n" + "".join(f"\n## {q} · {s}\n{t}\n> Rispondeva a: niente\n" for q, s, t in MESSAGGI))
scrivi("docs/DA-FARE.md", "# Da fare\n")
scrivi("app.md", "Il tasto **nuovo** c'è già da prima.\nLa frase vecchia resta qui.\n")
git("add", "-A")
git("commit", "-q", "-m", "inizio", data="2026-12-20T10:00:00+01:00")
controlla(r("conto")[1].endswith(": 0") and not os.path.isdir(os.path.join(P, "docs", "richieste")), "conto e verifica non scrivono niente")
controlla("10:02" in r("mancano")[1] and "19/12" not in r("mancano")[1], "parte da solo, dalle ultime 24 ore: il passato è un giro a parte")
r("mancano", chi=ALTRA)
controlla(os.listdir(os.path.join(P, "docs", "richieste")) == [f"inizio-{IO}.txt"], "la data d'inizio la scrive una chat sola")

c, u = r("riga", "21/12 10:02", "niente", "aggiungi il tasto")
controlla(c == 1 and "motivo" in u, "2 · «niente» senza motivo: rifiutato", u)
m = r("mancano")[1]
controlla("21/12 10:00 ·" not in m and "21/12 10:01 ·" not in m and "10:02 · senza esito · «ok ma aggiungi il tasto»" in m, "1 · «1» e «Ok, 21» saltati, «ok ma…» no", m)
controlla("19/12" not in m and "10:06" not in m and "10:07" not in m and "10:08" in m, "9, 10 · prima dell'inizio, voce e girati no; RICHIESTA DI MARIO sì", m)
controlla(m.count("10:10") == 1 and "10:09" not in m, "due messaggi nello stesso minuto: una voce; il messaggio dell'altra chat, fresco, no", m)
controlla("10:09 (chat " + ALTRA in r("mancano", ora="2026-12-22 11:30")[1], "8 · dopo 24 ore lo vede chiunque")

c, u = r("riga", "21/12 10:04", "fatta", "una cosa e poi un'altra", "app.md «Il tasto nuovo»")
controlla(c == 1 and "1/N" in u, "3 · messaggio lungo senza n/N: rifiutato", u)
c, u = r("riga", "21/12 10:04", "1/3", "niente", "una cosa", "domanda, risposto")
controlla(c == 0 and "10:04 · 1 esiti su 3" in r("mancano")[1], "3 · 1 esito su 3: manca ancora", u)

c, u = r("riga", "21/12 10:02", "fatta", "aggiungi il tasto", "app.md «testo che non esiste»")
controlla(c == 1 and "non trovo" in u, "4 · prova inesistente: rifiutata", u)
c, u = r("riga", "21/12 10:02", "fatta", "aggiungi il tasto", "app.md «c'è già da prima»")
controlla(c == 1 and "già prima" in u, "4 · testo nato prima del messaggio: «c'era»", u)
controlla(r("riga", "21/12 10:02", "c'era", "aggiungi il tasto", "app.md «Il tasto nuovo c'è»")[0] == 0, "4 · «c'era» accettata, senza badare ai grassetti")
c, u = r("riga", "21/12 10:03", "fatta", "pulsante blu", "app.md senza «frase vecchia resta»")
controlla(c == 1 and "c'è ancora" in u, "5 · frase vecchia ancora nel file: rifiutata", u)
scrivi("app.md", "Il tasto nuovo c'è\ngià da prima.\nPulsante blu acceso adesso.\n")
c, u = r("riga", "21/12 10:03", "fatta", "pulsante blu", "app.md «Pulsante blu acceso» + app.md senza «frase vecchia resta»")
controlla(c == 0, "fatta: testo nuovo e frase vecchia tolta", u)
controlla(r("verifica")[0] == 0, "6 · stesso testo con a capo diverso: regge")
git("add", "-A")
git("commit", "-q", "-m", "blu", data="2026-12-21T12:00:00+01:00")
sha = git("rev-parse", "HEAD")
c, u = r("riga", "21/12 10:10", "fatta", "stesso minuto", "commit " + sha[:10])
controlla(c == 1 and "2 messaggi" in u and "1/2" in u, "due messaggi nello stesso minuto, un esito solo: rifiutato", u)
r("riga", "21/12 10:10", "2/2", "niente", "secondo messaggio", "prova del test")
controlla("10:10 · 1 esiti su 2" in r("mancano")[1], "… chiuso uno, l'altro manca ancora", r("mancano")[1])
c, u = r("riga", "21/12 10:10", "1/2", "fatta", "stesso minuto", "commit " + sha[:10])
controlla(c == 0, "prova con un commit del ramo", u)
scrivi("app.md", "Il tasto nuovo c'è già da prima.\n")
c, u = r("verifica")
controlla(c == 1 and "«pulsante blu»" in u, "6 · fatta e poi rotta: verifica la vede", u)
controlla("1. 21/12 · «pulsante blu» · da rifare" in r("conto")[1], "… e Mario la rivede in testa alla coda", r("conto")[1])

c, u = r("riga", "21/12 10:08", "coda", "metti il logo")
controlla(c == 1 and "DA-FARE" in u, "7 · in coda senza la voce in Da fare: rifiutata", u)
scrivi("docs/DA-FARE.md", "# Da fare\n- 21/12 10:08 · logo in alto\n")
controlla(r("riga", "21/12 10:08", "coda", "metti il logo")[0] == 0 and "· «metti il logo» · in coda" in r("conto")[1], "7 · con la voce: in coda e nel piano")
scrivi("docs/DA-FARE.md", "# Da fare\n")
controlla(r("verifica")[0] == 1, "7 · la voce sparisce da Da fare: verifica la segnala")
c, u = r("riga", "21/12 10:03", "ritirata", "pulsante blu", "21/12 23:59")
controlla(c == 1, "11 · ritirata da un messaggio che non c'è: rifiutata", u)
controlla(r("riga", "21/12 10:03", "ritirata", "pulsante blu", "21/12 10:05")[0] == 0 and "pulsante" not in r("conto")[1], "11 · ritirata: esce dal piano")
controlla(r("riga", "21/12 10:05", "passata", "lascia il pulsante", "Main")[0] == 1, "passata senza la sessione: rifiutata")

scrivi("docs/DA-FARE.md", "# Da fare\n- 21/12 10:09 · foto grande\n- 21/12 10:08 · logo\n")
controlla(r("riga", "21/12 10:09", "coda", "foto più grande", chi=ALTRA)[0] == 0, "l'altra chat scrive nel suo file")
controlla(" · v" not in open(os.path.join(P, "docs", "richieste", f"2026-12-{ALTRA}.md"), encoding="utf-8").read(),
          "C24-y: le righe di altri messaggi nel mio file non contano come versioni della sua")
nomi = sorted(os.listdir(os.path.join(P, "docs", "richieste")))
controlla(nomi == [f"2026-12-{IO}.md", f"2026-12-{ALTRA}.md", f"inizio-{IO}.txt"], "8 · un file per chat", nomi)
controlla(r("riga", "21/12 10:09", "niente", "foto più grande", "provata, va bene", ora="2026-12-22 11:30")[0] == 0
          and "foto" not in r("conto")[1], "chiusa da un'altra chat: chiusa")
controlla(" · v2" in open(os.path.join(P, "docs", "richieste", f"2026-12-{IO}.md"), encoding="utf-8").read(), "la riga di un'altra chat: versione 2, nel mio file")
r("riga", "21/12 10:09", "coda", "foto più grande", chi=ALTRA)
controlla("foto più grande" in r("conto")[1], "riaperta dall'altra chat dopo (v3): vale l'ultima", r("conto")[1])
r("riga", "21/12 10:09", "niente", "foto più grande", "provata, va bene", ora="2026-12-22 11:30")
controlla("foto più grande" not in r("conto")[1], "… e richiusa (v4)")
controlla(any("10:02" in x for x in r("campione")[1].splitlines()[:3]), "campione: prima «niente», «c'era» e i lunghi", r("campione")[1])

# Mario 22/12 00:26 e 00:30: ogni richiesta resta in sospeso finché non è fatta (in coda, a metà, in attesa di lui), in una
# coda con le priorità; «tu che te le spunti quando hai fatto, ti recuperi quelle che ancora non hai fatto»
scrivi("docs/DA-FARE.md", "# Da fare\n- 21/12 10:08 · logo\n- 21/12 10:05 · resto del pulsante\n- 21/12 10:04 · le altre due\n- 19/12 09:00 · vecchia\n## 0. Aspetta Mario\n- 21/12 · 📮 B381 · il colore\n")
c, u = r("riga", "21/12 10:05", "metà", "lascia perdere il pulsante")
controlla(c == 1 and "prova della parte fatta" in u, "a metà senza la prova della parte fatta: rifiutata", u)
controlla(r("riga", "21/12 10:05", "metà", "lascia perdere il pulsante", "app.md «Il tasto nuovo»")[0] == 0, "a metà: prova della parte fatta, il resto in Da fare")
c, u = r("riga", "21/12 10:04", "2/3", "aspetta", "un'altra cosa")
controlla(c == 1 and "aspetti da Mario" in u, "in attesa senza dire di cosa: rifiutata", u)
c, u = r("righe", entrata="21/12 10:04 | 2/3 | aspetta | un'altra cosa | B381\n# commento\n21/12 10:04 | 3/3 | coda | la terza cosa | p3 | col colore blu\n"
                          "21/12 10:04 | 9/3 | coda | sbagliata\n19/12 09:00 | coda | quella vecchia | p1\n")
controlla(c == 1 and "3 scritte · 1 rifiutate" in u and "9/3" in u, "tante righe insieme: scritte le buone, detta la sbagliata", u)
p = r("piano")[1].splitlines()
controlla(p[0] == "📋 Piano di lavoro: 5 aperte (1 a metà · 3 in coda · 1 in attesa di te)", "piano: quante e in che stato", p[0])
controlla(p[1:6] == ["1. 19/12 · «quella vecchia» · in coda · urgente", "2. 21/12 · «lascia perdere il pulsante» · a metà",
                     "3. 21/12 · «metti il logo» · in coda", "4. 21/12 · «la terza cosa» · in coda · dopo",
                     "5. 21/12 · «un'altra cosa» · in attesa di te: B381"],
          "coda: urgente, poi a metà prima del nuovo, poi le vecchie, «dopo», e in fondo quelle che aspettano Mario", p[1:6])
controlla(p[6].startswith("✅ Chiuse: 1 fatte · 1 c'erano già · 1 ritirate da te · 3 domande e saluti") and "ancora da guardare: 1" in p[7] and p[8] == "🧭 Giro del passato: manca carte e app", "piano: le chiuse in una riga, i messaggi da guardare", p[6:])
controlla(r("verifica")[0] == 0 and r("conto")[1].splitlines()[1:] == p[1:6], "il blocco di fine messaggio è la stessa coda")
c, u = r("riga", "21/12 10:11", "unita", "questa nessuno l'ha guardata", "21/12 23:59")
controlla(c == 1 and "unirla" in u, "unita a un messaggio senza righe: rifiutata", u)
controlla(r("riga", "21/12 10:11", "unita", "questa nessuno l'ha guardata", "21/12 10:08")[0] == 0, "stessa richiesta di un altro messaggio: unita")
p = r("piano")[1].splitlines()
controlla(p[0].startswith("📋 Piano di lavoro: 5 aperte") and "1 unite a un'altra" in p[6] and len(p) == 8, "unita: Mario la legge una volta sola, e non resta da guardare", p)
controlla(r("riga", "21/12 10:08", "unita", "metti il logo", "21/12 10:11")[0] == 1, "mai unita a un'altra unita")
r("giro", "carte", "10 voci")
controlla(r("piano")[1].endswith("🧭 Giro del passato: manca app") and r("giro", "app", "nessuna app")[1].endswith("finito")
          and "🧭" not in r("piano")[1], "giro del passato: carte e app, poi la riga sparisce")
scrivi(".git/ti-devo-visto.json", '{"testo": "📋 Piano di lavoro: 2 aperte\\n1. 21/12 · «metti il logo» · in coda\\n2. 21/12 · «la terza cosa» · in coda · dopo"}')
c, u = r("prima", "2")
controlla(c == 0 and "«la terza cosa»" in u, "«prima la 2»: la 2 del blocco che Mario ha letto, non della coda di adesso", u)
controlla(r("conto")[1].splitlines()[1] == "1. 21/12 · «la terza cosa» · in coda · prima, come hai detto", "… e passa in testa a tutto", r("conto")[1])
terza = [x for x in open(os.path.join(P, "docs", "richieste", f"2026-12-{IO}.md"), encoding="utf-8").read().splitlines() if "«la terza cosa»" in x]
controlla(len(terza) == 1 and "p0" in terza[0] and "col colore blu" in terza[0], "C24-y: … e tiene il suo dettaglio", terza)
controlla(r("prima", "9")[0] == 1, "«prima la 9» che non c'è: lo dice")
c, u = r("prima", "4")
controlla(c == 0 and "logo" in u, "numero oltre il blocco letto: la coda di adesso (piano intero)", u)
scrivi("app.md", "Tutto cambiato.\n")
controlla("1. 21/12 · «lascia perdere il pulsante» · a metà" not in r("conto")[1] and r("verifica")[0] == 1, "la parte fatta si rompe: verifica lo dice")
# --- la prossima da fare da solo (Mario 22/12 01:42) e le voci ferme perché ne aspettano un'altra ---
scrivi("docs/DA-FARE.md", "- logo. 📋 20/12 09:01\n- colori. 📋 20/12 09:02\n- font. 📋 20/12 09:03\n- scelta. 📋 20/12 09:04\n- altra. 📋 20/12 09:05\n## 0. Aspetta Mario\n- 20/12 · 📮 B12 · la scelta\n")
scrivi("archivio/messaggi-mario/2026-12.md", "# Archivio\n" + "".join(
    f"\n## 2026-12-20 09:0{i} · {s}\nmessaggio {i}\n> Rispondeva a: niente\n" for i, s in ((1, IO), (2, IO), (3, IO), (4, IO), (5, ALTRA))))
shutil.rmtree(os.path.join(P, "docs", "richieste"))
controlla(r("prossima") == (0, ""), "piano vuoto: nessuna prossima")
controlla(r("righe", entrata="20/12 09:01 | coda | metti il logo | p1\n20/12 09:02 | coda | cambia i colori\n20/12 09:04 | aspetta | la scelta | p1 B12\n")[0] == 0, "tre voci scritte")
controlla(r("riga", "20/12 09:05", "coda", "voce di un'altra chat", "p1", chi=ALTRA)[0] == 0, "una voce di un'altra chat")
cod, usc = r("riga", "20/12 09:05", "niente", "voce di un'altra chat", "p1 domanda sua", chi=ALTRA)
scritte = [x for b, _, ff in os.walk(P) for f in ff if b.endswith("richieste") for x in open(os.path.join(b, f), encoding="utf-8").read().splitlines() if "voce di un'altra chat" in x]
controlla(cod == 0 and scritte and scritte[-1].endswith("» · domanda sua"), "«p1» in una chiusa: si ignora (3 rifiuti il 30/12)", (cod, usc, scritte))
r("riga", "20/12 09:05", "coda", "voce di un'altra chat", "p1", chi=ALTRA)
controlla(r("prossima") == (0, "20/12 · «metti il logo» · in coda"), "la prossima: la prima libera di QUESTA chat", r("prossima"))
c, u = r("riga", "20/12 09:01", "dopo", "metti il logo", "p1", "20/12 09:02")
controlla(c == 0 and r("prossima")[1] == "20/12 · «cambia i colori» · in coda", "ferma finché l'altra è aperta: si salta", (u, r("prossima")))
b = r("conto")[1]
controlla("1 ferme" in b and "«metti il logo» · aspetta un'altra: «cambia i colori»" in b, "nel blocco Mario legge quale aspetta", b)
CATENE = "# Chi fa cosa\n## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n|---|---|---|---|---|---|\n| Main | libri | 📗 | r2 | %s | — |\n"
scrivi("docs/CHI-FA-COSA.md", CATENE % f"session_{ALTRA}xyz")
controlla(r("prossima", chi=ALTRA)[1] == "20/12 · «voce di un'altra chat» · in coda", "chat di un'altra catena: solo le sue voci", r("prossima", chi=ALTRA))
scrivi("docs/CHI-FA-COSA.md", CATENE % f"session_{IO}xyz, prima session_{ALTRA}xyz")
controlla(r("prossima")[1] == "20/12 · «voce di un'altra chat» · in coda", "chat morta: la nuova della stessa catena prende le sue voci", r("prossima"))
with open(os.path.join(P, "archivio", "messaggi-mario", "2026-12.md"), "a", encoding="utf-8") as f:
    f.write(f"\n## 2026-12-21 21:50 · {ALTRA}\nultima richiesta mai guardata\n")
controlla("21:50" in r("mancano")[1], "chat morta: i suoi messaggi mai guardati li vede subito la nuova, non dopo 24 ore", r("mancano")[1])
controlla(r("prossima", chi=ALTRA) == (0, ""), "… e la vecchia, se torna, non fa lo stesso lavoro due volte", r("prossima", chi=ALTRA))
os.remove(os.path.join(P, "docs", "CHI-FA-COSA.md"))
controlla(r("riga", "20/12 09:02", "dopo", "cambia i colori", "20/12 09:01")[0] == 1, "due voci che si aspettano a vicenda: rifiutata")
controlla(r("riga", "20/12 09:02", "dopo", "cambia i colori", "20/12 23:59")[0] == 1, "aspetta una voce che non c'è: rifiutata")
scrivi("docs/richieste/2026-12-" + IO + ".md", open(os.path.join(P, "docs", "richieste", f"2026-12-{IO}.md"), encoding="utf-8").read() + f"2026-12-20 09:02 · {IO} · 1/1 · niente · «cambia i colori» · non serve più · v9\n")
controlla(r("prossima")[1] == "20/12 · «metti il logo» · in coda", "chiusa l'altra, la voce torna libera da sola", r("prossima"))


# --- E-riprende (Mario 26/12 15:38: «inizi una cosa, te ne dico un'altra e quella vecchia la lasci ferma»): il kit unico era
# «aspetta B499», Mario aveva risposto alle 11:23 e la voce dormiva ancora. Dorme solo ciò che ha qualcosa che lo sveglia.
AF = "- logo. 📋 20/12 09:01\n- colori. 📋 20/12 09:02\n- font. 📋 20/12 09:03\n- scelta. 📋 20/12 09:04\n- altra. 📋 20/12 09:05\n## 0. Aspetta Mario\n%s## Lavori\n- dopo la B12 si fa il resto\n"
CHAT = "session_01CCCCCCCCCC"
shutil.rmtree(os.path.join(P, "docs", "richieste"))
scrivi("docs/DA-FARE.md", AF % "- 20/12 · 📮 B12 · la scelta (era con la B13)\n")
controlla(r("riga", "20/12 09:04", "aspetta", "la scelta", "p1 B12, poi il resto")[0] == 0 and r("prossima") == (0, ""), "domanda aperta: la voce dorme", r("prossima"))
scrivi("docs/DA-FARE.md", AF % "- 20/12 · 📮 RC12 · la scelta (era con la B13)\n")
controlla(r("prossima") == (0, ""), "Kit 144: la B12 aperta adesso si chiama RC12: chi l'aspettava dorme ancora", r("prossima"))
scrivi("docs/DA-FARE.md", AF % "- 21/12 · 📮 B14 · un'altra cosa, nata dalla B12\n")
controlla(r("prossima") == (0, "20/12 · «la scelta» · a metà: B12 ha già la risposta"), "Mario ha risposto (via la riga 📮): il lavoro si sveglia da solo", r("prossima"))
controlla("1. 20/12 · «la scelta» · a metà: B12 ha già la risposta · urgente" in r("conto")[1] and "in attesa di te" not in r("conto")[1], "… e a Mario non risulta più in attesa di lui", r("conto")[1])
for falsa in ("B12", "un suo messaggio in chat", "permesso nella chat Alfa"):
    c, u = r("riga", "20/12 09:01", "aspetta", "metti il logo", falsa)
    controlla(c == 1 and "nessuno la sveglia" in u, f"si scrive solo con una sveglia vera: «{falsa}» rifiutata", u)
controlla(r("riga", "20/12 09:01", "aspetta", "metti il logo", f"p1 chat Alfa {CHAT}: il permesso")[0] == 0, "aspetta un'altra chat: si scrive col suo indirizzo")
b = r("conto", ora="2026-12-22 00:59")[1]
controlla("1 in attesa di un'altra chat" in b and "«metti il logo» · in attesa di un'altra chat: chat Alfa" in b and CHAT not in b, "Mario legge che aspetta una chat, non lui", b)
controlla("metti il logo" in r("prossima", ora="2026-12-22 01:01")[1] and "riguarda" in r("prossima", ora="2026-12-22 01:01")[1], "dopo 3 ore torna in cima: va riguardata", r("prossima", ora="2026-12-22 01:01"))
controlla(r("riga", "20/12 09:01", "aspetta", "metti il logo", f"p1 chat Alfa {CHAT}: il permesso", ora="2026-12-22 01:02")[0] == 0
          and "metti il logo" not in r("prossima", ora="2026-12-22 03:00")[1], "riguardata: altre 3 ore")
f = open(os.path.join(P, "docs", "richieste", f"2026-12-{IO}.md"), encoding="utf-8").read()
controlla(f.count(" · vista ") == 1 and " · vista 2026-12-22 01:02" in f, "l'ora la mette il programma, una sola", f)
# Kit 148 (RVC, 29/12: un pezzo fermo 5 giorni, due chat si rimandavano a vicenda ogni 3 ore): chi è aspettato lo vede subito fra le cose sue
def aspetta_l_altra(chi, altra, ora):
    return r("riga", "20/12 09:03", "aspetta", "il font", f"p1 chat Beta session_{altra}xyz", chi=chi, ora=ora)


controlla(aspetta_l_altra(IO, ALTRA, "2026-12-22 01:03")[0] == 0 and "il font" not in r("prossima", ora="2026-12-22 01:04")[1], "aspetto un'altra chat: da me dorme")
u = r("prossima", chi=ALTRA, ora="2026-12-22 01:04")[1]
controlla("«il font» · a metà: ti aspetta" in u and IO in u, "… e l'altra chat la trova subito fra le cose da fare", u)
b = r("conto", ora="2026-12-22 01:04")[1]
controlla(b.count("«il font»") == 1 and "«il font» · in attesa di un'altra chat" in b, "a Mario resta una voce sola", b)
c, u = aspetta_l_altra(ALTRA, IO, "2026-12-22 01:05")
controlla(c == 1 and "aspetta proprio te" in u, "due chat non possono aspettarsi a vicenda", u)
controlla(r("riga", "20/12 09:03", "aspetta", "il font", "fino al 03/01", chi=ALTRA, ora="2026-12-22 01:06")[0] == 0 and "il font" not in r("prossima", chi=ALTRA, ora="2026-12-22 01:07")[1]
          and "il font" not in r("prossima", ora="2026-12-23 01:07")[1], "presa dall'altra con una sua riga: non è più in lista due volte")
os.remove(os.path.join(P, "docs", "richieste", f"2026-12-{ALTRA}.md"))
controlla(r("riga", "20/12 09:02", "aspetta", "cambia i colori", "la pagella, fino al 28/12")[0] == 0 and "cambia i colori" not in r("prossima", ora="2026-12-27 23:59")[1]
          and "1 con una data" in r("conto")[1], "con una data dorme fino a quel giorno", r("conto")[1])
controlla("«cambia i colori» · a metà: è arrivato il 28/12" in r("conto", ora="2026-12-28 00:01")[1], "… e quel giorno si sveglia", r("conto", ora="2026-12-28 00:01")[1])
controlla(r("riga", "20/12 09:03", "aspetta", "il font", "fino al 03/01")[0] == 0 and "«il font» · con una data" in r("conto", ora="2026-12-31 10:00")[1]
          and "«il font» · a metà" in r("conto", ora="2027-01-03 00:01")[1], "data dell'anno dopo")
scrivi(f"docs/richieste/2026-12-{IO}.md", f"2026-12-20 09:04 · {IO} · 1/1 · aspetta · «la scelta» · p2 · il suo parere sulla pagina\n")
controlla("a metà: nessuno la sveglia" in r("prossima")[1], "riga vecchia senza sveglia: torna in cima, si riscrive una volta", r("prossima"))
scrivi(f"docs/richieste/2026-12-{IO}.md", f"2026-12-20 09:03 · {IO} · 1/1 · aspetta · «il font» · p2 · il suo parere\n2026-12-20 09:04 · {IO} · 1/1 · aspetta · «la scelta» · p2 · B12\n")
controlla("«la scelta» · a metà: B12" in r("prossima")[1], "prima quella a cui Mario ha già risposto, anche se è più nuova", r("prossima"))
scrivi(f"docs/richieste/2026-12-{IO}.md", f"2026-12-20 09:04 · {IO} · 1/1 · aspetta · «la scelta» · p2 · B12\n")
scrivi("docs/DA-FARE.md", "- scelta. 📋 20/12 09:04\n")
controlla(r("prossima") == (0, "") and "in attesa di te: B12" in r("conto")[1], "progetto senza «Aspetta Mario»: non si giudica", r("conto")[1])


def comandi_git():
    """Quanti comandi git servono per sapere la prossima voce (il «da solo» lo chiede a ogni turno, con 10 secondi di tempo)."""
    traccia = os.path.join(T, "traccia")
    os.environ["GIT_TRACE2_EVENT"] = traccia
    r("prossima")
    del os.environ["GIT_TRACE2_EVENT"]
    if not os.path.isfile(traccia):
        return 0  # nessuna prova con un commit: git non parte
    with open(traccia, encoding="utf-8") as f:
        quanti = f.read().count('"event":"start"')
    os.remove(traccia)
    return quanti


with open(os.path.join(P, "docs", "richieste", f"2026-12-{IO}.md"), "a", encoding="utf-8") as f:
    f.writelines(f"2026-12-20 08:{x} · {IO} · 1/1 · fatta · «cosa {x}» · prova: commit {sha}\n" for x in range(10, 40))
quanti = comandi_git()
controlla(0 < quanti < 5, "30 prove con un commit non vogliono 60 comandi: il tempo non cresce coi mesi", quanti)
# C24 F1i (23/12, dai fatti veri del 22/12: 2 foto su 3 arrivate un minuto dopo il messaggio scritto): una foto mandata
# senza parole vicino a un messaggio scritto della stessa chat è il suo allegato, non un messaggio in più da chiudere a mano
FOTO = "(foto o file senza parole)"
with open(os.path.join(P, "archivio", "messaggi-mario", "2026-12.md"), "a", encoding="utf-8") as f:
    f.write("".join(f"\n## {q} · {s}\n{x}\n" for q, s, x in (
        ("2026-12-22 08:00", IO, "metti la foto nuova in alto"), ("2026-12-22 08:01", IO, FOTO),
        ("2026-12-22 08:20", IO, FOTO),
        ("2026-12-22 08:30", IO, "guarda questa schermata"), ("2026-12-22 08:30", IO, FOTO),
        ("2026-12-22 08:40", IO, FOTO), ("2026-12-22 08:42", IO, "ecco, la foto di prima è il bordo"),
        ("2026-12-22 08:50", ALTRA, "la foto va più grande ancora"), ("2026-12-22 08:51", IO, FOTO),
        ("2026-12-22 09:00", IO, "ok"), ("2026-12-22 09:01", IO, FOTO))))
m = r("mancano", ora="2026-12-22 12:00")[1]
controlla("08:00" in m and "08:42" in m and "08:30" in m, "i messaggi scritti restano voci loro", m)
controlla("08:01" not in m, "foto un minuto dopo il messaggio scritto: è il suo allegato, non una voce in più", m)
controlla("08:40" not in m, "foto due minuti prima del messaggio scritto: lo stesso", m)
controlla("08:20" in m, "foto da sola, lontana da tutto: resta una voce sua, va guardata", m)
controlla("08:51" in m, "foto vicina solo al messaggio di un'altra chat: resta una voce sua", m)
controlla("09:01" in m, "foto vicina solo a un «ok»: resta una voce sua (l'«ok» non vuole un esito)", m)
scrivi("app.md", "Il tasto **nuovo** c'è già da prima.\nLa schermata è stata guardata.\n")
git("add", "-A")
git("commit", "-q", "-m", "schermata guardata", data="2026-12-22T10:00:00+01:00")
sha = git("rev-parse", "HEAD")
c, u = r("riga", "22/12 08:30", "fatta", "guarda questa schermata", "commit " + sha[:10], ora="2026-12-22 12:00")
controlla(c == 0 and "2 messaggi" not in u, "messaggio e foto nello stesso minuto: un esito solo basta", u)
c, u = r("riga", "22/12 08:01", "fatta", "foto guardata", "commit " + sha[:10], ora="2026-12-22 12:00")
controlla(c == 0, "l'esito scritto sulla foto allegata si può ancora dare (le righe già scritte non cadono)", u)
FILE_IO = os.path.join(P, "docs", "richieste", f"2026-12-{IO}.md")
# C24 F4 D: tre risposte insieme si scrivono col nome della domanda; resta una risposta, non una richiesta da chiudere
with open(os.path.join(P, "archivio", "messaggi-mario", "2026-12.md"), "a", encoding="utf-8") as f:
    f.write("".join(f"\n## 2026-12-22 {q} · {IO}\n{x}\n" for q, x in (("11:01", "1, B421 2, B430 1"), ("11:02", "421 1 e 430 2"),
                                                                        ("11:03", "1 e poi metti la foto"))))
m = r("mancano", ora="2026-12-22 12:00")[1]
controlla("11:01" not in m and "11:02" not in m and "11:03" in m, "più risposte col nome della domanda: nessun esito da scrivere; con una richiesta dentro sì", m)
# C24 M6 (23/12): il registro della chat segna quando Mario ha spedito, l'archivio quando l'hook l'ha letto: un minuto di
# differenza in 37 messaggi su 132, e `riga` rifiutava l'ora che la chat aveva davanti
with open(os.path.join(P, "archivio", "messaggi-mario", "2026-12.md"), "a", encoding="utf-8") as f:
    f.write("".join(f"\n## {q} · {s}\n{x}\n" for q, s, x in (
        ("2026-12-22 11:20", IO, "spedito un minuto prima"), ("2026-12-22 11:29", IO, "primo dei due vicini"),
        ("2026-12-22 11:31", IO, "secondo dei due vicini"), ("2026-12-22 11:41", IO, "mio, vicino a quello di un'altra chat"),
        ("2026-12-22 11:39", ALTRA, "di un'altra chat"), ("2026-12-01 00:00", IO, "spedito a novembre, letto a dicembre"),
        ("2026-12-22 23:59", IO, "scritto un attimo prima di mezzanotte"))))
c, u = r("riga", "22/12 11:19", "niente", "un minuto prima", "prova del test")
controlla(c == 0 and "(archiviato alle 11:20)" in u and "2026-12-22 11:20 · " + IO in open(FILE_IO, encoding="utf-8").read(),
          "ora di un minuto prima, un messaggio solo: è lui, scritto con l'ora dell'archivio e detto", u)
c, u = r("riga", "22/12 11:21", "niente", "un minuto dopo", "prova del test")
controlla(c == 0 and "(archiviato alle 11:20)" in u, "ora di un minuto dopo: lo stesso", u)
c, u = r("riga", "22/12 11:20", "niente", "ora esatta", "prova del test")
controlla(c == 0 and u == "22/12 11:20 niente", "ora esatta: niente cambia", u)
c, u = r("riga", "22/12 11:30", "niente", "quale dei due", "prova del test")
controlla(c == 1 and "nessun messaggio di Mario" in u and "22/12 11:29" in u and "22/12 11:31" in u, "due vicini: rifiutata, con le ore fra cui scegliere", u)
c, u = r("riga", "22/12 11:40", "niente", "il mio", "prova del test")
controlla(c == 0 and "11:41" in u, "uno mio e uno di un'altra chat: il mio, come con l'ora esatta", u)
c, u = r("riga", "22/12 11:23", "niente", "tre minuti", "prova del test")
controlla(c == 1 and "nessun messaggio" in u and "11:20" not in u, "oltre un minuto: rifiutata come prima", u)
c, u = r("riga", "30/11 23:59", "niente", "a cavallo del mese", "prova del test")
controlla(c == 0 and "(archiviato alle 00:00)" in u and "2026-12-01 00:00" in open(FILE_IO, encoding="utf-8").read(), "a cavallo di mezzanotte e del mese", u)
c, u = r("riga", "2026-12-23 00:00", "niente", "mezzanotte dopo", "prova del test")
controlla(c == 0 and "(archiviato alle 23:59)" in u, "a cavallo di mezzanotte, dall'altra parte, con la data intera", u)
c, u = r("righe", entrata="22/12 11:19 | niente | un minuto prima | prova del test\n22/12 11:29 | niente | primo | prova del test\n")
controlla(c == 0 and "(archiviato alle 11:20)" in u and "11:29" not in u and "2 scritte" in u, "tante righe insieme: dice solo quelle con l'ora diversa", u)
# C24 F3: nel ramo il file ha un byte non UTF-8, sul disco è già corretto: la prova si controlla lo stesso
with open(os.path.join(P, "app.md"), "wb") as f:
    f.write(b"Il caff\xe8 e il tasto rosso ci sono.\n")
git("commit", "-q", "-am", "byte strano", data="2026-12-22T10:05:00+01:00")
scrivi("app.md", "Il caffè e il tasto rosso ci sono.\n")
c, u = r("riga", "22/12 08:01", "fatta", "tasto rosso", "app.md «il tasto rosso ci sono»", ora="2026-12-22 12:00")
controlla(c == 0, "F3: file nel ramo con un byte non UTF-8", u)
# K142 (da Magic Cross, 27/12): lo stesso messaggio di Mario in due chat, «fatta» di qua e senza la sua voce di là: di qua non è «da rifare»
CONTINUA = "continua con tutto quello che puoi"
for chi, resto in ((IO, "fatta · «%s» · prova: app.md «il tasto rosso ci sono»" % CONTINUA), (ALTRA, "metà · «%s» · p2" % CONTINUA)):
    with open(os.path.join(P, "docs", "richieste", "2026-12-%s.md" % chi), "a", encoding="utf-8") as f:
        f.write("\n2026-12-24 19:51 · %s · 1/1 · %s\n" % (chi, resto))
spec = importlib.util.spec_from_file_location("richieste_k142", os.path.join(QUI, "richieste.py"))
RI = importlib.util.module_from_spec(spec)
spec.loader.exec_module(RI)
sue = lambda chi: [x[4] for x in RI.coda(P, chi) if x[2] == "2026-12-24 19:51"]
controlla(sue(IO) == [], "K142: la riga fatta di questa chat non è «da rifare» per la riga rotta di un'altra", sue(IO))
controlla(sue(ALTRA) == ["metà"], "K142: di là resta aperta", sue(ALTRA))
scrivi("app.md", "Il tasto non c'è più.\n")
controlla(sue(IO) == ["rotta"], "K142: la SUA prova sparita → «da rifare»", sue(IO))
# Casa del Kit 28/12: «righe --help» restava ad aspettare il testo per sempre, con la tastiera aperta
p = subprocess.Popen([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "richieste.py"), "--progetto", T, "righe", "--help"],
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=dict(os.environ, CLAUDE_CODE_REMOTE_SESSION_ID=IO))
try:
    esce = p.wait(timeout=10)
except subprocess.TimeoutExpired:
    esce = "appeso"
    p.terminate()
controlla(esce == 2 and "stdin" in p.stdout.read(), "«righe» con una parola in più: spiega ed esce, non resta appeso", esce)
shutil.rmtree(T, ignore_errors=True)
print(f"OK richieste: {n[0]} controlli")
