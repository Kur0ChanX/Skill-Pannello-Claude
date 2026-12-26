#!/usr/bin/env python3
# Prova di .claude/hooks/kit-aggiorna.py (C17 K13): progetti finti (git, un `origin` finto, i programmi veri
# tools/installa-kit.py e tools/scarica-kit.py copiati dentro) e fonte finta (server locale che conta le letture di
# casa/pubblicata.json: una per ogni volta che si chiede alla casa). I 24 casi del piano, più 5b, 11b e 25.
# Uso: python3 -I tools/test-kit-aggiorna.py     Controprova: `--hook <file>` (un hook sbagliato deve dare FALLITA).
import functools, hashlib, http.server, json, os, shutil, socket, subprocess, sys, tempfile, threading, time

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(os.path.dirname(QUI), ".claude", "hooks", "kit-aggiorna.py")
if len(sys.argv) == 3 and sys.argv[1] == "--hook":
    HOOK = os.path.abspath(sys.argv[2])
RAMO_CASA, RAMO = "claude/kit-ramo-definitivo", "lavoro"  # il primo è scritto in scarica-kit.py; il secondo è del progetto finto
KP = "docs/kit-progetto"
VERSIONE, INSTALLATO, DA_UNIRE, ESITO_KIT, FERMO = (KP + "/VERSIONE", KP + "/INSTALLATO.txt", KP + "/DA-UNIRE.txt",
                                                    KP + "/ESITO-KIT.txt", KP + "/KIT-FERMO.txt")
OK, ROSSA, LENTA = "import sys\nsys.exit(0)\n", "import sys\nprint('ok   va\\nERR  manca il bordo\\nERRORI: 1')\nsys.exit(1)\n", "import time\ntime.sleep(30)\n"
VECCHIA = "import os, sys\nsys.exit(1 if os.path.exists('rompi') else 0)\n"  # rossa col kit nuovo E con quello di prima
SPIA = "open('.git/spia', 'w').close()\n"
T0, ORA = 1_800_000_000, 3600
fallite, conta, commit, LETTURE = [], [0], [0], {}


def controlla(cond, nome, uscita=""):
    conta[0] += 1
    if not cond:
        fallite.append(nome)
        print("FALLITA:", nome, "·", str(uscita)[-400:])


def h(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def s16(t):
    return h(t)[:16]


def scrivi(base, rel, testo):
    p = os.path.join(base, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(testo)


def leggi(base, rel):
    try:
        with open(os.path.join(base, *rel.split("/")), encoding="utf-8", newline="") as f:
            return f.read()
    except OSError:
        return None


def foto(d):
    """Ogni file del progetto (fuori da .git) → il suo contenuto in byte."""
    fuori = {}
    for radice, cartelle, nomi in os.walk(d):
        cartelle[:] = [c for c in cartelle if c != ".git"]
        for n in nomi:
            p = os.path.join(radice, n)
            with open(p, "rb") as f:
                fuori[os.path.relpath(p, d).replace(os.sep, "/")] = f.read()
    return fuori


def git(d, *a):
    r = subprocess.run(["git", *a], cwd=d, capture_output=True, text=True)
    return (r.stdout + r.stderr).rstrip("\n")


SEGNO = "<{}>"  # un segnaposto dei modelli: scritto intero qui, il controllo del manifesto lo darebbe per dimenticato


def k81():
    return {"a.txt": ("uguale", "a1\n"), "b.txt": ("uguale", "b1\n"), "tools/test-ok.py": ("uguale", OK),
            "tools/test-vecchia.py": ("uguale", VECCHIA)}


def k82(cambi=None):
    return {**k81(), "a.txt": ("uguale", "a2\n"), **(cambi or {})}


def versione(numero, file):
    imp = h(json.dumps(sorted(file.items())) + str(numero))[:8]
    return f"Kit {numero} · 20/12/2026 · Preferenze v43 · impronta {imp}\n", imp


def pubblica(nome, numero, file, rotto=None):
    """Una casa finta a due piani, come la vera: <fonte>/<ramo>/casa/pubblicata.json, poi <fonte>/<commit>/…"""
    radice = os.path.join(FONTE, nome)
    commit[0] += 1
    c = format(commit[0], "040x")
    vers, imp = versione(numero, file)
    voci = []
    for p, (tipo, t) in sorted(file.items()):
        voci.append({"percorso": p, "sha256": h(t), "tipo": tipo, "da": p})
        scrivi(radice, f"{c}/{p}", t + ("manomesso\n" if p == rotto else ""))
    voci.append({"percorso": VERSIONE, "sha256": h(vers), "tipo": "uguale", "da": VERSIONE})
    scrivi(radice, f"{c}/{VERSIONE}", vers)
    scrivi(radice, f"{c}/{KP}/MANIFESTO.json", json.dumps({"impronta": imp, "file": voci, "tolti": []}))
    scrivi(radice, f"{c}/{KP}/IMPRONTE.txt", "".join(s16(t) + "\n" for _, t in [*k81().values(), *file.values()]))
    scrivi(radice, f"{RAMO_CASA}/casa/pubblicata.json",
           json.dumps({"numero": numero, "commit": c, "impronta": imp, "data": "20/12/2026"}))
    return vers, imp


V81, I81 = versione(81, k81())


def progetto(nome, cambi=None, finto=None):
    """Un progetto finto col Kit 81 installato e salvato, sul ramo di lavoro, con un `origin` finto allineato."""
    d, origine = os.path.join(BASE, "p-" + nome), os.path.join(BASE, "o-" + nome + ".git")
    subprocess.run(["git", "init", "-q", "--bare", "-b", RAMO, origine], check=True)
    os.makedirs(d)
    git(d, "init", "-q", "-b", RAMO)
    for k, v in (("user.name", "Prova"), ("user.email", "prova.example.invalid"), ("commit.gpgsign", "false"),
                 ("core.hooksPath", os.path.join(BASE, "nessun-hook"))):
        git(d, "config", k, v)
    file = {p: t for p, (_, t) in k81().items()}
    file.update({"mio.txt": "mio 1\n", "altro.txt": "altro 1\n", ".claude/ramo-di-lavoro.txt": RAMO + "\n"})
    file.update(cambi or {})
    for p, t in file.items():
        scrivi(d, p, t)
    for n in ("installa-kit.py", "scarica-kit.py"):
        shutil.copy2(os.path.join(QUI, n), os.path.join(d, "tools", n))
    if finto:
        scrivi(d, "tools/installa-kit.py", finto)
    righe = {p: (s16(t), s16(t)) for p, (_, t) in k81().items()}
    righe[VERSIONE] = (s16(V81), s16(V81))
    scrivi(d, VERSIONE, V81)
    scrivi(d, INSTALLATO, "".join(f"{k}  {pu}  {p}\n" for p, (k, pu) in sorted(righe.items())))
    git(d, "add", "-A")
    git(d, "commit", "-q", "-m", "inizio")
    git(d, "remote", "add", "origin", origine)
    git(d, "push", "-q", "origin", RAMO)
    return d


def finto(corpo):
    """Un installa-kit.py finto: «serve» dice sì, «annulla» lascia un segno, il resto lo decide il caso."""
    return ("import os, sys\na = sys.argv[1:]\n"
            "if a == ['--serve']:\n    print('installa: sì (Kit 82)')\n    sys.exit(0)\n"
            "if a[:1] == ['--annulla']:\n    open('.git/annullato', 'w').write(' '.join(a))\n    sys.exit(0)\n" + corpo)


def ambiente(d, extra=None):
    env = {k: v for k, v in os.environ.items() if k not in ("KIT_URL", "RVC_KIT_URL", "RVC_KIT_TOKEN")}
    env["CLAUDE_PROJECT_DIR"] = d
    env.update(extra or {})
    return env


def lavora(d, fonte, adesso, tetti=None, extra=None, aspetta=True, come="--attaccato"):
    """Il LAVORO dell'hook, con l'ora finta e senza l'attesa di 30 secondi → (uscita, testo, letture della fonte).
    Di norma «attaccato» (finisce prima di tornare); il caso 25 lo lancia come lo lancia Claude Code."""
    arg = [sys.executable, "-I", HOOK, "--lavora", "--adesso", str(adesso), "--tetti", "attesa=0" + ("," + tetti if tetti else "")]
    arg += [come] if come else []
    if fonte:
        arg += ["--fonte", fonte if fonte.startswith("http") else f"{URL}/{fonte}"]
    prima = LETTURE.get(fonte, 0)
    p = subprocess.Popen(arg, cwd=d, env=ambiente(d, extra), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True)
    if not aspetta:
        return p
    out = p.communicate(timeout=120)[0]
    return p.returncode, out.strip(), LETTURE.get(fonte, 0) - prima


def voce(d):
    t = time.monotonic()
    r = subprocess.run([sys.executable, "-I", HOOK], cwd=d, env=ambiente(d, {"KIT_URL": SPENTA}), input="{}",
                       capture_output=True, text=True, timeout=30)
    return r.returncode, (r.stdout + r.stderr).strip(), time.monotonic() - t


def stato(d):
    try:
        return json.loads(leggi(d, ".git/kit-aggiorna/stato.json") or "{}")
    except ValueError:
        return {"rotto": True}


def metti_stato(d, **k):
    scrivi(d, ".git/kit-aggiorna/stato.json", json.dumps(k))


def detto(d):
    return leggi(d, ".git/kit-aggiorna/da-dire.txt") or ""


def segni(d):
    return [n for n in ("in-corso", "lucchetto") if os.path.exists(os.path.join(d, ".git", "kit-aggiorna", n))]


def testa(d):
    return git(d, "rev-parse", "HEAD")


def nel_commit(d):
    return set(git(d, "show", "--name-only", "--format=", "HEAD").split())


def tentativi(d, kit):
    return ((stato(d).get("tentativi") or {}).get(kit) or {}).get("n", 0)


class Fonte(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.endswith("/casa/pubblicata.json"):
            nome = self.path.strip("/").split("/")[0]
            LETTURE[nome] = LETTURE.get(nome, 0) + 1
        super().do_GET()


with tempfile.TemporaryDirectory() as BASE:
    FONTE = os.path.join(BASE, "fonte")
    os.makedirs(FONTE)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Fonte, directory=FONTE))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    URL = f"http://127.0.0.1:{server.server_address[1]}"
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    SPENTA = f"http://127.0.0.1:{s.getsockname()[1]}"
    s.close()
    pubblica("uguale", 81, k81())
    V82, I82 = pubblica("nuovo", 82, k82())  # cambia solo a.txt
    K82 = f"82:{I82}"
    FILE_82 = {"a.txt", VERSIONE, INSTALLATO}

    # 1 · controllo di 1 ora fa → nessuna lettura della fonte
    d = progetto("c1")
    metti_stato(d, controllo=T0 - ORA)
    prima = foto(d)
    rc, out, n = lavora(d, "nuovo", T0)
    controlla((rc, out, n) == (0, "", 0) and foto(d) == prima, "caso 1: controllo di 1 ora fa → fonte non letta", (rc, out, n))

    # 2 · controllo di 3 ore fa, kit uguale → una lettura, niente scritto, nessuna riga
    d = progetto("c2")
    metti_stato(d, controllo=T0 - 3 * ORA)
    prima = foto(d)
    rc, out, n = lavora(d, "uguale", T0)
    controlla((rc, out, n) == (0, "", 1) and foto(d) == prima and detto(d) == "" and not segni(d)
              and abs(stato(d).get("controllo", 0) - T0) < 60, "caso 2: kit uguale → una lettura, niente scritto", (rc, out, n, stato(d)))

    # 3 · kit nuovo, tutto intatto, prove verdi → UN commit locale dei soli file scritti; la VOCE lo dice una volta
    d = progetto("c3")
    fuori = git(d, "ls-remote", "origin")
    rc, out, n = lavora(d, "nuovo", T0)
    controlla(rc == 0 and out == "" and leggi(d, "a.txt") == "a2\n" and leggi(d, VERSIONE) == V82
              and git(d, "rev-list", "--count", "HEAD") == "2" and nel_commit(d) == FILE_82
              and git(d, "status", "--porcelain") == "" and git(d, "ls-remote", "origin") == fuori and not segni(d)
              and not os.path.exists(os.path.join(d, ".git", "kit-prima"))
              and f"Kit 82 installato dall'hook kit-aggiorna · casa 0000" in git(d, "log", "-1", "--format=%s")
              and git(d, "log", "-1", "--format=%s").endswith(f"impronta {I82}"),
              "caso 3: kit nuovo → file scritti e UN commit locale, origin non toccato", (out, git(d, "log", "--stat", "-2")))
    rc, out, _ = voce(d)
    controlla(rc == 0 and "KIT 82 installato da solo dall'hook (1 file, prove del kit verdi; commit locale "
              + git(d, "rev-parse", "--short", "HEAD") in out and json.loads(out)["hookSpecificOutput"]["hookEventName"]
              == "UserPromptSubmit", "caso 3: la VOCE dice la riga del FATTO", out)
    controlla(voce(d)[:2] == (0, ""), "caso 3: la VOCE rilanciata non la ripete", voce(d))

    # 4 · un file della chat modificato e un altro già in «git add» → restano lì, uguali, fuori dal commit
    d = progetto("c4")
    scrivi(d, "mio.txt", "mio 2\n")
    scrivi(d, "altro.txt", "altro 2\n")
    git(d, "add", "altro.txt")
    lavora(d, "nuovo", T0)
    controlla(nel_commit(d) == FILE_82 and git(d, "status", "--porcelain").splitlines() == ["M  altro.txt", " M mio.txt"]
              and leggi(d, "mio.txt") == "mio 2\n" and leggi(d, "altro.txt") == "altro 2\n",
              "caso 4: i file della chat restano fuori dal commit dell'hook", git(d, "status", "--porcelain") + git(d, "log", "--stat", "-1"))

    # 5 · prove rosse → file uguali al byte a prima, riga in ESITO-KIT.txt, riga dell'ANNULLO; dopo 3 ore niente installazione
    _, IR = pubblica("rossa", 82, k82({"tools/test-rossa.py": ("uguale", ROSSA)}))
    d = progetto("c5")
    prima = foto(d)
    rc, out, n = lavora(d, "rossa", T0)
    riga = f"Kit 82 · impronta {IR} · annullato: prove rosse (test-rossa.py: «ERR manca il bordo»)\n"  # C24-m: file E controllo
    controlla(foto(d) == {**prima, ESITO_KIT: riga.encode("utf-8")} and nel_commit(d) == {ESITO_KIT}
              and git(d, "status", "--porcelain") == "" and not segni(d)
              and "KIT 82 NON installato: prove del kit rosse (test-rossa.py); rimesso il kit di prima, qui si aspetta il kit "
              "dopo. Dillo a Mario in «⚠️ ATTENZIONE»." in detto(d) and "anche col kit di prima" not in detto(d),
              "caso 5: prove rosse → rimesso tutto, riga in ESITO-KIT.txt e riga dell'ANNULLO", (out, detto(d), git(d, "status", "--porcelain")))
    controlla("Riga rossa: test-rossa.py: «ERR  manca il bordo»" in detto(d) and "tools/test-rossa.py" in (leggi(d, ".git/kit-aggiorna/rosse.txt") or ""),
              "caso 5: l'avviso dice la riga rossa, il resto in rosse.txt (E99)", detto(d))
    controlla("prove rosse (test-rossa.py: «ERR manca il bordo»)" in git(d, "log", "-1", "--format=%s"),
              "caso 5: anche il messaggio del commit dice il controllo rosso (C24-m)", git(d, "log", "-1", "--format=%s"))
    capo = testa(d)
    rc, out, n = lavora(d, "rossa", T0 + 3 * ORA)
    controlla(n == 1 and leggi(d, "a.txt") == "a1\n" and testa(d) == capo and detto(d).count("NON installato") == 1,
              "caso 5: dopo 3 ore quel kit non si reinstalla", (n, detto(d)))

    # 5c · la chat corregge e toglie la riga, ma è rossa ancora → anche il secondo annullo si dice (B379, 21/12: era muto)
    os.remove(os.path.join(d, *ESITO_KIT.split("/")))
    git(d, "add", "-A")
    git(d, "commit", "-q", "-m", "riprovo")
    open(os.path.join(d, ".git", "kit-aggiorna", "da-dire.txt"), "w").close()
    lavora(d, "rossa", T0 + 6 * ORA)
    controlla(leggi(d, "a.txt") == "a1\n" and detto(d).count("KIT 82 NON installato: prove del kit rosse (test-rossa.py)") == 1,
              "caso 5c: secondo annullo dello stesso kit → la chat lo sa", detto(d))

    # 5d (C24-m) · due prove rosse, più righe rosse, riga lunga con una cartella provvisoria → la prima riga della prima prova,
    # tagliata a 120, senza la cartella (cambia a ogni giro: due chat scriverebbero righe diverse); delle altre il nome
    LUNGA = ("import sys, tempfile\nprint('ok   va')\nprint('ERR  primo in ' + tempfile.mkdtemp() + '/x ' + 'lungo ' * 60)\n"
             "print('ERR  secondo')\nsys.exit(1)\n")
    _, I5 = pubblica("due-rosse", 82, k82({"tools/test-rossa-a.py": ("uguale", LUNGA), "tools/test-rossa-b.py": ("uguale", ROSSA)}))
    d = progetto("c5d")
    lavora(d, "due-rosse", T0)
    dentro = ("ERR primo in <provvisoria> " + "lungo " * 60)[:119].rstrip() + "…"
    motivo = f"prove rosse (test-rossa-a.py: «{dentro}», test-rossa-b.py)"
    controlla(leggi(d, ESITO_KIT) == f"Kit 82 · impronta {I5} · annullato: {motivo}\n" and motivo in git(d, "log", "-1", "--format=%s"),
              "caso 5d: la prima riga rossa, tagliata a 120, e il nome delle altre", (leggi(d, ESITO_KIT), git(d, "log", "-1", "--format=%s")))

    tutte = leggi(d, ".git/kit-aggiorna/rosse.txt") or ""
    controlla("── tools/test-rossa-a.py" in tutte and "── tools/test-rossa-b.py" in tutte and "ERR  secondo" in tutte and "manca il bordo" in tutte,
              "caso 5d: in rosse.txt ci sono tutte e due, la seconda non copre la prima (C24-y)", tutte)

    # 3b (C24-m) · le righe «AVVISO · » dell'installazione arrivano alla chat; .gitattributes sta nel commit del kit
    AVVIO, ATTR = ".claude/hooks/avvio-check.py", ".gitattributes"
    pubblica("attributi", 82, k82({AVVIO: ("uguale", 'ATTRIBUTI = ("docs/A.md merge=scorta", "docs/B.md merge=union")\n')}))
    d = progetto("c3b", cambi={ATTR: "docs/A.md merge=scorta\n"})
    lavora(d, "attributi", T0)
    controlla(leggi(d, ATTR) == "docs/A.md merge=scorta\ndocs/B.md merge=union\n" and nel_commit(d) == FILE_82 | {AVVIO, ATTR}
              and git(d, "status", "--porcelain") == "" and "installato da solo" in detto(d)
              and ".gitattributes: aggiunta 1 riga: docs/B.md merge=union" in detto(d),
              "caso 3b: .gitattributes completato nel commit del kit, e la chat lo sa", (detto(d), nel_commit(d)))

    # 3c (B455) · una prova verde che dice «AVVISO (file del progetto…)»: il kit resta e la riga arriva alla chat, una volta sola
    AVV = "import sys\nprint('AVVISO (file del progetto, non del kit) · docs/DA-FARE.md: C312 senza prova')\nsys.exit(0)\n"
    pubblica("difetto", 82, k82({"tools/test-ok.py": ("uguale", AVV), "tools/test-altra.py": ("uguale", AVV)}))
    d = progetto("c3c")
    lavora(d, "difetto", T0)
    controlla(leggi(d, "a.txt") == "a2\n" and "installato da solo" in detto(d) and "DA SISTEMARE in questo progetto" in detto(d)
              and detto(d).count("- docs/DA-FARE.md: C312 senza prova") == 1, "caso 3c: difetto del progetto = avviso, il kit resta", detto(d))

    # 5a · la riga rossa porta un «[skip ci]»: nel commit non resta, o i giri di GitHub del progetto non partono (C24-s)
    pubblica("salta", 82, k82({"tools/test-rossa.py": ("uguale", ROSSA.replace("manca il bordo", "messaggio [Skip CI]"))}))
    d = progetto("c5a")
    lavora(d, "salta", T0)
    capo = git(d, "log", "-1", "--format=%B")
    controlla("annullato dall'hook" in capo and "(Skip CI)" in capo and "[skip ci]" not in capo.lower(), "caso 5a: niente «[skip ci]» nel commit", capo)

    # 5b · rossa anche col kit di prima → la riga lo dice (non è colpa del kit)
    d = progetto("c5b")
    scrivi(d, "rompi", "")
    lavora(d, "nuovo", T0)
    controlla(leggi(d, "a.txt") == "a1\n" and "test-vecchia.py: rosse anche col kit di prima: non è colpa del kit; corrette, "
              "togli la riga da ESITO-KIT.txt." in detto(d), "caso 5b: rossa anche col kit di prima → lo dice", detto(d))

    # 6 · un file con righe del progetto → solo DA-UNIRE.txt e INSTALLATO.txt, DOMANDA una volta; chiuso dalla chat → subito
    pubblica("due", 82, k82({"b.txt": ("uguale", "b2\n")}))
    d = progetto("c6", cambi={"a.txt": "a1\nriga del progetto\n"})
    prima = foto(d)
    lavora(d, "due", T0)
    dopo = foto(d)
    controlla({p for p in dopo if dopo[p] != prima.get(p)} == {DA_UNIRE, INSTALLATO} and nel_commit(d) == {DA_UNIRE, INSTALLATO}
              and "a.txt" in (leggi(d, DA_UNIRE) or "") and detto(d).count("KIT 82 pronto, NON installato: 1 file vogliono te") == 1
              and stato(d).get("aspetta") == "da unire" and not segni(d),
              "caso 6: file con righe del progetto → DA UNIRE in un commit, riga della DOMANDA", (detto(d), sorted(dopo)))
    rc, out, n = lavora(d, "due", T0 + 60)
    controlla(n == 0 and leggi(d, "b.txt") == "b1\n", "caso 6: finché la chat non chiude, si aspettano le 2 ore", n)
    os.remove(os.path.join(d, *DA_UNIRE.split("/")))
    rc, out, n = lavora(d, "due", T0 + 120)
    controlla(leggi(d, "b.txt") == "b2\n" and leggi(d, VERSIONE) != V81 and leggi(d, "a.txt") == "a1\nriga del progetto\n"
              and "b.txt" in nel_commit(d) and detto(d).count("pronto, NON installato") == 1 and "installato da solo" in detto(d),
              "caso 6: tolto DA-UNIRE.txt → si installa senza aspettare le 2 ore", (n, detto(d)))

    # 6a · C29 (Mario 26/12): il kit che aspetta non resta muto: dal giorno dopo una riga al giorno, finché DA-UNIRE.txt c'è
    d = progetto("c6a", cambi={"a.txt": "a1\nriga del progetto\n"})
    data = {"GIT_COMMITTER_DATE": f"{T0} +0000", "GIT_AUTHOR_DATE": f"{T0} +0000"}
    lavora(d, "due", T0, extra=data)
    lavora(d, "due", T0 + 5 * ORA)
    controlla("KIT FERMO" not in detto(d), "caso 6a: il primo giorno basta la domanda", detto(d))
    with open(os.path.join(d, *DA_UNIRE.split("/")), "a", encoding="utf-8") as f:
        f.write(".claude/settings.json · sì di Mario\n")
    lavora(d, "due", T0 + 26 * ORA)
    lavora(d, "due", T0 + 29 * ORA)
    controlla(detto(d).count("KIT FERMO DA 1 GIORNO: ") == 1 and "(2 file in" in detto(d) and "Gli altri li unisci tu" in detto(d)
              and "Aspettano il sì di Mario: .claude/settings.json. Diglielo ADESSO" in detto(d),
              "caso 6a: il giorno dopo lo ridice, una volta, coi file che aspettano Mario", detto(d))
    lavora(d, "due", T0 + 24 * 6 * ORA + 9)
    controlla(detto(d).count("KIT FERMO DA") == 2 and "KIT FERMO DA 6 GIORNI" in detto(d), "caso 6a: dopo 6 giorni lo dice ancora", detto(d))

    # 6b · unito un file preso da un modello ma coi segnaposto → non installa e dice quali; riempiti → installa al turno dopo
    d = progetto("c6b", cambi={"a.txt": "a1\nriga del progetto\n"})
    lavora(d, "due", T0)
    controlla(SEGNO.format("OWNER") in detto(d), "caso 6b: la domanda dice di riempire i segnaposto", detto(d))
    scrivi(d, "a.txt", f"a2\nrepo {SEGNO.format('OWNER')}/{SEGNO.format('NOME-REPO')}\n")
    os.remove(os.path.join(d, *DA_UNIRE.split("/")))
    git(d, "add", "-A")
    git(d, "commit", "-q", "-m", "unito")
    capo = testa(d)
    lavora(d, "due", T0 + 120)
    controlla(leggi(d, "b.txt") == "b1\n" and testa(d) == capo and f"a.txt ({SEGNO.format('NOME-REPO')}, {SEGNO.format('OWNER')})" in detto(d) and not segni(d)
              and tentativi(d, "82:" + versione(82, k82({"b.txt": ("uguale", "b2\n")}))[1]) == 0,
              "caso 6b: segnaposto rimasti → niente installazione, nessun tentativo speso, la chat sa quali", (detto(d), stato(d)))
    scrivi(d, "a.txt", "a2\nrepo mario/prova\n")
    git(d, "commit", "-q", "-am", "riempito")
    lavora(d, "due", T0 + 180)
    controlla(leggi(d, "b.txt") == "b2\n" and "installato da solo" in detto(d), "caso 6b: riempiti → si installa senza aspettare 2 ore",
              (detto(d), stato(d)))

    # 7 · KIT-FERMO.txt → nessuna lettura
    d = progetto("c7", cambi={FERMO: "fermo: lo ha chiesto Mario\n"})
    prima = foto(d)
    rc, out, n = lavora(d, "nuovo", T0)
    controlla((rc, out, n) == (0, "", 0) and foto(d) == prima and not os.path.exists(os.path.join(d, ".git", "kit-aggiorna")),
              "caso 7: KIT-FERMO.txt → fine subito: fonte non letta, nemmeno lo stato scritto", (rc, out, n))

    # 8 · nella casa → nessuna lettura, niente scritto (nemmeno lo stato)
    d = progetto("c8", cambi={"casa/elenco.txt": "uguale  a.txt\n"})
    prima = foto(d)
    rc, out, n = lavora(d, "nuovo", T0)
    controlla((rc, out, n) == (0, "", 0) and foto(d) == prima and not os.path.exists(os.path.join(d, ".git", "kit-aggiorna")),
              "caso 8: nella casa → fonte non letta, niente scritto", (rc, out, n))

    # 9 · fonte spenta → silenzio, ora del controllo scritta; rilanciato subito → nessuna lettura
    d = progetto("c9")
    prima = foto(d)
    rc, out, _ = lavora(d, SPENTA, T0)
    controlla((rc, out) == (0, "") and detto(d) == "" and foto(d) == prima and not segni(d)
              and abs((stato(d).get("controllo") or 0) - T0) < 60, "caso 9: fonte spenta → silenzio, ora scritta", (out, stato(d)))
    rc, out, n = lavora(d, "nuovo", T0 + 60)
    controlla(n == 0 and leggi(d, "a.txt") == "a1\n", "caso 9: rilanciato subito → fonte non letta", n)

    morto = subprocess.run([sys.executable, "-I", "-c", "import os; print(os.getpid())"], capture_output=True, text=True)
    # 10 · lucchetto vivo → fine; lucchetto di 20 minuti fa → va avanti
    d = progetto("c10")
    scrivi(d, ".git/kit-aggiorna/lucchetto", str(T0 - 60))
    rc, out, n = lavora(d, "uguale", T0)
    controlla(n == 0 and "controllo" not in stato(d), "caso 10: lucchetto vivo → fine", (n, stato(d)))
    scrivi(d, ".git/kit-aggiorna/lucchetto", str(T0 - 1200))
    rc, out, n = lavora(d, "uguale", T0)
    controlla(n == 1 and not segni(d), "caso 10: lucchetto di 20 minuti fa → va avanti", (n, segni(d)))

    # 11 · segno «in-corso» e file scritti a metà = il contenitore si è spento, non un kit guasto (visto in RVC il 24/12):
    # file rimessi com'erano, nessuna riga che ferma quel kit, nessun tentativo contato, e si riprova subito
    def a_metà(nome, **k):
        d = progetto(nome)
        prima = foto(d)
        subprocess.run([sys.executable, "-I", "tools/installa-kit.py"], cwd=d, env=ambiente(d, {"KIT_URL": f"{URL}/nuovo"}),
                       capture_output=True)
        scrivi(d, ".git/kit-aggiorna/in-corso", K82)
        metti_stato(d, controllo=T0 - 600, **k)
        return d, prima, leggi(d, "a.txt") == "a2\n"
    d, prima, scritto = a_metà("c11")
    lavora(d, SPENTA, T0)  # la casa non risponde: si vede il solo rimettere
    controlla(scritto and foto(d) == prima and tentativi(d, K82) == 0 and stato(d).get("interrotti") == {K82: 1}
              and not segni(d) and "KIT" not in detto(d),
              "caso 11: contenitore spento a metà → file di prima, quel kit NON si ferma", (scritto, stato(d), detto(d)))
    d, prima, scritto = a_metà("c11a")
    rc, out, n = lavora(d, "nuovo", T0)  # l'ultimo controllo è di 10 minuti fa: non si aspettano le 2 ore
    controlla(scritto and n and leggi(d, "a.txt") == "a2\n" and leggi(d, ESITO_KIT) is None and not segni(d)
              and "KIT 82 installato da solo" in detto(d) and "Kit 82 installato" in git(d, "log", "-1", "--format=%s"),
              "caso 11a: spento a metà → al turno dopo il kit si installa", (n, stato(d), detto(d)))
    d, prima, scritto = a_metà("c11e", interrotti={K82: 2})
    lavora(d, "nuovo", T0)
    riga = f"Kit 82 · impronta {I82} · annullato: lavoro interrotto 3 volte\n"
    controlla(scritto and foto(d) == {**prima, ESITO_KIT: riga.encode("utf-8")} and tentativi(d, K82) == 1
              and not segni(d) and "KIT 82 NON installato: il lavoro dell'hook si è interrotto 3 volte" in detto(d),
              "caso 11e: spento per la terza volta → fermo, e la riga non dice «prove rosse»", (leggi(d, ESITO_KIT), stato(d), detto(d)))
    d = progetto("c11f")
    scrivi(d, ".git/kit-aggiorna/in-corso", K82)  # spento prima di scrivere: niente da rimettere, e nessun tentativo contato
    metti_stato(d, controllo=T0 - 600)
    lavora(d, "nuovo", T0)
    controlla(leggi(d, "a.txt") == "a2\n" and tentativi(d, K82) == 0 and "KIT 82 installato da solo" in detto(d),
              "caso 11f: spento prima di scrivere → si installa subito, nessun tentativo contato", (stato(d), detto(d)))
    # 10b · lucchetto di un minuto fa: di un processo vivo → fine; di un processo morto → va avanti subito (C24-t)
    for chi, letture in ((str(os.getpid()), 0), (morto.stdout.strip(), 1)):
        d = progetto(f"c10b{letture}")
        scrivi(d, ".git/kit-aggiorna/lucchetto", str(T0 - 60))
        scrivi(d, ".git/kit-aggiorna/lucchetto-di", chi)
        rc, out, n = lavora(d, "uguale", T0)
        controlla(n == letture, f"caso 10b: lucchetto di un processo {'morto → va avanti' if letture else 'vivo → fine'}", (n, chi))

    # 11b · il segno c'è ma l'hook aveva già fatto il suo commit → non si rimette niente, e la chat lo sa
    d = progetto("c11b")
    subprocess.run([sys.executable, "-I", "tools/installa-kit.py"], cwd=d, env=ambiente(d, {"KIT_URL": f"{URL}/nuovo"}),
                   capture_output=True)
    git(d, "add", "-A")
    git(d, "commit", "-q", "-m", f"Kit 82 installato dall'hook kit-aggiorna · impronta {I82}")
    scrivi(d, ".git/kit-aggiorna/in-corso", K82)
    lavora(d, "nuovo", T0)
    controlla(leggi(d, "a.txt") == "a2\n" and leggi(d, ESITO_KIT) is None and git(d, "status", "--porcelain") == ""
              and not segni(d) and "KIT 82 installato da solo" in detto(d), "caso 11b: lavoro morto DOPO il commit → niente rimesso",
              (git(d, "status", "--porcelain"), detto(d)))
    # 11c · il commit l'ha fatto la chat, col kit mai provato dentro → tolto dai file e anche dal commit (C24-t)
    d = progetto("c11c")
    prima = foto(d)
    subprocess.run([sys.executable, "-I", "tools/installa-kit.py"], cwd=d, env=ambiente(d, {"KIT_URL": f"{URL}/nuovo"}),
                   capture_output=True)
    git(d, "add", "-A")
    git(d, "commit", "-q", "-m", "la pagina nuova")
    scrivi(d, ".git/kit-aggiorna/in-corso", K82)
    lavora(d, SPENTA, T0)
    controlla(foto(d) == prima and git(d, "status", "--porcelain") == ""
              and "Kit 82 tolto" in git(d, "log", "-1", "--format=%s"), "caso 11c: mezzo kit nel commit della chat → esce anche da lì",
              (git(d, "status", "--porcelain"), git(d, "log", "-2", "--format=%s")))
    # 11d · intanto è arrivato un altro kit intero (un pull): le copie di prima non ci vanno sopra
    d = progetto("c11d")
    subprocess.run([sys.executable, "-I", "tools/installa-kit.py"], cwd=d, env=ambiente(d, {"KIT_URL": f"{URL}/nuovo"}),
                   capture_output=True)
    scrivi(d, "a.txt", "a3\n")
    scrivi(d, VERSIONE, leggi(d, VERSIONE).replace("Kit 82", "Kit 83"))
    git(d, "add", "-A")
    git(d, "commit", "-q", "-m", "arriva il Kit 83")
    scrivi(d, ".git/kit-aggiorna/in-corso", K82)
    prima = foto(d)
    lavora(d, "nuovo", T0)
    controlla(foto(d) == prima and not segni(d), "caso 11d: un altro kit arrivato nel frattempo resta", (git(d, "status", "--porcelain"), detto(d)))

    # 12 · due guasti (kit rotto, uscita 5) sullo stesso kit → al terzo lavoro niente installazione; «2 tentativi» una volta
    _, IX = pubblica("rotto", 82, k82(), rotto="a.txt")
    d = progetto("c12")
    lette = [lavora(d, "rotto", T0 + i * 3 * ORA)[2] for i in range(4)]
    controlla(lette == [3, 3, 2, 2] and tentativi(d, f"82:{IX}") == 2 and leggi(d, "a.txt") == "a1\n"
              and detto(d).count("Kit 82: 2 tentativi falliti qui (kit rotto nella casa): fermo fino al kit dopo.") == 1
              and detto(d).count("KIT ROTTO nella casa: a.txt. Dillo a Mario") == 1 and not segni(d),
              "caso 12: due guasti → il terzo lavoro non installa, la riga «2 tentativi» esce una volta", (lette, detto(d)))

    # 13 · ramo diverso da quello di lavoro, o unione a metà → niente scritto
    d = progetto("c13")
    git(d, "checkout", "-q", "-b", "altro")
    prima = foto(d)
    rc, out, n = lavora(d, "nuovo", T0)
    controlla(n == 0 and foto(d) == prima, "caso 13: ramo diverso → niente scritto", n)
    d = progetto("c13b")
    scrivi(d, ".git/MERGE_HEAD", testa(d) + "\n")
    prima = foto(d)
    rc, out, n = lavora(d, "nuovo", T0)
    controlla(n == 0 and foto(d) == prima, "caso 13: unione a metà → niente scritto", n)

    # 14 · origin/<ramo> ha già il kit nuovo → niente scritto (arriva col pull della chat)
    d = progetto("c14")
    altra = os.path.join(BASE, "altra-chat")
    git(BASE, "clone", "-q", os.path.join(BASE, "o-c14.git"), altra)
    for k, v in (("user.name", "Altra"), ("user.email", "altra.example.invalid"), ("commit.gpgsign", "false")):
        git(altra, "config", k, v)
    scrivi(altra, VERSIONE, V82)
    git(altra, "commit", "-q", "-am", "kit 82")
    git(altra, "push", "-q", "origin", RAMO)
    prima, capo = foto(d), testa(d)
    rc, out, n = lavora(d, "nuovo", T0)
    controlla(n == 2 and foto(d) == prima and testa(d) == capo and not segni(d) and detto(d) == ""
              and os.path.exists(os.path.join(d, ".git", "FETCH_HEAD")), "caso 14: origin ha già il kit → niente scritto", (n, detto(d)))

    # 15 · KIT_URL nell'ambiente (una fonte finta con un kit più alto) → ignorata: si chiede solo alla casa vera, che qui
    #      è spenta (il passaggio https porta a una porta chiusa: nessuna lettura in rete)
    pubblica("alta", 83, k82())
    d = progetto("c15")
    prima = foto(d)
    senza_rete = {k: SPENTA for k in ("https_proxy", "HTTPS_PROXY")}
    rc, out, _ = lavora(d, None, T0, extra={"KIT_URL": f"{URL}/alta", "RVC_KIT_URL": f"{URL}/alta", "no_proxy": "127.0.0.1",
                                           "NO_PROXY": "127.0.0.1", "http_proxy": "", "HTTP_PROXY": "", **senza_rete})
    controlla(LETTURE.get("alta", 0) == 0 and foto(d) == prima and abs((stato(d).get("controllo") or 0) - T0) < 60,
              "caso 15: KIT_URL nell'ambiente → ignorata", (LETTURE.get("alta"), stato(d)))

    # 16 · la VOCE con la rete spenta e senza da-dire.txt → silenzio, uscita 0, in meno di 1 secondo
    d = progetto("c16")
    rc, out, t = voce(d)
    controlla((rc, out) == (0, "") and t < 1, "caso 16: la VOCE senza niente da dire → silenzio, subito", (rc, out, t))

    # 17 · ramo sbagliato → nessuna ora, riprove 1, fonte non letta; al turno dopo col ramo giusto → una lettura, riprove 0
    d = progetto("c17")
    git(d, "checkout", "-q", "-b", "altro")
    rc, out, n = lavora(d, "uguale", T0)
    controlla(n == 0 and not stato(d).get("controllo") and stato(d).get("riprove") == 1,
              "caso 17: ramo sbagliato → nessuna ora scritta, riprove 1", (n, stato(d)))
    git(d, "checkout", "-q", RAMO)
    rc, out, n = lavora(d, "uguale", T0 + 60)
    controlla(n == 1 and stato(d).get("riprove") == 0 and stato(d).get("controllo"),
              "caso 17: al turno dopo col ramo giusto → una lettura, riprove 0", (n, stato(d)))

    # 18 · index.lock per 5 turni → al quinto l'ora è scritta e riprove 0; sesto turno entro 2 ore → nessun controllo
    d = progetto("c18")
    scrivi(d, ".git/index.lock", "")
    quattro = [lavora(d, "uguale", T0 + i * 60)[2] for i in range(4)]
    al_quarto = dict(stato(d))
    quinto = lavora(d, "uguale", T0 + 240)[2]
    controlla(quattro == [0] * 4 and quinto == 0 and not al_quarto.get("controllo") and al_quarto.get("riprove") == 4
              and abs((stato(d).get("controllo") or 0) - T0 - 240) < 60 and stato(d).get("riprove") == 0,
              "caso 18: index.lock per 5 turni → al quinto l'ora è scritta, riprove 0", (al_quarto, stato(d)))
    os.remove(os.path.join(d, ".git", "index.lock"))
    controlla(lavora(d, "uguale", T0 + 600)[2] == 0, "caso 18: sesto turno entro 2 ore → nessun controllo")

    # 19 · index.lock che nasce durante l'attesa → ora tolta, riprove 1, lucchetto tolto, nessun git fetch
    d = progetto("c19")
    prima = foto(d)
    p = lavora(d, "nuovo", T0, tetti="attesa=3", aspetta=False)
    fine = time.monotonic() + 20
    while not os.path.exists(os.path.join(d, ".git", "kit-aggiorna", "lucchetto")) and time.monotonic() < fine:
        time.sleep(0.05)
    scrivi(d, ".git/index.lock", "")
    p.communicate(timeout=120)
    controlla(stato(d).get("controllo") is None and stato(d).get("riprove") == 1 and not segni(d) and foto(d) == prima
              and not os.path.exists(os.path.join(d, ".git", "FETCH_HEAD")),
              "caso 19: index.lock nato durante l'attesa → ora tolta, riprove 1, nessun fetch", (stato(d), segni(d)))

    # 20 · una prova più lunga del suo tetto = non provato, non rosso (idea di RVC, 22/12): file uguali a prima, nessuna riga
    # che ferma quel kit, nessun tentativo contato, si riprova dopo 2 ore; alla terza volta si ferma e lo dice
    _, IL = pubblica("lenta", 82, k82({"tools/test-lenta.py": ("uguale", LENTA)}))
    d = progetto("c20")
    prima, t = foto(d), time.monotonic()
    for volta in (1, 2):
        lavora(d, "lenta", T0 + (volta - 1) * 7300, tetti="una=1")
        controlla(foto(d) == prima and tentativi(d, f"82:{IL}") == 0 and not segni(d) and f"({volta} di 3)" in detto(d)
                  and "prove del kit rosse" not in detto(d) and time.monotonic() - t < 40,
                  f"caso 20: tempo finito, volta {volta} → file di prima, nessun blocco, si riprova", (detto(d), stato(d)))
    lavora(d, "lenta", T0 + 2 * 7300, tetti="una=1")
    riga = f"Kit 82 · impronta {IL} · annullato: tempo: test-lenta.py\n"
    controlla(foto(d) == {**prima, ESITO_KIT: riga.encode("utf-8")} and tentativi(d, f"82:{IL}") == 1 and not segni(d)
              and "KIT 82 NON installato: tempo finito 3 volte (test-lenta.py)" in detto(d),
              "caso 20: tempo finito per la terza volta → fermo, con la riga e il motivo", (detto(d), stato(d)))

    # 20b · C24-zy (RVC, 24/12 23:22: 82 prove a due alla volta non finite in 300 secondi): insieme quante ne regge il computer, da 2 a 4.
    # Ogni prova finta aspetta di vedere le altre: a meno alla volta non si incontrano e sono rosse
    quante = max(2, min(4, os.cpu_count() or 2))
    INCONTRO = ("import os, sys, time\nopen('.git/viva-' + str(os.getpid()), 'w').close()\nfine = time.monotonic() + 8\n"
                f"while sum(x.startswith('viva-') for x in os.listdir('.git')) < {quante}:\n"
                "    time.sleep(0.05)\n    if time.monotonic() > fine:\n        sys.exit(1)\n")
    pubblica("insieme", 82, k82({f"tools/test-insieme-{i}.py": ("uguale", INCONTRO) for i in range(quante)}))
    d = progetto("c20b")
    lavora(d, "insieme", T0, tetti="rilancio=9999")
    controlla((leggi(d, VERSIONE) or "").startswith("Kit 82 ·") and "KIT 82 installato" in detto(d), f"caso 20b: {quante} prove insieme", detto(d))

    # 20c · una prova rossa per caso (test-scorta.py in RVC, 25/12: 1 volta su 3) non ferma il kit: le rosse si rifanno una volta sul kit
    # nuovo; verde la seconda = installato, e l'avviso lo dice. Rossa due volte = rossa (casi 5 e 21)
    CASO = "import os, sys\nif os.path.exists('.git/gia'):\n    sys.exit(0)\nopen('.git/gia', 'w').close()\nprint('ERR  per caso')\nsys.exit(1)\n"
    pubblica("caso", 82, k82({"tools/test-caso.py": ("uguale", CASO)}))
    d = progetto("c20c")
    lavora(d, "caso", T0)
    controlla((leggi(d, VERSIONE) or "").startswith("Kit 82 ·") and "KIT 82 installato" in detto(d) and "test-caso.py" in detto(d) and "«ERR  per caso»" in detto(d)
              and not segni(d), "caso 20c: rossa una volta sola → installato, e l'avviso la nomina", (detto(d), stato(d)))

    # 21 · tempo che non basta per rilanciare le rosse → la riga dell'ANNULLO lo dice
    d = progetto("c21")
    lavora(d, "rossa", T0, tetti="rilancio=9999")
    controlla("prove del kit rosse (test-rossa.py)" in detto(d) and detto(d).rstrip().endswith("Prove rosse non rilanciate: tempo.")
              and leggi(d, "a.txt") == "a1\n", "caso 21: niente tempo per il rilancio → «non rilanciate: tempo»", detto(d))

    # 22 · installa-kit.py (finto) che esce 2 → annullo, un tentativo in più, riga del guasto, nessun commit
    d = progetto("c22", finto=finto(
        "os.makedirs('.git/kit-prima', exist_ok=True)\nopen('.git/kit-prima/SCRITTI.txt', 'w').write('S uno.txt\\n')\n"
        "print('Guasto del programma installa: boh')\nsys.exit(2)\n"))
    capo = testa(d)
    lavora(d, "nuovo", T0)
    controlla((leggi(d, ".git/annullato") or "").startswith("--annulla --perche") and tentativi(d, K82) == 1
              and "KIT: guasto del programma installa (Guasto del programma installa: boh). Dillo a Mario" in detto(d)
              and testa(d) == capo and not segni(d), "caso 22: installa esce 2 → annullo, tentativo, riga del guasto, nessun commit",
              (leggi(d, ".git/annullato"), stato(d), detto(d)))

    # 23 · uscita 0 «a posto» con scritti=0 → nessuna prova lanciata, nessun commit, segno e lucchetto tolti
    d = progetto("c23", cambi={"tools/test-ok.py": SPIA}, finto=finto(
        "print('ESITO a-posto kit=82 impronta=0000abcd scritti=0 tolti=0 da-unire=0')\nsys.exit(0)\n"))
    capo = testa(d)
    lavora(d, "nuovo", T0)
    controlla(not os.path.exists(os.path.join(d, ".git", "spia")) and testa(d) == capo and not segni(d) and detto(d) == "",
              "caso 23: a posto → nessuna prova, nessun commit", (detto(d), segni(d)))

    # 24 · SCRITTI.txt con 2 file e un terzo file modificato dalla chat → il commit ha solo i 2
    d = progetto("c24", finto=finto(
        "os.makedirs('.git/kit-prima', exist_ok=True)\nopen('.git/kit-prima/SCRITTI.txt', 'w').write('S uno.txt\\nS due.txt\\n')\n"
        "open('uno.txt', 'w').write('uno\\n')\nopen('due.txt', 'w').write('due\\n')\n"
        "print('ESITO installato kit=82 impronta=0000abcd scritti=2 tolti=0 da-unire=0')\nsys.exit(0)\n"))
    scrivi(d, "mio.txt", "mio 2\n")
    lavora(d, "nuovo", T0)
    controlla(nel_commit(d) == {"uno.txt", "due.txt"} and git(d, "status", "--porcelain") == " M mio.txt"
              and "KIT 82 installato da solo dall'hook (2 file" in detto(d), "caso 24: il commit ha solo i file di SCRITTI.txt",
              (git(d, "status", "--porcelain"), git(d, "log", "--stat", "-1"), detto(d)))

    # 25 · lanciato come lo lancia Claude Code: l'hook torna subito, il lavoro continua staccato e finisce da solo
    d = progetto("c25")
    t = time.monotonic()
    rc, out, _ = lavora(d, "nuovo", T0, tetti="attesa=3", come=None)
    subito, ancora = time.monotonic() - t, leggi(d, "a.txt")
    fine = time.monotonic() + 60
    while (segni(d) or leggi(d, VERSIONE) != V82) and time.monotonic() < fine:
        time.sleep(0.1)
    controlla((rc, out) == (0, "") and subito < 2.5 and ancora == "a1\n" and leggi(d, "a.txt") == "a2\n"
              and nel_commit(d) == FILE_82 and not segni(d), "caso 25: l'hook torna subito, il lavoro staccato finisce da solo",
              (subito, ancora, segni(d), detto(d)))

    server.shutdown()

# C24 F1b (rilettura del Kit 125): la «riga rossa» dell'avviso è la riga che dice cosa non va, comunque la prova la scriva.
# I casi sono uscite vere: test-foto-check con la soglia rotta scriveva «NO  …» e in fondo il conto, e arrivava il conto.
import importlib.util
_s = importlib.util.spec_from_file_location("kit_aggiorna", HOOK)
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
dice = lambda testo: getattr(_m, "riga_che_dice", lambda righe: "(manca riga_che_dice)")(testo.splitlines())
for nome, testo, attesa in (
        ("«NO» e in fondo il conto (test-foto-check)", "ok  jpg 1170 px: passa\nNO  bassa risoluzione (390 px): bloccata → exit 0 \n"
         "NO  jpg 390×800: bloccata → exit 0 \n\n6 ROSSE (foto-check)\n", "NO  bassa risoluzione (390 px): bloccata → exit 0"),
        ("«ERR» (come prima)", "ok   va\nERR  manca il bordo\nERRORI: 1\n", "ERR  manca il bordo"),
        ("«FALLITA:» (come prima)", "FALLITA: caso 5 · (1, '')\n30 controlli · 29 verdi · 1 rossi\n", "FALLITA: caso 5 · (1, '')"),
        ("«✗»", "✓ git status passa\n✗ git push -f passa\n1 rossa su 2\n", "✗ git push -f passa"),
        ("«ERRORE:»", "ERRORE: manca docs/DA-FARE.md\n", "ERRORE: manca docs/DA-FARE.md"),
        ("un segno noto vince su una riga qualsiasi di prima", "(ESLint non installato: controlli saltati)\nFALLITA: due\n1 rossi\n", "FALLITA: due"),
        ("errore di Python: la riga che lo chiude, non il codice rientrato", "ok uno\nTraceback (most recent call last):\n"
         '  File "tools/test-x.py", line 3, in <module>\n    KO = fai()\n         ^^^^^\nsubprocess.TimeoutExpired: Command \'x\' timed out\n',
         "subprocess.TimeoutExpired: Command 'x' timed out"),
        ("errore di Python senza «Error» nel nome", "Traceback (most recent call last):\n  File \"x.py\", line 1, in <module>\nKeyboardInterrupt\n", "KeyboardInterrupt"),
        ("segno mai visto: la prima riga non «ok», non il conto in fondo", "ok  uno\nSBAGLIATO  due: atteso 3\nok  tre\n1 sbagliati su 3\n", "SBAGLIATO  due: atteso 3"),
        ("tabella a parti: la parte non verde", "1 accende      31/31 VERDE\n2 spegne        3/4 ROSSA\n3 tetto        14/14 VERDE\nUNA PARTE ROSSA\n", "2 spegne        3/4 ROSSA"),
        ("solo il conto", "6 ROSSE (foto-check)\n", "6 ROSSE (foto-check)"),
        ("uscita vuota", "\n\n", "")):
    controlla(dice(testo) == attesa, f"C24 F1b riga rossa: {nome}", dice(testo))
# C24-y: un file tolto da tutte e due le parti è «uguale», sennò un kit intero passa per mezzo kit
with tempfile.TemporaryDirectory() as d:
    for nome, corpo in (("a", "x"), ("b", "x"), ("c", "y")):
        with open(os.path.join(d, nome), "w") as f:
            f.write(corpo)
    for a, b, atteso in (("a", "b", True), ("a", "c", False), ("no1", "no2", True), ("a", "no1", False)):
        controlla(bool(_m.uguali(os.path.join(d, a), os.path.join(d, b))) is atteso, f"C24-y uguali {a} {b}: {atteso}")
print(f"{conta[0]} controlli · {conta[0] - len(fallite)} verdi · {len(fallite)} rossi")
sys.exit(1 if fallite else 0)
