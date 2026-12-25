#!/usr/bin/env python3
# Prova di tools/riproponi.py (C16, Mario 20/12: «me le deve riproporre in fondo alla chat»): una domanda e una cosa da
# fare della chat, 🛑 prima, a giro; mai i controlli 🔎 né le righe di altre chat. Uso: python3 -I tools/test-riproponi.py
import json, os, re, subprocess, sys, tempfile, time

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
controlla(c == 0 and out.index("DOMANDA B20 · 🔁") < out.index("🔁 DOMANDA B14") < out.index("🔁 DOMANDA B11"),
          "tre domande: la più recente, la più importante (🛑), la più vecchia", out + err)
controlla("📌 Di cosa parliamo: quale nome per la chat" in out and "\n1 · Main (consiglio)\n2 · Capo" in out and "C17" not in out,
          "la prima intera, coi numeri 1 · 2, senza la sigla del lavoro", out)
controlla("\n1 · Blu (consiglio)\n2 · Rosso\n3 · non serve più (la tolgo)" in out and "\n1 · Sì\n2 · No\n3 · non serve più" in out and not re.search(r"(?m)^[2-9]\d · ", out),
          "in ogni domanda 1, 2, 3 (Mario 23/12, B433 = 1), mai 21 o 31; le vecchie con «non serve più»", out)
controlla("🔁 DOMANDA B14 · la più importante fra le altre" in out and "🔁 DOMANDA B11 · una rimasta indietro" in out,
          "C24-y: ognuna detta per quello che è", out)
controlla("il nome e il numero, per esempio «B20 1, B14 2»; un numero da solo vale per la prima." in out, "come rispondere, con l'esempio", out)
controlla("👉 DA FARE TU\n🔁 Te la ripropongo · B13 · abilitare la chiave sul sito: https://esempio.test/chiavi" in out,
          "una cosa da fare, col suo link", out)
controlla(out.index("👉 DA FARE TU") < out.index("❓ DOMANDE"), "C24-zg: le domande per ultime, come i blocchi fissi di REGOLE", out)
controlla("B15" not in out and "B16" not in out, "mai il controllo 🔎 né la riga di un'altra chat", out)
controlla("CONTROLLO B14" in err and "CONTROLLO B11" in err and "CONTROLLO B20" not in err and "CONTROLLO" not in out,
          "da ricontrollare: le vecchie sì, quella di oggi no (Mario: «non c'è bisogno nell'ultima»); mai nel testo per lui", err)
c, out, err = lancia()
controlla("🔁 DOMANDA B12" in out and "B11" not in out, "2° messaggio: la terza gira (B12)", out + err)
controlla("📌 la domanda vecchia, intera." in out and "\n1 · A, la prima\n2 · B (consiglio)\n3 · non serve più" in out
          and "Pro" not in out, "corta dal suo file: senza pro e contro, col consiglio segnato", out)
c, out, err = lancia("--guarda")
c, out2, err = lancia("--guarda")
controlla("🔁 DOMANDA B11" in out and out2 == out, "--guarda non fa avanzare il giro", out + out2)
c, out, err = lancia("--nuove", "B20", "--guarda")
controlla("DOMANDA B20" not in out and out.startswith("🔁 DOMANDA B14") and "\n1 · Blu" in out and "\n1 · Sì" in out and "«B20 1, B14 2»" in out and "👉" not in out,
          "domanda nuova già nel messaggio: solo le altre due, niente cosa da fare, e la riga su come rispondere parte dalla nuova", out + err)
c, out, err = lancia("--solo", "B14", "--guarda")
controlla(c == 0 and re.findall(r"DOMANDA (B\d+)", out) == ["B14"], "C24-y: --solo B14: soltanto lei", out + err)
c, out, err = lancia("--nuove", "B20,B14", "--guarda")
controlla(out.count("DOMANDA B") == 1 and "🔁 DOMANDA B" in out, "due nuove: una sola vecchia, sempre tre in tutto", out + err)
c, out, err = lancia("--nuove", "B20,B14,B12", "--guarda")
controlla(c == 0 and out == "", "tre nuove: niente altro", out + err)
giro_da_capo()
righe(R20.replace(" · 📒", " · ❗ · 📒", 1), R14.replace("🛑", "❗"), R12.replace(" · 📒", " · ❗ · 📒", 1), R11)
visti = [lancia()[1].split("🔁 DOMANDA B")[1][:2] for _ in range(3)]
controlla(visti == ["14", "12", "14"], "a pari importanza (❗) la seconda gira: nessuna resta nascosta", str(visti))
giro_da_capo()
righe(R12)
c, out, err = lancia()
controlla(out.startswith("❓ DOMANDE\nDOMANDA B12 · 🔁") and "Per rispondere" not in out,
          "una sola aperta: solo lei, intera", out + err)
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
controlla("🔁 DOMANDA B12" in out and "ha foto" not in err, "corta: niente foto", out + err)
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
controlla("❓ DOMANDE\nDOMANDA B12 · 🔁" in out or "🔁 DOMANDA B12" in out, "C24-yd: quella che oggi non ha letto esce per esteso", out + err)
controlla("🔁 B20 · quale nome per la chat · 1 = Main (consiglio) · 2 = Capo" in out and "🔁 B14 · quale colore per il bottone · 1 = Blu (consiglio) · 2 = Rosso" in out,
          "C24-yd: le già lette in una riga, coi numeri per rispondere", out + err)
controlla(out.index("DOMANDA B12") < out.index("🔁 B20") and out.count("📌") == 1, "C24-yd: prima quella da leggere", out)
lette(_iso(0), B20="intera", B14="intera", B12="intera")
c, out, err = lancia("--guarda")
controlla(out.startswith("❓ DOMANDE\n🔁 B20 · ") and "📌" not in out and "Per rispondere" not in out and out.count("🔁 B") == 3, "C24-yd: tutte lette oggi: tre righe e basta", out + err)
lette(_iso(0), B20="corta")
c, out, err = lancia("--guarda")
controlla("DOMANDA B20 · 🔁 te la ripropongo" in out, "C24-yd: letta solo in corto, tocca a lei per prima: esce intera", out + err)
lette(_iso(1), B20="intera", B14="intera", B12="intera")
c, out, err = lancia("--guarda")
controlla("DOMANDA B20 · 🔁 te la ripropongo" in out and "🔁 B14 · " not in out, "C24-yd: letta ieri: oggi torna intera", out + err)
print(f"OK: {ok_n} controlli")
