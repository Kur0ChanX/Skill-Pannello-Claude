#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/kit-push.py (C17 K16): il cancello al push della casa del kit. I 9 casi del piano in
# repo finti con un «origin» finto e i programmi veri della casa copiati dentro (pubblica-kit.py, classe-cambio.py,
# manifesto-kit.py, test-file-del-si.py). Nessun file vero del progetto, niente rete. Uso: python3 -I tools/test-kit-push.py
# Fuori dalla casa (niente tools/pubblica-kit.py qui accanto) non c'è niente da provare: «salto: non sono la casa».
# Controprova: `--hook <file>` prova un altro hook al posto di quello vero (uno sbagliato deve dare FALLITA).
import json, os, shutil, subprocess, sys, tempfile, time

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(os.path.dirname(QUI), ".claude", "hooks", "kit-push.py")
if len(sys.argv) == 3 and sys.argv[1] == "--hook":
    HOOK = os.path.abspath(sys.argv[2])
PROGRAMMI = ("pubblica-kit.py", "classe-cambio.py", "manifesto-kit.py", "test-file-del-si.py")
if not all(os.path.isfile(os.path.join(QUI, p)) for p in PROGRAMMI):
    print("salto: non sono la casa")
    sys.exit(0)
RAMO = "claude/prova"
GUARDIA = ".claude/hooks/guardia.py"
KP = "docs/kit-progetto/"
BASE = {
    "casa/elenco.txt": f"# kit finto\nuguale  {GUARDIA}\nuguale  {KP}PREFERENZE-CHAT.txt\nuguale  {KP}REGOLE.md\n"
                       f"uguale  {KP}VERSIONE\n",
    "casa/fuori-dal-kit.txt": "# solo di qui\n" + "".join(f"tools/{p}\n" for p in PROGRAMMI),
    GUARDIA: "print('guardia')\n",
    ".gitignore": "__pycache__/\n",  # come nei progetti veri: pubblica-kit.py carica test-file-del-si.py
    KP + "REGOLE.md": "# Regole di lavoro · Kit 81 · 01/12/2026\n- una regola\n",
    KP + "VERSIONE": "Kit 81 · 01/12/2026 · Preferenze v43 · impronta 00000000\n",
    KP + "PREFERENZE-CHAT.txt": "v43 · 04/12/2026 · preferenze finte\n",
}
FRASE = "sì, procedi pure con il cambio della guardia"
CARTELLA = tempfile.mkdtemp(prefix="test-kit-push-")
fallite = []


class Repo:
    def __init__(self):
        self.d = tempfile.mkdtemp(dir=CARTELLA)
        origin = self.d + ".origin.git"
        subprocess.run(["git", "init", "-q", "--bare", origin], check=True)
        self.git("init", "-q")
        self.git("checkout", "-q", "-b", RAMO)
        for p, t in BASE.items():
            self.scrivi(p, t)
        os.makedirs(os.path.join(self.d, "tools"), exist_ok=True)
        for p in PROGRAMMI:
            shutil.copy(os.path.join(QUI, p), os.path.join(self.d, "tools", p))
        self.commit("base", ora="10:00")
        self.git("remote", "add", "origin", origin)
        self.git("push", "-q", "origin", RAMO)

    def git(self, *a, env=None):
        r = subprocess.run(["git", *a], cwd=self.d, capture_output=True, text=True, env=env)
        if r.returncode:
            raise RuntimeError(f"git {a}: {r.stderr}")
        return r.stdout.strip()

    def scrivi(self, p, t):
        q = os.path.join(self.d, *p.split("/"))
        os.makedirs(os.path.dirname(q), exist_ok=True)
        with open(q, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)

    def commit(self, msg="cambio", giorno=10, ora="12:30"):
        quando = f"2026-12-{giorno:02d}T{ora}:00+01:00"
        env = dict(os.environ, GIT_AUTHOR_DATE=quando, GIT_COMMITTER_DATE=quando, GIT_AUTHOR_NAME="Claude",
                   GIT_COMMITTER_NAME="Claude", GIT_AUTHOR_EMAIL="finto@example.invalid",
                   GIT_COMMITTER_EMAIL="finto@example.invalid")
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", msg, env=env)

    def guardia(self, testo="print('guardia, cambiata')\n", si=None, prima_riga=None):
        self.scrivi(GUARDIA, testo)
        if si:
            riga1 = prima_riga or f"Sì di Mario 10/12/2026 12:00: «{FRASE}»"
            self.scrivi(f"proposte/approvate/{si}.md", f"{riga1}\nLettera: (g)\n- {GUARDIA}\n")
        self.commit()

    def archivio(self):
        self.scrivi("archivio/messaggi-mario/2026-12.md", f"# Archivio finto\n\n## 2026-12-10 12:00 · 01FINTO0000\n{FRASE}\n\n")

    def push(self, cmd=f"git push -u origin {RAMO}"):
        dati = json.dumps({"tool_input": {"command": cmd}, "cwd": self.d})
        r = subprocess.run([sys.executable, "-I", HOOK], input=dati, capture_output=True, text=True, timeout=60,
                           env=dict(os.environ, CLAUDE_PROJECT_DIR=self.d))
        try:
            uscita = json.loads(r.stdout)["hookSpecificOutput"]
            return r.returncode, uscita.get("permissionDecision"), uscita.get("permissionDecisionReason", "")
        except (ValueError, KeyError, TypeError):
            return r.returncode, None, r.stdout + r.stderr


def stato(r):
    """La riga di pubblica-kit.py, lanciato come lo lancia l'hook: un silenzio giusto deve venire da una riga vera."""
    base = r.git("merge-base", f"origin/{RAMO}", "HEAD")
    o = subprocess.run([sys.executable, "-I", "tools/pubblica-kit.py", "stato", "--senza-archivio", "--da", base],
                       cwd=r.d, capture_output=True, text=True, timeout=60)
    return (o.stdout.strip().splitlines() or [o.stderr.strip()[-200:]])[-1]


def silenzio_verde(r):
    riga = stato(r)
    return silenzio(r.push()) if riga == "da pubblicare: verde" else f"pubblica-kit.py doveva dire verde, dice: {riga}"


def silenzio(r):
    return True if r[0] == 0 and r[1] is None and not r[2].strip() else f"atteso silenzio, avuto {r}"


def nega(r, *parole):
    return True if r[0] == 0 and r[1] == "deny" and all(p in r[2] for p in parole) else f"atteso deny con {parole}, avuto {r}"


def uno(nome, prova):
    try:
        esito = prova()
    except Exception as e:  # un caso che si rompe è un caso fallito
        esito = f"eccezione {type(e).__name__}: {e}"
    if esito is not True:
        fallite.append(nome)
        print(f"FALLITA {nome}: {esito}")


def caso1():
    r = Repo()
    r.guardia()
    os.remove(os.path.join(r.d, "casa", "elenco.txt"))
    return silenzio(r.push())


def caso2():
    r = Repo()
    r.scrivi("tools/test-nuovo.py", "print('prova nuova')\n")
    r.scrivi("casa/elenco.txt", BASE["casa/elenco.txt"] + "uguale  tools/test-nuovo.py\n")
    r.commit()
    return silenzio_verde(r)


def caso3():
    r = Repo()
    r.guardia()
    return nega(r.push(), GUARDIA, "proposte/LEGGIMI.md")


def caso4():
    r = Repo()
    r.archivio()
    r.guardia(si="2026-12-10-guardia")
    return silenzio_verde(r)


def caso5():
    r = Repo()
    r.guardia()
    return silenzio(r.push('echo "poi faccio git push"'))


def caso6():
    r = Repo()
    r.guardia()
    r.scrivi("tools/pubblica-kit.py", "import time\ntime.sleep(30)\n")
    t = time.time()
    esito = silenzio(r.push())
    return esito if esito is not True or time.time() - t < 20 else f"troppo lento: {time.time() - t:.0f} s"


def caso7():
    r = Repo()
    r.guardia(si="2026-12-10-guardia")  # sì e push nello stesso turno: la frase non è ancora nell'archivio
    return silenzio_verde(r)


def caso8():
    r = Repo()
    r.guardia(si="2026-12-10-guardia", prima_riga=f"Mario ha detto di sì il 10/12: «{FRASE}»")
    return nega(r.push(), "proposte/approvate/2026-12-10-guardia.md", "proposte/LEGGIMI.md")


def caso9():
    r = Repo()
    r.guardia(si="2026-12-10-guardia")
    r.git("push", "-q", "origin", RAMO)
    r.guardia("print('guardia, cambiata di nuovo')\n")
    return nega(r.push(), GUARDIA)


def caso10():  # collaudo di Fable: il giudice rotto non chiude la porta (lo ferma il robot)
    r = Repo()
    r.guardia()
    r.scrivi("tools/classe-cambio.py", "import sys\nsys.exit(2)\n")
    riga = stato(r)
    return silenzio(r.push()) if riga.startswith("ferma: rossa senza sì: classe-cambio.py") else f"riga inattesa: {riga}"


INSIEME = "git add -A && git commit -q -m nastro && git push -q origin HEAD"  # C21-e: commit e push nello stesso comando


def tutti(*esiti):
    return next((e for e in esiti if e is not True), True)


def tutto_del_repo(r):
    """I nomi di tutto ciò che sta in .git e lo stato dei file: il cancello non deve lasciare niente."""
    return sorted(os.path.join(d, n) for d, _, nn in os.walk(os.path.join(r.d, ".git")) for n in nn), r.git("status", "--porcelain")


def caso11():  # il cambio non è ancora in un commit quando il cancello guarda
    r = Repo()
    r.scrivi(GUARDIA, "print('guardia, cambiata')\n")
    prima = tutto_del_repo(r)
    esito = nega(r.push(INSIEME), GUARDIA, "push da solo")
    return tutti(esito, True if tutto_del_repo(r) == prima else "il cancello ha lasciato qualcosa nel repo")


def caso12():
    r = Repo()
    r.scrivi(GUARDIA, "print('guardia, cambiata')\n")
    return nega(r.push("git commit -qam nastro && git push -q origin HEAD"), GUARDIA, "push da solo")


def caso13():  # lo sporco non parte: il push da solo passa, come prima
    r = Repo()
    r.scrivi(GUARDIA, "print('guardia, cambiata')\n")
    return silenzio(r.push())


def caso14():  # il salvataggio di tutti i giorni: soli documenti, commit e push insieme
    r = Repo()
    r.scrivi("docs/DA-FARE.md", "- una nota\n")
    r.scrivi("archivio/C1/nota.md", "nota\n")
    return silenzio(r.push(INSIEME))


def caso15():  # un cambio verde (prova nuova con la sua riga) non ancora salvato
    r = Repo()
    r.scrivi("tools/test-nuovo.py", "print('prova nuova')\n")
    r.scrivi("casa/elenco.txt", BASE["casa/elenco.txt"] + "uguale  tools/test-nuovo.py\n")
    return silenzio(r.push(INSIEME))


def caso16():  # E422: la parola dentro un testo non è il comando
    r = Repo()
    r.scrivi(GUARDIA, "print('guardia, cambiata')\n")
    return tutti(silenzio(r.push('grep -n "git commit" docs/x.md; git push -q origin HEAD')),
                 silenzio(r.push('echo "poi git merge e git commit" && git push -q origin HEAD')))


def caso17():  # un'unione nello stesso comando porta commit che il cancello non può vedere
    r = Repo()
    return tutti(nega(r.push("git merge --no-edit origin/altro && git push -q origin HEAD"), "git merge", "push da solo"),
                 nega(r.push("git pull -q origin altro; git push -q origin HEAD"), "git pull", "push da solo"))


def caso18():  # E422: il messaggio di un commit che nomina un'unione non è un'unione
    r = Repo()
    r.scrivi("docs/DA-FARE.md", "- una nota\n")
    return silenzio(r.push('git commit -qam "dopo git merge; git pull non serve" && git push -q origin HEAD'))


def caso21():  # C24-y: un file seguito e insieme ignorato c'è già nell'ultimo commit: non è un cambio, il cancello tace
    r = Repo()
    r.scrivi(".gitignore", "__pycache__/\n.claude/hooks/\n")
    r.commit()
    r.git("push", "-q", "origin", RAMO)
    r.scrivi("docs/DA-FARE.md", "- una nota\n")
    return silenzio(r.push(INSIEME))


def caso19():  # niente di sporco: commit vuoto e push insieme passano
    r = Repo()
    return silenzio(r.push("git commit -q --allow-empty -m vuoto && git push -q origin HEAD"))


def caso20():  # rosso già in un commit e un documento salvato e mandato insieme: ferma come il caso 3
    r = Repo()
    r.guardia()
    r.scrivi("docs/DA-FARE.md", "- una nota\n")
    return nega(r.push(INSIEME), GUARDIA, "proposte/LEGGIMI.md")


uno("1 progetto senza casa/elenco.txt → silenzio", caso1)
uno("2 nella casa, commit verde (prova nuova con la sua riga) → silenzio", caso2)
uno("3 guardia.py cambiata senza file del sì → deny col nome del file", caso3)
uno("4 lo stesso col file del sì giusto → silenzio", caso4)
uno("5 «git push» dentro un testo → silenzio", caso5)
uno("6 pubblica-kit.py che non risponde entro il tempo → silenzio", caso6)
uno("7 file del sì giusto ma frase non ancora nell'archivio → il push passa", caso7)
uno("8 file del sì scritto male → deny che nomina proposte/LEGGIMI.md", caso8)
uno("9 sì già su origin e cambio nuovo senza un sì nuovo → deny", caso9)
uno("10 giudice rotto (classe-cambio.py esce 2) → silenzio", caso10)
uno("11 cambio importante non salvato, «add, commit e push» insieme → deny, e nel repo non resta niente", caso11)
uno("12 lo stesso con «commit -am» → deny", caso12)
uno("13 cambio importante non salvato e push da solo → silenzio (lo sporco non parte)", caso13)
uno("14 soli documenti, commit e push insieme → silenzio", caso14)
uno("15 prova nuova con la sua riga, commit e push insieme → silenzio", caso15)
uno("21 file importante che git ignora ma segue già, niente di cambiato → silenzio", caso21)
uno("16 «git commit» e «git merge» dentro un testo → silenzio", caso16)
uno("17 merge o pull e push nello stesso comando → deny", caso17)
uno("18 messaggio del commit che nomina merge e pull → silenzio", caso18)
uno("19 commit vuoto e push insieme → silenzio", caso19)
uno("20 rosso già in un commit, documento salvato e mandato insieme → deny come il caso 3", caso20)
shutil.rmtree(CARTELLA, ignore_errors=True)
if fallite:
    print(f"FALLITA: {len(fallite)} casi rossi su 21")
    sys.exit(1)
print("kit-push: i 9 casi del piano, il 10 del collaudo e i 10 di «commit e push insieme» (C21-e) e il file ignorato (C24-y) verdi")
