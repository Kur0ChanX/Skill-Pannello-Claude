#!/usr/bin/env python3
# Cosa fa: prova tools/manifesto-kit.py (C17 K5): i 15 casi del piano, alla lettera, ognuno in un repo git finto, più
# alcuni casi limite (dal 16). Come si prova: python3 -I tools/test-manifesto-kit.py
# Nessun file vero del progetto (salvo il confronto dei segnaposto con .claude/hooks/kit-aggiorna.py e del nome piegato con
# tools/classe-cambio.py), niente rete.
# Controprova: `--programma <file>` prova un altro programma al posto di quello vero (uno sbagliato deve dare FALLITA).
import hashlib, importlib.util, json, os, re, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
PROGRAMMA = os.path.join(QUI, "manifesto-kit.py")
if len(sys.argv) == 3 and sys.argv[1] == "--programma":
    PROGRAMMA = os.path.abspath(sys.argv[2])
fallite = []
ELENCO, FUORI, TOLTI = "casa/elenco.txt", "casa/fuori-dal-kit.txt", "casa/tolti.txt"
MANIFESTO = "docs/kit-progetto/MANIFESTO.json"
VALORI = {"<PROGETTO>": "Progetto Finto", "<ICONA>": "🧪", "<REPO>": "finto-owner/finto-repo",
          "<OWNER>": "finto-owner", "<NOME-REPO>": "finto-repo", "<RAMO>": "claude/ramo-finto",
          "<ALTRI>": "Altro Finto 🧱", "<INDIRIZZO-ANTEPRIMA>": "anteprima.finta.example"}
PURO_MODELLO = '{"ramo": "<RAMO>"}\n'
PURO_SOLO = "# Da fare di <PROGETTO>\n"
VIVO_SOLO = "# Da fare\n- B999 carta di lavoro di questo progetto\n"
BASE = {
    ELENCO: "# il kit finto\nuguale  .claude/hooks/uno.py\nmodello  .claude/settings.json\n"
            "solo-se-manca  docs/DA-FARE.md\n",
    FUORI: "tools/solo-qui.py\n",
    TOLTI: ".claude/hooks/vecchio.py\n",
    "casa/modelli/.claude/settings.json.modello": PURO_MODELLO,
    "casa/modelli/docs/DA-FARE.md": PURO_SOLO,
    "casa/modelli/valori-finti.json": json.dumps(VALORI, ensure_ascii=False) + "\n",
    ".claude/hooks/uno.py": "print('uno')\n",
    ".claude/settings.json": '{"ramo": "claude/vero"}\n',
    "docs/DA-FARE.md": VIVO_SOLO,
    "tools/solo-qui.py": "print('solo qui')\n",
}
CARTELLA = tempfile.mkdtemp(prefix="test-manifesto-")


def sha(t):
    return hashlib.sha256(t.encode("utf-8") if isinstance(t, str) else t).hexdigest()


def scrivi(d, p, testo):
    q = os.path.join(d, *p.split("/"))
    os.makedirs(os.path.dirname(q), exist_ok=True)
    with open(q, "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)


def repo(file=None, cambi=None, via=()):
    """Un repo git finto: i file di BASE (o quelli dati), con i cambi sopra e senza quelli in `via`."""
    d = tempfile.mkdtemp(dir=CARTELLA)
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)
    tutti = dict(BASE if file is None else file)
    tutti.update(cambi or {})
    for p, t in tutti.items():
        if p not in via:
            scrivi(d, p, t)
    return d


def lancia(d, *argomenti):
    r = subprocess.run([sys.executable, "-I", PROGRAMMA, *argomenti], cwd=d, capture_output=True, text=True,
                       timeout=60)
    return r.returncode, r.stdout + r.stderr


def manifesto(d):
    with open(os.path.join(d, *MANIFESTO.split("/")), encoding="utf-8") as f:
        return json.load(f)


def uno(nome, prova):
    try:
        esito = prova()
    except Exception as e:  # un caso che si rompe è un caso fallito, non una prova che si ferma
        esito = f"eccezione {type(e).__name__}: {e}"
    if esito is not True:
        fallite.append(nome)
        print(f"FALLITA {nome}: {esito}")


def esce(d, codice, *nomi, argomenti=("--controlla",)):
    c, u = lancia(d, *argomenti)
    if c != codice:
        return f"uscita {c} invece di {codice}: {u.strip()[-300:]}"
    manca = [n for n in nomi if n not in u]
    return f"l'uscita non nomina {manca}: {u.strip()[-300:]}" if manca else True


def impronta(d):
    c, u = lancia(d, "--impronta")
    return u.strip() if c == 0 else f"uscita {c}: {u.strip()[-200:]}"


def caso1():
    d = repo()
    c, u = lancia(d, "--scrivi")
    if c:
        return f"--scrivi esce {c}: {u}"
    m = manifesto(d)
    voci = {v["percorso"]: v for v in m["file"]}
    atteso = {
        ".claude/hooks/uno.py": ("uguale", ".claude/hooks/uno.py", sha("print('uno')\n")),
        ".claude/settings.json": ("modello", "casa/modelli/.claude/settings.json.modello", sha(PURO_MODELLO)),
        "docs/DA-FARE.md": ("solo-se-manca", "casa/modelli/docs/DA-FARE.md", sha(PURO_SOLO)),
    }
    trovato = {p: (v["tipo"], v["da"], v["sha256"]) for p, v in voci.items()}
    if trovato != atteso or len(m["file"]) != 3:
        return f"voci {trovato}"
    if [v["percorso"] for v in m["file"]] != sorted(atteso) or list(m["file"][0]) != ["percorso", "sha256", "tipo", "da"]:
        return "ordine delle voci o delle chiavi sbagliato"
    if m["tolti"] != [".claude/hooks/vecchio.py"] or len(m["impronta"]) != 8:
        return f"tolti {m['tolti']} · impronta {m['impronta']}"
    return esce(d, 0)


def caso2():
    d = repo()
    prima = impronta(d)
    scrivi(d, ".claude/hooks/uno.py", "print('unO')\n")
    cambiata = impronta(d)
    scrivi(d, ".claude/hooks/uno.py", "print('uno')\n")
    dopo = impronta(d)
    if len(prima) != 8 or cambiata == prima or dopo != prima:
        return f"prima {prima} · con un byte cambiato {cambiata} · rimesso {dopo}"
    return True


def caso9():
    file = {"a.txt": "uno\n", "b/c.txt": "due\n", "docs/kit-progetto/VERSIONE": "Kit 1 · impronta 00000000\n",
            ELENCO: "uguale  b/c.txt\nuguale  docs/kit-progetto/VERSIONE\nuguale  a.txt\n"}
    d = repo(file)
    # La formula di GD 11 scritta per intero: riga «percorso spazio impronta16 a capo», fuori VERSIONE, sorted(),
    # unione senza separatore, prime 8 cifre dello sha256 dell'unione.
    righe = sorted(p + " " + hashlib.sha256(file[p].encode("utf-8")).hexdigest()[:16] + "\n" for p in ("a.txt", "b/c.txt"))
    a_mano = hashlib.sha256("".join(righe).encode("utf-8")).hexdigest()[:8]
    if a_mano != "d851971b":  # calcolata a mano il 20/12: se cambia, è cambiata la formula di questa prova
        return f"la formula della prova dà {a_mano}"
    trovata = impronta(d)
    return True if trovata == a_mano else f"impronta {trovata} invece di {a_mano}"


def caso10():
    d = repo()
    finto = os.path.join(CARTELLA, "finto-" + os.path.basename(d))
    c, u = lancia(d, "--progetto-finto", finto)
    if c:
        return f"uscita {c}: {u}"
    trovati = sorted(os.path.relpath(os.path.join(r, n), finto).replace(os.sep, "/")
                     for r, cartelle, nomi in os.walk(finto) if ".git" not in os.path.relpath(r, finto).split(os.sep)
                     for n in nomi)
    if trovati != [".claude/hooks/solo-di-qui.py", ".claude/hooks/uno.py", ".claude/settings.json", "docs/DA-FARE.md",
                   "docs/kit-progetto/INSTALLATO.txt"]:
        return f"file nel progetto finto: {trovati}"
    if not os.path.isdir(os.path.join(finto, ".git")):
        return "niente git init"
    origine = subprocess.run(["git", "remote", "get-url", "origin"], cwd=finto, capture_output=True, text=True).stdout.strip()
    if origine != f"https://github.com/{VALORI['<REPO>']}.git":  # K9: come un progetto vero, sennò la guardia non sa di chi è
        return f"origin del progetto finto: «{origine}»"
    testi = {p: open(os.path.join(finto, *p.split("/")), encoding="utf-8").read() for p in trovati}
    if any(s in t for t in testi.values() for s in VALORI):
        return "segnaposto rimasto"
    letto = json.loads(testi[".claude/settings.json"])
    if letto.get("ramo") != "claude/ramo-finto" or "solo-di-qui.py" not in str(letto.get("hooks", {}).get("Stop")):
        return f"modello riempito male: {testi['.claude/settings.json']!r}"
    if testi["docs/DA-FARE.md"] != "# Da fare di Progetto Finto\n" or "B999" in "".join(testi.values()):
        return "le carte di questo progetto sono finite nel progetto finto"
    pieno = os.path.join(CARTELLA, "pieno-" + os.path.basename(d))
    scrivi(pieno, "x.txt", "c'è già\n")
    return esce(d, 2, "vuota", argomenti=("--progetto-finto", pieno))


def caso11():
    d = repo(cambi={TOLTI: ".claude/hooks/uno.py\n"})
    r = esce(d, 2, ".claude/hooks/uno.py")
    if r is not True:
        return r
    d = repo(cambi={TOLTI: "tools/zeta.py\n.claude/hooks/alfa.py\n"})
    c, u = lancia(d, "--scrivi")
    if c:
        return f"--scrivi esce {c}: {u}"
    t = manifesto(d)["tolti"]
    return True if t == ["tools/zeta.py", ".claude/hooks/alfa.py"] else f"tolti {t}"


def caso12():
    d = repo()
    lancia(d, "--scrivi")
    v = {x["percorso"]: x for x in manifesto(d)["file"]}["docs/DA-FARE.md"]
    if v["da"] != "casa/modelli/docs/DA-FARE.md" or v["sha256"] != sha(PURO_SOLO) or v["sha256"] == sha(VIVO_SOLO):
        return f"col testo puro: {v}"
    d = repo(via=("casa/modelli/docs/DA-FARE.md",))
    lancia(d, "--scrivi")
    v = {x["percorso"]: x for x in manifesto(d)["file"]}["docs/DA-FARE.md"]
    if v["da"] != "docs/DA-FARE.md" or v["sha256"] != sha(VIVO_SOLO):
        return f"senza testo puro: {v}"
    return True


def caso13():
    for riga in (".claude/hooks/guardia.py", ".claude/settings.json", ".github/workflows/pulisci-scorte.yml",
                 ".Claude/Hooks/Guardia.py", ".github/CODEOWNERS"):
        d = repo(cambi={TOLTI: riga + "\n"}, via=(".claude/settings.json", ELENCO) if riga == ".claude/settings.json"
                 else ())
        if riga == ".claude/settings.json":  # l'elenco senza le impostazioni: il problema è solo tolti.txt
            scrivi(d, ELENCO, "uguale  .claude/hooks/uno.py\nsolo-se-manca  docs/DA-FARE.md\n")
        r = esce(d, 2, riga)
        if r is not True:
            return f"{riga}: {r}"
    return True


def caso14():
    d = repo()
    lancia(d, "--scrivi")
    scrivi(d, ".claude/hooks/uno.py", "print('uno, cambiato')\n")
    c, u = lancia(d, "--controlla")
    return True if c == 1 and "elenchi sbagliati" not in u else f"uscita {c}: {u}"


def caso15():
    for nome in ("casa/modelli/CLAUDE.md", "casa/modelli/.claude/skills/x/SKILL.md", "casa/claude.local.md",
                 "casa/modelli/Skill.MD"):
        r = esce(repo(cambi={nome: "# istruzioni\n"}), 2, nome)
        if r is not True:
            return f"{nome}: {r}"
    d = repo(cambi={"casa/modelli/CLAUDE.md.modello": "# istruzioni\n",
                    "casa/modelli/.claude/skills/x/SKILL.md.modello": "# istruzioni\n"})
    lancia(d, "--scrivi")
    return esce(d, 0)


def carica(nome, file):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(QUI, file))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def caso_uguali():
    """Il programma legge segnaposto e nomi come gli altri due programmi della casa."""
    prog = carica("manifesto_provato", os.path.relpath(PROGRAMMA, QUI))
    with open(os.path.join(QUI, "..", ".claude", "hooks", "kit-aggiorna.py"), encoding="utf-8") as f:
        nomi = re.search(r"^NOMI = \((.*?)\)", f.read(), re.M)
    if not nomi or sorted(f"<{n}>" for n in re.findall(r'"([A-Z-]+)"', nomi[1])) != sorted(prog.SEGNAPOSTO):
        return "NOMI di .claude/hooks/kit-aggiorna.py diversi dai SEGNAPOSTO del manifesto"
    cc = carica("classe_cambio", "classe-cambio.py")
    nomi = (".claude/Hooks/x.py", "CASA/elenco.txt", ".MCP.json", "tools\\x.py", "toolś/x.py", "ﬁle.py", "a. /b ",
            "İstanbul/ı.py", "doc\u200bs/x.md", ".claude/skills/x/SKILL.md")
    diversi = [n for n in nomi if prog.chiave(n) != cc.chiave(n)]
    return True if not diversi else f"nome piegato diverso da classe-cambio.py per {diversi}"


def main():
    if not os.path.isfile(PROGRAMMA):
        print("FALLITA: manca il programma", PROGRAMMA)
        return 1
    uno("1 tre file, uno per tipo: tre voci, modello col testo puro", caso1)
    uno("2 un byte cambiato cambia l'impronta, rimesso torna", caso2)
    uno("3 l'elenco nomina un file che non c'è", lambda: esce(repo(cambi={ELENCO: BASE[ELENCO] + "uguale  tools/manca.py\n"}),
                                                            2, "tools/manca.py"))
    uno("4 un file uguale con un segnaposto", lambda: esce(repo(cambi={".claude/hooks/uno.py": "RAMO = '<RAMO>'\n"}),
                                                         2, ".claude/hooks/uno.py", "<RAMO>"))

    def caso5():
        d = repo()
        lancia(d, "--scrivi")
        scrivi(d, ".claude/hooks/uno.py", "print('due')\n")
        r = esce(d, 1)
        if r is not True:
            return "dopo il cambio: " + r
        lancia(d, "--scrivi")
        return esce(d, 0)
    uno("5 --controlla: 1 dopo un cambio, 0 dopo --scrivi", caso5)

    def caso6():
        d1 = repo()
        d2 = repo(cambi={ELENCO: "solo-se-manca  docs/DA-FARE.md\n# altro ordine\nuguale  .claude/hooks/uno.py\n"
                                 "modello  .claude/settings.json\n"})
        i1, i2 = impronta(d1), impronta(d2)
        return True if i1 == i2 and len(i1) == 8 else f"{i1} e {i2}"
    uno("6 righe dell'elenco in altro ordine: stessa impronta", caso6)
    uno("7 un hook fuori dai due elenchi", lambda: esce(repo(cambi={".claude/hooks/nuovo.py": "print(1)\n"}),
                                                      2, ".claude/hooks/nuovo.py"))
    uno("7b un hook in una cartella scritta con le maiuscole", lambda: esce(
        repo(cambi={".claude/Hooks/nuovo.py": "print(1)\n"}), 2, ".claude/Hooks/nuovo.py"))

    def caso7c():
        c, u = lancia(repo(cambi={".claude/hooks/due parole.py": "print(1)\n"}), "--controlla")
        ok = c == 2 and "rinomina il file: .claude/hooks/due parole.py" in u and "fuori dai due elenchi" not in u
        return ok or f"uscita {c}: {u.strip()[-300:]}"
    uno("7c un hook col nome con lo spazio: «rinomina il file», non «va in elenco» (K5.1)", caso7c)
    uno("8 un file in tutti e due gli elenchi", lambda: esce(
        repo(cambi={ELENCO: BASE[ELENCO] + "uguale  tools/solo-qui.py\n"}), 2, "tools/solo-qui.py"))
    uno("9 impronta calcolata a mano", caso9)
    uno("10 progetto finto: solo i file dell'elenco, senza segnaposto né carte di qui", caso10)
    uno("11 tolti.txt: un file anche nell'elenco; due righe in ordine", caso11)
    uno("12 solo-se-manca: col testo puro e senza", caso12)
    uno("13 tolti.txt non toglie guardia, impostazioni, .github/", caso13)
    uno("14 manifesto solo vecchio: 1, mai 2", caso14)
    uno("15 sotto casa/ un nome che Claude carica come istruzioni", caso15)
    uno("16 riga dell'elenco col tab, con un commento in coda, con un solo spazio", lambda: next(
        (f"{r!r}: {e}" for r in ("uguale\t.claude/hooks/uno.py", "uguale  .claude/hooks/uno.py # nota",
                                 "uguale .claude/hooks/uno.py", "uguale  .claude/hooks/uno.py\r")
         for e in [esce(repo(cambi={ELENCO: r + "\nmodello  .claude/settings.json\nsolo-se-manca  docs/DA-FARE.md\n"}),
                        2, ELENCO)] if e is not True), True))
    uno("17 un nome che esce dal repo", lambda: esce(repo(cambi={ELENCO: BASE[ELENCO] + "uguale  ../fuori.py\n"}),
                                                   2, "../fuori.py"))
    uno("18 lo stesso file due volte (anche con maiuscole diverse)", lambda: esce(
        repo(cambi={ELENCO: BASE[ELENCO] + "uguale  .claude/hooks/UNO.py\n", ".claude/hooks/UNO.py": "x = 1\n"}),
        2, ".claude/hooks/UNO.py"))
    uno("19 un modello senza il suo testo", lambda: esce(repo(via=("casa/modelli/.claude/settings.json.modello",)),
                                                       2, "casa/modelli/.claude/settings.json.modello"))
    uno("19b B381: nel repo pubblico c'è il modello ma non il file della casa: va bene (1 = manifesto da scrivere)",
        lambda: esce(repo(via=(".claude/settings.json",)), 1, "manca"))
    uno("20 il manifesto dentro l'elenco", lambda: esce(
        repo(cambi={ELENCO: BASE[ELENCO] + "uguale  " + MANIFESTO + "\n", MANIFESTO: "{}\n"}), 2, MANIFESTO))
    uno("21 senza --scrivi il manifesto manca: 1", lambda: esce(repo(), 1, "manca"))
    def caso22():
        d = repo()
        scrivi(d, "lista.txt", ".claude/hooks/uno.py\ndocs/DA-FARE.md\n")
        r = lancia(d, "--impronta-di", "lista.txt")
        atteso = f"{sha(BASE['.claude/hooks/uno.py'])[:16]}  .claude/hooks/uno.py\n{sha(PURO_SOLO)[:16]}  docs/DA-FARE.md\n"
        return True if r == (0, atteso) else f"uscita {r}"
    uno("22 --impronta-di: impronta16 del testo che viaggia", caso22)
    uno("22b --impronta-di con un file che non c'è", lambda: (
        lambda d: (scrivi(d, "lista.txt", "tools/manca.py\n"),
                   esce(d, 2, "tools/manca.py", argomenti=("--impronta-di", "lista.txt")))[1])(repo()))
    uno("23 segnaposto e nome piegato uguali agli altri programmi della casa", caso_uguali)
    def caso24():  # E46: un difetto degli elenchi della casa vera si vede nel giro, prima del commit
        radice = os.path.dirname(QUI)
        if not os.path.exists(os.path.join(radice, "casa", "elenco.txt")):
            return True  # fuori dalla casa: niente da guardare
        r = lancia(radice, "--controlla")
        return True if r[0] != 2 else "la casa vera ha elenchi sbagliati: " + r[1][-300:]
    uno("24 la casa vera: --controlla non dà 2 (1 = manifesto solo vecchio va bene)", caso24)

    def caso25():  # C24-m: un file che il kit ha portato e non porta più resta nei progetti finché tolti.txt non lo nomina
        radice = os.path.dirname(QUI)
        if not os.path.exists(os.path.join(radice, *ELENCO.split("/"))):
            return True
        git = lambda *a: subprocess.run(["git", "-c", "core.quotepath=off", *a], cwd=radice, capture_output=True, text=True).stdout
        nomi = lambda t: {r.split("  ", 1)[1].strip() for r in t.splitlines() if "  " in r and not r.startswith("#")}
        portati = set()  # solo ciò che il kit ha portato davvero: un file mai portato (installa.py della vecchia fabbrica di RVC) qui non entra
        for c in git("log", "--format=%H", "--", ELENCO).split():
            portati |= nomi(git("show", f"{c}:{ELENCO}"))
        oggi, tolti = (open(os.path.join(radice, *f.split("/")), encoding="utf-8").read() for f in (ELENCO, TOLTI))
        restano = sorted(portati - nomi(oggi) - set(tolti.split("\n")))
        return True if not restano else f"portati dal kit in passato, né in elenco né in {TOLTI}: {', '.join(restano)}"
    uno("25 la casa vera: ogni file uscito dal kit sta in tolti.txt", caso25)
    shutil.rmtree(CARTELLA, ignore_errors=True)
    if fallite:
        print(f"FALLITA: {len(fallite)} casi rossi")
        return 1
    print("manifesto-kit: tutti i casi verdi (15 del piano più 12 limite)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
