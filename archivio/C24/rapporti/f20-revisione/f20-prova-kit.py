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


    def testo(nome, d):
        print("\n####", nome); print("detto:", detto(d)[:900]); print("ultimo commit:", git(d, "log", "-1", "--format=%s")); print("ESITO-KIT:", leggi(d, "docs/kit-progetto/ESITO-KIT.txt"))
    A1 = "import sys\nprint('AVVISO (file di questo progetto con una chiave, non del kit) · Bash git add -A · docs/nota.txt')\nprint('AVVISO (difesa di questo progetto, non del kit) · Bash git branch -a')\nsys.exit(0)\n"
    pubblica("chiave", 82, k82({"tools/test-ok.py": ("uguale", A1)})); d = progetto("f1"); lavora(d, "chiave", T0); testo("K1 prova verde con l'avviso «con una chiave» di test-guardia.py:399", d)
    R2 = "import sys\nprint(\"✗ Bash git commit -m 'Archivio 510: tetto [skip ci]': atteso deny, avuto passa\")\nsys.exit(1)\n"
    pubblica("salta", 82, k82({"tools/test-ok.py": ("uguale", R2)})); d = progetto("f2"); lavora(d, "salta", T0); testo("K2 riga rossa con [skip ci]", d)
    R3 = "import sys, time\nprint(f'ERR  finita in {time.time() % 1000:.3f} s, tetto 5')\nsys.exit(1)\n"
    pubblica("tempi", 82, k82({"tools/test-ok.py": ("uguale", R3)}))
    for n in ("f3a", "f3b"):
        d = progetto(n); lavora(d, "tempi", T0); print("K3", n, "·", (leggi(d, "docs/kit-progetto/ESITO-KIT.txt") or "").strip())
    AV = 'ATTRIBUTI = ("docs/A.md merge=scorta", "docs/B.md merge=union")\n'
    pubblica("attr2", 82, k82({".claude/hooks/avvio-check.py": ("uguale", AV)})); d = progetto("f7", cambi={".gitattributes": "docs/A.md merge=scorta\n"})
    scrivi(d, ".gitattributes", "docs/A.md merge=scorta\n*.png binary-a-meta\n"); scrivi(d, "mio.txt", "mio cambiato\n"); lavora(d, "attr2", T0)
    testo("K7 .gitattributes con una modifica della chat non salvata", d); print(git(d, "show", "--format=%s", "HEAD", "--", ".gitattributes")[-400:]); print("stato:", git(d, "status", "--porcelain"))
