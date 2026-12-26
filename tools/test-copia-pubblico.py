#!/usr/bin/env python3
# Prova di tools/copia-pubblico.py (B381): due repo finti, la casa e il pubblico. Uso: python3 -I tools/test-copia-pubblico.py
import json, os, shutil, subprocess, sys, tempfile

PROGRAMMA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "copia-pubblico.py")
T = tempfile.mkdtemp(prefix="copia-pubblico-")
CASA, LA = os.path.join(T, "casa"), os.path.join(T, "pubblico")
KP = "docs/kit-progetto/"
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", str(extra)[:500])
        shutil.rmtree(T, ignore_errors=True)
        sys.exit(1)
    ok_n += 1


def git(d, *a):
    r = subprocess.run(["git", "-C", d, "-c", "user.name=p", "-c", "user.email=p@p.invalid", "-c", "commit.gpgsign=false", *a],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def scrivi(d, rel, testo):
    p = os.path.join(d, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(testo)


def leggi(d, rel):
    p = os.path.join(d, *rel.split("/"))
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else None


def elenco(*da):
    """casa/elenco.txt coi testi `da`: un modello si scrive col nome che avrà nel progetto."""
    m = "casa/modelli/"
    scrivi(CASA, "casa/elenco.txt", "".join(f"modello  {x[len(m):-len('.modello')]}\n" if x.startswith(m) else f"uguale  {x}\n" for x in da))


def lancia(*a):
    r = subprocess.run([sys.executable, "-I", PROGRAMMA, *(a or ("--in", LA))], cwd=CASA, capture_output=True, text=True)
    assert "Traceback" not in r.stderr, r.stderr
    return r.returncode, r.stdout.strip()


def tutto(d):
    return {p: leggi(d, p) for p in git(d, "ls-files", "-co").splitlines()}


for d in (CASA, LA):
    os.makedirs(d)
    git(d, "init", "-q", "-b", "main")
SERVONO = ("tools/manifesto-kit.py", "tools/test-manifesto-kit.py", "tools/test-kit-pulito.py", "tools/pubblica-kit.py", "tools/classe-cambio.py",
           "casa/guscio/attiva.py", "casa/guscio/impacchetta.py")
KIT = ("tools/uno.py", "casa/modelli/CLAUDE.md.modello", KP + "REGOLE.md", KP + "VERSIONE")
LISTE = ("casa/host-permessi.txt", "casa/pulito-eccezioni.txt")  # le legge la pulizia che il robot di là fa su sé stesso
for p in KIT + SERVONO + LISTE + ("casa/modelli/valori-finti.json",):
    scrivi(CASA, p, f"testo di {p}\n")
scrivi(CASA, "casa/fuori-dal-kit.txt", "\n".join(SERVONO + ("tools/solo-qui.py",)) + "\n")
scrivi(CASA, "casa/tolti.txt", "# niente\n")
scrivi(CASA, KP + "REGOLE.md", "# Regole · Kit 9\n- una\n")
for p in ("archivio/messaggi-mario/2026-12.md", "docs/DA-FARE.md", ".claude/settings.json", "proposte/a.md", "tools/solo-qui.py"):
    scrivi(CASA, p, "segreto della casa\n")
scrivi(CASA, "casa/nomi-privati.txt", "# nomi che non escono\nProgetto Segreto\nalbergo.invalid\n")
elenco(*KIT)
scrivi(CASA, KP + "MANIFESTO.json", json.dumps({"file": []}))  # vecchio: dopo il cambio lo scrive solo il robot di là
os.chmod(os.path.join(CASA, "tools", "uno.py"), 0o755)
for p, t in ((KP + "REGOLE.md", "# Regole · Kit 100\n- vecchia\n"), (KP + "VERSIONE", "Kit 100\n"), ("casa/pubblicata.json", "{}\n"),
             ("casa/esito.json", "{}\n"), (".github/workflows/pubblica.yml", "robot\n"), ("README.md", "ciao\n"), ("tools/vecchio.py", "via\n")):
    scrivi(LA, p, t)
git(LA, "add", "-A")
git(LA, "commit", "-q", "-m", "inizio")

controlla(lancia("--in", CASA)[0] == 2 and lancia("--in", T)[0] == 2, "la casa stessa, o una cartella senza git: uso sbagliato")
controlla(lancia("--in", LA, "--da-dove") == (3, ""), "nessuna copia ancora: niente sha")
c, u = lancia()
controlla(c == 0 and "tolti 1: tools/vecchio.py" in u, "copia: dice nuovi, cambiati, tolti", u)
di_la = tutto(LA)
controlla(not any("segreto della casa" in (t or "") for t in di_la.values()) and "casa/nomi-privati.txt" not in di_la, "diari, impostazioni e lista dei nomi non escono", sorted(di_la))
controlla(set(di_la) - {"tools/vecchio.py"} == set(KIT) | set(SERVONO) | set(LISTE) | {
          "casa/elenco.txt", "casa/fuori-dal-kit.txt", "casa/tolti.txt", "casa/modelli/valori-finti.json", "casa/pubblicata.json", "casa/esito.json",
          ".github/workflows/pubblica.yml", "README.md"}, "di là c'è la lista chiusa e niente di più", sorted(di_la))
controlla(di_la[KP + "REGOLE.md"] == "# Regole · Kit 100\n- una\n", "REGOLE: testo nuovo, prima riga di là", di_la[KP + "REGOLE.md"])
controlla(di_la[KP + "VERSIONE"] == "Kit 100\n" and di_la[".github/workflows/pubblica.yml"] == "robot\n" and di_la["README.md"] == "ciao\n", "i file del robot e del repo di là restano")
controlla(os.access(os.path.join(LA, "tools", "uno.py"), os.X_OK), "il permesso di esecuzione viaggia")
controlla(lancia()[0] == 3, "secondo giro uguale: niente di nuovo")
SHA = "a" * 40
git(LA, "add", "-A")
git(LA, "commit", "-q", "-m", f"Kit dalla casa\n\nDalla casa {SHA}")
git(LA, "commit", "-q", "--allow-empty", "-m", "Kit 101")
controlla(lancia("--in", LA, "--da-dove") == (0, SHA), "lo sha dell'ultima copia, anche dopo i commit del robot")

prima = tutto(LA)
scrivi(CASA, "tools/uno.py", "x\nvale per Progetto Segreto e basta\n")
c, u = lancia()
controlla(c == 1 and "tools/uno.py:2: «Progetto Segreto»" in u and tutto(LA) == prima, "nome privato: fermo, col posto giusto, e di là niente cambia", u)
scrivi(CASA, "tools/uno.py", "x\n")
for cattivo in ("archivio/messaggi-mario/2026-12.md", "docs/DA-FARE.md", ".claude/settings.json", "proposte/a.md", "casa/nomi-privati.txt"):
    elenco(*KIT, cattivo)
    c, u = lancia()
    controlla(c == 1 and f"{cattivo}: non può uscire" in u and tutto(LA) == prima, f"{cattivo} infilato nell'elenco: fermo", u)
os.symlink(os.path.join(CASA, "archivio", "messaggi-mario", "2026-12.md"), os.path.join(CASA, "tools", "finto.py"))
elenco(*KIT, "tools/finto.py")
controlla(lancia()[0] == 1 and "è un link" in lancia()[1], "link verso un diario: fermo", lancia()[1])
os.remove(os.path.join(CASA, "tools", "finto.py"))
elenco(*KIT)
scrivi(CASA, "tools/nuovo.py", "nuovo\n")
c, u = lancia()
controlla(c == 1 and "tools/nuovo.py" in u and tutto(LA) == prima, "file nuovo fuori dai due elenchi: fermo", u)
elenco(*KIT, "tools/nuovo.py")
c, u = lancia()
controlla(c == 0 and leggi(LA, "tools/nuovo.py") == "nuovo\n", "file nuovo del kit col MANIFESTO vecchio: parte lo stesso", u)
prima = tutto(LA)
os.remove(os.path.join(CASA, "casa", "nomi-privati.txt"))
controlla(lancia()[0] == 1 and tutto(LA) == prima, "senza la lista dei nomi non parte")

# La copia VERA della casa, con dentro gli stessi controlli che fa il robot di là: coi file finti i due buchi del 22/12/2026
# (liste della pulizia e classe-cambio.py non copiati) non si vedevano, e il primo kit pubblico sarebbe stato rosso.
VERA = os.path.dirname(os.path.dirname(os.path.abspath(PROGRAMMA)))
if os.path.isfile(os.path.join(VERA, "casa", "nomi-privati.txt")):
    di_la = os.path.join(T, "vera")
    os.makedirs(di_la)
    git(di_la, "init", "-q", "-b", "main")
    scrivi(di_la, ".gitignore", "__pycache__/\n*.pyc\n")
    for p in (KP + "VERSIONE", KP + "IMPRONTE.txt", "casa/pubblicata.json"):  # questi e .gitignore li mette la prima copia, a mano
        scrivi(di_la, p, leggi(VERA, p))
    r = subprocess.run([sys.executable, "-I", PROGRAMMA, "--in", di_la], cwd=VERA, capture_output=True, text=True)
    controlla(r.returncode == 0, "copia vera: parte", r.stdout + r.stderr)
    for prova in (("tools/test-manifesto-kit.py",), ("tools/test-kit-pulito.py", "--giro")):
        r = subprocess.run([sys.executable, "-I", *prova], cwd=di_la, capture_output=True, text=True)
        controlla(r.returncode == 0, f"copia vera: di là {prova[0]} è verde", (r.stdout + r.stderr)[-400:])
shutil.rmtree(T, ignore_errors=True)
print(f"OK copia-pubblico: {ok_n} controlli")
