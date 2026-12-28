#!/usr/bin/env python3
# Prova di tools/riproponi.py (C16, Mario 20/12: «me le deve riproporre in fondo alla chat»): una domanda e una cosa da
# fare della chat, 🛑 prima, a giro; mai i controlli 🔎 né le righe di altre chat. Uso: python3 -I tools/test-riproponi.py
import importlib.util, json, os, re, subprocess, sys, tempfile, time

FUORI = dict(os.environ)               # il programma parte con l'orologio della macchina…
os.environ["TZ"] = "Europe/Rome"       # …la prova conta i giorni in ora italiana (E89)
getattr(time, "tzset", lambda: None)()  # su Windows non c'è

QUI = os.path.dirname(os.path.abspath(__file__))
ATTREZZO = os.path.join(QUI, "riproponi.py")
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


P = tempfile.mkdtemp()
os.makedirs(os.path.join(P, "docs", "domande"))
os.makedirs(os.path.join(P, ".git"))
RIGHE = [
    "# Da fare", "", "## 0. Aspetta Mario", "",
    "- 20/12 · 🔎 · 📒 Casa del Kit r3 · 📮 B15 · Controllo: apri la pagina e guarda il bottone",
    "- 20/12 · 🛑 · 📒 Casa del Kit r3 · 📮 B14 · ❓ C17, quale colore per il bottone: 1 · Blu (consiglio) · 2 · Rosso",
    "- 19/12 · 🟡 Principale r9 · 📮 B16 · ❓ C9, domanda di un'altra chat: 1 · Sì · 2 · No",
    "- 19/12 · 📒 Casa del Kit r2 · 📮 B13 · 👉 C17: abilitare la chiave sul sito: https://esempio.test/chiavi",
    "- 18/12 · 📒 Casa del Kit r1 · 📮 B12 · ❓ C17, la domanda vecchia: 1 · A · 2 · B",
    "", "## 1. Altro", "",
]
with open(os.path.join(P, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(RIGHE))
with open(os.path.join(P, "docs", "domande", "B12.txt"), "w", encoding="utf-8") as f:
    f.write("❓ DOMANDE\nDOMANDA B12\n📌 Di cosa parliamo: la domanda vecchia, intera.\n1 · A (consiglio)\n2 · B\n")
TITOLO = "📒 🧩 Casa del Kit r3 · lavoro"


def lancia(*extra, titolo=TITOLO):
    r = subprocess.run([sys.executable, "-I", ATTREZZO, "--titolo", titolo, "--progetto", P, "--sessione", "prova", *extra],
                       capture_output=True, text=True, timeout=30, env=FUORI)
    return r.returncode, r.stdout, r.stderr


import datetime as _d
_oggi = _d.date.today()
_g = lambda n: (_oggi - _d.timedelta(days=n)).strftime("%d/%m")
def righe(*r):
    with open(os.path.join(P, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(["# Da fare", "", "## 0. Aspetta Mario", ""] + list(r) + ["", "## 1. Altro", ""]))
def giro_da_capo():
    for f in os.listdir(os.path.join(P, ".git")):
        os.remove(os.path.join(P, ".git", f))
R13 = f"- {_g(2)} · 📒 Casa del Kit r2 · 📮 B13 · 👉 C17: abilitare la chiave sul sito: https://esempio.test/chiavi"
R15 = f"- {_g(1)} · 🔎 · 📒 Casa del Kit r3 · 📮 B15 · Controllo: apri la pagina e guarda il bottone"
R16 = f"- {_g(2)} · 🟡 Principale r9 · 📮 B16 · ❓ C9, domanda di un'altra chat: 1 · Sì · 2 · No"
R20 = f"- {_g(0)} · 📒 Casa del Kit r3 · 📮 B20 · ❓ C17, quale nome per la chat: 1 · Main (consiglio) · 2 · Capo"
R14 = f"- {_g(1)} · 🛑 · 📒 Casa del Kit r3 · 📮 B14 · ❓ C17, quale colore per il bottone: 1 · Blu (consiglio) · 2 · Rosso"
R12 = f"- {_g(9)} · 📒 Casa del Kit r1 · 📮 B12 · ❓ C17, la domanda vecchia: 1 · A · 2 · B"
R11 = f"- {_g(12)} · 📒 Casa del Kit r1 · 📮 B11 · ❓ C17, la più vecchia: 1 · Sì · 2 · No"
with open(os.path.join(P, "docs", "domande", "B12.txt"), "w", encoding="utf-8") as f:
    f.write("❓ DOMANDE\nDOMANDA B12\n📌 Di cosa parliamo: la domanda vecchia, intera.\n1 · A, la prima. 👍 Pro: facile. 👎 Contro: "
            "lenta.\n2 · B 👍 Pro: rapida.\n💡 Consiglio: la 2, perché è rapida.\n")
righe(R20, R14, R16, R15, R13, R12, R11)

# Mario 21/12 21:43: la più recente, poi la seconda per priorità, poi una vecchia ancora valida
c, out, err = lancia()
controlla(c == 0 and out.index("DOMANDA B20 · 🔁") < out.index("🔁 B14 · ") < out.index("🔁 B11 · "),
          "tre domande: la più recente, la più importante (🛑), la più vecchia", out + err)
controlla("📌 Di cosa parliamo: quale nome per la chat" in out and "\n1 · Main (consiglio)\n2 · Capo" in out and "C17" not in out,
          "la prima intera, coi numeri 1 · 2, senza la sigla del lavoro", out)
# C30: le voci figlie («C24-xa», «C20-d») sono sigle anche loro; una parola col trattino («A4-orizzontale: …») resta
MR = importlib.util.module_from_spec(importlib.util.spec_from_file_location("riproponi_mod", ATTREZZO))
MR.__spec__.loader.exec_module(MR)
for scritta, attesa in (("C17, quale nome?", "quale nome?"), ("C24-xa, quale nome?", "quale nome?"), ("C20-d: quale nome?", "quale nome?"),
                        ("C24-zg2, quale nome?", "quale nome?"), ("A4-orizzontale: va bene?", "A4-orizzontale: va bene?"), ("Quale nome, C17?", "Quale nome, C17?")):
    controlla(MR.LAVORO.sub("", scritta) == attesa, f"sigla del lavoro in testa: «{scritta}» diventa «{attesa}»", MR.LAVORO.sub("", scritta))
SCELTE = lambda x: re.findall(r"(?:^|· )(\d+) (?:·|=) ", x, re.M)  # noqa: E731
controlla(SCELTE(out) == ["1", "2"] * 3 and "🔁 B14 · quale colore per il bottone · 1 = Blu (consiglio) · 2 = Rosso\n🔁 B11 · la più vecchia · 1 = Sì · 2 = No\n" in out,
          "Mario 28/12: tre domande, ognuna con le sue risposte 1 2 3 4; intera solo la prima", out)
controlla("Per rispondere: numero e scelta, per esempio «14 1». Un «1» da solo vale per la prima." in out, "come si risponde: numero e scelta", out)
controlla("👉 DA FARE TU\n🔁 Te la ripropongo · B13 · abilitare la chiave sul sito: https://esempio.test/chiavi" in out,
          "una cosa da fare, col suo link", out)
controlla(out.index("👉 DA FARE TU") < out.index("❓ DOMANDE"), "C24-zg: le domande per ultime, come i blocchi fissi di REGOLE", out)
controlla("B15" not in out and "B16" not in out, "mai il controllo 🔎 né la riga di un'altra chat", out)
controlla("CONTROLLO B14" in err and "CONTROLLO B11" in err and "CONTROLLO B20" not in err and "CONTROLLO" not in out,
          "da ricontrollare: le vecchie sì, quella di oggi no (Mario: «non c'è bisogno nell'ultima»); mai nel testo per lui", err)
c, out, err = lancia()
controlla("🔁 B12 · la domanda vecchia, intera · 1 = A, la prima · 2 = B (consiglio)\n" in out and "B11" not in out, "2° messaggio: la terza gira (B12)", out + err)
c, out, err = lancia("--guarda")
c, out2, err = lancia("--guarda")
controlla("🔁 B11 · " in out and out2 == out, "--guarda non fa avanzare il giro", out + out2)
c, out, err = lancia("--nuove", "B20", "--guarda")
controlla(out.startswith("🔁 B14 · ") and out.count("🔁 B") == 2 and SCELTE(out) == ["1", "2"] * 2 and "«14 1»" in out and "👉" not in out,
          "domanda nuova già nel messaggio: le altre due in una riga con le scelte, niente cosa da fare", out + err)
c, out, err = lancia("--nuove", "B20,B12", "--guarda")
controlla("«12 2»" in out, "l'esempio porta la scelta consigliata: copiato com'è non fa mai la cosa sbagliata", out + err)
c, out, err = lancia("--nuove", "0", "--guarda")
controlla("B0" not in out and "«0 " not in out and "vale per la prima" in out, "nuova scritta senza numero: nessuna «B0»", out + err)
c, out, err = lancia("--solo", "B14", "--guarda")
controlla(c == 0 and re.findall(r"DOMANDA (B\d+)", out) == ["B14"], "C24-y: --solo B14: soltanto lei", out + err)
c, out, err = lancia("--nuove", "B20,B14", "--guarda")
controlla(re.findall(r"🔁 B(\d+)", out) == ["11"] and "«14 1»" in out, "due nuove già intere nel messaggio: qui solo la terza, vecchia", out + err)
c, out, err = lancia("--nuove", "B20,B14,B12", "--guarda")
controlla(c == 0 and "🔁" not in out and out.strip() == "Per rispondere: numero e scelta, per esempio «14 1». Un «1» da solo vale per la prima.", "tre nuove già intere: solo come si risponde", out + err)
c, out, err = lancia("--nuove", "B20,B14,B12,B11", "--guarda")
controlla(c == 0 and "🔁" not in out, "quattro nuove: qui niente altro (la quarta la ferma domande-chiare.py)", out + err)
with open(os.path.join(P, ".git", "scorta-msg.md"), "w", encoding="utf-8") as f:
    f.write("vai")
os.utime(os.path.join(P, ".git", "scorta-msg.md"), (time.time() - 60,) * 2)
os.utime(os.path.join(P, "docs", "domande", "B12.txt"), (time.time() - 3600,) * 2)  # quella è di prima
for n in ("14", "20"):
    with open(os.path.join(P, "docs", "domande", f"B{n}.txt"), "w", encoding="utf-8") as f:
        f.write(f"❓ DOMANDE\nDOMANDA B{n}\n📌 Di cosa parliamo: la numero {n}.\n1 · Sì\n2 · No\n💡 Consiglio: la 1.\n")
c, out, err = lancia("--guarda")
controlla(re.findall(r"DOMANDA B(\d+)", out) == ["14", "20"] and out.count("❓ DOMANDE") == 1 and out.count("📌") == 2, "due nate adesso: tutte e due intere, un titolo solo", out + err)
for n in ("14", "20"):
    os.remove(os.path.join(P, "docs", "domande", f"B{n}.txt"))
os.remove(os.path.join(P, ".git", "scorta-msg.md"))
giro_da_capo()
righe(R20.replace(" · 📒", " · ❗ · 📒", 1), R14.replace("🛑", "❗"), R12.replace(" · 📒", " · ❗ · 📒", 1), R11)
visti = [lancia()[1].split("🔁 B")[1][:2] for _ in range(3)]
controlla(visti == ["14", "12", "14"], "a pari importanza (❗) la seconda gira: nessuna resta nascosta", str(visti))
giro_da_capo()
righe(R12)
c, out, err = lancia()
controlla(out.startswith("❓ DOMANDE\nDOMANDA B12 · 🔁") and "Per rispondere" not in out,
          "una sola aperta: solo lei, intera", out + err)
controlla("\n2 · B 👍 Pro: rapida.\n3 · non serve più (la tolgo)\n💡" in out, "vecchia: ha in più «non serve più», col numero dopo", out)
_b12 = os.path.join(P, "docs", "domande", "B12.txt")
_quattro = open(_b12, encoding="utf-8").read()
with open(_b12, "w", encoding="utf-8") as f:
    f.write(_quattro.replace("💡", "3 · C\n4 · D\n💡"))
c, out, err = lancia("--guarda")
controlla("\n4 · D\n" in out and "\n5 · " not in out, "Mario 25/12, «solo 123 e 4»: con quattro scelte nessuna quinta", out)
with open(_b12, "w", encoding="utf-8") as f:
    f.write(_quattro)
controlla("CONTROLLO B12" in err, "… e da ricontrollare, perché non è di oggi", err)
# C24: la domanda che torna intera dice le sue foto a chi la rimanda; la corta no
_foto, _reg = "archivio/C17/prova-bottone.png", os.path.join(P, "registro-foto.jsonl")
os.makedirs(os.path.join(P, "archivio", "C17"), exist_ok=True)
open(os.path.join(P, _foto), "w").close()
_riga = lambda blocchi: json.dumps({"type": "assistant", "message": {"role": "assistant", "content": blocchi}}, ensure_ascii=False) + "\n"  # noqa: E731
with open(_reg, "w", encoding="utf-8") as f:
    f.write(_riga([{"type": "tool_use", "id": "t1", "name": "SendUserFile", "input": {"files": [os.path.join(P, _foto)]}}])
            + _riga([{"type": "text", "text": "❓ DOMANDE\nDOMANDA B12\n📌 Di cosa parliamo: la domanda vecchia.\n1 · A\n2 · B"}]))
c, out, err = lancia("--registro", _reg, "--guarda")
controlla("B12 ha foto: rimandale prima del messaggio" in err and _foto in err and "foto" not in out, "intera: dice quali foto rimandare, solo a chi la scrive", out + err)
c, out, err = lancia("--registro", _reg, "--nuove", "B99", "--guarda")
controlla("🔁 B12 · " in out and "ha foto" not in err, "solo nominata: niente foto", out + err)
giro_da_capo()
righe(R20, R14, R16, R15, R13, R12, R11)
c, out, err = lancia(titolo="📒 🧩 Altra chat 4 · lavoro")
controlla(c == 0 and out == "", "chat senza righe sue: niente da riproporre, esce 0", out + err)
# Mario 20/12: prima di riproporre, vale ancora? I commit sul lavoro della riga dopo la sua data (stderr)
import datetime, importlib.util
G = tempfile.mkdtemp()
subprocess.run(["git", "init", "-q", G], check=True)
os.makedirs(os.path.join(G, "docs", "lavori-in-corso"))
_D = os.path.join(G, "docs", "lavori-in-corso", "C17-prova.md")
def _commit(testo, quando):  # come i commit veri: titolo della chat, diario del lavoro toccato, a un'ora data
    open(_D, "a").write(testo + "\n")
    subprocess.run(["git", "-C", G, "add", "-A"], check=True)
    subprocess.run(["git", "-C", G, "-c", "user.name=p", "-c", "user.email=p@p", "commit", "-q", "-m", testo], check=True,
                   env=dict(os.environ, GIT_AUTHOR_DATE=quando, GIT_COMMITTER_DATE=quando))
import datetime as _dt
_commit("📗 🧩 Prova r1 · ieri sera", (_dt.date.today() - _dt.timedelta(days=1)).isoformat() + "T23:30:00")
_commit("📗 🧩 Prova r1 · regola nuova già scritta", _dt.date.today().isoformat() + "T00:00:01")
sp = importlib.util.spec_from_file_location("rip", ATTREZZO); rip = importlib.util.module_from_spec(sp)
sp.loader.exec_module(rip)
oggi = datetime.date.today()
riga_c = f"- {oggi.day}/{oggi.month} · 📒 Prova r1 · 📮 B90 · ❓ C17, vale ancora? 1 · sì"
txt = rip.da_controllare(riga_c, G)
controlla("CONTROLLO B90" in txt and "regola nuova già scritta" in txt and "Nel dubbio resta" in txt
          and "C17-prova.md" in txt, "controllo di validità: commit di oggi (anche di prima dell'ora di adesso) sul diario", txt)
controlla("ieri sera" not in txt, "commit di prima della data della riga: non conta", txt)
controlla("(nessuno)" in rip.da_controllare(riga_c.replace("C17", "C99"), G), "nessun commit sul lavoro: (nessuno)")
# C24 F3: un messaggio non UTF-8 (scritto da un altro programma: git li raddrizza) faceva dire «(nessuno)»
_chi = f" p <p@p> {int(_dt.datetime.now().timestamp())} +0100\n".encode()
_git = lambda *a, **k: subprocess.run(["git", "-C", G, *a], capture_output=True, check=True, **k).stdout.decode().strip()
_prima = _git("rev-parse", "HEAD")
_git("update-ref", "HEAD", _git("hash-object", "-t", "commit", "-w", "--stdin", input=f"tree {_git('rev-parse', 'HEAD^{tree}')}\nparent {_prima}\n".encode()
                            + b"author" + _chi + b"committer" + _chi + b"\nC98 caff\xe8 fatto\n"))
txt = rip.da_controllare(riga_c.replace("C17", "C98"), G)
controlla("C98 caff\ufffd fatto" in txt, "F3: messaggio di commit non UTF-8: il commit si vede", ascii(txt))
_git("update-ref", "HEAD", _prima)
controlla(rip.da_controllare("- riga senza data né lavoro", G) == "", "riga senza data o lavoro: niente")
c, out, err = lancia("--guarda")
controlla("CONTROLLO B" in err and "CONTROLLO" not in out, "il controllo va su stderr, mai nel blocco per Mario", err)
# E62 (21/12): B365 (30/11, «pensa in italiano») rifatta contro B361 (20/12, ragionamento in inglese) perché il controllo
# guardava solo il lavoro della riga: anche le risposte di Mario sullo stesso tema negli altri diari, le più vicine prima
with open(os.path.join(G, "docs", "lavori-in-corso", "C12-preferenze.md"), "w", encoding="utf-8") as f:
    f.write("# C12\n- 20/12 20:43 · Mario 20/12 20:4x, B361: «1» → testo v45 col ragionamento in inglese, risposte sempre in "
            "italiano. Preferenze v45 nei tre account.\n"
            "- 20/12 21:53 · Mario 20/12 21:5x, B363 «1»: le domande rimaste indietro tornano in fondo, con una skill.\n"
            "- 20/12 22:10 · Nota senza risposta: preferenze e italiano, solo appunti.\n"
            "- 20/12 11:25 · K27 CHIUSO (Fable): Mario «1» a B350: giro della pulizia da 178 punti, 26 scusati, token e skill "
            "nelle prove verdi, archivio dei rapporti, eccezioni, tabella dei numeri e versioni del robot.\n"
            + "- 20/12 · appunto sui token della skill.\n" * 4)
# la domanda vera di E62 (B365 del 21/12): la risposta B361 deve venire prima della riga lunga che ha solo parole comuni
riga_t = (f"- {oggi.day}/{oggi.month} · 📒 Prova r1 · 📮 B365 · ❓ C17, Vuoi la regola «pensa in italiano» anche nelle "
          "regole del kit? 1 · Sì: aggiungo la frase e alzo il limite di 10 token (consiglio) · 2 · Sì, ma faccio spazio in "
          "una skill · 3 · Non serve più: basta la riga delle Preferenze")
txt = rip.da_controllare(riga_t, G)
controlla("TEMA B365" in txt and "C12-preferenze.md:2 · " in txt and "B361" in txt,
          "E62: risposta di Mario sullo stesso tema in un altro lavoro: la mostra, col file e la riga", txt)
controlla("C12-preferenze.md:5 · " not in txt or txt.index("C12-preferenze.md:2 · ") < txt.index("C12-preferenze.md:5 · "),
          "E62: la più vicina prima: la riga lunga con sole parole comuni dopo", txt)
controlla("B363" not in txt and "solo appunti" not in txt, "E62: tema diverso o riga senza risposta di Mario: no", txt)
controlla("TEMA" not in rip.da_controllare(riga_c, G), "E62: nessuna risposta sullo stesso tema: niente blocco TEMA")
controlla("TEMA" not in rip.da_controllare(riga_t.replace("B365", "B361"), G), "E62: la riga della stessa domanda non conta")
# 22/12: B384-B387 scritte a mano in «0. Aspetta Mario» (senza tools/domanda.py) sono uscite la PRIMA volta come «🔁»,
# e i controlli di forma saltano ciò che ha «🔁»: chi ripropone lo deve sapere (stderr, mai un fermo)
righe(f"- {_g(0)} · 📒 Casa del Kit r3 · 📮 B95 · ❓ C17, Tengo il file? 1 · sì (consiglio) · 2 · no")
giro_da_capo()
c, out, err = lancia("--guarda")
controlla("MAI CHIESTA? B95" in err and "MAI CHIESTA" not in out, "domanda senza docs/domande/B<n>.txt: avviso su stderr", err)
with open(os.path.join(P, "docs", "domande", "B95.txt"), "w", encoding="utf-8") as f:
    f.write("DOMANDA B95\n📌 Di cosa parliamo: tengo il file?\n1 · sì (consiglio)\n2 · no\n")
c, out, err = lancia("--guarda")
controlla("B95" in out and "MAI CHIESTA" not in err, "domanda col suo blocco: nessun avviso", err)
# C24-yd (Mario 25/12, B483 = 1): letta oggi per esteso → una riga col numero e le scelte; domani di nuovo intera
def lette(giorno, **come):
    with open(os.path.join(P, ".git", "domande-lette.json"), "w", encoding="utf-8") as f:
        json.dump({"giorno": giorno, "lette": {k[1:]: v for k, v in come.items()}}, f)


_iso = lambda n: (_oggi - _d.timedelta(days=n)).isoformat()
righe(R20, R14, R12)
giro_da_capo()
lette(_iso(0), B20="intera", B14="corta")
c, out, err = lancia("--guarda")
controlla(out.startswith("❓ DOMANDE\nDOMANDA B12 · 🔁") and "CONTROLLO B14" not in err, "C24-yd: quella che oggi non ha letto esce per esteso, e si ricontrolla solo lei", out + err)
controlla("🔁 B20 · quale nome per la chat · 1 = Main (consiglio) · 2 = Capo\n🔁 B14 · quale colore per il bottone · 1 = Blu" in out, "le già lette: una riga con le scelte", out + err)
controlla(out.index("DOMANDA B12") < out.index("🔁 B20") and out.count("📌") == 1, "C24-yd: prima quella da leggere", out)
lette(_iso(0), B20="intera", B14="intera", B12="intera")
c, out, err = lancia("--guarda")
controlla(out.startswith("❓ DOMANDE\n🔁 B20 · quale nome per la chat · 1 = Main (consiglio) · 2 = Capo\n") and "📌" not in out and SCELTE(out)[:2] == ["1", "2"] and out.count("🔁 B") == 3,
          "C24-yd: tutte lette oggi: ognuna in una riga con le scelte", out + err)
# nessuna resta nascosta: Mario scrive d'altro, a ogni messaggio ne legge una, e in pochi messaggi le ha lette tutte
giro_da_capo()
righe(R20, R14, R12, R11, R11.replace("B11", "B10"))
viste = []
for _ in range(6):
    c, out, err = lancia()
    controlla(SCELTE(out).count("1") <= 3 and out.count("📌") <= 1, "a ogni messaggio al massimo tre con le scelte, una sola intera", out)
    viste += re.findall(r"DOMANDA B(\d+)", out)
    lette(_iso(0), **{f"B{n}": "intera" for n in viste})
controlla(sorted(viste) == ["10", "11", "12", "14", "20"], "cinque aperte: in sei messaggi lette tutte per intero", str(viste))
righe(R20, R14, R12)
giro_da_capo()
lette(_iso(1), B20="intera", B14="intera", B12="intera")
c, out, err = lancia("--guarda")
controlla("DOMANDA B20 · 🔁 te la ripropongo" in out, "C24-yd: letta ieri: oggi torna intera", out + err)
print(f"OK: {ok_n} controlli")
