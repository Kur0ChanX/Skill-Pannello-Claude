#!/usr/bin/env python3
# Cosa fa: prova tools/pubblica-kit.py (C17 K8): i 21 casi del piano, alla lettera, ognuno in un repo git finto con
# tools/classe-cambio.py e tools/manifesto-kit.py veri. Come si prova: python3 -I tools/test-pubblica-kit.py
# Nessun file vero del progetto, niente rete. Le date dei commit sono scritte a mano (GIT_*_DATE).
# Controprova: `--programma <file>` prova un altro programma al posto di quello vero (uno sbagliato deve dare FALLITA;
# la copia deve trovare i programmi della casa: QUI va puntato su questa cartella tools/).
import json, os, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
PROGRAMMA = os.path.join(QUI, "pubblica-kit.py")
if len(sys.argv) == 3 and sys.argv[1] == "--programma":
    PROGRAMMA = os.path.abspath(sys.argv[2])
ROBOT = "github-actions[bot]"
KP = "docs/kit-progetto/"
HOOK = ".claude/hooks/uno.py"
FRASE = "sì, procedi pure con il cambio dell'hook"
BASE = {
    "casa/elenco.txt": "# kit finto\nuguale  .claude/hooks/uno.py\nuguale  docs/kit-progetto/PREFERENZE-CHAT.txt\n"
                       "uguale  docs/kit-progetto/REGOLE.md\nuguale  docs/kit-progetto/VERSIONE\n",
    "casa/fuori-dal-kit.txt": "# solo di qui\n",
    HOOK: "print('uno')\n",
    KP + "REGOLE.md": "# Regole di lavoro · Kit 81 · 01/12/2026\n- una regola\n",
    KP + "VERSIONE": "Kit 81 · 01/12/2026 · Preferenze v43 · impronta 00000000\n",
    KP + "PREFERENZE-CHAT.txt": "v43 · 04/12/2026 · preferenze finte\n",
}
CARTELLA = tempfile.mkdtemp(prefix="test-pubblica-")
fallite = []


def data(giorno, ora="12:30"):
    return f"2026-12-{giorno:02d}T{ora}:00+01:00" if giorno <= 31 else f"2027-01-{giorno - 31:02d}T{ora}:00+01:00"


class Repo:
    def __init__(self, pubblicata=True, apertura=False):
        self.d = tempfile.mkdtemp(dir=CARTELLA)
        self.git("init", "-q")
        for p, t in BASE.items():
            self.scrivi(p, t)
        self.base = self.commit("base", giorno=10, ora="10:00")
        if pubblicata:
            self.scrivi("casa/pubblicata.json", json.dumps({"numero": 81, "commit": None if apertura else self.base,
                                                            "impronta": None, "data": "01/12/2026"}) + "\n")
            self.commit("puntatore", autore=ROBOT, giorno=10, ora="10:05")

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

    def leggi(self, p):
        with open(os.path.join(self.d, *p.split("/")), encoding="utf-8") as f:
            return f.read()

    def commit(self, msg="cambio", autore="Claude", giorno=10, ora="12:30"):
        quando = data(giorno, ora)
        env = dict(os.environ, GIT_AUTHOR_DATE=quando, GIT_COMMITTER_DATE=quando, GIT_AUTHOR_NAME=autore,
                   GIT_COMMITTER_NAME=autore, GIT_AUTHOR_EMAIL="finto@example.invalid",
                   GIT_COMMITTER_EMAIL="finto@example.invalid")
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", msg, env=env)
        return self.git("rev-parse", "HEAD")

    def lancia(self, *a):
        r = subprocess.run([sys.executable, "-I", PROGRAMMA, *a], cwd=self.d, capture_output=True, text=True, timeout=120)
        return r.returncode, (r.stdout.strip().split("\n") or [""])[-1]

    def si(self, nome, frase=FRASE, quando="10/12/2026 12:00", file=(HOOK,), lettera=True):
        righe = [f"Sì di Mario {quando}: «{frase}»"] + (["Lettera: (g)"] if lettera else []) + [f"- {f}" for f in file]
        self.scrivi(f"proposte/approvate/{nome}.md", "\n".join(righe) + "\n")

    def archivio(self, messaggio, titolo="2026-12-10 12:00"):
        p = "archivio/messaggi-mario/2026-12.md"
        prima = self.leggi(p) if os.path.exists(os.path.join(self.d, *p.split("/"))) else "# Archivio finto\n\n"
        self.scrivi(p, prima + f"## {titolo} · 01FINTO0000\n{messaggio}\n\n")


def caso22():
    def giudica(testo):
        r = subprocess.run([sys.executable, "-I", PROGRAMMA, "protetto"], input=testo, cwd=CARTELLA,
                           capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout.strip()
    tutte = '[{"type":"deletion","ruleset_id":1},{"type":"non_fast_forward","ruleset_id":1},{"type":"creation"}]'
    non_letta = "ferma: la risposta di GitHub sulle regole del ramo non si legge: nel dubbio il ramo non è protetto"
    guida = " (regola «Rami protetti»: docs/GUIDE-GIUSTE.md)"
    casi = [
        (tutte, 0, "ramo protetto: deletion non_fast_forward"),
        ('[{"type":"deletion"}]', 1, "ferma: il ramo non è protetto su GitHub, manca non_fast_forward" + guida),
        ("[]", 1, "ferma: il ramo non è protetto su GitHub, manca deletion e non_fast_forward" + guida),
        ('{"message":"Not Found","status":"404"}', 1, non_letta),
        ("", 1, non_letta),
        ('["deletion","non_fast_forward"]', 1, non_letta),
    ]
    for testo, uscita, riga in casi:
        esito = atteso(giudica(testo), uscita, riga)
        if esito is not True:
            return f"con «{testo[:40]}»: {esito}"
    return True


def caso23():
    # C16: una richiesta di Mario segnata «fatta» che non regge più ferma l'uscita; un messaggio senza esito no
    r = Repo()
    r.scrivi("tools/test-nuovo.py", "print('ok, tasto verde')\n")
    r.scrivi("casa/elenco.txt", BASE["casa/elenco.txt"] + "uguale  tools/test-nuovo.py\n")
    r.archivio("voglio il tasto verde", titolo="2026-12-10 11:00")
    r.archivio("e questa nessuno l'ha ancora guardata", titolo="2026-12-10 11:05")
    r.scrivi("docs/richieste/inizio-01FINTO0000.txt", "2026-12-10 10:00\n")
    r.scrivi("docs/richieste/2026-12-01FINTO0000.md",
             "2026-12-10 11:00 · 01FINTO0000 · 1/1 · fatta · «il tasto verde» · prova: tools/test-nuovo.py «print('ok, tasto verde')»\n")
    r.commit()
    esito = atteso(r.lancia("stato"), 0, "da pubblicare: verde")
    if esito is not True:
        return f"con un messaggio senza esito: {esito}"
    r.scrivi("tools/test-nuovo.py", "print('cambiato')\n")
    r.commit()
    c, riga = r.lancia("stato")
    return True if c == 1 and riga.startswith("ferma: richiesta rotta: 10/12 11:00 · «il tasto verde»") else f"avuto {(c, riga)}"


def atteso(r, uscita, riga):
    return True if r == (uscita, riga) else f"avuto {r}, atteso {(uscita, riga)}"


def uno(nome, prova):
    try:
        esito = prova()
    except Exception as e:  # un caso che si rompe è un caso fallito
        esito = f"eccezione {type(e).__name__}: {e}"
    if esito is not True:
        fallite.append(nome)
        print(f"FALLITA {nome}: {esito}")


def hook_cambiato(r, giorno=10):
    r.scrivi(HOOK, "print('uno, cambiato')\n")
    r.commit(giorno=giorno)


def con_si(r, giorno_si=10, giorno=10, **k):
    r.scrivi(HOOK, "print('uno, cambiato')\n")
    r.si("2026-12-10-cambio", **k)
    r.commit(giorno=giorno)


def caso1():
    r = Repo(pubblicata=False)
    prima = r.git("status", "--porcelain")
    esito = atteso(r.lancia("stato"), 0, "casa chiusa")
    return esito if esito is not True else (True if r.git("status", "--porcelain") == prima else "ha scritto qualcosa")


def caso3(r=None):
    r = r or Repo()
    r.scrivi("tools/test-nuovo.py", "print('ok')\n")
    r.scrivi("casa/elenco.txt", BASE["casa/elenco.txt"] + "uguale  tools/test-nuovo.py\n")
    r.commit()
    esito = atteso(r.lancia("stato"), 0, "da pubblicare: verde")
    if esito is not True:
        return esito
    if r.lancia("prepara") != (0, "82"):
        return "prepara non stampa 82"
    if not r.leggi(KP + "VERSIONE").startswith("Kit 82 · 10/12/2026 · Preferenze v43 · impronta "):
        return "VERSIONE: " + r.leggi(KP + "VERSIONE")
    if not r.leggi(KP + "REGOLE.md").startswith("# Regole di lavoro · Kit 82 · 10/12/2026\n- una regola\n"):
        return "REGOLE.md: " + r.leggi(KP + "REGOLE.md")[:60]
    c = subprocess.run([sys.executable, "-I", os.path.join(QUI, "manifesto-kit.py"), "--controlla"], cwd=r.d,
                       capture_output=True, text=True).returncode
    return True if c == 0 else f"manifesto-kit --controlla esce {c}"


def caso8():
    r = Repo()
    caso3(r)
    testi = [r.leggi(KP + n) for n in ("VERSIONE", "REGOLE.md", "MANIFESTO.json", "IMPRONTE.txt")]
    secondo = r.lancia("prepara")
    dopo = [r.leggi(KP + n) for n in ("VERSIONE", "REGOLE.md", "MANIFESTO.json", "IMPRONTE.txt")]
    return True if secondo == (0, "82") and dopo == testi else f"seconda volta {secondo}, file cambiati: {dopo != testi}"


def caso8b():
    r = Repo()
    caso3(r)
    prima = [r.leggi(KP + n) for n in ("VERSIONE", "REGOLE.md")]
    storta = r.lancia("prepara", "--data", "domani")
    if storta[0] != 1 or [r.leggi(KP + n) for n in ("VERSIONE", "REGOLE.md")] != prima:
        return f"data scritta male: {storta}, file cambiati"
    con = r.lancia("prepara", "--data", "31/12/2026")
    versione, regole = r.leggi(KP + "VERSIONE"), r.leggi(KP + "REGOLE.md").split("\n")[0]
    ok = con == (0, "82") and versione.startswith("Kit 82 · 31/12/2026 · ") and "Kit 82 · 31/12/2026" in regole
    return True if ok else f"con la data: {con} · {versione.strip()[:60]} · {regole[:60]}"


def caso9(autore):
    r = Repo()
    caso3(r)
    c = r.commit("prepara", autore=autore, ora="13:00")
    if r.lancia("puntatore", c)[0]:
        return "puntatore rifiutato"
    pun = json.loads(r.leggi("casa/pubblicata.json"))
    if pun["numero"] != 82 or pun["commit"] != c or len(pun["impronta"]) != 8 or pun["data"] != "10/12/2026":
        return f"pubblicata.json: {pun}"
    r.commit("puntatore", autore=autore, ora="13:05")
    if autore == ROBOT:
        return atteso(r.lancia("stato"), 0, "niente da pubblicare")
    u, riga = r.lancia("stato")
    return True if u == 1 and riga.startswith("ferma: rossa senza sì: ") else f"avuto {(u, riga)}"


def caso10():
    r = Repo()
    caso3(r)
    return True if r.lancia("puntatore", r.base)[0] == 1 else "puntatore accettato con VERSIONE diversa"


def caso11():
    r = Repo(apertura=True)
    r.si("2026-12-10-apertura", frase="apri la casa nuova del kit, numero 82", file=("casa/pubblicata.json",))
    r.archivio("apri la casa nuova del kit, numero 82")
    r.commit()
    esito = atteso(r.lancia("stato"), 0, "da pubblicare: apertura")
    if esito is not True:
        return esito
    return True if r.lancia("prepara") == (0, "82") and r.leggi(KP + "VERSIONE").startswith("Kit 82 ·") else "prepara"


def caso12():
    r = Repo(pubblicata=False)
    hook_cambiato(r)
    return atteso(r.lancia("stato", "--da", r.base), 1, f"ferma: rossa senza sì: {HOOK}")


def caso13(senza):
    r = Repo()
    con_si(r)
    if senza:
        return atteso(r.lancia("stato", "--senza-archivio"), 0, "da pubblicare: verde")
    esito = atteso(r.lancia("stato"), 3, "attesa: sì non ancora nell'archivio: proposte/approvate/2026-12-10-cambio.md")
    if esito is not True:
        return esito
    r.archivio(FRASE)
    r.commit("archivio", ora="13:00")
    return atteso(r.lancia("stato"), 0, "da pubblicare: verde")


def frase_corta(messaggio, trovata):
    r = Repo()
    r.archivio(messaggio)
    con_si(r, frase="1", giorno=13)
    if trovata:
        return atteso(r.lancia("stato"), 0, "da pubblicare: verde")
    return atteso(r.lancia("stato"), 1, "ferma: sì non trovato nell'archivio: proposte/approvate/2026-12-10-cambio.md")


def caso16():
    r = Repo()
    frase = "va bene, cambia pure quel file"  # 30 caratteri
    assert len(frase) == 30
    r.archivio("allora ti dico che va  bene, cambia\npure quel file e poi vediamo")
    con_si(r, frase=frase)
    return atteso(r.lancia("stato"), 0, "da pubblicare: verde")


def caso17():
    for testo in (f"Sì: «{FRASE}»\n- {HOOK}\n", f"Sì di Mario 10/12/2026 12:00: «{FRASE}»\nMario ha detto sì\n- {HOOK}\n"):
        r = Repo()
        r.archivio(FRASE)
        r.scrivi(HOOK, "print('uno, cambiato')\n")
        r.scrivi("proposte/approvate/2026-12-10-cambio.md", testo)
        r.commit()
        esito = atteso(r.lancia("stato"), 1, "ferma: file del sì scritto male: proposte/approvate/2026-12-10-cambio.md")
        if esito is not True:
            return esito
    return True


def caso18():
    r = Repo(pubblicata=False)
    r.archivio(FRASE)
    r.si("2026-12-10-vecchio")
    vecchio = r.commit()
    r.scrivi("casa/pubblicata.json", json.dumps({"numero": 81, "commit": vecchio, "impronta": None, "data": "x"}) + "\n")
    r.commit(autore=ROBOT, ora="12:40")
    hook_cambiato(r)
    esito = atteso(r.lancia("stato"), 1, f"ferma: rossa senza sì: {HOOK}")
    if esito is not True:
        return esito
    r.si("2026-12-10-nuovo")
    r.commit(ora="13:00")
    return atteso(r.lancia("stato"), 0, "da pubblicare: verde")


def caso19(giorni):
    r = Repo()
    r.archivio(FRASE)
    con_si(r, giorno=10 + giorni)
    if giorni > 30:
        return atteso(r.lancia("stato"), 1, "ferma: sì scaduto: proposte/approvate/2026-12-10-cambio.md")
    return atteso(r.lancia("stato"), 0, "da pubblicare: verde")


def caso21():
    r = Repo()
    r.archivio(FRASE)
    con_si(r)  # con la riga «Lettera: (g)» e le righe dei file
    esito = atteso(r.lancia("stato"), 0, "da pubblicare: verde")
    if esito is not True:
        return esito
    r = Repo()
    r.archivio(FRASE)
    r.scrivi(HOOK, "print('uno, cambiato')\n")
    r.si("2026-12-10-madre", file=())
    r.commit()
    return atteso(r.lancia("stato"), 1, f"ferma: rossa senza sì: {HOOK}")


def main():
    if not os.path.isfile(PROGRAMMA):
        print("FALLITA: manca il programma", PROGRAMMA)
        return 1
    uno("1 senza pubblicata.json: casa chiusa, niente scritto", caso1)
    uno("2 nessun file del kit cambiato", lambda: atteso(Repo().lancia("stato"), 0, "niente da pubblicare"))
    uno("3 prova nuova con la sua riga uguale: verde; prepara scrive 82", caso3)

    def caso4():
        r = Repo()
        hook_cambiato(r)
        return atteso(r.lancia("stato"), 1, f"ferma: rossa senza sì: {HOOK}")
    uno("4 hook cambiato senza sì", caso4)

    def caso5():
        r = Repo()
        r.archivio(FRASE)
        con_si(r)
        return atteso(r.lancia("stato"), 0, "da pubblicare: verde")
    uno("5 hook cambiato col sì e la frase nell'archivio", caso5)

    def caso6():
        r = Repo()
        r.archivio(FRASE)
        con_si(r, file=(".claude/hooks/altro.py",))
        return atteso(r.lancia("stato"), 1, f"ferma: rossa senza sì: {HOOK}")
    uno("6 il sì nomina un altro file", caso6)

    def caso7():
        for messaggio, titolo in (("tutt'altra cosa, niente sì qui dentro", "2026-12-10 12:00"),
                                  (FRASE, "2026-12-10 12:05")):
            r = Repo()
            r.archivio(messaggio, titolo)
            con_si(r, giorno=13)
            esito = atteso(r.lancia("stato"), 1,
                           "ferma: sì non trovato nell'archivio: proposte/approvate/2026-12-10-cambio.md")
            if esito is not True:
                return f"{titolo}: {esito}"
        return True
    uno("7 sì di 3 giorni prima, frase assente o a un'altra ora", caso7)
    uno("8 prepara due volte: stesso numero, stessi file", caso8)
    uno("8b prepara --data: il giorno della pubblicazione in VERSIONE e REGOLE; data storta rifiutata (K8.4)", caso8b)
    uno("9a commit del robot: niente da pubblicare", lambda: caso9(ROBOT))
    uno("9b gli stessi commit di Claude: rossa", lambda: caso9("Claude"))
    uno("10 puntatore con VERSIONE di un altro numero", caso10)
    uno("11 apertura: 81 col sì giusto, prepara scrive 82", caso11)
    uno("12 --da a casa chiusa, rossa senza sì", caso12)
    uno("13 sì di oggi non ancora nell'archivio: attesa, poi verde", lambda: caso13(False))
    uno("14 lo stesso con --senza-archivio: verde", lambda: caso13(True))
    uno("15a frase «1», messaggio «1»: trovata", lambda: frase_corta("1", True))
    uno("15b frase «1», messaggio più lungo: non trovata", lambda: frase_corta("1 e poi guarda anche questo", False))
    uno("16 frase di 30 caratteri dentro un messaggio con spazi doppi e a capo", caso16)
    uno("17 file del sì scritto male", caso17)
    uno("18 un sì che c'era già alla base non conta; uno nuovo sì", caso18)
    uno("19a sì aggiunto 31 giorni dopo: scaduto", lambda: caso19(31))
    uno("19b sì aggiunto 29 giorni dopo: vale", lambda: caso19(29))
    uno("20 frase «1» con «> Rispondeva a:» sotto", lambda: frase_corta(
        "1\n\n> Rispondeva a:\n> DOMANDA B1\n> 1 · sì\n> 2 · no", True))
    uno("21 riga Lettera: scritto bene; il file madre non copre niente", caso21)
    uno("22 ramo protetto: tutte e due le regole; una sola, nessuna, risposta rotta o vuota = ferma", caso22)
    uno("23 richiesta fatta e poi rotta: ferma; messaggio senza esito: non ferma", caso23)
    shutil.rmtree(CARTELLA, ignore_errors=True)
    if fallite:
        print(f"FALLITA: {len(fallite)} casi rossi")
        return 1
    print("pubblica-kit: tutti i 23 casi verdi")
    return 0


if __name__ == "__main__":
    sys.exit(main())
