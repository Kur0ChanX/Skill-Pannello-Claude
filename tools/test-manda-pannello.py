#!/usr/bin/env python3
"""Prova del robot che manda il pannello Sessioni nel repo pubblico (B381, .github/workflows/manda-pannello.yml).
Prende il blocco `run` dal file vero e lo lancia con bash su due repo finti (negozio e pubblico). Niente rete.
Il risultato lo giudica tools/test-pubblicata.py, cioè le stesse regole con cui le copie decidono di aggiornarsi.
Uso: python3 -I tools/test-manda-pannello.py"""
import importlib.util, json, os, re, shutil, subprocess, sys, tempfile, textwrap

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
FILE = os.path.join(RADICE, ".github", "workflows", "manda-pannello.yml")
T = tempfile.mkdtemp(prefix="manda-pannello-")
fatti = 0


def controlla(cond, nome, extra=""):
    global fatti
    if not cond:
        print("FALLITA:", nome, "·", str(extra)[-900:])
        shutil.rmtree(T, ignore_errors=True)
        sys.exit(1)
    fatti += 1


def git(dove, *a):
    r = subprocess.run(["git", "-C", dove, "-c", "user.name=prova", "-c", "user.email=prova@example.com", *a], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"git {a}: {r.stderr}")
    return r.stdout.strip()


def scrivi(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(t)


with open(FILE, encoding="utf-8") as f:
    robot = f.read()
controlla("    if: vars.KIT_PUBBLICO != ''\n" in robot, "spento senza KIT_PUBBLICO")
controlla("branches:\n      - main\n" in robot and "claude/" not in robot, "parte solo da main")
righe = robot.split("run: |\n", 1)[1].split("\n")
comandi = textwrap.dedent("\n".join(r for r in righe if r.startswith(" " * 10) or not r.strip()))
controlla("${{" not in comandi, "nei comandi niente testo incollato da GitHub")

pubblico, casa = os.path.join(T, "pubblico.git"), os.path.join(T, "casa")
subprocess.run(["git", "init", "-q", "--bare", "-b", "main", pubblico], check=True)
semina = os.path.join(T, "semina")
subprocess.run(["git", "clone", "-q", pubblico, semina], check=True, capture_output=True)
git(semina, "checkout", "-q", "-B", "main")
scrivi(os.path.join(semina, "README.md"), "Kit\n")
git(semina, "add", "-A")
git(semina, "commit", "-q", "-m", "Inizio")
git(semina, "push", "-q", "origin", "main")

os.makedirs(casa)
git(casa, "init", "-q", "-b", "main")
NOMI = [".claude-plugin/plugin.json", "hooks/hooks.json", "hooks/register.tsx", "types/index.d.ts"]
with open(os.path.join(RADICE, "sessioni", "hooks", "register.tsx"), encoding="utf-8") as f:
    vero = f.read()


def pannello(v, puntatore=None, extra=()):
    """Il pannello vero col numero `v` nel negozio finto; `puntatore`: la versione che dice pubblicata.json."""
    shutil.rmtree(os.path.join(casa, "sessioni"), ignore_errors=True)
    s = os.path.join(casa, "sessioni")
    scrivi(os.path.join(s, "hooks", "register.tsx"), re.sub(r"VERSIONE = '[^']*'", f"VERSIONE = '{v}'", vero, count=1))
    scrivi(os.path.join(s, ".claude-plugin", "plugin.json"), json.dumps({"name": "sessioni", "version": v}))
    scrivi(os.path.join(s, "hooks", "hooks.json"), "{}\n")
    scrivi(os.path.join(s, "types", "index.d.ts"), "export {}\n")
    for n in extra:
        scrivi(os.path.join(s, *n.split("/")), "export {}\n")
    scrivi(os.path.join(s, "pubblicata.json"), json.dumps({"nome": "sessioni", "versione": puntatore or v, "commit": "a" * 40, "file": NOMI + list(extra)}))
    scrivi(os.path.join(casa, ".claude-plugin", "marketplace.json"), "{}\n")
    git(casa, "add", "-A", "--", "sessioni", ".claude-plugin")
    git(casa, "commit", "-q", "-m", v, "--allow-empty")


def lancia(fresco=True):
    la = os.path.join(casa, "la")
    if fresco:
        shutil.rmtree(la, ignore_errors=True)
        subprocess.run(["git", "clone", "-q", "-b", "main", pubblico, la], check=True)
    r = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", comandi], cwd=casa, capture_output=True, text=True,
                       env={**os.environ, "GITHUB_STEP_SUMMARY": os.path.join(T, "riassunto")})
    return r.returncode, r.stdout + r.stderr


def punta():
    return git(pubblico, "rev-parse", "main")


def giudizio():
    """Le regole vere delle copie, su un clone fresco del pubblico."""
    d = tempfile.mkdtemp(dir=T)
    subprocess.run(["git", "clone", "-q", "-b", "main", pubblico, d], check=True)
    spec = importlib.util.spec_from_file_location("tp", os.path.join(QUI, "test-pubblicata.py"))
    tp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tp)
    tp.RADICE = d
    return tp.controlla(os.path.join(d, "sessioni", "pubblicata.json")), d


pannello("1.0.0", extra=("hooks/vecchio.ts",))
rc, out = lancia()
errori, d = giudizio()
controlla(rc == 0 and not errori, "primo invio: le copie lo accettano", (rc, out, errori))
controlla(git(d, "show", "HEAD:README.md") == "Kit" and git(d, "rev-list", "--count", "HEAD") == "3", "README di là intatto, due commit in più")
prima = punta()
rc, out = lancia()
controlla(rc == 0 and punta() == prima, "stesso pannello: non manda niente", out)

pannello("1.1.0", puntatore="1.0.0")
rc, out = lancia()
controlla(rc == 0 and punta() == prima, "versione non ancora pubblicata: non manda niente", out)

pannello("1.1.0")
rc, out = lancia()
errori, d = giudizio()
controlla(rc == 0 and not errori and punta() != prima, "versione nuova: mandata e accettata", (rc, out, errori))
controlla(not os.path.exists(os.path.join(d, "sessioni", "hooks", "vecchio.ts")), "un file tolto qui sparisce anche di là")

pannello("1.2.0")
shutil.rmtree(os.path.join(casa, "la"))
subprocess.run(["git", "clone", "-q", "-b", "main", pubblico, os.path.join(casa, "la")], check=True)
git(semina, "pull", "-q", "origin", "main")
scrivi(os.path.join(semina, "README.md"), "Kit 2\n")
git(semina, "commit", "-q", "-am", "altro lavoro")
git(semina, "push", "-q", "origin", "main")
prima = punta()
rc, out = lancia(fresco=False)
controlla(rc != 0 and punta() == prima and "NON mandato" in out, "push rifiutato: rosso e niente a metà di là", (rc, out))
rc, out = lancia()
controlla(rc == 0 and not giudizio()[0], "rilanciato: arriva", out)

# C20-c (24/12): una versione più vecchia rimessa su main non copre quella nuova di là; dopo, una nuova passa
for v in ("1.1.9", "0.30.0"):
    pannello(v)
    prima = punta()
    rc, out = lancia()
    controlla(rc != 0 and punta() == prima and f"Pannello {v} NON mandato: di là c'è già il 1.2.0" in out, f"versione vecchia {v}: rosso e niente mandato", (rc, out))
pannello("1.10.0")
rc, out = lancia()
controlla(rc == 0 and not giudizio()[0], "1.10.0 dopo la 1.2.0: è più nuova, arriva", out)

# Il pannello vero va in un posto pubblico: nomi dei progetti solo dove servono al programma (B382), mai nelle note.
with open(os.path.join(RADICE, "casa", "nomi-privati.txt"), encoding="utf-8") as f:
    privati = [r.strip() for r in f if r.strip() and not r.startswith("#")]
# Tutti i file di codice che partono, non solo il primo (C20: il disegno e le corsie stanno in file loro).
codice = {n: open(os.path.join(RADICE, "sessioni", "hooks", n), encoding="utf-8").read() for n in sorted(os.listdir(os.path.join(RADICE, "sessioni", "hooks"))) if n.endswith((".ts", ".tsx")) and ".test." not in n}
note = [f"{f}:{i}: {n}" for f, testo in codice.items() for i, r in enumerate(testo.split("\n"), 1) for n in privati if n in r and not re.search(r"^\s*'[^']+': '|^const (ORDINE|COLORI)\b", r)]
controlla(len(codice) >= 3, "il controllo dei nomi legge anche corsie e disegno", sorted(codice))
controlla(not note, "nomi dei progetti nelle note del pannello", note)
controlla("Kur0ChanX/kit-ynoy" in vero and "Skill-Pannello-Claude" not in vero, "il pannello guarda l'indirizzo nuovo")
shutil.rmtree(T, ignore_errors=True)
print(f"test-manda-pannello: {fatti} controlli verdi")
