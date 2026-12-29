#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/file-vecchi.py (ferma una volta chi lavora su un file o una copia vecchia, E319),
# su un progetto finto con il suo remoto. Uso: python3 -I tools/test-file-vecchi.py
import json, os, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "file-vecchi.py")  # acceso: ok di Mario 10/11 01:58 «ok controllo file vecchi»
ok_n = 0


def controlla(cond, nome):
    global ok_n
    if not cond:
        print("FALLITA:", nome)
        sys.exit(1)
    ok_n += 1


def hook(progetto, strumento, entrata, sessione="s1", grezzo=None):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=progetto)
    testo = grezzo if grezzo is not None else json.dumps(
        {"tool_name": strumento, "tool_input": entrata, "session_id": sessione})
    r = subprocess.run([sys.executable, "-I", HOOK], input=testo, capture_output=True, text=True, env=env,
                       cwd=progetto)
    controlla(r.returncode == 0, "uscita 0 sempre")
    if not r.stdout.strip():
        return ""
    dati = json.loads(r.stdout)["hookSpecificOutput"]
    controlla(dati["hookEventName"] == "PreToolUse", "formato PreToolUse")
    if "permissionDecision" not in dati:
        return "AVVISO " + dati["additionalContext"]
    controlla(dati["permissionDecision"] == "deny", "ferma con deny")
    return dati["permissionDecisionReason"]


def scrivi(cartella, relativo, testo="x\n"):
    p = os.path.join(cartella, relativo)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(testo)


def git(cartella, *argomenti):
    return subprocess.run(["git", "-C", cartella, *argomenti], check=True, capture_output=True,
                          text=True).stdout.strip()


def utente(cartella):
    git(cartella, "config", "user.email", "prova@example.com")
    git(cartella, "config", "user.name", "Prova")


base = tempfile.mkdtemp(dir="/tmp")
try:
    remoto = os.path.join(base, "remoto.git")
    git(base, "init", "-q", "--bare", "-b", "lavoro", remoto)
    prog = os.path.join(base, "progetto")
    git(base, "clone", "-q", remoto, prog)
    utente(prog)
    git(prog, "checkout", "-q", "-b", "lavoro")
    scrivi(prog, "app/src/ui/logo.js", "logo 1\n")
    scrivi(prog, "app/src/ui/intro.js", "intro 1\n")
    scrivi(prog, "app/src/altro.js", "altro 1\n")
    scrivi(prog, "docs/DA-FARE.md", "| C1 | voce |\n")
    scrivi(prog, ".claude/skills/pr/SKILL.md", "pr\n")
    scrivi(prog, ".claude/gemelli.txt",
           "# prova\napp/src/ui/logo.js | app/src/ui/intro.js   # logo\n"
           "docs/kit-progetto/skills/ <- .claude/skills/\ndocs/kit/P.md <- docs/P.md\n")
    git(prog, "add", "-A")
    git(prog, "commit", "-qm", "inizio")
    git(prog, "push", "-q", "-u", "origin", "lavoro")

    def edit(rel, sessione="s1"):
        return hook(prog, "Edit", {"file_path": os.path.join(prog, rel), "old_string": "a", "new_string": "b"},
                    sessione)

    # Casi 2 e 3 (Kit 148): si guardano al salvataggio, da cui passano i file cambiati con qualunque strumento. Prima solo Edit e Write
    def salva(messaggio, *cambi, comando="git add -A && git commit -qm x"):
        for rel, testo in cambi:
            scrivi(prog, rel, testo)
        if cambi:
            git(prog, "add", "-A")
            git(prog, "commit", "-qm", messaggio)
        r = subprocess.run([sys.executable, "-I", HOOK, "dopo"], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": comando}}),
                           capture_output=True, text=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=prog), cwd=prog)
        controlla(r.returncode == 0, "dopo il commit: uscita 0 sempre")
        d = json.loads(r.stdout)["hookSpecificOutput"] if r.stdout.strip() else {}
        controlla(not d or d["hookEventName"] == "PostToolUse", "dopo il commit: avviso, mai un blocco")
        return d.get("additionalContext", "")

    LOGO, INTRO = "app/src/ui/logo.js", "app/src/ui/intro.js"
    m = salva("logo nuovo", (LOGO, "logo 2\n"))
    controlla("Gemelli" in m and INTRO in m and "git log" in m, "gemelli: cambiato uno solo → col nome dell'altro e le sue correzioni")
    controlla(salva("tutti e due", (LOGO, "logo 3\n"), (INTRO, "intro 3\n")) == "", "gemelli: cambiati tutti → zitto")
    controlla(salva("intro da solo", (INTRO, "intro 4\n")) != "", "gemelli: la volta dopo si rivede (una chat dura settimane)")
    controlla(salva("logo nuovo\n\ngemelli: l'intro resta com'è, lo vuole Mario", (LOGO, "logo 4\n")) == "", "gemelli: il perché è scritto nel commit → zitto")
    controlla(salva("altro file", ("app/src/altro.js", "altro 1b\n")) == "", "file senza gemelli: zitto")
    controlla(edit(LOGO) == "" and edit(INTRO) == "", "gemelli: aprire il primo dei due non ferma più")
    m = salva("copia a mano", ("docs/kit-progetto/skills/pr/SKILL.md", "pr a mano\n"))
    controlla("Copia generata" in m and ".claude/skills/pr/SKILL.md" in m, "copia generata cambiata senza la fonte: dice la fonte vera")
    controlla("docs/P.md" in salva("copia singola", ("docs/kit/P.md", "x\n")), "copia generata, file singolo: dice la fonte")
    controlla(salva("fonte e copia", (".claude/skills/pr/SKILL.md", "pr 2\n"), ("docs/kit-progetto/skills/pr/SKILL.md", "pr 2\n")) == "", "fonte e copia insieme: zitto")
    controlla(salva("", comando="git status") == "", "comando che non salva: zitto")
    scrivi(prog, LOGO, "logo 5\n")
    git(prog, "add", "-A")
    subprocess.run(["git", "-C", prog, "commit", "-qm", "vecchio"], check=True, env=dict(os.environ, GIT_COMMITTER_DATE="2026-01-01T10:00:00+0000"))
    controlla(salva("") == "", "commit non riuscito: l'ultimo è vecchio, già guardato: zitto")
    git(prog, "push", "-q")

    # Caso 1, ramo indietro: un'altra chat cambia altro.js sul remoto; il fetch lo porta, il merge no.
    altra = os.path.join(base, "altra")
    git(base, "clone", "-q", "-b", "lavoro", remoto, altra)
    utente(altra)
    scrivi(altra, "app/src/altro.js", "altro 2\n")
    scrivi(altra, "docs/DA-FARE.md", "| C1 | voce cambiata |\n")
    git(altra, "commit", "-qam", "altra chat")
    git(altra, "push", "-q")
    controlla(edit("app/src/altro.js") == "", "prima del fetch il remoto non si vede: passa")
    git(prog, "fetch", "-q")
    m = edit("app/src/altro.js")
    controlla("File vecchio" in m and "merge --ff-only" in m, "ramo indietro sul file: fermato col merge")
    controlla(edit("app/src/altro.js") == "", "ramo indietro: secondo tentativo passa")
    controlla(edit("app/src/ui/intro.js", "s3").count("🕰️") == 0, "file non cambiato sul remoto: niente ramo")
    git(prog, "merge", "-q", "--ff-only", "origin/lavoro")
    controlla(edit("app/src/altro.js", "s4") == "", "dopo il merge passa")

    vecchio = git(prog, "rev-parse", "HEAD~1")  # per il caso 4
    # File rinominato dall'altra chat (RVC, 29/12): col riconoscimento dei nomi git dice solo il nome nuovo, e chi lavora sul vecchio non lo sa.
    scrivi(prog, "app/src/nome-di-prima.js", "".join(f"riga {n}\n" for n in range(40)))
    git(prog, "add", "-A")
    git(prog, "commit", "-qm", "file da rinominare")
    git(prog, "push", "-q")
    git(altra, "pull", "-q", "--ff-only")
    git(altra, "mv", "app/src/nome-di-prima.js", "app/src/nome-nuovo.js")
    git(altra, "commit", "-qm", "rinominato")
    git(altra, "push", "-q")
    git(prog, "fetch", "-q")
    controlla("File vecchio" in edit("app/src/nome-di-prima.js", "s6"), "file rinominato sul remoto: chi tocca il nome di prima è avvisato")
    git(prog, "merge", "-q", "--ff-only", "origin/lavoro")
    col_nome = os.path.join(base, "k4", "rinominati")
    git(prog, "worktree", "add", "-q", "--detach", col_nome, "HEAD~1")
    m = hook(prog, "Bash", {"command": f"ls {col_nome}/app/src"}, "s6")
    controlla("nome-di-prima.js" in m and "nome-nuovo.js" in m, "copia vecchia con un file rinominato: dice tutti e due i nomi")
    git(prog, "worktree", "remove", "--force", col_nome)

    # Caso 4, copia vecchia fuori dal progetto: worktree a un commit vecchio.
    copia = os.path.join(base, "k4", "copia")
    git(prog, "worktree", "add", "-q", "--detach", copia, vecchio)
    m = hook(prog, "Bash", {"command": f"cd {copia} && node f.cjs uscita"})
    controlla(m.startswith("AVVISO") and "Copia vecchia" in m and "app/src/altro.js" in m, "C19: worktree vecchio: avviso coi file diversi, il comando passa")
    controlla("rifai lo stesso comando" not in m, "C19: l'avviso non chiede di rifare il comando")
    controlla("docs/DA-FARE.md" not in m, "worktree vecchio: docs/ non conta")
    controlla(hook(prog, "Bash", {"command": f"ls {copia}/app"}) == "", "worktree vecchio: secondo tentativo passa")
    prima = os.path.join(base, "k4", "prima")
    git(prog, "worktree", "add", "-q", "--detach", prima, vecchio)
    controlla(hook(prog, "Bash", {"command": f"ls {prima}/app/src"}) == "", "cartella «prima»: il vecchio voluto passa")
    nuovo = os.path.join(base, "nuova")
    git(prog, "worktree", "add", "-q", "--detach", nuovo, "HEAD")
    controlla(hook(prog, "Bash", {"command": f"ls {nuovo}/app/src"}) == "", "worktree al commit di adesso: passa")
    m = hook(prog, "Edit", {"file_path": os.path.join(copia, "app/src/ui/logo.js")}, "s5")
    controlla(m.startswith("AVVISO") and "Copia vecchia" in m, "Edit dentro un worktree vecchio: avviso (all'unione lo ferma git)")
    # C19 (22/12): contatori, proposte e la scheda della casa cambiano a ogni giro: non rendono vecchia una copia
    fermo = os.path.join(base, "ferma")
    git(prog, "worktree", "add", "-q", "--detach", fermo, "HEAD")
    for nome in (".claude/riassunti/Casa.json", "proposte/in-attesa/x.md", "casa/pubblicata.json"):
        scrivi(prog, nome)
    git(prog, "add", "-A"); git(prog, "commit", "-q", "-m", "contatori")
    controlla(hook(prog, "Bash", {"command": f"ls {fermo}/app"}) == "", "C19: cambiati solo contatori e proposte: zitto")

    # Caso 4, copia semplice (cp -r): diversa → fermata; uguale → passa; cambia il progetto → fermata di nuovo.
    semplice = os.path.join(base, "semplice")
    shutil.copytree(os.path.join(prog, "app"), os.path.join(semplice, "app"))
    controlla(hook(prog, "Bash", {"command": f"node {semplice}/app/x.cjs"}) == "", "copia uguale al progetto: passa")
    scrivi(prog, "app/src/ui/logo.js", "logo 2 corretto\n")
    m = hook(prog, "Bash", {"command": f"node {semplice}/app/x.cjs"})
    controlla(not m.startswith("AVVISO") and "Copia vecchia" in m and "app/src/ui/logo.js" in m, "progetto corretto dopo la copia senza git: fermato")
    controlla(hook(prog, "Bash", {"command": f"node {semplice}/app/x.cjs"}) == "", "copia semplice: secondo passa")
    scrivi(prog, "app/src/altro.js", "altro 3\n")
    controlla(hook(prog, "Bash", {"command": f"node {semplice}/app/x.cjs"}) != "", "altra correzione: fermato di nuovo")

    # Bash senza percorsi in /tmp, percorsi senza copie, entrate rotte: silenzio.
    controlla(hook(prog, "Bash", {"command": "git status && npm run build"}) == "", "Bash normale: passa")
    controlla(hook(prog, "Bash", {"command": f"ls {base}/vuota/foto.png"}) == "", "cartella senza copia: passa")
    controlla(hook(prog, "Read", {"file_path": os.path.join(prog, "app/src/ui/logo.js")}) == "", "Read: passa")
    controlla(hook(prog, "Bash", {}, grezzo="non json") == "", "entrata rotta: silenzio")
    controlla(hook(prog, "Edit", {}) == "", "Edit senza percorso: silenzio")
finally:
    shutil.rmtree(base, ignore_errors=True)

print(f"test-file-vecchi: {ok_n} controlli verdi")
