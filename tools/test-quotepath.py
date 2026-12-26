#!/usr/bin/env python3
# C9 (giudizio tecnico, 14/12): con `core.quotepath=off` git scrive i nomi dei file così come sono; un nome non UTF-8
# (zip di Windows, vecchi sistemi) con `text=True` faceva `UnicodeDecodeError` e l'hook taceva.
# Prova: (1) ogni chiamata git con quotepath=off negli hook e in tools/ decodifica in modo sicuro (errors=...),
# provata davvero con le sue opzioni su un repo finto con un nome non UTF-8; (2) file-nuovi.py, dal vivo sullo
# stesso repo finto, vede ancora il file nuovo normale.
# Uso: python3 -I tools/test-quotepath.py
import ast, json, os, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
CARTELLE = [os.path.join(RADICE, ".claude", "hooks"), QUI]
ok_n, errori = 0, []


def controlla(cond, nome):
    global ok_n
    if cond:
        ok_n += 1
    else:
        errori.append(nome)


def git(cartella, *a):
    subprocess.run(["git", "-C", cartella, *a], check=True, capture_output=True)


def del_kit():
    """I file del kit: nella casa da casa/elenco.txt, nei progetti da docs/kit-progetto/INSTALLATO.txt (il percorso è l'ultima
    parola); None senza i due. Gemella di quella di tools/test-controlli-rotti.py."""
    for via in (("casa", "elenco.txt"), ("docs", "kit-progetto", "INSTALLATO.txt")):
        try:
            with open(os.path.join(RADICE, *via), encoding="utf-8") as h:
                return {r.split()[-1] for r in h if len(r.split()) > 1}
        except OSError:
            continue
    return None


# C24 F1k (23/12, resto di E99; provato: Kit 125 annullato in un progetto): un programma che ha solo il progetto, anche
# scritto male o con una chiamata a git senza errors=, non lo giudica il kit.
KIT = del_kit()


def chiamate_quotepath():
    """(file, riga, valore di errors o None) per ogni subprocess.run con 'core.quotepath=off' e text=True."""
    trovate = []
    for cartella in CARTELLE:
        for nome in sorted(os.listdir(cartella)):
            if not nome.endswith(".py") or nome == os.path.basename(__file__):
                continue
            percorso = os.path.join(cartella, nome)
            if KIT is not None and os.path.relpath(percorso, RADICE).replace(os.sep, "/") not in KIT:
                continue
            with open(percorso, encoding="utf-8") as f:
                albero = ast.parse(f.read())
            for n in ast.walk(albero):
                if not (isinstance(n, ast.Call) and n.args and isinstance(n.args[0], ast.List)):
                    continue
                if not any(isinstance(e, ast.Constant) and e.value == "core.quotepath=off" for e in n.args[0].elts):
                    continue
                kw = {k.arg: k.value for k in n.keywords}
                if not (isinstance(kw.get("text"), ast.Constant) and kw["text"].value is True):
                    continue
                err = kw.get("errors")
                trovate.append((os.path.relpath(percorso, RADICE), n.lineno,
                                err.value if isinstance(err, ast.Constant) else None))
    return trovate


with tempfile.TemporaryDirectory() as base:
    prog = os.path.join(base, "progetto")
    os.makedirs(os.path.join(prog, "docs"))
    git(prog, "init", "-q")
    git(prog, "config", "user.email", "prova@example.com")
    git(prog, "config", "user.name", "Prova")
    with open(os.path.join(prog, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("| C1 | voce |\n")
    git(prog, "add", "-A")
    git(prog, "commit", "-qm", "inizio")
    # il nome non UTF-8: «é» in latin-1 (byte 0xE9 da solo)
    with open(os.path.join(os.fsencode(prog), b"docs", b"\xe9-latin1.txt"), "w") as f:
        f.write("x\n")
    with open(os.path.join(prog, "docs", "NUOVO.md"), "w", encoding="utf-8") as f:
        f.write("x\n")

    # Il guasto esiste davvero: senza errors=, la stessa chiamata si rompe.
    try:
        subprocess.run(["git", "-c", "core.quotepath=off", "-C", prog, "status", "--porcelain", "--untracked-files=all"],
                       capture_output=True, text=True, timeout=10)
        guasto = False
    except UnicodeDecodeError:
        guasto = True
    controlla(guasto, "il guasto si riproduce (senza errors= c'è UnicodeDecodeError)")

    # (1) ogni chiamata: ha errors= e, con quel valore, non si rompe sul nome non UTF-8
    trovate = chiamate_quotepath()
    controlla(len(trovate) >= 9, f"trovate almeno le 9 chiamate degli hook (sono {len(trovate)})")
    for rel, riga, err in trovate:
        if err not in ("replace", "surrogateescape", "backslashreplace"):
            controlla(False, f"{rel}:{riga} chiamata git con quotepath=off senza errors= sicuro")
            continue
        try:
            r = subprocess.run(["git", "-c", "core.quotepath=off", "-C", prog, "status", "--porcelain",
                                "--untracked-files=all"], capture_output=True, text=True, errors=err, timeout=10)
            controlla("NUOVO.md" in r.stdout, f"{rel}:{riga} legge lo stato con errors={err}")
        except UnicodeDecodeError:
            controlla(False, f"{rel}:{riga} si rompe ancora con errors={err}")

    # (2) dal vivo: file-nuovi.py con `git add` vede ancora docs/NUOVO.md accanto al nome non UTF-8
    hook = os.path.join(RADICE, ".claude", "hooks", "file-nuovi.py")
    r = subprocess.run([sys.executable, "-I", hook], capture_output=True, text=True, cwd=prog,
                       env=dict(os.environ, CLAUDE_PROJECT_DIR=prog),
                       input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "git add -A"}}))
    controlla(r.returncode == 0, "file-nuovi esce con 0")
    controlla("docs/NUOVO.md" in r.stdout, "file-nuovi dal vivo vede docs/NUOVO.md accanto al nome non UTF-8")

for e in errori:
    print("FALLITA:", e)
print(f"{'ROSSO' if errori else 'VERDE'}: {ok_n} ok, {len(errori)} fallite")
sys.exit(1 if errori else 0)
