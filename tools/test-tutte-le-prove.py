#!/usr/bin/env python3
# Prova di tools/tutte-le-prove.py (C10 B3). Solo cartelle FINTE con prove finte: mai le prove vere (niente giri
# dentro i giri). Uno strumento che dà il verde va provato: se sbaglia lui, sbagliano tutti i giri dopo.
# Uso: python3 -I tools/test-tutte-le-prove.py
import os
import re
import subprocess
import sys
import tempfile
import time

QUI = os.path.dirname(os.path.abspath(__file__))
STR = os.path.join(QUI, "tutte-le-prove.py")
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", str(extra)[:600])
        sys.exit(1)
    ok_n += 1


def gira(cartella, *opz, fuso=None, **altro):
    r = subprocess.run([sys.executable, "-I", STR, "--cartella", cartella, *opz], stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, timeout=90, env=dict(os.environ, **({"TZ": fuso} if fuso else {}), **altro))
    return r.returncode, r.stdout + r.stderr


def nuova(base, nome, **prove):
    """Cartella finta `<base>/<nome>/tools` con una prova per voce (`a_b` diventa `test-a-b.py`)."""
    d = os.path.join(base, nome, "tools")
    os.makedirs(d)
    for chiave, corpo in prove.items():
        with open(os.path.join(d, "test-" + chiave.replace("_", "-") + ".py"), "w", encoding="utf-8") as f:
            f.write(("" if chiave == "zitta" else "print('gira')\n") + corpo)  # una prova vera dice sempre qualcosa (C24-y)
    return d


def vivo(pid):
    try:
        with open(f"/proc/{pid}/stat", encoding="utf-8", errors="replace") as f:
            return f.read().rsplit(")", 1)[1].split()[0] != "Z"
    except (OSError, IndexError):
        return False


VERDE = "print('SPIA-VERDE')\n"
LEGGE = "import sys\nsys.stdin.read()\nprint('SPIA-VERDE')\n"
ROTTA = "import sys\nfor i in range(1, 9):\n    print('riga', i)\nprint()\nsys.exit(1)\n"
ECCEZIONE = "raise RuntimeError('SPIA-ECC')\n"
ESCE3 = "import sys\nprint('x' * 900)\nsys.exit(3)\n"

def muta(base):
    """C24-y: «esce 0» senza una riga non è una prova riuscita: rossa nella casa del kit, avviso in un progetto."""
    d = nuova(base, "muta", uno=VERDE, zitta="import os\nos._exit(0)\n")
    c, u = gira(d)
    controlla(c == 0 and "AVVISO (file del progetto, non del kit) · tools/test-zitta.py: esce 0 senza dire niente" in u, "muta in un progetto: avviso", u)
    os.makedirs(os.path.join(os.path.dirname(d), "casa"))
    open(os.path.join(os.path.dirname(d), "casa", "elenco.txt"), "w").close()
    c, u = gira(d)
    controlla(c == 1 and "ROSSA test-zitta.py · esce 0 senza dire niente" in u and "2 prove · 1 verde · 1 rossa" in u, "muta nella casa: rossa", u)


with tempfile.TemporaryDirectory() as base:
    muta(base)
    # 0 · 24/12: quattro «test-giro-*» insieme si dividono gli stessi posti di lavoro e l'attesa conta nel loro tempo (94 s da sola, oltre 240 in
    # fila: rosse senza un guasto). Una alla volta, con accanto le leggere
    segna = ("import os, sys, time\nd = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), 'ore.txt')\n"
             "def s(x):\n    with open(d, 'a') as f:\n        f.write(f'{x} {os.path.basename(sys.argv[0])}\\n')\ns('entra')\ntime.sleep(0.4)\ns('esce')\n")
    d = nuova(base, "grandi", giro_uno=segna, giro_due=segna, giro_tre=segna, altra_uno=segna, altra_due=segna, altra_tre=segna)
    c, u = gira(d)
    dentro, piene, accanto = set(), 0, False
    with open(os.path.join(d, "ore.txt"), encoding="utf-8") as f:
        for verso, nome in (r.split() for r in f):
            (dentro.add if verso == "entra" else dentro.discard)(nome)
            piene = max(piene, sum("giro" in n for n in dentro))
            accanto = accanto or len({"giro" in n for n in dentro}) == 2
    controlla(c == 0 and u.strip().startswith("6 prove · 6 verdi"), "0 le grandi e le leggere girano tutte", u)
    controlla(piene == 1 and accanto, "0 una prova grande alla volta, con accanto le leggere", (piene, accanto))

    # 1 · tutte verdi: esce 0, una riga sola, le verdi tacciono; la tastiera è chiusa (una prova la legge)
    d = nuova(base, "verdi", uno=VERDE, due=VERDE, legge=LEGGE)
    c, u = gira(d)
    controlla(c == 0, "1 tutte verdi → esce 0", u)
    controlla(u.strip().startswith("3 prove · 3 verdi · 0 rosse · ") and u.strip().endswith("(4 alla volta)"),
              "1 il totale", u)
    controlla(len(u.strip().splitlines()) == 1 and "SPIA-VERDE" not in u and "ROSSA" not in u, "1 le verdi tacciono", u)

    # 1b (B455) · una verde che dice «AVVISO (file del progetto…)»: esce 0 e la riga si vede
    d = nuova(base, "avviso", uno=VERDE, storto="print('AVVISO (file del progetto, non del kit) · docs/DA-FARE.md: C1 storta')\n")
    c, u = gira(d)
    controlla(c == 0 and u.count("AVVISO (file del progetto, non del kit) · docs/DA-FARE.md: C1 storta") == 1, "1b l'avviso si vede", u)

    # 2 · una rossa: esce 1 col suo nome e le ultime 5 righe non vuote, non di più
    d = nuova(base, "una-rossa", uno=VERDE, due=VERDE, tre=VERDE, rotta=ROTTA)
    c, u = gira(d)
    controlla(c == 1, "2 una rossa → esce 1", u)
    controlla("ROSSA test-rotta.py · esce 1" in u, "2 il nome della rossa", u)
    controlla("    riga 4\n" in u and "    riga 8\n" in u and "riga 3" not in u, "2 le ultime 5 righe", u)
    controlla("4 prove · 3 verdi · 1 rossa · " in u, "2 il totale", u)
    d = nuova(base, "rossa-che-parla", uno=VERDE, parla="print('ok uno')\nprint('FALLITA: il bordo · manca')\nraise SystemExit(1)\n")
    c, u = gira(d)
    controlla(c == 1 and "\nROSSA test-parla.py · esce 1 · FALLITA: il bordo · manca\n" in "\n" + u, "2 il perché sta nella riga del nome (C29)", u)
    d = nuova(base, "rossa-che-cade", uno=VERDE, cade="raise OSError('cartella piena')\n")
    c, u = gira(d)
    controlla(c == 1 and "\nROSSA test-cade.py · esce 1 · OSError: cartella piena\n" in "\n" + u, "2 caduta senza FALLITA: l'ultima riga (C29)", u)
    controlla("test-uno.py" not in u, "2 le verdi non si nominano", u)

    # 3 · errore di Python e codice diverso da 1: rosse tutte e due; la riga lunga è tagliata
    d = nuova(base, "errori", eccezione=ECCEZIONE, esce3=ESCE3)
    c, u = gira(d)
    controlla(c == 1 and "RuntimeError: SPIA-ECC" in u, "3 l'errore di Python si vede", u)
    controlla("ROSSA test-esce3.py · esce 3" in u and "2 prove · 0 verdi · 2 rosse · " in u, "3 esce 3 è rossa", u)
    controlla("x" * 300 in u and "x" * 301 not in u, "3 riga tagliata a 300", u[:200])

    # C24 E: in ogni prova il riordino automatico di git è spento, e le voci che l'ambiente ha già restano
    d = nuova(base, "riordino", conta="import os, subprocess, sys\n"
              "print([subprocess.run(['git', 'config', '--get', x], cwd='/', capture_output=True, text=True).stdout.strip() for x in ('gc.auto', 'prova.mia')])\n"
              "sys.exit(1)\n")
    pulito = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_COUNT": ""}
    c, u = gira(d, **pulito)
    controlla("['0', '']" in u, "C24 E: gc.auto è 0 dentro una prova", u)
    c, u = gira(d, **{**pulito, "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "prova.mia", "GIT_CONFIG_VALUE_0": "sì"})
    controlla("['0', 'sì']" in u, "C24 E: la voce che c'era già resta", u)

    # C24-d (24/12): a macchina carica 7 prove su 118 rosse solo perché lente, con ogni tetto di tempo provato. Dopo `--tempo` conta il
    # LAVORO del processore: chi lavora va avanti, chi non lavora più o gira a vuoto si ferma, e c'è un tetto a tutto
    BRUCIA = "import subprocess, sys\nfor _ in %s:\n    subprocess.run([sys.executable, '-c', 'import time\\nt = time.process_time()\\nwhile time.process_time() < t + 0.15: pass'])\n"
    d = nuova(base, "lavora", lenta=BRUCIA % "range(30)")
    c, u = gira(d, "--tempo", "2")
    controlla(c == 0 and "1 prova · 1 verde" in u, "4a lenta ma al lavoro, oltre il suo tempo: verde", u)
    d = nuova(base, "figlio-suo", staccato="import subprocess, sys\nsubprocess.run([sys.executable, '-c', 'import time\\nfor _ in range(40):\\n"
              "    t = time.process_time()\\n    while time.process_time() < t + 0.03: pass\\n    time.sleep(0.12)'], start_new_session=True)\n")
    c, u = gira(d, "--tempo", "2")
    controlla(c == 0 and "1 prova · 1 verde" in u, "4a conta anche il lavoro di un figlio con una sessione sua", u)
    d = nuova(base, "a-vuoto", ciclo="import time\nt = time.time()\nwhile time.time() < t + 60:\n    pass\n",
              sonnecchia="import time\nfor _ in range(1200):\n    time.sleep(0.05)\n")  # finiti: se il programma è rotto non restano accesi
    t0 = time.monotonic()
    c, u = gira(d, "--tempo", "2")
    controlla(c == 1 and re.search(r"ROSSA test-ciclo\.py · gira a vuoto: un processo solo ha lavorato \d s", u), "4b un giro senza fine si ferma, e si dice", u)
    controlla(re.search(r"ROSSA test-sonnecchia\.py · tempo scaduto dopo \d s: da 2 s non lavora più", u), "4b chi si sveglia solo per guardare l'ora non lavora", u)
    controlla(time.monotonic() - t0 < 30, "4b si ferma presto", time.monotonic() - t0)
    d = nuova(base, "senza-fine", infinita=BRUCIA % "range(300)")
    c, u = gira(d, "--tempo", "1", "--tetto", "4")
    controlla(c == 1 and re.search(r"ROSSA test-infinita\.py · tempo scaduto dopo [4-9] s: tetto di 4 s", u), "4c lavora senza finire mai: c'è un tetto", u)

    # 4 · tempo scaduto = rossa, e il figlio della prova non resta appeso
    segno = os.path.join(base, "pid-figlio")
    lenta = ("import subprocess, sys, time\n"
             "p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])\n"
             f"open({segno!r}, 'w').write(str(p.pid))\n"
             "print('SPIA-PRIMA', flush=True)\ntime.sleep(120)\n")
    d = nuova(base, "lenta", lenta=lenta, uno=VERDE)
    t0 = time.monotonic()
    c, u = gira(d, "--tempo", "2")
    durata = time.monotonic() - t0
    controlla(c == 1 and re.search(r"ROSSA test-lenta\.py · tempo scaduto dopo \d s: da 2 s non lavora più", u), "4 bloccata → rossa", u)
    controlla("SPIA-PRIMA" in u and "2 prove · 1 verde · 1 rossa · " in u, "4 coda e totale", u)
    controlla(durata < 30, "4 non aspetta la prova lenta", durata)
    pid = int(open(segno).read())
    fine = time.monotonic() + 5
    while vivo(pid) and time.monotonic() < fine:
        time.sleep(0.1)
    controlla(not vivo(pid), "4 il figlio della prova è fermo", pid)

    # 5 · insieme davvero: 4 prove che si aspettano a vicenda; una alla volta non si incontrano (controprova)
    def incontro(dove, attesa):
        return ("import os, sys, time\n"
                f"d = {dove!r}\n"
                "mio = os.path.join(d, 'qui-%d' % os.getpid())\n"
                "open(mio, 'w').close()\n"
                f"fine = time.monotonic() + {attesa}\n"
                "while time.monotonic() < fine:\n"
                "    if len(os.listdir(d)) >= 4:\n        sys.exit(0)\n"
                "    time.sleep(0.05)\n"
                "os.remove(mio)\nprint('SOLA')\nsys.exit(1)\n")  # chi resta sola toglie il suo segno
    for nome, attesa, opz, atteso in (("insieme", 30, (), 0), ("in-fila", 0.4, ("--insieme", "1"), 1)):
        piazza = os.path.join(base, "piazza-" + nome)
        os.makedirs(piazza)
        d = nuova(base, nome, **{f"p{i}": incontro(piazza, attesa) for i in range(4)})
        c, u = gira(d, *opz)
        controlla(c == atteso, f"5 {nome} → esce {atteso}", u)
    controlla("4 prove · 0 verdi · 4 rosse · " in u and "(1 alla volta)" in u, "5 in fila: 4 rosse", u)

    # 6 · mai più di N insieme (qui 2 su 6 prove)
    sala = os.path.join(base, "sala")
    troppi = os.path.join(base, "TROPPI")
    os.makedirs(sala)
    tetto = ("import os, time\n"
             f"mio = os.path.join({sala!r}, str(os.getpid()))\n"
             "open(mio, 'w').close()\n"
             f"if len(os.listdir({sala!r})) > 2:\n    open({troppi!r}, 'w').close()\n"
             "time.sleep(0.3)\nos.remove(mio)\n")
    d = nuova(base, "tetto", **{f"p{i}": tetto for i in range(6)})
    c, u = gira(d, "--insieme", "2")
    controlla(c == 0 and "6 prove · 6 verdi · 0 rosse · " in u and "(2 alla volta)" in u, "6 il giro a 2", u)
    controlla(not os.path.exists(troppi), "6 mai più di 2 insieme")

    # 7 · ordine fisso (alfabetico, non d'arrivo) e cartella di lavoro = la radice, come a mano
    d = nuova(base, "ordine", a="import os, sys, time\ntime.sleep(0.6)\nprint('CWD', os.getcwd())\nsys.exit(1)\n",
              b="import sys\nsys.exit(1)\n")
    c, u = gira(d)
    controlla(c == 1 and 0 <= u.find("ROSSA test-a.py") < u.find("ROSSA test-b.py"), "7 ordine alfabetico", u)
    controlla("CWD " + os.path.realpath(os.path.dirname(d)) in u.replace(os.path.dirname(d), os.path.realpath(
        os.path.dirname(d))), "7 parte dalla radice", u)

    # 8 · --tempi: in fondo le più lente
    d = nuova(base, "tempi", lenta="import time\ntime.sleep(1.2)\n", uno=VERDE)
    c, u = gira(d, "--tempi")
    controlla(c == 0 and u.strip().splitlines()[-1].startswith("più lente: test-lenta.py 1 s"), "8 le più lente", u)

    # 9 · uso sbagliato: mai un «tutto verde» senza prove
    vuota = os.path.join(base, "vuota")
    os.makedirs(vuota)
    c, u = gira(vuota)
    controlla(c == 2 and "nessuna prova" in u, "9 cartella vuota → esce 2", u)
    c, u = gira(os.path.join(base, "non-esiste"))
    controlla(c == 2 and "non c'è" in u, "9 cartella che non c'è → esce 2", u)
    c, u = gira(d, "--insieme", "0")
    controlla(c == 2, "9 --insieme 0 → esce 2", u)

    # 11 · esito del giro in .git/ (E44, C19 T5): solo il giro VERO (le prove accanto al lanciatore), mai --cartella
    import json
    import shutil
    prog = os.path.join(base, "esito")
    d = nuova(base, "esito", uno=VERDE)
    for nome in ("tutte-le-prove.py", "lavoro.py"):
        shutil.copy(os.path.join(QUI, nome), d)
    G = ["git", "-c", "user.name=Prova", "-c", "user.email=prova@example.com"]
    subprocess.run(G + ["init", "-q"], cwd=prog, capture_output=True, timeout=20)
    subprocess.run(G + ["add", "-A"], cwd=prog, capture_output=True, timeout=20)
    subprocess.run(G + ["commit", "-q", "-m", "primo"], cwd=prog, capture_output=True, timeout=20)
    copia, stato = os.path.join(d, "tutte-le-prove.py"), os.path.join(prog, ".git", "lavoro-prove.json")

    def giro_vero(*opz, robot=""):
        # la cartella temporanea è della prova: un giro vero pulisce quelle vecchie (B451), e qui non deve toccare quelle vere
        r = subprocess.run([sys.executable, "-I", copia, *opz], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           timeout=90, cwd=base, env=dict(os.environ, TMPDIR=base, CI=robot))
        return r.returncode, r.stdout + r.stderr

    c, u = giro_vero()
    letto = json.load(open(stato, encoding="utf-8")) if os.path.isfile(stato) else {}
    imp = subprocess.run([sys.executable, "-I", os.path.join(d, "lavoro.py"), "impronta"], cwd=prog, capture_output=True,
                         text=True, timeout=30).stdout.strip()
    controlla(c == 0 and letto.get("prove") == 1 and letto.get("rosse") == 0 and letto.get("impronta") == imp and len(imp) == 64,
              "11 giro vero verde → esito in .git/ con l'impronta dei file", (u, letto))
    if os.path.isfile(os.path.join(QUI, "test-giro-notte.py")):  # solo nella casa: un nome cambiato spegnerebbe il giro corto in silenzio
        with open(os.path.join(QUI, "tutte-le-prove.py"), encoding="utf-8") as f:
            elenco = json.loads("[" + f.read().split("PROVE_CARTE = (", 1)[1].split(")", 1)[0] + "]")
        perse = [x for x in elenco if not os.path.isfile(os.path.join(QUI, x))]
        controlla(elenco and not perse, "11 giro corto: le prove dell'elenco PROVE_CARTE ci sono tutte", perse)
    # Kit 144: dal giro intero verde è cambiata solo una carta del lavoro → girano le sole PROVE_CARTE, e l'esito lo dice; --tutte le fa tutte
    import re
    with open(copia, encoding="utf-8") as f:
        intero = f.read()
    with open(copia, "w", encoding="utf-8") as f:
        f.write(re.sub(r"(?ms)^PROVE_CARTE = \(.*?\)$", 'PROVE_CARTE = ("test-uno.py",)', intero, count=1))
    with open(os.path.join(d, "test-zero.py"), "w", encoding="utf-8") as f:
        f.write(VERDE)
    c, u = giro_vero()
    controlla(c == 0 and "giro corto" not in u and "2 prove" in u, "11 cambiato un programma: giro intero", u)
    os.makedirs(os.path.join(prog, "docs"), exist_ok=True)
    with open(os.path.join(prog, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n")
    c, u = giro_vero()
    controlla(c == 0 and "giro corto: 1 prove su 2" in u and json.load(open(stato, encoding="utf-8")).get("corto") is True, "11 cambiata solo una carta: giro corto, segnato come corto", u)
    with open(copia, encoding="utf-8") as f:
        due = f.read()
    with open(copia, "w", encoding="utf-8") as f:
        f.write(due.replace('PROVE_CARTE = ("test-uno.py",)', 'PROVE_CARTE = ("test-uno.py", "test-solo-della-casa.py")'))
    giro_vero()
    with open(os.path.join(prog, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n- riga\n")
    c, u = giro_vero()
    controlla(c == 0 and "giro corto" not in u and "2 prove" in u, "11 progetto senza le prove misurate nella casa: sempre giro intero", u)
    with open(copia, "w", encoding="utf-8") as f:
        f.write(due)
    giro_vero()
    c, u = giro_vero(robot="true")
    controlla(c == 0 and "giro corto" not in u and "2 prove" in u, "11 sul robot di GitHub (prima di un'uscita): sempre giro intero", u)
    c, u = giro_vero("--tutte")
    controlla(c == 0 and "giro corto" not in u and "corto" not in json.load(open(stato, encoding="utf-8")), "11 --tutte: giro intero lo stesso", u)
    os.remove(os.path.join(d, "test-zero.py"))
    os.remove(os.path.join(prog, "docs", "DA-FARE.md"))
    with open(copia, "w", encoding="utf-8") as f:
        f.write(intero)
    c, u = giro_vero()
    letto = json.load(open(stato, encoding="utf-8"))
    altra = nuova(base, "esito/altra", due=ROTTA)
    c, u = giro_vero("--cartella", altra)
    controlla(c == 1 and json.load(open(stato, encoding="utf-8")) == letto, "11 --cartella non tocca l'esito del giro vero", u)
    finta = os.path.join(d, "uscita-kit.py")  # E98: a giro verde si vede subito se il kit esce davvero (solo nella casa)
    with open(finta, "w", encoding="utf-8") as f:
        f.write("import os, sys\nprint('NON ESCE: manca esci' if sys.argv[1:] == ['pronto'] and os.path.isdir('tools') else 'BOH')\nsys.exit(1)\n")
    c, u = giro_vero()
    controlla(c == 0 and u.strip().endswith("uscita del kit: NON ESCE: manca esci"), "11 casa del kit, giro verde: dice se il kit esce", u)
    c, u = giro_vero("--cartella", nuova(base, "esito/terza", tre=VERDE))
    controlla(c == 0 and "uscita del kit" not in u, "11 prove finte con --cartella: dell'uscita non parla", u)
    with open(os.path.join(d, "test-due.py"), "w", encoding="utf-8") as f:
        f.write(ROTTA)
    c, u = giro_vero()
    controlla("uscita del kit" not in u, "11 giro rosso: dell'uscita non parla", u)
    os.remove(finta)
    letto = json.load(open(stato, encoding="utf-8"))
    controlla(c == 1 and letto.get("prove") == 2 and letto.get("rosse") == 1, "11 giro vero con una rossa → esito rosso", (u, letto))
    os.remove(os.path.join(d, "lavoro.py"))
    os.remove(stato)
    c, u = giro_vero()
    controlla(c == 1 and not os.path.exists(stato) and "Traceback" not in u, "11 senza lavoro.py: il giro va lo stesso, nessun esito", u)

    # 10 · prova lunga per natura (LUNGHE, 18/12): test-pacchetto-nuovo ha il suo tetto, non quello di --tempo
    d = nuova(base, "lunghe", pacchetto_nuovo="import time\ntime.sleep(3)\nprint('SPIA-VERDE')\n",
              lenta="import time\ntime.sleep(3)\n")
    c, u = gira(d, "--tempo", "1")
    controlla(c == 1 and "ROSSA test-lenta.py · tempo scaduto dopo " in u and "test-pacchetto-nuovo" not in u,
              "10 test-pacchetto-nuovo non scade col tetto corto, le altre sì", u)

# 11 · E89: ogni prova gira con un orologio dove NON è il giorno italiano, qualunque sia l'ora: un programma che prende
# «oggi» dalla macchina è rosso qui, non a mezzanotte in un progetto. Si guardano tutte le 24 ore, senza aspettarle
with tempfile.TemporaryDirectory() as base:
    d = nuova(base, "orologio", giorno="import datetime, zoneinfo\n"
              "roma = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Rome')).date()\n"
              "print('SPIA-GIORNO'); raise SystemExit(0 if datetime.date.today() != roma else 1)")
    c, u = gira(d, fuso="Europe/Rome")  # fisso: dentro il giro della casa il fuso è già quello di un altro giorno
    controlla(c == 1, "11 in un progetto l'orologio non si tocca: le prove sue non devono annullare il kit (G2-13)", u)
    casa = os.path.join(os.path.dirname(d), "casa")
    os.makedirs(casa)
    open(os.path.join(casa, "elenco.txt"), "w").close()
    c, u = gira(d, fuso="Europe/Rome")
    controlla(c == 0, "11 nella casa del kit, dentro una prova «oggi» della macchina non è il giorno italiano", u)
import datetime as _dt, importlib.util as _iu, zoneinfo as _zi
_s = _iu.spec_from_file_location("tlp", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tutte-le-prove.py"))
_m = _iu.module_from_spec(_s); _s.loader.exec_module(_m)
for mese in (1, 7):  # ora solare e ora legale
    for ora in range(24):
        roma = _dt.datetime(2026, mese, 15, ora, 59, tzinfo=_zi.ZoneInfo("Europe/Rome"))
        la = roma.astimezone(_zi.ZoneInfo(_m.altro_giorno(ora)))
        controlla(la.date() != roma.date(), f"11 alle {ora}:59 di un giorno del mese {mese}: altro giorno", la)

# 12 · B451 (24/12): le prove lasciano in giro le loro cartelle temporanee (29.811 in /tmp, disco al 98 %). Il giro ne usa
# una sola, sua, e alla fine la toglie; `--pulisci` toglie quelle vecchie, con una regola stretta
import shutil as _sh, signal as _sg

LASCIA = ("import os, tempfile\n"
          "for d in (tempfile.mkdtemp(), tempfile.mkdtemp(prefix='nota-')):\n"
          "    open(os.path.join(d, 'file'), 'w').write('x')\n"
          "print('SPIA-TMP', tempfile.gettempdir())\n")


def gira_in(tmp, programma, *opz, cloud=False):
    amb = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_REMOTE"}
    amb.update(TMPDIR=tmp, **({"CLAUDE_CODE_REMOTE": "true"} if cloud else {}))
    r = subprocess.run([sys.executable, "-I", programma, *opz], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                       timeout=90, env=amb)
    return r.returncode, r.stdout + r.stderr


with tempfile.TemporaryDirectory() as base:
    tmp = os.path.join(base, "t")
    os.makedirs(tmp)
    d = nuova(base, "lascia", lascia=LASCIA, uno=VERDE)
    c, u = gira_in(tmp, STR, "--cartella", d)
    controlla(c == 0 and os.listdir(tmp) == [], "12 giro verde: nella cartella temporanea non resta niente", (u, os.listdir(tmp)))
    rossa = nuova(base, "lascia-rossa", lascia=LASCIA + "raise SystemExit(1)\n")
    c, u = gira_in(tmp, STR, "--cartella", rossa)
    controlla(c == 1 and os.sep + "giro-prove-" in u and os.listdir(tmp) == [],
              "12 giro rosso: la prova lavorava nella cartella del giro, e non resta niente", (u, os.listdir(tmp)))

    # fermato da fuori (SIGTERM, come fa `timeout`): le prove si fermano e la cartella del giro va via lo stesso
    segno = os.path.join(base, "pid-lenta")
    lenta = nuova(base, "ferma", lenta=LASCIA + f"import time\nopen({segno!r}, 'w').write(str(os.getpid()))\ntime.sleep(120)\n")
    p = subprocess.Popen([sys.executable, "-I", STR, "--cartella", lenta], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, env=dict(os.environ, TMPDIR=tmp))
    fine = time.monotonic() + 30
    while not (os.path.exists(segno) and open(segno).read()) and time.monotonic() < fine:
        time.sleep(0.05)
    pid = int(open(segno).read())
    p.send_signal(_sg.SIGTERM)
    u = p.communicate(timeout=30)[0]
    controlla(p.returncode == 130 and "interrotto" in u, "12 fermato da fuori → dice «interrotto» ed esce 130", (p.returncode, u))
    fine = time.monotonic() + 5
    while vivo(pid) and time.monotonic() < fine:
        time.sleep(0.1)
    controlla(not vivo(pid) and os.listdir(tmp) == [], "12 fermato da fuori: prova ferma e niente lasciato", (pid, os.listdir(tmp)))

    def cartella(nome, giorni=0, dentro="file"):
        q = os.path.join(tmp, nome)
        os.makedirs(q)
        open(os.path.join(q, dentro), "w").close()
        if giorni:
            quando = time.time() - giorni * 86400
            os.utime(os.path.join(q, dentro), (quando, quando))
            os.utime(q, (quando, quando))
        return q

    aiuti = []

    def scena():
        """Vecchie di due giorni: due delle prove (nome di Python, prefisso di una prova), una col prefisso di nessuno, una col
        nome corto, un FILE col nome giusto, una dove lavora un processo vivo, un giro morto e uno vivo. Giovani: una di
        Python e un giro appena nato."""
        while aiuti:
            a = aiuti.pop()
            a.terminate()
            a.wait(timeout=10)
        for n in os.listdir(tmp):
            q = os.path.join(tmp, n)
            _sh.rmtree(q) if os.path.isdir(q) else os.remove(q)
        for nome in ("tmpabcdefgh", "nota-abcdefgh", "altro-abcdefgh", "tmpabc"):
            cartella(nome, 2)
        cartella("tmpzzzzzzzz")
        cartella("giro-prove-mortoooo", 2, ".vivo")
        cartella("giro-prove-appenana", 0, ".vivo")
        viva, usata = cartella("giro-prove-vivaaaaa", 2, ".vivo"), cartella("tmpusata000", 2)
        open(os.path.join(tmp, "tmpfile0000"), "w").close()
        os.utime(os.path.join(tmp, "tmpfile0000"), (1, 1))
        tiene = "import fcntl, sys, time\nf = open(sys.argv[1])\nfcntl.flock(f, fcntl.LOCK_EX)\nprint('ok', flush=True)\ntime.sleep(90)\n"
        for cmd, dove in (([sys.executable, "-c", tiene, os.path.join(viva, ".vivo")], base),
                          ([sys.executable, "-c", "import time\nprint('ok', flush=True)\ntime.sleep(90)\n"], usata)):
            a = subprocess.Popen(cmd, cwd=dove, stdout=subprocess.PIPE, text=True)
            a.stdout.readline()
            aiuti.append(a)
        quando = time.time() - 2 * 86400
        os.utime(usata, (quando, quando))

    TUTTE = {"tmpabcdefgh", "nota-abcdefgh", "altro-abcdefgh", "tmpabc", "tmpzzzzzzzz", "giro-prove-mortoooo",
             "giro-prove-appenana", "giro-prove-vivaaaaa", "tmpusata000", "tmpfile0000"}
    scena()
    c, u = gira_in(tmp, STR, "--cartella", d, "--pulisci")
    controlla(c == 0 and set(os.listdir(tmp)) == TUTTE - {"giro-prove-mortoooo"} and "pulizia: 1 cartella" in u,
              "12 --pulisci fuori dal cloud: solo il giro morto, le cartelle vecchie non si toccano", (u, sorted(os.listdir(tmp))))
    scena()
    c, u = gira_in(tmp, STR, "--cartella", d, "--pulisci", cloud=True)
    controlla(c == 0 and set(os.listdir(tmp)) == TUTTE - {"giro-prove-mortoooo", "tmpabcdefgh", "nota-abcdefgh"}
              and "pulizia: 3 cartelle" in u,
              "12 --pulisci in cloud: via le vecchie delle prove e il giro morto; restano le giovani, quelle di altri, quella "
              "in uso, il giro vivo e il file", (u, sorted(os.listdir(tmp))))
    c, u = gira_in(tmp, STR, "--cartella", d, "--pulisci", cloud=True)
    controlla(c == 0 and "niente da togliere" in u, "12 --pulisci una seconda volta: niente da togliere", u)
    scena()
    c, u = gira_in(tmp, STR, "--cartella", d, cloud=True)
    controlla(c == 0 and set(os.listdir(tmp)) == TUTTE and "pulizia" not in u,
              "12 un giro con --cartella (prove finte) non pulisce niente di vecchio", (u, sorted(os.listdir(tmp))))
    copia = os.path.join(d, "tutte-le-prove.py")
    _sh.copy(STR, copia)
    c, u = gira_in(tmp, copia, cloud=True)
    controlla(c == 0 and set(os.listdir(tmp)) == TUTTE - {"giro-prove-mortoooo", "tmpabcdefgh", "nota-abcdefgh"}
              and u.startswith("pulizia: 3 cartelle") and "2 prove · 2 verdi · 0 rosse · " in u,
              "12 il giro VERO in cloud pulisce prima di partire e lo dice in una riga", (u, sorted(os.listdir(tmp))))
    while aiuti:
        a = aiuti.pop()
        a.terminate()
        a.wait(timeout=10)


print(f"OK · {ok_n} controlli · ERRORI 0")
