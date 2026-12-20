#!/usr/bin/env python3
# Prova di tools/per-il-kit.py (C9 09-P1) in un progetto finto: la patch unica, applicata sul kit installato, ridà i
# file del kit uguali al byte; i file nuovi solo del progetto restano fuori; --controlla vede la patch vecchia.
# Uso: python3 -I tools/test-per-il-kit.py
import os, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(QUI, "per-il-kit.py")
ok_n, errori = 0, []


def controlla(cond, nome, extra=""):
    global ok_n
    if cond:
        ok_n += 1
    else:
        errori.append(f"{nome} · {extra}"[:300])


def scrivi(base, rel, testo):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(testo)


def leggi(base, rel):
    with open(os.path.join(base, rel), encoding="utf-8") as f:
        return f.read()


def git(base, *a):
    return subprocess.run(["git", "-c", "user.name=prova", "-c", "user.email=prova@example.com", *a], cwd=base,
                          capture_output=True, text=True)


def lancia(base, *a):
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=base)
    return subprocess.run([sys.executable, "-I", SCRIPT, *a], cwd=base, capture_output=True, text=True, env=amb)


with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "progetto")
    os.makedirs(p)
    git(p, "init", "-q")
    # senza installazione registrata → 2
    r = lancia(p)
    controlla(r.returncode == 2, "senza INSTALLATO esce con 2", r.stdout)
    kit = {".claude/hooks/uno.py": "print('uno')\n", ".claude/skills/a/SKILL.md": "---\nname: a\n---\nriga\n",
           "tools/fai.py": "x = 1\n", "docs/kit-progetto/REGOLE.md": "# Regole · Kit 9\n- una\n",
           "docs/kit-progetto/VERSIONE": "Kit 9 · 01/12/2026 · Preferenze v1\n"}
    for rel, t in kit.items():
        scrivi(p, rel, t)
    scrivi(p, "docs/kit-progetto/INSTALLATO.txt",
           "".join(f"aaaa  bbbb  {rel}\n" for rel in sorted(kit)) + "aaaa  bbbb  docs/kit-progetto/INSTALLATO.txt\n")
    scrivi(p, "docs/per-il-kit/LEGGIMI.md", "# note\n")
    git(p, "add", "-A")
    git(p, "commit", "-qm", "kit 9 installato")
    copia_base = os.path.join(d, "base")
    os.makedirs(copia_base)
    subprocess.run(f"git archive HEAD | tar -x -C '{copia_base}'", shell=True, cwd=p, check=True)
    # niente cambiato → nessuna patch
    r = lancia(p)
    controlla(r.returncode == 0 and "nessuna patch" in r.stdout, "kit intatto: nessuna patch", r.stdout)
    r = lancia(p, "--controlla")
    controlla(r.returncode == 0, "kit intatto: --controlla verde", r.stdout)
    # cambi: hook cambiato, regola cambiata, hook nuovo, prova nuova citata in LEGGIMI, file solo del progetto
    scrivi(p, ".claude/hooks/uno.py", "print('uno, corretto')\n")
    scrivi(p, "docs/kit-progetto/REGOLE.md", "# Regole · Kit 9\n- una\n- due\n")
    scrivi(p, ".claude/hooks/due.py", "print('due')\n")
    scrivi(p, "tools/test-due.py", "assert True\n")
    scrivi(p, "tools/solo-mio.py", "print('progetto')\n")
    # C9 (giudizio tecnico 14/12): un programma del kit va con la sua prova anche se LEGGIMI cita solo il programma
    # (gemello-token.py partiva senza test-gemello-token.py); un hook nuovo con la sua prova
    scrivi(p, "tools/attrezzo.py", "print('attrezzo')\n")
    scrivi(p, "tools/test-attrezzo.py", "assert 'attrezzo'\n")
    scrivi(p, ".claude/hooks/tre.py", "print('tre')\n")
    scrivi(p, "tools/test-tre.py", "assert 'tre'\n")
    scrivi(p, "tools/test-solo-mio.py", "assert 'progetto'\n")
    # C9 14/12: i dati di una prova in una cartella citata in LEGGIMI («`tools/copioni-x/`») partono anche loro
    scrivi(p, "tools/copioni-x/uno.js", "agent('x')\n")
    scrivi(p, "docs/per-il-kit/LEGGIMI.md", "# note\n## 1 · hook due (`tools/test-due.py`, `vecchia.patch`)\n"
           "## 2 · `tools/attrezzo.py`, dati in `tools/copioni-x/`\n")
    scrivi(p, "docs/per-il-kit/vecchia.patch", "diff finto\n")
    scrivi(p, "archivio/vecchia.patch", "diff finto\n")
    scrivi(p, "docs/kit-progetto/VERSIONE", "Kit 9 · 01/12/2026 · Preferenze v1\n")
    git(p, "add", "-A")
    git(p, "commit", "-qm", "lavoro")
    # file non salvato: non entra (solo HEAD)
    scrivi(p, ".claude/hooks/uno.py", "print('a metà')\n")
    r = lancia(p, "--controlla")
    controlla(r.returncode == 1, "--controlla: patch mancante → 1", r.stdout)
    r = lancia(p)
    nome = "docs/per-il-kit/TUTTO-dal-kit-9.patch"
    controlla(r.returncode == 0 and os.path.isfile(os.path.join(p, nome)), "patch scritta", r.stdout + r.stderr)
    testo = leggi(p, nome)
    for rel in (".claude/hooks/uno.py", "docs/kit-progetto/REGOLE.md", ".claude/hooks/due.py", "tools/test-due.py",
                "tools/attrezzo.py", "tools/test-attrezzo.py", ".claude/hooks/tre.py", "tools/test-tre.py"):
        controlla(f"a/{rel} " in testo, f"dentro: {rel}", testo[:200])
    controlla("tools/copioni-x/uno.js" in testo, "C9: file in una cartella citata in LEGGIMI: dentro", r.stdout)
    controlla("test-solo-mio.py" not in testo, "C9: la prova di un programma solo del progetto resta fuori", r.stdout)
    controlla("git apply --3way" in r.stdout, "C9: l'istruzione consiglia git apply --3way", r.stdout)
    controlla("solo-mio.py" not in testo and "solo-mio.py" in r.stdout, "file solo del progetto fuori ed elencato", r.stdout)
    controlla("LEGGIMI.md" not in testo, "LEGGIMI.md fuori dalla patch")
    controlla("vecchia.patch" not in testo, "patch vecchie e archivio fuori anche se citate", testo[:300])
    controlla("a metà" not in testo, "lavoro non salvato fuori dalla patch")
    # applicata sul kit installato ridà i file salvati uguali al byte
    a = subprocess.run(["git", "apply", os.path.join(p, nome)], cwd=copia_base, capture_output=True, text=True)
    controlla(a.returncode == 0, "si applica sul kit installato", a.stderr)
    for rel in (".claude/hooks/due.py", "tools/test-due.py", "docs/kit-progetto/REGOLE.md"):
        controlla(leggi(copia_base, rel) == git(p, "show", f"HEAD:{rel}").stdout, f"uguale al byte: {rel}")
    controlla(leggi(copia_base, ".claude/hooks/uno.py") == "print('uno, corretto')\n", "uguale al byte: uno.py")
    # C9: in un progetto col kit ritoccato in un file (es. settings.json) `git apply` salta tutto; `--3way` no
    k3 = os.path.join(d, "kit3")
    os.makedirs(k3)
    subprocess.run(f"git archive {git(p, 'log', '-1', '--format=%H', '--', 'docs/kit-progetto/INSTALLATO.txt').stdout.strip()}"
                   f" | tar -x -C '{k3}'", shell=True, cwd=p, check=True)
    git(k3, "init", "-q")
    git(k3, "add", "-A")
    git(k3, "commit", "-qm", "kit installato")
    scrivi(k3, "docs/kit-progetto/REGOLE.md", "# Regole · Kit 9\n- una\n- due\n")  # poi ritoccato lì, uguale
    git(k3, "commit", "-qam", "ritocco del progetto")
    semplice = subprocess.run(["git", "apply", "--check", os.path.join(p, nome)], cwd=k3, capture_output=True, text=True)
    tre = subprocess.run(["git", "apply", "--3way", os.path.join(p, nome)], cwd=k3, capture_output=True, text=True)
    controlla(semplice.returncode != 0 and tre.returncode == 0 and os.path.isfile(os.path.join(k3, "tools/test-attrezzo.py"))
              and leggi(k3, "tools/test-attrezzo.py") == "assert 'attrezzo'\n",
              "C9: kit ritoccato → git apply rifiuta, git apply --3way entra", semplice.stderr + tre.stderr)
    r = lancia(p, "--controlla")
    controlla(r.returncode == 0, "--controlla dopo la scrittura → 0", r.stdout)
    scrivi(p, ".claude/skills/a/SKILL.md", "---\nname: a\n---\nriga cambiata\n")
    git(p, "commit", "-qam", "altro")
    r = lancia(p, "--controlla")
    controlla(r.returncode == 1, "--controlla: patch vecchia → 1", r.stdout)

print(f"{ok_n} ok, {len(errori)} errori")
for e in errori:
    print("ERR ", e)
sys.exit(1 if errori else 0)
