#!/usr/bin/env python3
# Prova dei due robot del kit pubblico (B381): .github/workflows/manda-kit.yml e casa/pubblico/pubblica-kit.yml.
# Prende i blocchi `run` dai file veri e li lancia con bash come fa GitHub, su due repo finti: la casa e il pubblico
# (un repo git nudo). Finti anche `sleep`, `curl` e le prove del kit. Niente rete. Uso: python3 -I tools/test-robot-kit.py
import importlib.util, json, os, re, shutil, subprocess, sys, tempfile, textwrap

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
RAMO = "claude/kit-ramo-definitivo"
KP = "docs/kit-progetto/"
HOOK = ".claude/hooks/uno.py"
MANDA, PUBBLICO, VECCHIO = ".github/workflows/manda-kit.yml", "casa/pubblico/pubblica-kit.yml", ".github/workflows/pubblica-kit.yml"
sys.argv = sys.argv[:1]


def carica(nome, file):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(QUI, file))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


tpk = carica("tpk", "test-pubblica-kit.py")
T = tpk.CARTELLA
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", str(extra)[-900:])
        shutil.rmtree(T, ignore_errors=True)
        sys.exit(1)
    ok_n += 1


def testo(rel):
    with open(os.path.join(RADICE, *rel.split("/")), encoding="utf-8") as f:
        return f.read()


def blocco(rel, passo):
    """Il testo del `run: |` del passo che si chiama così."""
    dopo = testo(rel).split(f"- name: {passo}\n", 1)[1].split("run: |\n", 1)[1].split("\n")
    rientro = len(dopo[0]) - len(dopo[0].lstrip())
    fine = next((i for i, r in enumerate(dopo) if r.strip() and len(r) - len(r.lstrip()) < rientro), len(dopo))
    return textwrap.dedent("\n".join(dopo[:fine])) + "\n"


# --- cosa accende chi ---
manda, vecchio, pubblico = testo(MANDA), testo(VECCHIO), testo(PUBBLICO)
controlla("  manda:\n    if: vars.KIT_PUBBLICO != ''\n" in manda, "manda-kit nasce spento: serve KIT_PUBBLICO")
controlla(re.search(r"\n  prove:\n(    #.*\n)*    if: vars\.KIT_PUBBLICO == ''\n", vecchio), "la stessa variabile spegne il robot di qui")
giri = carica("giri", "giri-fermi.py")
filtro = giri.inneschi_di(manda)["percorsi"]
viaggiano, problemi = carica("copia", "copia-pubblico.py").lista(RADICE)
controlla(not problemi and len(viaggiano) > 150, "gli elenchi veri della casa si leggono", problemi)
fuori = [p for p in viaggiano | {"archivio/messaggi-mario/2026-12.md", "proposte/approvate/x.md"} if not giri.tocca(filtro, [p])]
controlla(not fuori, "ogni file che viaggia (e i sì, e i messaggi) fa partire l'invio", fuori)
controlla(not giri.tocca(filtro, ["docs/DA-FARE.md"]), "un diario non fa partire l'invio")
for nome, t in ((MANDA, manda), (PUBBLICO, pubblico)):
    controlla("${{" not in "".join(re.findall(r"run: \|\n((?: {10}.*\n|\n)+)", t)), f"{nome}: nei comandi niente testo incollato da GitHub")

# --- i due repo finti ---
FINTE = os.path.join(T, "bin")
os.makedirs(FINTE)
PROTETTO = os.path.join(T, "protetto.json")
for nome, corpo in (("sleep", "exit 0"), ("curl", f'cat "{PROTETTO}"')):
    with open(os.path.join(FINTE, nome), "w", encoding="utf-8") as f:
        f.write(f"#!/bin/bash\n{corpo}\n")
    os.chmod(f.name, 0o755)
with open(PROTETTO, "w", encoding="utf-8") as f:
    f.write('[{"type":"deletion"},{"type":"non_fast_forward"}]')
VERI = ("copia-pubblico.py", "uscita-kit.py", "pubblica-kit.py", "manifesto-kit.py", "classe-cambio.py", "test-file-del-si.py")
FINTI = ("test-pubblica-kit.py", "test-copia-pubblico.py", "test-manifesto-kit.py", "test-kit-pulito.py")
casa = tpk.Repo()
casa.git("checkout", "-q", "-b", RAMO)
for n in VERI:
    casa.scrivi(f"tools/{n}", testo(f"tools/{n}"))
for n in FINTI:
    casa.scrivi(f"tools/{n}", "print('verde')\n")
casa.scrivi("tools/tutte-le-prove.py", "print('1 prove')\n")
casa.scrivi("casa/elenco.txt", casa.leggi("casa/elenco.txt") + "uguale  tools/tutte-le-prove.py\n")
# C26: il pacco del kit unico, finto: qui conta che il robot lo salvi e che la copia dopo non lo tolga
casa.scrivi("casa/guscio/attiva.py", "pass\n")
casa.scrivi("casa/guscio/impacchetta.py", "import os\nos.makedirs('unico', exist_ok=True)\nopen('unico/stabile.json', 'w').write(open('docs/kit-progetto/VERSIONE').read())\n")
casa.scrivi("casa/fuori-dal-kit.txt", "".join(f"tools/{n}\n" for n in VERI + FINTI))
casa.scrivi("casa/tolti.txt", "# niente\n")
casa.scrivi("casa/modelli/valori-finti.json", testo("casa/modelli/valori-finti.json"))
for n in ("casa/host-permessi.txt", "casa/pulito-eccezioni.txt"):
    casa.scrivi(n, testo(n))
casa.scrivi("casa/nomi-privati.txt", "Progetto Segreto\n")
casa.scrivi("proposte/uscite.txt", "# Uscite\n\n## Da parte\n\n## Uscite\n")
inizio = casa.commit("casa pronta")
NUDO = os.path.join(T, "pubblico.git")
subprocess.run(["git", "init", "-q", "--bare", "-b", RAMO, NUDO], check=True)
n_giro = 0


def git(d, *a):
    r = subprocess.run(["git", "-C", d, "-c", "user.name=p", "-c", "user.email=p@p.invalid", *a], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def di_la(p):
    return git(NUDO, "show", f"{RAMO}:{p}")


def punta():
    return git(NUDO, "rev-parse", RAMO)


def gira(rel, passo, cartella, **env):
    """→ (uscita, tutto ciò che ha detto, uscite del passo)."""
    global n_giro
    n_giro += 1
    d = os.path.join(T, f"giro{n_giro}")
    os.makedirs(d)
    v = dict(os.environ, PATH=FINTE + os.pathsep + os.environ["PATH"], RAMO=RAMO, GIRO="https://giro.invalid/1", RUNNER_TEMP=d, GH_TOKEN="x",
             GITHUB_API_URL="https://api.invalid", GITHUB_REPOSITORY="p/k", GITHUB_OUTPUT=os.path.join(d, "out"),
             GITHUB_STEP_SUMMARY=os.path.join(d, "riassunto"), **env)
    for f in ("out", "riassunto"):
        open(os.path.join(d, f), "w").close()
    r = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", blocco(rel, passo)], cwd=cartella, env=v, capture_output=True, text=True, timeout=120)
    with open(os.path.join(d, "out"), encoding="utf-8") as f, open(os.path.join(d, "riassunto"), encoding="utf-8") as g:
        uscite = dict(x.split("=", 1) for x in f.read().splitlines())
        return r.returncode, r.stdout + r.stderr + g.read(), uscite


def invio():
    la = os.path.join(casa.d, "la")
    shutil.rmtree(la, ignore_errors=True)
    subprocess.run(["git", "clone", "-q", NUDO, la], check=True)
    try:
        return gira(MANDA, "Giudica il sì, copia, manda", casa.d)
    finally:
        shutil.rmtree(la, ignore_errors=True)


def chiedi(cosa, quando):
    """Un'uscita chiesta in proposte/uscite.txt (tools/uscita-kit.py)."""
    casa.scrivi("proposte/uscite.txt", casa.leggi("proposte/uscite.txt").replace("## Uscite\n", f"## Uscite\n- {quando} · {cosa}\n"))


def clone():
    d = tempfile.mkdtemp(dir=T)
    subprocess.run(["git", "clone", "-q", NUDO, d], check=True, stderr=subprocess.DEVNULL)
    return d


def robot():
    """Il giro intero di là: prove → pubblica → racconta. → (uscite dei passi, stato)."""
    d = clone()
    c, detto, uscite = gira(PUBBLICO, "Stato", d)
    motivo = uscite.get("motivo", "")
    if c == 0 and uscite["stato"] == "da pubblicare":
        c, piu, u2 = gira(PUBBLICO, "Prove", d)
        detto, motivo = detto + piu, u2.get("motivo", "")
        if c == 0:
            c, piu, _ = gira(PUBBLICO, "Numero, due commit del robot, un push", clone(), PROVATO=uscite["commit"])
            detto += piu
    if c:
        c2, piu, _ = gira(PUBBLICO, "Scrive l'esito rosso", clone(), PROVATO=uscite["commit"], MOTIVO=motivo)
        controlla(c2 == 0, "l'esito rosso si scrive sempre", piu)
    return c, detto


# --- la prima copia, a mano: numero e impronte della casa, puntatore senza commit, NIENTE manifesto ---
d = clone()
git(d, "checkout", "-q", "-B", RAMO)
git(d, "commit", "-q", "--allow-empty", "-m", "nasce")
git(d, "push", "-q", "origin", f"HEAD:{RAMO}")
c, detto, _ = invio()
controlla(c == 1 and "la prima si fa a mano" in detto, "senza una prima copia l'invio si ferma e lo dice", detto)
r = subprocess.run([sys.executable, "-I", "tools/copia-pubblico.py", "--in", d], cwd=casa.d, capture_output=True, text=True)
controlla(r.returncode == 0, "prima copia", r.stdout + r.stderr)
for p, t in ((KP + "VERSIONE", casa.leggi(KP + "VERSIONE")), (KP + "IMPRONTE.txt", ""), ("casa/pubblicata.json", '{"numero": 81, "commit": null}\n')):
    with open(os.path.join(d, *p.split("/")), "w", encoding="utf-8") as f:
        f.write(t)
git(d, "add", "-A")
git(d, "commit", "-q", "-m", "File del kit", "-m", f"Dalla casa {inizio}")
git(d, "push", "-q", "origin", f"HEAD:{RAMO}")
c, detto = robot()
puntatore = json.loads(di_la("casa/pubblicata.json"))
controlla(c == 0 and di_la(KP + "VERSIONE").startswith("Kit 82 ") and puntatore["numero"] == 82, "primo numero di là: 82", detto)
controlla(git(NUDO, "show", f"{puntatore['commit']}:{KP}VERSIONE") == di_la(KP + "VERSIONE"), "il puntatore nomina un commit che di là c'è")
controlla(json.loads(di_la("casa/esito.json"))["esito"] == "verde", "esito verde scritto")
controlla(di_la("unico/stabile.json").startswith("Kit 82 "), "il pacco del kit unico esce insieme al numero")
prima = punta()
c, detto = robot()
controlla(c == 0 and punta() == prima, "secondo giro senza cambi: niente numero", detto)
c, detto, _ = invio()
controlla(c == 0 and punta() == prima, "casa ferma: niente mandato", detto)

# --- il sì ---
casa.scrivi(HOOK, "print('uno, cambiato')\n")
casa.commit("cambio senza sì")
c, detto, _ = invio()
controlla(c == 1 and "rossa senza sì" in detto and punta() == prima, "cambio senza sì: fermo, di là niente", detto)
casa.si("2026-12-10-cambio")
casa.commit("il sì")
c, detto, _ = invio()
controlla(c == 0 and "attesa" in detto and punta() == prima, "sì non ancora nell'archivio: aspetta, senza errore", detto)
casa.archivio(tpk.FRASE)
casa.commit("messaggi")
c, detto, _ = invio()
controlla(c == 0 and "nessuna uscita chiesta" in detto and punta() == prima, "sì arrivato ma nessuna uscita chiesta: resta da parte", detto)
chiedi("UTILE: prova · primo gruppo", "10/12/2026 10:00")
dalla = casa.commit("uscita chiesta")
# il primo push viene rifiutato, come quando il robot di là scrive nello stesso momento
rifiuta = os.path.join(NUDO, "hooks", "pre-receive")
os.makedirs(os.path.dirname(rifiuta), exist_ok=True)
with open(rifiuta, "w", encoding="utf-8") as f:
    f.write(f'#!/bin/bash\n[ -e "{T}/gia" ] && exit 0\ntouch "{T}/gia"; exit 1\n')
os.chmod(rifiuta, 0o755)
c, detto, _ = invio()
controlla(c == 0 and "tentativo 2" in detto and di_la(HOOK) == "print('uno, cambiato')", "arrivato il messaggio parte, al secondo tentativo", detto)
controlla(di_la("unico/stabile.json").startswith("Kit 82 "), "la copia dopo non cancella il pacco del kit unico")
controlla(f"Dalla casa {dalla}" in git(NUDO, "log", "-1", "--format=%B", RAMO), "la copia dice da quale commit viene")
tutti = git(NUDO, "ls-tree", "-r", "--name-only", RAMO)
controlla(not re.search(r"^(archivio|proposte)/|nomi-privati", tutti, re.M) and tpk.FRASE not in git(NUDO, "log", "-p", RAMO), "né diari né sì di là, nemmeno nella storia", tutti)
c, detto = robot()
controlla(c == 0 and di_la(KP + "VERSIONE").startswith("Kit 83 "), "la copia mandata diventa il Kit 83", detto)

# --- ciò che va storto ---
casa.scrivi("tools/tutte-le-prove.py", "import sys\nprint('ROSSA test-x.py · esce 1')\nsys.exit(1)\n")
casa.si("2026-12-10-prove", file=("tools/tutte-le-prove.py",))
chiedi("la prova", "10/12/2026 11:00")
casa.commit("prova che cade")
c, detto, _ = invio()
controlla(c == 0 and "cosa porta di utile" in detto and di_la("tools/tutte-le-prove.py") == "print('1 prove')", "uscita senza una cosa utile: resta da parte", detto)
chiedi("UTILE: prova · la prova, subito dopo", "10/12/2026 11:05")
casa.commit("uscita subito dopo, con la cosa utile")
controlla(invio()[0] == 0, "la prova rossa di là la trova il robot di là")
c, detto = robot()
esito = json.loads(di_la("casa/esito.json"))
controlla(c == 1 and di_la(KP + "VERSIONE").startswith("Kit 83 ") and esito["esito"] == "rosso" and "ROSSA test-x.py" in esito["motivo"], "prova rossa: niente numero, e l'esito dice quale", (detto, esito))
casa.scrivi("tools/tutte-le-prove.py", "print('2 prove')\n")
casa.si("2026-12-10-prove-bis", file=("tools/tutte-le-prove.py",))
chiedi("URGENTE: prova rossa di là · rimessa", "11/12/2026 12:00")
casa.commit("prova rimessa")
controlla(invio()[0] == 0, "l'invio riparte anche dopo un esito rosso")
with open(PROTETTO, "w", encoding="utf-8") as f:
    f.write("[]")
c, detto = robot()
controlla(c == 1 and "non è protetto" in json.loads(di_la("casa/esito.json"))["motivo"], "ramo di là non protetto: fermo", detto)
with open(PROTETTO, "w", encoding="utf-8") as f:
    f.write('[{"type":"deletion"},{"type":"non_fast_forward"}]')
d = clone()
vecchia = git(d, "rev-parse", "HEAD~1")
c, detto, _ = gira(PUBBLICO, "Numero, due commit del robot, un push", d, PROVATO=vecchia)
controlla(c == 0 and "il suo giro" in detto and di_la(KP + "VERSIONE").startswith("Kit 83 "), "copia nuova arrivata durante le prove: il numero lo dà il suo giro", detto)
c, detto = robot()
controlla(c == 0 and di_la(KP + "VERSIONE").startswith("Kit 84 ") and json.loads(di_la("casa/esito.json"))["esito"] == "verde", "corretta la prova: Kit 84, esito di nuovo verde", detto)
prima = punta()
casa.scrivi(HOOK, "print('vale per Progetto Segreto')\n")
casa.si("2026-12-10-nome")
chiedi("URGENTE: prova · nome privato", "11/12/2026 13:00")
casa.commit("nome privato")
c, detto, _ = invio()
controlla(c == 1 and "«Progetto Segreto»" in detto and punta() == prima, "nome privato in un file: fermo, di là niente", detto)
shutil.rmtree(T, ignore_errors=True)
print(f"OK robot-kit: {ok_n} controlli")
