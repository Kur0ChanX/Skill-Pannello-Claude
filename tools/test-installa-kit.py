#!/usr/bin/env python3
# Prova di tools/installa-kit.py (C17 K12): progetti finti (git init) e fonte finta (server locale, casa a due piani come
# in test-scarica-kit.py: <fonte>/<ramo>/casa/pubblicata.json, poi <fonte>/<commit>/…). I casi del piano (1-28, 31-33 e
# 35-37; il 34 è uscito con `estrai-kit.py`) più i casi delle funzioni del giudizio (sha, impronte_storiche, installato, intatto,
# con_ereditate). Uso: python3 -I tools/test-installa-kit.py
# Controprova: `--programma <file>` (uno sbagliato deve dare FALLITA; accanto deve esserci scarica-kit.py).
import functools, hashlib, http.server, importlib.util, json, os, shutil, socket, subprocess, sys, tempfile, threading

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(QUI, "installa-kit.py")
if len(sys.argv) == 3 and sys.argv[1] == "--programma":
    SCRIPT = os.path.abspath(sys.argv[2])
RAMO = "claude/kit-ramo-definitivo"
KP = "docs/kit-progetto"
VERSIONE, INSTALLATO, DA_UNIRE, ESITO_KIT, FERMO = (KP + "/VERSIONE", KP + "/INSTALLATO.txt", KP + "/DA-UNIRE.txt",
                                                    KP + "/ESITO-KIT.txt", KP + "/KIT-FERMO.txt")
SETTINGS, GUARDIA = ".claude/settings.json", ".claude/hooks/guardia.py"
SEGNO = "<" + "PROGETTO>"  # a pezzi: intero, manifesto-kit.py vorrebbe questa prova «modello» (E46)
ERR_KIT = "# Errori\n\n## Lezioni ereditate\n- L1\n\n## Mie\n"
ERR_PROG = "# Errori del progetto\n\n## Lezioni ereditate\n- L1\n\n## Mie\n- M1 del progetto\n"
fallite, conta, commit = [], [0], [0]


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


def k81():
    return {"a.txt": ("uguale", "a1\n"), "b.txt": ("uguale", "b1\n"), "tools/c.py": ("uguale", "c1\n"),
            "CLAUDE.md": ("modello", f"# {SEGNO}\n"), ".github/workflows/x.yml": ("uguale", "w1\n"),
            SETTINGS: ("uguale", '{"s": 1}\n'), GUARDIA: ("uguale", "g1\n"),
            "docs/DA-FARE.md": ("solo-se-manca", "# Da fare\n"), "docs/ERRORI.md": ("solo-se-manca", ERR_KIT)}


def k82(cambi=None, via=()):
    k = k81()
    k.update(cambi or {})
    for p in via:
        k.pop(p)
    return k


def versione(numero, file):
    imp = h(json.dumps(sorted(file.items())) + str(numero))[:8]
    return f"Kit {numero} · 20/12/2026 · Preferenze v43 · impronta {imp}\n", imp


def pubblica(nome, numero, file, tolti=(), storico=(), rotto=None, apertura=False, imp_manifesto=None):
    radice = os.path.join(FONTE, nome)
    commit[0] += 1
    c = format(commit[0], "040x")
    vers, imp = versione(numero, file)
    voci = []
    for p, (tipo, t) in sorted(file.items()):
        da = f"casa/modelli/{p}.modello" if tipo == "modello" else p
        voci.append({"percorso": p, "sha256": h(t), "tipo": tipo, "da": da})
        scrivi(radice, f"{c}/{da}", t + ("manomesso\n" if p == rotto else ""))
    voci.append({"percorso": VERSIONE, "sha256": h(vers), "tipo": "uguale", "da": VERSIONE})
    scrivi(radice, f"{c}/{VERSIONE}", vers)
    scrivi(radice, f"{c}/{KP}/MANIFESTO.json", json.dumps({"impronta": imp_manifesto or imp, "file": voci,
                                                           "tolti": list(tolti)}))
    vecchi = [t for tp, t in k81().values() if tp == "uguale"]  # lo storico ha sempre i testi del Kit 81
    nuovi = [t for tp, t in file.values() if tp == "uguale"]
    scrivi(radice, f"{c}/{KP}/IMPRONTE.txt", "".join(s16(t) + "\n" for t in [*vecchi, *storico, *nuovi]))
    scrivi(radice, f"{RAMO}/casa/pubblicata.json",
           json.dumps({"numero": numero, "commit": None if apertura else c, "impronta": imp, "data": "20/12/2026"}))
    return vers, imp


V81, I81 = versione(81, k81())
P81 = {"a.txt": "a1\n", "b.txt": "b1\n", "tools/c.py": "c1\n", "CLAUDE.md": "# Vero\n",
       ".github/workflows/x.yml": "w1\n", SETTINGS: '{"s": 1}\n', GUARDIA: "g1\n",
       "docs/DA-FARE.md": "# Da fare\n- mio\n", "docs/ERRORI.md": ERR_PROG}


def progetto(nome, cambi=None, via=(), inst=None, vers=V81):
    """Un progetto finto col Kit 81 installato; `cambi` e `via` sui suoi file, `inst` sulle righe di INSTALLATO.txt."""
    d = os.path.join(BASE, "p-" + nome)
    os.makedirs(d)
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)
    file = dict(P81, **{}) if not cambi else {**P81, **cambi}
    for p in via:
        file.pop(p)
    for p, t in file.items():
        scrivi(d, p, t)
    righe = {p: (s16(t), s16(t) if tp == "uguale" else "-") for p, (tp, t) in k81().items() if tp != "solo-se-manca"}
    righe[VERSIONE] = (s16(V81), s16(V81))
    for p, r in (inst or {}).items():
        if r is None:
            righe.pop(p, None)
        else:
            righe[p] = r
    scrivi(d, VERSIONE, vers)
    scrivi(d, INSTALLATO, "".join(f"{k}  {pu}  {p}\n" for p, (k, pu) in sorted(righe.items())))
    return d


def lancia(d, fonte, *arg):
    env = {k: v for k, v in os.environ.items() if k not in ("KIT_URL", "RVC_KIT_URL", "RVC_KIT_TOKEN")}
    env["KIT_URL"] = fonte if fonte.startswith("http") else f"{URL}/{fonte}"
    r = subprocess.run([sys.executable, "-I", SCRIPT, *arg], cwd=d, capture_output=True, text=True, env=env, timeout=120)
    return r.returncode, (r.stdout + r.stderr).strip()


def es(out):
    ultima = out.splitlines()[-1] if out else ""
    if not ultima.startswith("ESITO "):
        return {}
    parti = ultima.split()
    return {"stato": parti[1], **dict(x.split("=", 1) for x in parti[2:] if "=" in x)}


def inst_di(d):
    fuori = {}
    for r in (leggi(d, INSTALLATO) or "").splitlines():
        pezzi = r.split("  ", 2)
        if len(pezzi) == 3:
            fuori[pezzi[2]] = (pezzi[0], pezzi[1])
    return fuori


def scritti(d):
    return (leggi(os.path.join(d, ".git", "kit-prima"), "SCRITTI.txt") or "").splitlines()


def via_da_unire(d):
    os.remove(os.path.join(d, *DA_UNIRE.split("/")))


class Fonte(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def funzioni():
    """I casi delle funzioni del giudizio."""
    spec = importlib.util.spec_from_file_location("installa_kit", SCRIPT)
    ik = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ik)
    IMP = KP + "/IMPRONTE.txt"
    controlla(ik.sha("") == "e3b0c44298fc1c14" and ik.sha("a1\n") == s16("a1\n"), "funzione sha: 16 esadecimali")
    righe = f"intestazione\n{s16('x')}\n  {s16('y')}  \nnon esadecimale\n{s16('z')[:15]}\n"
    controlla(ik.impronte_storiche([("altro.txt", s16("w")), (IMP, righe)]) == {s16("x"), s16("y")}
              and ik.impronte_storiche([("altro.txt", s16("w"))]) == set(), "funzione impronte_storiche")
    p = tempfile.mkdtemp(dir=BASE)
    s = s16("v")
    scrivi(p, INSTALLATO, f"rotta\n{s}  x  a.txt\n{s}  -  ../fuori.py\n\n{s} {s} a.txt\n{s}  -  b.txt\n{s}  {s}  c.txt\n")
    vuoto = tempfile.mkdtemp(dir=BASE)
    controlla(ik.installato(p) == {"b.txt": (s, "-"), "c.txt": (s, s)} and ik.installato(vuoto) == {},
              "funzione installato: righe rotte ignorate (caso 14 di estrai)", ik.installato(p))
    inst = {"a.txt": (s16("k"), s16("mio")), "b.txt": (s16("k"), "-")}
    controlla(ik.intatto("x.txt", "vecchio", {s16("vecchio")}, {}) and ik.intatto("a.txt", "mio", set(), inst)
              and not ik.intatto("b.txt", "mio", set(), inst) and not ik.intatto("a.txt", "altro", set(), inst),
              "funzione intatto: storico, puro, «-» e diverso")
    kit = "# K\n\n## Lezioni ereditate\n- L1\n- L2\n\n## Altro\n"
    controlla(ik.con_ereditate(ERR_PROG, kit) == "# Errori del progetto\n\n## Lezioni ereditate\n- L1\n- L2\n\n## Mie\n- M1 del progetto\n"
              and ik.con_ereditate("# P\n\n## Mie\n- M\n", kit) == "# P\n\n## Lezioni ereditate\n- L1\n- L2\n\n## Mie\n- M\n"
              and ik.con_ereditate("# P\n- M\n", kit) == "# P\n- M\n\n## Lezioni ereditate\n- L1\n- L2\n\n"
              and ik.con_ereditate(ERR_PROG, "# K senza sezione\n") == ERR_PROG, "funzione con_ereditate: 4 forme")
    nate = ERR_KIT.replace("ereditate", "ereditate da Finto (numeri «Finto E..»)")
    for origine, atteso in (("https://github.com/Uno/finto.git", True), ("http://proxy@127.0.0.1:4000/git/Uno/Finto", True),
                            ("https://github.com/Uno/finto-due", False), ("https://github.com/Finto/altro", False), (None, False)):
        q = tempfile.mkdtemp(dir=BASE)
        subprocess.run(["git", "init", "-q"], cwd=q, check=True)
        if origine:
            subprocess.run(["git", "remote", "add", "origin", origine], cwd=q, check=True)
        controlla(ik.nate_qui(q, nate) is atteso and ik.nate_qui(q, ERR_KIT) is False, f"funzione nate_qui: origin {origine}")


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
    A2, B2, C2 = ("uguale", "a2\n"), ("uguale", "b2\n"), ("uguale", "c2\n")

    funzioni()

    # 1 e 37 · kit uguale → a posto, niente toccato; le copie dell'ultima scrittura restano com'erano
    pubblica("f1", 81, k81())
    d = progetto("c1")
    scrivi(os.path.join(d, ".git", "kit-prima"), "SCRITTI.txt", "S a.txt\n")
    prima = foto(d)
    rc, out = lancia(d, "f1")
    e = es(out)
    controlla(rc == 0 and e.get("stato") == "a-posto" and foto(d) == prima, "caso 1: kit uguale → a posto", out)
    controlla(e.get("kit") == "81" and e.get("scritti") == "0" and e.get("tolti") == "0" and scritti(d) == ["S a.txt"],
              "caso 37: ESITO a-posto scritti=0 tolti=0, SCRITTI.txt non toccato", out)

    # 2 · kit nuovo, 2 file intatti cambiati → riscritti, VERSIONE nuova, INSTALLATO.txt aggiornato
    V82, I82 = pubblica("f2", 82, k82({"a.txt": A2, "b.txt": B2}))
    d = progetto("c2")
    rc, out = lancia(d, "f2")
    e = es(out)
    controlla(rc == 0 and leggi(d, "a.txt") == "a2\n" and leggi(d, "b.txt") == "b2\n" and leggi(d, VERSIONE) == V82
              and inst_di(d).get("a.txt") == (s16("a2\n"), s16("a2\n")) and inst_di(d).get(VERSIONE) == (s16(V82), s16(V82))
              and leggi(d, "CLAUDE.md") == "# Vero\n" and e.get("stato") == "installato" and e.get("scritti") == "2",
              "caso 2: due file intatti riscritti", out)

    # 3, 32, 10 · un file con una riga del progetto, cambiato dal kit → DA UNIRE; secondo giro; unito → installato
    V82a, I82a = pubblica("f3", 82, k82({"a.txt": A2}))
    d = progetto("c3", {"a.txt": "a1\nmia\n"})
    rc, out = lancia(d, "f3")
    du = leggi(d, DA_UNIRE) or ""
    controlla(rc == 1 and leggi(d, "a.txt") == "a1\nmia\n" and du == f"# Kit 82 · impronta {I82a}\na.txt\n"
              and leggi(d, VERSIONE) == V81 and es(out).get("stato") == "da-unire" and es(out).get("da-unire") == "1",
              "caso 3: righe del progetto → DA UNIRE, VERSIONE vecchia", out)
    rc, out = lancia(d, "f3")
    controlla(rc == 1 and leggi(d, "a.txt") == "a1\nmia\n" and leggi(d, VERSIONE) == V81 and "a.txt" in leggi(d, DA_UNIRE)
              and inst_di(d).get("a.txt") == (s16("a2\n"), "-"), "caso 32: DA-UNIRE.txt ancora lì → resta, VERSIONE vecchia", out)
    scrivi(d, "a.txt", "a2\nmia\n")
    via_da_unire(d)
    rc, out = lancia(d, "f3")
    controlla(rc == 0 and leggi(d, VERSIONE) == V82a and leggi(d, DA_UNIRE) is None and leggi(d, "a.txt") == "a2\nmia\n",
              "caso 10: unito e tolto DA-UNIRE.txt → VERSIONE nuova, DA-UNIRE.txt non rinasce", out)

    # 4 e 33 (modello) · un modello cambiato → non toccato, DA UNIRE; tolto DA-UNIRE.txt → installato
    V, I = pubblica("f4", 82, k82({"CLAUDE.md": ("modello", f"# {SEGNO} v2\n")}))
    d = progetto("c4")
    rc, out = lancia(d, "f4")
    controlla(rc == 1 and leggi(d, "CLAUDE.md") == "# Vero\n" and "CLAUDE.md" in (leggi(d, DA_UNIRE) or ""),
              "caso 4: modello cambiato → DA UNIRE", out)
    via_da_unire(d)
    rc, out = lancia(d, "f4")
    controlla(rc == 0 and leggi(d, VERSIONE) == V and leggi(d, DA_UNIRE) is None and leggi(d, "CLAUDE.md") == "# Vero\n",
              "caso 33 (modello): tolto DA-UNIRE.txt → non più DA UNIRE, VERSIONE nuova", out)

    # 5 e 33 (.github) · file sotto .github/workflows/ cambiato (intatto nel progetto) → mai toccato, DA UNIRE
    V, I = pubblica("f5", 82, k82({".github/workflows/x.yml": ("uguale", "w2\n")}))
    d = progetto("c5")
    rc, out = lancia(d, "f5")
    controlla(rc == 1 and leggi(d, ".github/workflows/x.yml") == "w1\n"
              and ".github/workflows/x.yml" in (leggi(d, DA_UNIRE) or ""), "caso 5: .github/ cambiato → DA UNIRE", out)
    via_da_unire(d)
    rc, out = lancia(d, "f5")
    controlla(rc == 0 and leggi(d, VERSIONE) == V and leggi(d, DA_UNIRE) is None and leggi(d, ".github/workflows/x.yml") == "w1\n",
              "caso 33 (.github): tolto DA-UNIRE.txt → VERSIONE nuova, DA-UNIRE.txt non rinasce", out)

    # 6 · solo-se-manca che c'è → non toccato e non DA UNIRE
    pubblica("f6", 82, k82({"docs/DA-FARE.md": ("solo-se-manca", "# Da fare v2\n"), "a.txt": A2}))
    d = progetto("c6")
    rc, out = lancia(d, "f6")
    controlla(rc == 0 and leggi(d, "docs/DA-FARE.md") == "# Da fare\n- mio\n" and leggi(d, DA_UNIRE) is None
              and leggi(d, "a.txt") == "a2\n", "caso 6: solo-se-manca che c'è → suo", out)

    # 7 · dopo una scrittura (anche un file nuovo), --annulla → tutto uguale al byte, e c'è ESITO-KIT.txt
    pubblica("f7", 82, k82({"a.txt": A2, "nuovo/n.txt": ("uguale", "n\n")}))
    d = progetto("c7")
    prima = foto(d)
    rc, out = lancia(d, "f7")
    rc2, out2 = lancia(d, "f7", "--annulla")
    dopo = foto(d)
    esito_t = dopo.pop(ESITO_KIT, b"").decode()
    controlla(rc == 0 and rc2 == 0 and dopo == prima and "annullato: prove rosse" in esito_t
              and not os.path.exists(os.path.join(d, ".git", "kit-prima")), "caso 7: --annulla rimette tutto", out + out2)

    # 7b · la chat scrive mentre girano le prove, poi --annulla: si toglie solo la parte del kit (C24-t)
    lungo = "".join(f"riga {i}\n" for i in range(9))
    pubblica("f7b", 82, k82({"a.txt": A2, "b.txt": ("uguale", lungo.replace("riga 0", "riga del kit")), "nuovo/n.txt": ("uguale", "n\n")}))
    d = progetto("c7b", {"b.txt": lungo}, inst={"b.txt": (s16(lungo), s16(lungo))})
    rc, out = lancia(d, "f7b")
    kit_dentro = leggi(d, "b.txt")
    scrivi(d, "b.txt", kit_dentro + "della chat\n")
    scrivi(d, "a.txt", "a2 e la chat\n")
    scrivi(d, "nuovo/n.txt", "n\ndella chat\n")
    rc2, out2 = lancia(d, "f7b", "--annulla")
    restano = [r for r in out2.splitlines() if r.startswith("RESTA")]
    controlla(kit_dentro.startswith("riga del kit\n") and rc2 == 0 and leggi(d, "b.txt") == lungo + "della chat\n",
              "caso 7b: le righe della chat restano, il cambio del kit esce", [leggi(d, "b.txt"), out2])
    controlla(restano == ["RESTA · a.txt", "RESTA · nuovo/n.txt"] and leggi(d, "a.txt") == "a2 e la chat\n"
              and leggi(d, "nuovo/n.txt") == "n\ndella chat\n", "caso 7b: stessa riga, o file nuovo → resta com'è e si dice", out2)

    # 7c · una copia persa di un file che c'era: mai scambiata per un file nuovo da togliere · copie di un programma di prima
    #      (senza NUOVI.txt e dopo/): come sempre, senza copia = nuovo
    for vecchie in (False, True):
        d = progetto(f"c7c{int(vecchie)}")
        prima = foto(d)
        lancia(d, "f7")
        kp = os.path.join(d, ".git", "kit-prima")
        if vecchie:
            os.remove(os.path.join(kp, "NUOVI.txt"))
            shutil.rmtree(os.path.join(kp, "dopo"))
        else:
            os.remove(os.path.join(kp, "file", "a.txt"))
        rc, out = lancia(d, "f7", "--annulla")
        dopo = foto(d)
        dopo.pop(ESITO_KIT, None)
        controlla(rc == 0 and (dopo == prima if vecchie else leggi(d, "a.txt") == "a2\n" and "RESTA · a.txt" in out),
                  f"caso 7c: {'copie di un programma di prima' if vecchie else 'copia persa'}", out)

    # 8 · fonte con un file rotto (sha256) → niente scritto, uscita 5; manifesto e VERSIONE con impronte diverse → 5
    pubblica("f8", 82, k82({"a.txt": A2}), rotto="a.txt")
    d = progetto("c8")
    prima = foto(d)
    rc, out = lancia(d, "f8")
    pubblica("f8b", 82, k82({"a.txt": A2}), imp_manifesto="00000000")
    rc2, out2 = lancia(d, "f8b")
    controlla(rc == 5 and rc2 == 5 and foto(d) == prima and es(out).get("stato") == "impronta"
              and es(out2).get("stato") == "impronta", "caso 8: kit rotto → uscita 5, niente scritto", out + out2)

    # 9 · --prova → dice cosa farebbe, niente scritto
    d = progetto("c9")
    prima = foto(d)
    rc, out = lancia(d, "f2", "--prova")
    controlla(rc == 0 and foto(d) == prima and "a.txt" in out and not os.path.exists(os.path.join(d, ".git", "kit-prima")),
              "caso 9: --prova non scrive", out)

    # 11 · progetto molto indietro: impronta solo nello storico → riscritto; IMPRONTE.txt non nasce
    pubblica("f11", 82, k82({"a.txt": A2}), storico=["a0\n"])
    d = progetto("c11", {"a.txt": "a0\n"}, inst={"a.txt": None})
    rc, out = lancia(d, "f11")
    controlla(rc == 0 and leggi(d, "a.txt") == "a2\n" and leggi(d, KP + "/IMPRONTE.txt") is None,
              "caso 11: intatto per lo storico → riscritto", out)

    # 12 · c'è casa/elenco.txt → sono la casa, uscita 6, niente scritto
    d = progetto("c12", {"casa/elenco.txt": "uguale  a.txt\n"})
    prima = foto(d)
    rc, out = lancia(d, "f2")
    rc2, out2 = lancia(d, "f2", "--serve")
    controlla(rc == 6 and rc2 == 6 and es(out).get("stato") == "casa" and foto(d) == prima, "caso 12: sono la casa", out)

    # 13 · stesso numero, impronta diversa in VERSIONE → si installa come un kit nuovo
    d = progetto("c13", vers="Kit 82 · 01/12/2026 · Preferenze v43 · impronta 00000000\n")
    rc, out = lancia(d, "f2")
    controlla(rc == 0 and leggi(d, VERSIONE) == V82 and leggi(d, "a.txt") == "a2\n", "caso 13: stesso numero, impronta diversa", out)

    # 14 · un file in «tolti», intatto → tolto; --annulla lo rimette uguale al byte
    pubblica("f14", 82, k82({"a.txt": A2}, via=["tools/c.py"]), tolti=["tools/c.py"])
    d = progetto("c14")
    prima = foto(d)
    rc, out = lancia(d, "f14")
    tolto = leggi(d, "tools/c.py") is None and "tools/c.py" not in inst_di(d)
    rc2, out2 = lancia(d, "f14", "--annulla")
    dopo = foto(d)
    dopo.pop(ESITO_KIT, None)
    controlla(rc == 0 and tolto and dopo == prima, "caso 14: tolto e rimesso", out + out2)

    # 15 · un file in «tolti» con una riga del progetto → non toccato, DA UNIRE
    d = progetto("c15", {"tools/c.py": "c1\nmia\n"})
    rc, out = lancia(d, "f14")
    controlla(rc == 1 and leggi(d, "tools/c.py") == "c1\nmia\n" and "tools/c.py" in (leggi(d, DA_UNIRE) or ""),
              "caso 15: tolto con righe del progetto → DA UNIRE", out)

    # 16 · docs/ERRORI.md: cambia solo «## Lezioni ereditate», le righe del progetto restano, mai DA UNIRE
    ERR2 = "# Errori\n\n## Lezioni ereditate\n- L1\n- L2\n\n## Mie\n"
    pubblica("f16", 82, k82({"docs/ERRORI.md": ("solo-se-manca", ERR2), "a.txt": A2}))
    d = progetto("c16")
    rc, out = lancia(d, "f16")
    controlla(rc == 0 and leggi(d, "docs/ERRORI.md") == ERR_PROG.replace("- L1\n", "- L1\n- L2\n")
              and leggi(d, DA_UNIRE) is None and "S docs/ERRORI.md" in scritti(d), "caso 16: lezioni ereditate rinnovate", out)
    # 16 bis · nel progetto dove quelle lezioni sono nate la sezione non si aggiunge: sarebbero doppie (RVC, 22/12/2026)
    pubblica("f16b", 82, k82({"docs/ERRORI.md": ("solo-se-manca", ERR2.replace("ereditate", "ereditate da Finto")), "a.txt": A2}))
    MIO = "# Errori\n\n## Mie\n- **E1** la L1, nata qui\n"
    d = progetto("16b", {"docs/ERRORI.md": MIO})
    subprocess.run(["git", "remote", "add", "origin", "https://github.com/Uno/Finto.git"], cwd=d, check=True)
    rc, out = lancia(d, "f16b")
    controlla(rc == 0 and leggi(d, "docs/ERRORI.md") == MIO and leggi(d, "a.txt") == A2[1], "caso 16 bis: nate qui, niente righe doppie", out)

    # 17 · la stessa sezione già uguale → ERRORI.md non toccato
    pubblica("f17", 82, k82({"docs/ERRORI.md": ("solo-se-manca", "# Altro titolo\n\n## Lezioni ereditate\n- L1\n"),
                             "a.txt": A2}))
    d = progetto("c17")
    rc, out = lancia(d, "f17")
    controlla(rc == 0 and leggi(d, "docs/ERRORI.md") == ERR_PROG and "S docs/ERRORI.md" not in scritti(d),
              "caso 17: sezione uguale → non toccato", out)

    # 18 · «tolti» nomina guardia.py, intatto → NON tolto, e l'uscita lo dice
    pubblica("f18", 82, k82({"a.txt": A2}, via=[GUARDIA]), tolti=[GUARDIA])
    d = progetto("c18")
    rc, out = lancia(d, "f18")
    controlla(rc == 0 and leggi(d, GUARDIA) == "g1\n" and f"non tolto: {GUARDIA}" in out, "caso 18: guardia mai tolta", out)

    # 19 · --serve con un kit nuovo → «installa: sì (Kit 82)», niente toccato
    d = progetto("c19")
    prima = foto(d)
    rc, out = lancia(d, "f2", "--serve")
    controlla(rc == 0 and out == "installa: sì (Kit 82)" and foto(d) == prima, "caso 19: --serve sì", out)

    # 20 · KIT-FERMO.txt → «no: fermo», anche con la fonte spenta
    d = progetto("c20", {FERMO: "fermo per prova\n"})
    rc, out = lancia(d, "f2", "--serve")
    rc2, out2 = lancia(d, SPENTA, "--serve")
    controlla(rc == 10 and rc2 == 10 and out == out2 == "no: fermo in questo progetto", "caso 20: fermo", out + out2)

    # 21 · kit uguale, fonte più bassa → «no: a posto»; fonte spenta o puntatore di apertura → uscita 3
    d = progetto("c21")
    rc1, o1 = lancia(d, "f1", "--serve")
    pubblica("f21", 80, k81())
    rc2, o2 = lancia(d, "f21", "--serve")
    rc3, o3 = lancia(d, SPENTA, "--serve")
    pubblica("f21b", 82, k82({"a.txt": A2}), apertura=True)
    rc4, o4 = lancia(d, "f21b", "--serve")
    controlla(rc1 == rc2 == 10 and o1 == o2 == "no: a posto" and rc3 == 3 and rc4 == 3, "caso 21: a posto e fonte", [o1, o2, o3, o4])

    # 22 · lo stesso kit con «annullato: prove rosse» → «no: kit fermo (…)»; impronta diversa → sì
    d = progetto("c22", {ESITO_KIT: f"Kit 82 · impronta {I82} · annullato: prove rosse (t.py)\n"})
    rc, out = lancia(d, "f2", "--serve")
    d2 = progetto("c22b", {ESITO_KIT: "Kit 82 · impronta 00000000 · annullato: prove rosse (t.py)\n"})
    rc2, out2 = lancia(d2, "f2", "--serve")
    controlla(rc == 10 and out == "no: kit fermo (annullato: prove rosse (t.py))" and rc2 == 0
              and out2 == "installa: sì (Kit 82)", "caso 22: kit fermo", out + " | " + out2)

    # 23 · c'è DA-UNIRE.txt → «no: aspetta la chat»; tolto → sì
    d = progetto("c23", {DA_UNIRE: "# Kit 82\na.txt\n"})
    rc, out = lancia(d, "f2", "--serve")
    via_da_unire(d)
    rc2, out2 = lancia(d, "f2", "--serve")
    controlla(rc == 10 and out == "no: aspetta la chat (da unire)" and rc2 == 0 and out2 == "installa: sì (Kit 82)",
              "caso 23: da unire", out + " | " + out2)

    # 24 · TUTTO O NIENTE: 2 intatti cambiati e 1 con una riga del progetto → nessuno scritto; unito → i 2 scritti
    V, I = pubblica("f24", 82, k82({"a.txt": A2, "b.txt": B2, "tools/c.py": C2}))
    d = progetto("c24", {"tools/c.py": "c1\nmia\n"})
    rc, out = lancia(d, "f24")
    controlla(rc == 1 and leggi(d, "a.txt") == "a1\n" and leggi(d, "b.txt") == "b1\n" and leggi(d, VERSIONE) == V81
              and leggi(d, DA_UNIRE) == f"# Kit 82 · impronta {I}\ntools/c.py\n", "caso 24: tutto o niente", out)
    scrivi(d, "tools/c.py", "c2\nmia\n")
    via_da_unire(d)
    rc, out = lancia(d, "f24")
    controlla(rc == 0 and leggi(d, "a.txt") == "a2\n" and leggi(d, "b.txt") == "b2\n" and leggi(d, VERSIONE) == V
              and leggi(d, "tools/c.py") == "c2\nmia\n", "caso 24: secondo giro installa", out)

    # 25 · SORVEGLIANTE intatto cambiato dal kit → DA UNIRE «· sì di Mario»; tolta la riga → scritto (settings e guardia)
    for nome, rel, nuovo in (("f25", SETTINGS, '{"s": 2}\n'), ("f25g", GUARDIA, "g2\n")):
        V, I = pubblica(nome, 82, k82({rel: ("uguale", nuovo), "a.txt": A2}))
        d = progetto("c" + nome)
        rc, out = lancia(d, nome)
        controlla(rc == 1 and leggi(d, rel) == P81[rel] and leggi(d, "a.txt") == "a1\n"
                  and f"{rel} · sì di Mario" in (leggi(d, DA_UNIRE) or ""), f"caso 25: {rel} aspetta il sì", out)
        via_da_unire(d)
        rc, out = lancia(d, nome)
        controlla(rc == 0 and leggi(d, rel) == nuovo and leggi(d, "a.txt") == "a2\n" and leggi(d, VERSIONE) == V,
                  f"caso 25: {rel} scritto al secondo giro", out)

    # 26 · sorvegliante con una riga del progetto → DA UNIRE senza la coda, mai scritto
    pubblica("f26", 82, k82({SETTINGS: ("uguale", '{"s": 2}\n'), "a.txt": A2}))
    d = progetto("c26", {SETTINGS: '{"s": 1, "mio": 1}\n'})
    rc, out = lancia(d, "f26")
    righe = (leggi(d, DA_UNIRE) or "").splitlines()
    controlla(rc == 1 and SETTINGS in righe and f"{SETTINGS} · sì di Mario" not in righe, "caso 26: senza la coda", out)
    via_da_unire(d)
    rc, out = lancia(d, "f26")
    controlla(rc == 0 and leggi(d, SETTINGS) == '{"s": 1, "mio": 1}\n', "caso 26: non scritto al secondo giro", out)

    # 27 · --annulla --perche → riga senza data, uguale al byte se rifatto; un kit dopo installato → ESITO-KIT.txt via
    V, I = pubblica("f27", 82, k82({"a.txt": A2}))
    d = progetto("c27")
    lancia(d, "f27")
    lancia(d, "f27", "--annulla", "--perche", "test-x.py")
    t1 = leggi(d, ESITO_KIT)
    lancia(d, "f27")
    lancia(d, "f27", "--annulla", "--perche", "test-x.py")
    t2 = leggi(d, ESITO_KIT)
    # C24-y: --annulla con una parola che non esiste non annulla niente
    lancia(d, "f27")
    prima27 = foto(d)
    fuori27 = [lancia(d, "f27", "--annulla", "--boh", "x"), lancia(d, "f27", "--annulla", "--perche")]
    controlla(foto(d) == prima27 and all("Uso: " in o for _, o in fuori27), "caso 27: --annulla con opzioni sbagliate non tocca niente", fuori27)
    pubblica("f27", 83, k82({"a.txt": ("uguale", "a3\n")}))
    rc, out = lancia(d, "f27")
    controlla(t1 == f"Kit 82 · impronta {I} · annullato: prove rosse (test-x.py)\n" and t2 == t1 and rc == 0
              and leggi(d, ESITO_KIT) is None and leggi(d, "a.txt") == "a3\n", "caso 27: ESITO-KIT.txt", [t1, t2, out])

    # 28 · due progetti uguali installano lo stesso kit → file uguali al byte
    d1, d2 = progetto("c28a"), progetto("c28b")
    lancia(d1, "f24")
    lancia(d2, "f24")
    lancia(d1, "f2")
    lancia(d2, "f2")
    controlla(foto(d1) == foto(d2) and leggi(d1, VERSIONE) == V82, "caso 28: due progetti, file uguali al byte")

    # 31 · righe del progetto in un file che il kit NON ha cambiato → non toccato e non DA UNIRE
    d = progetto("c31", {"b.txt": "b1\nmia\n"}, inst={"b.txt": (s16("b1\n"), "-")})
    rc, out = lancia(d, "f3")
    controlla(rc == 0 and leggi(d, "b.txt") == "b1\nmia\n" and leggi(d, DA_UNIRE) is None and leggi(d, VERSIONE) == V82a
              and leggi(d, "a.txt") == "a2\n", "caso 31: a posto con righe tue", out)

    # 35 · errore finto nella scrittura del terzo file → uscita 2, i primi due rimessi, ESITO guasto
    pubblica("f35", 82, k82({"a.txt": A2, "b.txt": B2, "zz/c.txt": ("uguale", "nuovo\n")}))
    d = progetto("c35", {"zz": "un file, non una cartella\n"})
    prima = foto(d)
    rc, out = lancia(d, "f35")
    controlla(rc == 2 and foto(d) == prima and es(out).get("stato") == "guasto"
              and not os.path.exists(os.path.join(d, ".git", "kit-prima")), "caso 35: guasto a metà → tutto rimesso", out)

    # 36 · 2 file scritti e 1 tolto → ESITO e SCRITTI.txt giusti
    pubblica("f36", 82, k82({"a.txt": A2, "b.txt": B2}, via=["tools/c.py"]), tolti=["tools/c.py"])
    d = progetto("c36")
    rc, out = lancia(d, "f36")
    e, sc = es(out), scritti(d)
    kit_righe = [r for r in sc if r.split(" ", 1)[1] not in (VERSIONE, INSTALLATO, DA_UNIRE, ESITO_KIT)]
    controlla(rc == 0 and e.get("stato") == "installato" and e.get("scritti") == "2" and e.get("tolti") == "1"
              and e.get("da-unire") == "0" and kit_righe == ["S a.txt", "S b.txt", "T tools/c.py"]
              and sc[-1] == f"S {VERSIONE}" and f"S {INSTALLATO}" in sc, "caso 36: ESITO e SCRITTI.txt", [out, sc])

    # 38 (collaudo di Fable) · un file diventa cartella e una cartella diventa file → installato; --annulla rimette tutto
    pubblica("f38", 82, k82({"tools/c.py/n.txt": ("uguale", "n\n"), "dd": ("uguale", "ora sono un file\n")}, via=["tools/c.py"]),
             tolti=["tools/c.py", "dd/x.txt"], storico=["x1\n"])
    d = progetto("c38", {"dd/x.txt": "x1\n"})
    prima = foto(d)
    rc, out = lancia(d, "f38")
    fatto = leggi(d, "tools/c.py/n.txt") == "n\n" and leggi(d, "dd") == "ora sono un file\n"
    rc2, out2 = lancia(d, "f38", "--annulla")
    dopo = foto(d)
    dopo.pop(ESITO_KIT, None)
    controlla(rc == 0 and fatto and rc2 == 0 and dopo == prima, "caso 38: file che diventa cartella e viceversa", out + out2)

    # 39 (collaudo di Fable) · un modello che manca non si scrive coi segnaposto: DA UNIRE «· modello nuovo», lo crea la chat
    V, I = pubblica("f39", 82, k82({"nuovo.cfg": ("modello", f"nome = {SEGNO}\n"), "a.txt": A2}))
    d = progetto("c39")
    rc, out = lancia(d, "f39")
    controlla(rc == 1 and leggi(d, "nuovo.cfg") is None and "nuovo.cfg · modello nuovo" in (leggi(d, DA_UNIRE) or "").splitlines(),
              "caso 39: modello che manca → DA UNIRE, non scritto", out)
    scrivi(d, "nuovo.cfg", "nome = Vero\n")
    via_da_unire(d)
    rc, out = lancia(d, "f39")
    controlla(rc == 0 and leggi(d, "nuovo.cfg") == "nome = Vero\n" and leggi(d, "a.txt") == "a2\n" and leggi(d, VERSIONE) == V,
              "caso 39: creato dalla chat → installato, il modello resta suo", out)

    # 40 (C24-m, RVC 24/12) · un «tolto» che qui il kit non ha mai installato (INSTALLATO.txt non lo nomina): copia esatta di
    # un testo del kit → tolto; ritoccato → resta uguale al byte, il kit si installa lo stesso e l'uscita ne dice il nome
    AVANZO = KP + "/installa.py"
    V, I = pubblica("f40", 82, k82({"a.txt": A2}), tolti=[AVANZO], storico=["vecchio\n"])
    for nome, dentro_, resta in (("c40", "vecchio\n", None), ("c40b", "vecchio\nritoccato\n", "vecchio\nritoccato\n")):
        d = progetto(nome, {AVANZO: dentro_})
        rc, out = lancia(d, "f40")
        detto = [r for r in out.splitlines() if r.startswith("AVVISO · ") and AVANZO in r]
        controlla(rc == 0 and leggi(d, AVANZO) == resta and leggi(d, VERSIONE) == V and leggi(d, "a.txt") == "a2\n"
                  and leggi(d, DA_UNIRE) is None and len(detto) == (1 if resta else 0),
                  f"caso 40: avanzo {'ritoccato → resta e lo dice' if resta else 'intatto → tolto'}, kit installato", out)

    # 41 (C24-m) · .gitattributes: in coda le righe di ATTRIBUTI (avvio-check.py del kit nuovo) che mancano, e l'uscita lo dice
    ATTR, AVVIO = ".gitattributes", ".claude/hooks/avvio-check.py"
    R1, R2, R3 = "docs/A.md merge=scorta", "docs/B.md merge=registro", "docs/r/*.md merge=union"
    TUTTE = f"{R1}\n{R2}\n{R3}\n"
    AVVIO_KIT = f'import os\nATTRIBUTI = (  # un commento\n    "{R1}", "{R2}",\n    "{R3}")\nos.abort()\n'  # letto, mai eseguito
    V, I = pubblica("f41", 82, k82({"a.txt": A2, AVVIO: ("uguale", AVVIO_KIT), ATTR: ("solo-se-manca", TUTTE)}))
    pubblica("f41v", 82, k82({"a.txt": A2, AVVIO: ("uguale", AVVIO_KIT), ATTR: ("solo-se-manca", R1 + "\n")}))
    ALTRA = "docs/B.md merge=mio"
    for nome, fonte, ha, atteso, dice in (
            ("assente", "f41", None, TUTTE, None),
            ("assente, il modello è indietro", "f41v", None, TUTTE, f"aggiunte 2 righe: {R2} · {R3}"),
            ("tutte le righe", "f41", "# mie\n" + TUTTE, "# mie\n" + TUTTE, None),
            ("spazi diversi", "f41", f"docs/A.md   merge=scorta\n{R2}\n\t{R3} \n", f"docs/A.md   merge=scorta\n{R2}\n\t{R3} \n", None),
            ("ne manca una, righe mie", "f41", f"*.png binary\n{R2}\n{R1}\n", f"*.png binary\n{R2}\n{R1}\n{R3}\n", f"aggiunta 1 riga: {R3}"),
            ("senza a capo in fondo", "f41", f"{R1}\n{R2}", TUTTE, f"aggiunta 1 riga: {R3}"),
            ("a capo di Windows", "f41", f"{R1}\r\n{R2}\r\n", f"{R1}\r\n{R2}\r\n{R3}\r\n", f"aggiunta 1 riga: {R3}"),
            ("altra regola", "f41", f"{R1}\n{ALTRA}\n", f"{R1}\n{ALTRA}\n{R3}\n", f"«{ALTRA}»"),
            ("vuoto", "f41", "", TUTTE, "aggiunte 3 righe")):
        d = progetto("c41 " + nome, {} if ha is None else {ATTR: ha})
        prima = foto(d)
        rc, out = lancia(d, fonte)
        detto = " | ".join(r for r in out.splitlines() if r.startswith("AVVISO · ") and ATTR in r)
        cambiato = atteso != ha
        controlla(rc == 0 and leggi(d, ATTR) == atteso and (f"S {ATTR}" in scritti(d)) == cambiato
                  and ((dice in detto) if dice else detto == ""), f"caso 41: .gitattributes, {nome}", [out, leggi(d, ATTR)])
        os.remove(os.path.join(d, *VERSIONE.split("/")))  # come un kit nuovo: rifà tutto il giro
        rc, out = lancia(d, fonte)
        controlla(rc == 0 and leggi(d, ATTR) == atteso and f"S {ATTR}" not in scritti(d) and "scritti=0" in out
                  and "aggiunt" not in out, f"caso 41: {nome}, la seconda installazione non lo tocca", out)
    d = progetto("c41-annulla", {ATTR: f"{R1}\n{R2}"})
    prima = foto(d)
    lancia(d, "f41")
    lancia(d, "f41", "--annulla", "--riprova")
    controlla(foto(d) == prima, "caso 41: --annulla rimette .gitattributes uguale al byte")
    prima = foto(d)
    rc, out = lancia(d, "f41", "--prova")
    controlla(rc == 0 and foto(d) == prima and f"farei: .gitattributes: aggiunta 1 riga: {R3}" in out, "caso 41: --prova lo dice e non scrive", out)
    pubblica("f41r", 82, k82({"a.txt": A2, AVVIO: ("uguale", "ATTRIBUTI = tuple(altro)\n")}))
    d = progetto("c41-rotto", {ATTR: R1})
    rc, out = lancia(d, "f41r")
    controlla(rc == 0 and leggi(d, ATTR) == R1 and "AVVISO · .gitattributes: elenco" in out,
              "caso 41: elenco del kit illeggibile → kit installato, file non toccato, e lo dice", out)

    # 42 (C24-m) · il motivo dell'annullo può portare il controllo rosso: una riga sola anche se ha degli a capo
    V, I = pubblica("f42", 82, k82({"a.txt": A2}))
    d = progetto("c42")
    lancia(d, "f42")
    lancia(d, "f42", "--annulla", "--perche", "test-x.py: «ERR  C1:\n uno»")
    controlla(leggi(d, ESITO_KIT) == f"Kit 82 · impronta {I} · annullato: prove rosse (test-x.py: «ERR C1: uno»)\n",
              "caso 42: motivo con a capo → una riga", leggi(d, ESITO_KIT))
    rc, out = lancia(d, "f42", "--serve")
    controlla(rc == 10 and "test-x.py: «ERR C1: uno»" in out, "caso 42: quel kit resta fermo", out)

    server.shutdown()

print(f"{conta[0]} controlli · {conta[0] - len(fallite)} verdi · {len(fallite)} rossi")
sys.exit(1 if fallite else 0)
