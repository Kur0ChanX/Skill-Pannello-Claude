#!/usr/bin/env python3
# Prova di tools/scarica-kit.py (C17 K10): la casa pubblica del kit, finta (server locale) e a due piani:
# <fonte>/<ramo>/casa/pubblicata.json, poi <fonte>/<commit>/… I 10 casi del piano più --leggi e «nessuna chiave».
# Uso: python3 -I tools/test-scarica-kit.py · Controprova: `--programma <file>` (uno sbagliato deve dare FALLITA).
import functools, hashlib, http.server, json, os, subprocess, sys, tempfile, threading

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(QUI, "scarica-kit.py")
if len(sys.argv) == 3 and sys.argv[1] == "--programma":
    SCRIPT = os.path.abspath(sys.argv[2])
RAMO = "claude/kit-ramo-definitivo"
C1, C2 = "1" * 40, "2" * 40
KP = "docs/kit-progetto"
fallite = []


def controlla(cond, nome, uscita=""):
    if not cond:
        fallite.append(nome)
        print("FALLITA:", nome, "·", str(uscita)[:300])


def sha(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def scrivi(base, rel, testo):
    p = os.path.join(base, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(testo)


class Fonte(http.server.SimpleHTTPRequestHandler):
    chiavi = []

    def log_message(self, *a):
        pass

    def do_GET(self):
        Fonte.chiavi.append(self.headers.get("Authorization"))
        super().do_GET()


# Il kit finto: 5 file (uno è un modello), ognuno col suo testo «da».
FILE = {"a.txt": "uno\n", "b.txt": "due\n", "c.txt": "tre\n", "tools/d.py": "print(4)\n"}
# il segnaposto si scrive a pezzi: intero, manifesto-kit.py vorrebbe questa prova «modello» (E46)
MODELLO = ("CLAUDE.md", "casa/modelli/CLAUDE.md.modello", "# Progetto <" + "PROGETTO>\n")


def pubblica(fonte, commit, numero, file=FILE, rotto=None):
    voci = [{"percorso": p, "sha256": sha(t), "tipo": "uguale", "da": p} for p, t in sorted(file.items())]
    voci.append({"percorso": MODELLO[0], "sha256": sha(MODELLO[2]), "tipo": "modello", "da": MODELLO[1]})
    for p, t in file.items():
        scrivi(fonte, f"{commit}/{p}", t if p != rotto else t + "manomesso\n")
    scrivi(fonte, f"{commit}/{MODELLO[1]}", MODELLO[2])
    scrivi(fonte, f"{commit}/{KP}/MANIFESTO.json", json.dumps({"impronta": "abcd1234", "file": voci, "tolti": []}))
    scrivi(fonte, f"{commit}/{KP}/IMPRONTE.txt", "".join(sha(t)[:16] + "\n" for t in file.values()))
    scrivi(fonte, f"{commit}/{KP}/VERSIONE", f"Kit {numero} · 20/12/2026 · Preferenze v43 · impronta abcd1234\n")


def puntatore(fonte, numero, commit):
    scrivi(fonte, f"{RAMO}/casa/pubblicata.json", json.dumps({"numero": numero, "commit": commit, "impronta": None,
                                                               "data": "20/12/2026"}))


def esegui(cwd, url, *arg):
    env = {k: v for k, v in os.environ.items() if k not in ("RVC_KIT_TOKEN", "RVC_KIT_URL", "KIT_URL")}
    env["KIT_URL"] = url
    r = subprocess.run([sys.executable, "-I", SCRIPT, *arg], cwd=cwd, capture_output=True, text=True, env=env, timeout=60)
    return r.returncode, r.stdout.strip()


def progetto(base, numero=81):
    d = tempfile.mkdtemp(dir=base)
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)
    scrivi(d, f"{KP}/VERSIONE", f"Kit {numero} · 01/12/2026 · Preferenze v43 · impronta 00000000\n")
    for p, t in FILE.items():  # 3 file uguali alla fonte, 2 diversi (b.txt cambiato, tools/d.py manca)
        if p != "tools/d.py":
            scrivi(d, p, t if p != "b.txt" else "due, vecchio\n")
    scrivi(d, "CLAUDE.md", "# Progetto Vero\n")
    return d


def contenuto(d):
    return sorted(os.path.relpath(os.path.join(r, n), d).replace(os.sep, "/") for r, _, nomi in os.walk(d) for n in nomi)


with tempfile.TemporaryDirectory() as base:
    fonte = os.path.join(base, "fonte")
    pubblica(fonte, C1, 82)
    puntatore(fonte, 82, C1)
    scrivi(fonte, f"{RAMO}/{KP}/VERSIONE", "Kit 99 · cima del ramo, non pubblicata\n")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Fonte, directory=fonte))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}"
    qui = progetto(base)
    fuori = tempfile.mkdtemp(dir=base)

    c, out = esegui(qui, url, "--versione")
    controlla(c == 0 and out == "Kit 82 · 20/12/2026 · Preferenze v43 · impronta abcd1234", "1 --versione: Kit 82", out)

    spenta = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fonte)
    porta = spenta.server_address[1]
    spenta.server_close()
    c, out = esegui(qui, f"http://127.0.0.1:{porta}", "--versione")
    controlla(c == 3 and out == "Kit della fonte: non raggiungibile" and "chiave" not in out.lower(), "2 fonte spenta", out)

    rotta = os.path.join(base, "rotta")
    scrivi(rotta, f"{RAMO}/casa/pubblicata.json", "{ questo non è json")
    s2 = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Fonte, directory=rotta))
    threading.Thread(target=s2.serve_forever, daemon=True).start()
    c, out = esegui(qui, f"http://127.0.0.1:{s2.server_address[1]}", "--versione")
    controlla(c == 3 and out == "Kit della fonte: non raggiungibile", "3 pubblicata.json rotto", out)

    dove = os.path.join(fuori, "k4")
    c, out = esegui(qui, url, "--cambiati", "--cartella", dove)
    controlla(c == 0 and contenuto(dove) == sorted(["b.txt", "tools/d.py", "CLAUDE.md", "MANIFESTO.json",
                                                     "pubblicata.json", "IMPRONTE.txt"]),
              "4 --cambiati: i 2 file diversi (più il modello), manifesto, puntatore, IMPRONTE", f"{out} {contenuto(dove) if os.path.isdir(dove) else ''}")

    controlla(out.startswith("Scaricato il Kit 82 ") and "3 file cambiati" in out and dove in out, "4 dice cosa ha scaricato e dove", out)

    piena = os.path.join(fuori, "piena")  # C24-y: una cartella con dentro qualcosa non si tocca
    scrivi(piena, "mio.txt", "mio\n")
    c, out = esegui(qui, url, "--cambiati", "--cartella", piena)
    controlla(c == 1 and "non è vuota" in out and contenuto(piena) == ["mio.txt"], "15 cartella non vuota: si ferma e non scrive", out)
    sotto = os.path.join(qui, "tools")  # lanciato da una sottocartella: il progetto è sempre quello intero
    os.makedirs(sotto, exist_ok=True)
    c, out = esegui(sotto, url, "--cambiati", "--cartella", os.path.join(fuori, "k15"))
    controlla(c == 0 and "3 file cambiati" in out, "17 da una sottocartella: confronta tutto il progetto", out)
    un_file = os.path.join(fuori, "file")
    scrivi(fuori, "file", "mio\n")
    c, out = esegui(qui, url, "--cambiati", "--cartella", un_file)
    controlla(c == 1 and "non è vuota" in out and os.path.isfile(un_file), "16 al posto della cartella c'è un file: si ferma", out)
    strana, dove3 = os.path.join(base, os.fsdecode(b"caff\xe8")), os.path.join(fuori, "k-f3")
    os.rename(progetto(base), strana)  # C24 F3
    c, out = esegui(strana, url, "--cambiati", "--cartella", dove3)
    controlla(c == 0 and "3 file cambiati" in out, "F3: progetto in una cartella col nome non UTF-8: scarica, non dà la colpa alla rete", out)

    m8 = os.path.join(dove, "CLAUDE.md")
    controlla(os.path.exists(m8) and open(m8, encoding="utf-8").read() == MODELLO[2],
              "8 il modello arriva col testo puro, coi segnaposto", dove)

    pubblica(fonte, C2, 83, rotto="c.txt")
    puntatore(fonte, 83, C2)
    qui5 = progetto(base)
    os.remove(os.path.join(qui5, "c.txt"))  # così c.txt va scaricato, e alla fonte è manomesso
    dove = os.path.join(fuori, "k5")
    c, out = esegui(qui5, url, "--cambiati", "--cartella", dove)
    controlla(c == 5 and out.endswith("KIT ROTTO: c.txt") and not os.path.exists(dove)
              and not any(n.startswith("k5") for n in os.listdir(fuori)), "5 sha256 sbagliata: uscita 5, niente scritto", out)

    puntatore(fonte, 82, C1)
    dove = os.path.join(fuori, "k6")
    c, out = esegui(progetto(base, numero=90), url, "--cambiati", "--cartella", dove)
    controlla(c == 0 and out.startswith("a posto") and not os.path.exists(dove), "6 fonte più vecchia: a posto", out)

    # 7: la cima del ramo ha già un kit più nuovo (c.txt diverso), ma il puntatore dice ancora C1
    pubblica(fonte, RAMO, 83, file=dict(FILE, **{"c.txt": "tre, versione della cima\n"}))
    dove = os.path.join(fuori, "k7")
    q7 = progetto(base)
    os.remove(os.path.join(q7, "c.txt"))
    c, out = esegui(q7, url, "--cambiati", "--cartella", dove)
    letto = open(os.path.join(dove, "c.txt"), encoding="utf-8").read() if os.path.exists(os.path.join(dove, "c.txt")) else None
    controlla(c == 0 and letto == "tre\n", "7 i file sono quelli del commit scritto nel puntatore", f"{out} {letto!r}")

    c, out = esegui(qui, url, "--cambiati", "--cartella", os.path.join(qui, "dentro"))
    controlla(c == 1 and not os.path.exists(os.path.join(qui, "dentro")), "9 cartella dentro il progetto", out)

    puntatore(fonte, 81, None)
    dove = os.path.join(fuori, "k10")
    c1, out1 = esegui(qui, url, "--versione")
    c2, out2 = esegui(qui, url, "--cambiati", "--cartella", dove)
    controlla(c1 == 3 and out1 == "Kit della fonte: non ancora pronto" and c2 == 3 and out2 == out1 and not os.path.exists(dove),
              "10 puntatore di apertura: uscita 3, niente scaricato", f"{out1} · {out2}")

    c, out = esegui(qui, url, "--leggi", f"{KP}/VERSIONE")
    controlla(c == 0 and out.startswith("Kit 83 · "), "11 --leggi: dalla cima del ramo", out)
    c, out = esegui(qui, url, "--leggi", "non/ce.txt")
    controlla(c == 4, "12 --leggi: file che non c'è → 4", out)
    c, out = esegui(qui, url, "--leggi", "../fuori")
    controlla(c == 1, "13 --leggi: percorso con «..» → 1", out)
    controlla(Fonte.chiavi and all(k is None for k in Fonte.chiavi), "14 nessuna chiave mandata, mai", Fonte.chiavi[:3])
    server.shutdown()
    s2.shutdown()

if fallite:
    print(f"FALLITA: {len(fallite)} casi rossi")
    sys.exit(1)
print("scarica-kit: tutti i casi verdi (10 del piano più 4)")
