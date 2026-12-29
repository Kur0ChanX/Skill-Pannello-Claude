#!/usr/bin/env python3
# Prova di tools/controlli-rotti.py e delle code degli hook (B385a): un controllo rotto lascia traccia e si vede.
# Progetto finto in una cartella temporanea. Uso: python3 -I tools/test-controlli-rotti.py
import json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

QUI = os.path.dirname(os.path.abspath(__file__))
CASA = os.path.join(QUI, "..")
T = tempfile.mkdtemp(prefix="rotti-")
n = [0]


def controlla(cond, nome, extra=""):
    n[0] += 1
    if not cond:
        print("FALLITA:", nome, "·", str(extra)[:900])
        shutil.rmtree(T, ignore_errors=True)
        sys.exit(1)


def progetto(nome, hook, settings=None):
    p = os.path.join(T, nome)
    os.makedirs(os.path.join(p, ".claude", "hooks"))
    os.makedirs(os.path.join(p, ".git"))
    for f, testo in hook.items():
        if testo is not None:
            with open(os.path.join(p, ".claude", "hooks", f), "w", encoding="utf-8") as h:
                h.write(testo)
    s = settings if settings is not None else json.dumps({"hooks": {"Stop": [{"hooks": [
        {"type": "command", "command": f'python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/{f}" 2>/dev/null || true'} for f in hook]}]}})
    with open(os.path.join(p, ".claude", "settings.json"), "w", encoding="utf-8") as h:
        h.write(s)
    return p


def lancia(p, *arg):
    r = subprocess.run([sys.executable, "-I", os.path.join(QUI, "controlli-rotti.py"), "--progetto", p, *arg], capture_output=True, text=True)
    return r.returncode, r.stdout.strip() + r.stderr.strip()


controlla(lancia(progetto("sano", {"a.py": "print(1)\n"})) == (0, ""), "tutto sano: niente uscita")
c, u = lancia(progetto("rotto", {"a.py": "print(1)\n", "b.py": "def (\n", "c.py": None}))
controlla(c == 0 and "b.py: Python non lo legge (riga 1" in u and "c.py: il file manca" in u and "a.py" not in u, "file rotto e file che manca", u)
controlla("nessun controllo lavora" in lancia(progetto("impostazioni", {"a.py": ""}, settings="{rotto"))[1], "settings.json illeggibile: lo dice")
p = progetto("gira", {"a.py": "print(1)\n"})
with open(os.path.join(p, ".git", "hook-guasti.log"), "w", encoding="utf-8") as h:
    h.write("a.py · KeyError: 'x'\n" * 3 + "z.py · ValueError: no\n")
c, u = lancia(p, "--visti")
controlla("a.py · KeyError: 'x' (3 volte)" in u and "z.py · ValueError: no" in u, "errori mentre girava: contati", u)
controlla(lancia(p) == (0, ""), "già visti: non tornano")

# ogni controllo di settings.json scrive il suo errore: `main` cambiato apposta perché si rompa (la guardia no: lei blocca e lo dice)
with open(os.path.join(CASA, ".claude", "settings.json"), encoding="utf-8") as h:
    NOMI = set(re.findall(r"\.claude/hooks/([\w.-]+\.py)", h.read())) - {"guardia.py"}


def del_kit():
    """I file del kit: nella casa da casa/elenco.txt, nei progetti da INSTALLATO.txt (il percorso è l'ultima parola); None senza i due."""
    for via in (("casa", "elenco.txt"), ("docs", "kit-progetto", "INSTALLATO.txt")):
        try:
            with open(os.path.join(CASA, *via), encoding="utf-8") as h:
                return {r.split()[-1] for r in h if len(r.split()) > 1}
        except OSError:
            continue
    return None


# un hook che ha solo il progetto (RVC ne ha 4) non lo giudica il kit: sennò rifiuterebbe ogni kit nuovo (robot giro 237)
KIT = del_kit()
NOMI = sorted(f for f in NOMI if KIT is None or ".claude/hooks/" + f in KIT)
SENZA_MAIN = {"avvio-check.py", "soglia-riassunto.py", "nota-turno.py"}  # codice in fondo al file: si guarda che scrivano
DA_SOLI = {"kit-check.py"}  # il suo guasto lo scrive già in chat all'avvio
MAIN = re.compile(r"(?m)^def main\([^\n]*\n")


MODULI = ("titoli.py", "messaggio.py", "mittente.py")  # non sono hook: li importano gli hook, e viaggiano con loro


def aperto(f):
    with open(os.path.join(CASA, ".claude", "hooks", f), encoding="utf-8") as h:
        return h.read()


def rompi(f):
    with open(os.path.join(CASA, ".claude", "hooks", f), encoding="utf-8") as h:
        testo = h.read()
    if f in SENZA_MAIN | DA_SOLI:
        return f, "" if "hook-guasti.log" in testo or (f in DA_SOLI and "non è riuscito a leggere" in testo) else "non scrive il suo guasto", ""
    rotto, quanti = MAIN.subn("def main(*a, **k):\n    raise KeyError('prova')\n\n\ndef _main_vero(*a, **k):\n", testo)
    if quanti != 1:
        return f, "senza una «def main» sola", ""
    p = progetto("h-" + f[:-3], {f: rotto, **{m: aperto(m) for m in MODULI if re.search(rf"(?m)^\s*import {m[:-3]}\b", testo)}})
    r = subprocess.run([sys.executable, "-I", os.path.join(p, ".claude", "hooks", f)], input="{}", capture_output=True, text=True, timeout=30,
                       cwd=p, env=dict(os.environ, CLAUDE_PROJECT_DIR=p))
    log = os.path.join(p, ".git", "hook-guasti.log")
    scritto = open(log, encoding="utf-8").read() if os.path.exists(log) else ""
    return f, "" if f"{f} · KeyError: 'prova'" in scritto and r.returncode == 0 else f"uscita {r.returncode}, scritto «{scritto.strip()}» {r.stderr[-160:]}", ""


with ThreadPoolExecutor(4) as x:
    male = [f"{f}: {perche}" for f, perche, _ in x.map(rompi, NOMI) if perche]
controlla(not male, f"{len(male)} controlli su {len(NOMI)} si rompono in silenzio", "\n  ".join(male))
# C24-y: chi scrive il guasto con sys.excepthook si rompe DAVVERO qui (con Python 3.13 la riga si perdeva, e si guardava solo il testo)
for f in ("avvio-check.py", "soglia-riassunto.py"):
    testo = aperto(f)
    guasta, quante = re.subn(r"(?m)^( *)sys\.excepthook = guasto$", r"\g<0>\n\1raise KeyError('prova')", testo)
    controlla(quante == 1, f"{f}: una riga «sys.excepthook = guasto»", quante)
    p = progetto("excepthook-" + f[:-3], {f: guasta})
    r = subprocess.run([sys.executable, "-I", os.path.join(p, ".claude", "hooks", f)], input="{}", capture_output=True, text=True, timeout=30,
                       cwd=p, env=dict(os.environ, CLAUDE_PROJECT_DIR=p))
    log = os.path.join(p, ".git", "hook-guasti.log")
    scritto = open(log, encoding="utf-8").read() if os.path.exists(log) else ""
    controlla(f"{f} · KeyError: 'prova'" in scritto, f"{f} rotto davvero: il guasto resta scritto", scritto + r.stderr[-300:])
# kit installato a metà: il modulo manca → il guasto è scritto e la chat non si ferma
for f in ("titolo-forma.py", "titolo-giallo.py"):
    p = progetto("senza-" + f[:-3], {f: aperto(f)})
    r = subprocess.run([sys.executable, "-I", os.path.join(p, ".claude", "hooks", f)], input="{}", capture_output=True, text=True, timeout=30,
                       cwd=p, env=dict(os.environ, CLAUDE_PROJECT_DIR=p))
    log = os.path.join(p, ".git", "hook-guasti.log")
    scritto = open(log, encoding="utf-8").read() if os.path.exists(log) else ""
    controlla(r.returncode == 0 and f"{f} · ModuleNotFoundError" in scritto, f"{f} senza titoli.py: scrive il guasto e passa", scritto + r.stderr[-300:])
# Kit 146: i due lettori soli li importano in tanti; se mancano, nessun controllo ferma la chat né le parla in inglese
LETTORI = [f for f in NOMI if re.search(r"(?m)^\s*import (?:messaggio|mittente)\b", aperto(f))]
controlla(len(LETTORI) >= 9, "i controlli che usano i due lettori", LETTORI)
controlla(all("sys.dont_write_bytecode = True" in aperto(f) for f in LETTORI), "chi usa i lettori non lascia __pycache__ nel progetto", LETTORI)
for f in LETTORI:
    p = progetto("lettori-" + f[:-3], {f: aperto(f), "titoli.py": aperto("titoli.py")})
    for modo in ([], ["prompt"], ["stop"]):
        r = subprocess.run([sys.executable, "-I", os.path.join(p, ".claude", "hooks", f), *modo], input='{"prompt": "vai avanti", "last_assistant_message": "Fatto."}',
                           capture_output=True, text=True, timeout=30, cwd=p, env=dict(os.environ, CLAUDE_PROJECT_DIR=p))
        controlla(r.returncode == 0 and "Traceback" not in r.stderr, f"{f} {modo} senza i due lettori: passa", f"{r.returncode} {r.stderr[-300:]}")
for f in ("avvio-check.py", "fine-turno.py"):
    with open(os.path.join(CASA, ".claude", "hooks", f) if f.startswith("avvio") else os.path.join(QUI, f), encoding="utf-8") as h:
        controlla("controlli-rotti.py" in h.read(), f"{f} mostra i controlli rotti")
# le prove rompono hook apposta: mai nel .git/hook-guasti.log del progetto vero (sennò un falso allarme a ogni kit nuovo)
finte = os.path.join(T, "finte", "tools")
os.makedirs(finte)
with open(os.path.join(finte, "test-x.py"), "w", encoding="utf-8") as h:
    h.write("import os, sys\nsys.exit(1 if os.environ.get('CLAUDE_PROJECT_DIR') else 0)\n")
r = subprocess.run([sys.executable, "-I", os.path.join(QUI, "tutte-le-prove.py"), "--cartella", finte], capture_output=True, text=True,
                   env=dict(os.environ, CLAUDE_PROJECT_DIR=T))
controlla(r.returncode == 0, "tutte-le-prove.py non passa alle prove la cartella del progetto vero", r.stdout + r.stderr)
with open(os.path.join(CASA, ".claude", "hooks", "kit-aggiorna.py"), encoding="utf-8") as h:
    controlla('if k != "CLAUDE_PROJECT_DIR"' in h.read(), "… e nemmeno kit-aggiorna.py")
shutil.rmtree(T, ignore_errors=True)
print(f"OK controlli-rotti: {n[0]} controlli, {len(NOMI)} hook provati rotti")
