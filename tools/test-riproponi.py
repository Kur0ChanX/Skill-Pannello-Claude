#!/usr/bin/env python3
# Prova di tools/riproponi.py (C16, Mario 20/12: «me le deve riproporre in fondo alla chat»): una domanda e una cosa da
# fare della chat, 🛑 prima, a giro; mai i controlli 🔎 né le righe di altre chat. Uso: python3 -I tools/test-riproponi.py
import os, subprocess, sys, tempfile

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
                       capture_output=True, text=True, timeout=30)
    return r.returncode, r.stdout, r.stderr


c, out, err = lancia()
controlla(c == 0 and "DOMANDA B14 · 🔁 te la ripropongo" in out, "1° messaggio: prima la 🛑 (B14), anche se più nuova", out + err)
controlla("📌 Di cosa parliamo: quale colore per il bottone" in out and "\n1 · Blu (consiglio)\n2 · Rosso" in out
          and "C17" not in out, "dalla riga: domanda e scelte una per riga, senza la sigla del lavoro", out)
controlla("👉 DA FARE TU\n🔁 Te la ripropongo · B13 · abilitare la chiave sul sito: https://esempio.test/chiavi" in out,
          "una cosa da fare, col suo link", out)
controlla("B15" not in out and "B16" not in out, "mai il controllo 🔎 né la riga di un'altra chat", out)
c, out, err = lancia()
controlla(c == 0 and "DOMANDA B12 · 🔁 te la ripropongo" in out and "la domanda vecchia, intera." in out,
          "2° messaggio: a giro la B12, dal suo file intero", out + err)
c, out, err = lancia("--guarda")
controlla("DOMANDA B14" in out, "3° (--guarda): di nuovo la B14, il giro ricomincia", out)
c, out2, err = lancia("--guarda")
controlla(out2 == out, "--guarda non fa avanzare il giro", out2)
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
controlla(rip.da_controllare("- riga senza data né lavoro", G) == "", "riga senza data o lavoro: niente")
c, out, err = lancia("--guarda")
controlla("CONTROLLO B" in err and "CONTROLLO" not in out, "il controllo va su stderr, mai nel blocco per Mario", err)
print(f"OK: {ok_n} controlli")
