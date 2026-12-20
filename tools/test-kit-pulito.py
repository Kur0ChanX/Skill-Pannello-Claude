#!/usr/bin/env python3
# Cosa fa: la pulizia dei dati privati del kit (C17 K7). Due modi:
# - senza argomenti (o `--prova`): SOLO i 7 casi su file finti, esce 0 se tornano (lo lancia tutte-le-prove.py);
# - `--giro` (dalla cartella del repo): per ogni file che viaggia (il testo `da` di tools/manifesto-kit.py, calcolato sul
#   momento: per le carte di lavoro il testo puro, mai il file vivo), per ogni file di casa/modelli/ e di proposte/,
#   nessuna riga deve far scattare un modello di SEGRETI o PERSONALI di .claude/hooks/scorta.py (caricate per percorso;
#   niente togli_segreti, niente variabili d'ambiente, niente «parole lunghe»), né contenere github_pat_, ghp_, sk-ant-;
#   ogni sito dopo https:// deve stare in casa/host-permessi.txt. Eccezione solo con la riga «percorso · testo esatto»
#   in casa/pulito-eccezioni.txt. Stampa TUTTI i punti (file, riga, modello), in fondo «N punti», esce 1 se almeno uno
#   è fuori eccezione. I segreti si stampano coperti (prime 6 lettere).
# Controprova: si prova una copia sbagliata di questo file con `--prova` (i casi lanciano `--giro` dello stesso file).
import importlib.util, os, re, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
CASA = os.path.dirname(QUI)
PERMESSI, ECCEZIONI = "casa/host-permessi.txt", "casa/pulito-eccezioni.txt"
CHIAVI = ("github_pat_", "ghp_", "sk-ant-")
SITO = re.compile(r"https://([^\s/:?#\"'<>()\[\]`*|\\]+)")
ANNIDATO = "TEST_KIT_PULITO_ANNIDATO"  # il caso 7 lancia il modo senza argomenti: lì non rifà il caso 7


def carica(nome, percorso):
    spec = importlib.util.spec_from_file_location(nome, percorso)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def righe_di(radice, p):
    try:
        with open(os.path.join(radice, *p.split("/")), encoding="utf-8") as f:
            return [r.strip() for r in f if r.strip() and not r.startswith("#")]
    except OSError:
        return []


def da_guardare(radice):
    kit = carica("manifesto_kit", os.path.join(QUI, "manifesto-kit.py")).Kit(radice)
    guasti = [f"{motivo}: {dove}" for motivo, dove in kit.problemi]
    if guasti or not kit.tipi:  # K7.1: con gli elenchi rotti i file da guardare non si sanno: mai «0 punti»
        return None, guasti or ["l'elenco è vuoto: casa/elenco.txt"]
    file = {kit.da(p) for p in kit.tipi}
    for cartella in ("casa/modelli", "proposte"):
        for r, _, nomi in os.walk(os.path.join(radice, cartella)):
            file |= {os.path.relpath(os.path.join(r, n), radice).replace(os.sep, "/") for n in nomi}
    return sorted(f for f in file if os.path.isfile(os.path.join(radice, *f.split("/")))), []


def giro(radice):
    scorta = carica("scorta", os.path.join(CASA, ".claude", "hooks", "scorta.py"))
    modelli = [(f"segreto {i}", m, True) for i, m in enumerate(scorta.SEGRETI, 1)]
    modelli += [(f"personale {i}", m, False) for i, m in enumerate(scorta.PERSONALI, 1)]
    modelli += [(f"chiave {c}", re.compile(re.escape(c) + r"\S*"), True) for c in CHIAVI]
    permessi = {h.lower() for h in righe_di(radice, PERMESSI)}
    eccezioni = {tuple(x.strip() for x in r.split(" · ", 1)) for r in righe_di(radice, ECCEZIONI) if " · " in r}
    punti = fuori = 0
    file, guasti = da_guardare(radice)
    if guasti:
        print(f"ELENCHI ROTTI ({len(guasti)}): {guasti[0]}")
        print("il giro della pulizia non sa quali file guardare e non può dire «pulito»: "
              "prima `python3 -I tools/manifesto-kit.py --controlla`")
        return 2
    for p in file:
        with open(os.path.join(radice, *p.split("/")), encoding="utf-8", errors="replace") as f:
            testo = f.read().split("\n")
        for n, riga in enumerate(testo, 1):
            trovati = [(nome, m.group(0), segreto) for nome, mod, segreto in modelli for m in mod.finditer(riga)]
            trovati += [("sito non in host-permessi.txt", m[1], False) for m in SITO.finditer(riga)
                        if m[1].lower().rstrip(".") not in permessi]
            for nome, t, segreto in trovati:
                scusato = (p, t) in eccezioni
                punti += 1
                fuori += not scusato
                mostra = t[:6] + "…" if segreto else t[:80]
                print(f"{p}:{n}: {nome}: «{mostra}»" + (" (eccezione)" if scusato else ""))
    print(f"{punti} punti · {fuori} fuori eccezione")
    return 1 if fuori else 0


# --- i casi su file finti ---
def finto(testo, eccezioni="", cartella=None):
    d = tempfile.mkdtemp(dir=cartella)
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)
    for p, t in {"casa/elenco.txt": "uguale  docs/x.md\n", PERMESSI: "# siti permessi\nexample.com\n",
                 ECCEZIONI: "# eccezioni\n" + eccezioni, "docs/x.md": testo}.items():
        os.makedirs(os.path.dirname(os.path.join(d, p)), exist_ok=True)
        with open(os.path.join(d, p), "w", encoding="utf-8") as f:
            f.write(t)
    return d


def lancia(d, *argomenti, env=None):
    r = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), *argomenti], cwd=d, capture_output=True,
                       text=True, timeout=120, env=env)
    return r.returncode, r.stdout + r.stderr


def prova():
    base = tempfile.mkdtemp(prefix="test-kit-pulito-")
    posta = "mario.rossi@esempio-finto.it"
    chiave = "github_pat_" + "A1b2" * 8
    casi = [
        ("1 indirizzo di posta: rosso con file e riga", lambda: (lambda c, u: c == 1 and "docs/x.md:2:" in u)(
            *lancia(finto(f"# nota\nscrivi a {posta}\n", cartella=base), "--giro"))),
        ("2 lo stesso fra le eccezioni: verde", lambda: lancia(finto(f"# nota\nscrivi a {posta}\n",
                                                                       f"docs/x.md · {posta}\n", base), "--giro")[0] == 0),
        ("3 sito non in lista: rosso", lambda: (lambda c, u: c == 1 and "sito-non-permesso.example" in u)(
            *lancia(finto("vedi https://sito-non-permesso.example/pagina\n", cartella=base), "--giro"))),
        ("4 file pulito: verde", lambda: lancia(finto("tutto pulito, https://example.com/ok\n", cartella=base),
                                                "--giro")[0] == 0),
        ("5 chiave finta github_pat_: rossa, coperta", lambda: (lambda c, u: c == 1 and chiave not in u)(
            *lancia(finto(f"chiave = {chiave}\n", cartella=base), "--giro"))),
    ]

    def caso6():
        d = finto(f"scrivi a {posta}\n", cartella=base)
        con = dict(os.environ, GITHUB_SERVER_URL="https://github.com")
        senza = {k: v for k, v in os.environ.items() if k != "GITHUB_SERVER_URL"}
        a, b = lancia(d, "--giro", env=con), lancia(d, "--giro", env=senza)
        return a == b and a[0] == 1
    casi.append(("6 stesso esito con GITHUB_SERVER_URL messa e tolta", caso6))
    if not os.environ.get(ANNIDATO):
        def caso7():
            d = finto(f"scrivi a {posta}\n", cartella=base)
            senza = lancia(d, env=dict(os.environ, **{ANNIDATO: "1"}))[0]
            return senza == 0 and lancia(d, "--giro")[0] == 1
        casi.append(("7 senza argomenti non guarda i file veri; --giro sì", caso7))

    def rotto(guasta):
        d = finto(f"scrivi a {posta}\n", cartella=base)
        guasta(os.path.join(d, "casa", "elenco.txt"))
        c, u = lancia(d, "--giro")
        return c == 2 and "ELENCHI ROTTI" in u and "punti ·" not in u

    def storpia(elenco):
        with open(elenco, "a", encoding="utf-8") as f:
            f.write("uguale  docs/due parole.md\n")
    casi.append(("8 senza l'elenco: esce 2, mai «0 punti» (K7.1)", lambda: rotto(os.remove)))
    casi.append(("8b una riga dell'elenco scritta male: esce 2 (K7.1)", lambda: rotto(storpia)))
    rossi = []
    for nome, f in casi:
        try:
            ok = f() is True
        except Exception as e:
            ok, nome = False, f"{nome} ({type(e).__name__}: {e})"
        if not ok:
            rossi.append(nome)
            print("FALLITA", nome)
    shutil.rmtree(base, ignore_errors=True)
    if rossi:
        print(f"FALLITA: {len(rossi)} casi rossi")
        return 1
    print(f"kit-pulito: {len(casi)} casi verdi")
    return 0


def main(argv):
    if argv == ["--giro"]:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if r.returncode:
            print("non sono in un repo git")
            return 2
        return giro(r.stdout.strip())
    if argv in ([], ["--prova"]):
        return prova()
    print("uso: python3 -I tools/test-kit-pulito.py [--prova | --giro]")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
