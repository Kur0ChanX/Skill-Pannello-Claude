#!/usr/bin/env python3
# Prova della sentinella «kit non caricato» (C10 C5): al primo messaggio di una sessione, se il progetto ha tolto degli hook
# perché li porta il kit (`.claude/kit-plugin.json` › `dal_plugin`) e il kit non ha lasciato il suo segno, lo dice alla chat.
# Uso: python3 -I tools/test-kit-sentinella.py
import json, os, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(os.path.dirname(QUI), ".claude", "hooks", "kit-sentinella.py")
CART = tempfile.mkdtemp(prefix="test-kit-sentinella-")
TRE = ["ora-futura", "lingua-check", "foto-check"]
ATTESO = ("⚠️ ATTENZIONE: il kit non è caricato in questa chat: mancano 3 regole automatiche (ora-futura, lingua-check, foto-check). "
          "Dillo a Mario nella prima riga. Per rimetterle subito: `git log --oneline -1 -- .claude/kit-plugin.json` dà il commit "
          "da annullare con `git revert`.")
ZITTO = (0, "", b"")
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def progetto(nome, elenco=None, grezzo=None, git=True):
    p = os.path.join(CART, nome)
    os.makedirs(os.path.join(p, ".claude"))
    if git:
        os.makedirs(os.path.join(p, ".git"))
    if elenco is not None or grezzo is not None:
        with open(os.path.join(p, ".claude", "kit-plugin.json"), "w", encoding="utf-8") as f:
            f.write(grezzo if grezzo is not None else json.dumps({"dal_plugin": elenco}))
    return p


def segno(p, cartella, nome="visto"):
    os.makedirs(os.path.join(p, ".git", "kit", cartella), exist_ok=True)
    open(os.path.join(p, ".git", "kit", cartella, nome), "a").close()


def lancia(p, sid="s1", grezzo=None):
    evento = {"hook_event_name": "UserPromptSubmit", "prompt": "ciao", "cwd": p}
    if sid is not None:
        evento["session_id"] = sid
    r = subprocess.run([sys.executable, "-I", HOOK], input=grezzo if grezzo is not None else json.dumps(evento).encode(),
                       capture_output=True, timeout=30, env=dict(os.environ, CLAUDE_PROJECT_DIR=p), cwd=p)
    testo = ""
    if r.stdout.strip():
        uscita = json.loads(r.stdout)["hookSpecificOutput"]
        controlla(uscita["hookEventName"] == "UserPromptSubmit", "l'avviso è per l'evento giusto", uscita)
        testo = uscita["additionalContext"]
    return r.returncode, testo, r.stderr


def fuori_da_git(p):
    return sorted(os.path.join(c, n) for c, _, file in os.walk(p) if os.sep + ".git" not in c for n in file)


controlla(os.path.isfile(HOOK), "la sentinella c'è", HOOK)
# 1 · elenco vuoto → silenzio, e nessun segno lasciato (niente da guardare)
P1 = progetto("p1", [])
controlla(lancia(P1) == ZITTO and not os.path.exists(os.path.join(P1, ".git", "kit")), "elenco vuoto → silenzio, nessun segno", lancia(P1))
# 2 · elenco pieno e segno del kit presente → silenzio
P2 = progetto("p2", TRE)
segno(P2, "s1")
controlla(lancia(P2) == ZITTO, "elenco pieno e kit caricato → silenzio", lancia(P2))
# 3 · elenco pieno e segno assente → l'avviso, parola per parola · 4 · secondo messaggio della stessa sessione → silenzio
P3 = progetto("p3", TRE)
prima = fuori_da_git(P3)
r = lancia(P3)
controlla(r == (0, ATTESO, b""), "elenco pieno e kit non caricato → l'avviso, parola per parola", r)
controlla(lancia(P3) == ZITTO, "secondo messaggio della stessa sessione → silenzio", lancia(P3))
controlla(lancia(P3, "s2")[1] == ATTESO, "un'altra sessione nello stesso progetto → il suo avviso")
controlla(fuori_da_git(P3) == prima, "non scrive mai in un file del repo (solo sotto .git/kit)", fuori_da_git(P3))
# 5 · file assente o rotto → silenzio, uscita 0
controlla(lancia(progetto("p5")) == ZITTO, "kit-plugin.json assente → silenzio")
for i, rotto in enumerate(("{", "[]", '{"dal_plugin": "ora-futura"}', '{"altro": 1}', "")):
    controlla(lancia(progetto(f"p5-{i}", grezzo=rotto)) == ZITTO, f"kit-plugin.json rotto ({rotto!r}) → silenzio")
# In più: i casi dove non si può sapere restano in silenzio (mai un falso allarme a ogni chat)
controlla(lancia(progetto("p6", TRE, git=False)) == ZITTO, "progetto senza cartella .git (il kit non lascia segni) → silenzio")
controlla(lancia(progetto("p7", TRE), sid=None) == ZITTO, "evento senza session_id → silenzio")
controlla(lancia(progetto("p8", TRE), grezzo=b"non json") == ZITTO and lancia(progetto("p9", TRE), grezzo=b"") == ZITTO, "evento rotto o vuoto → silenzio")
# In più: il nome della sessione passa dalla stessa regola del lanciatore, i nomi con «.py» valgono lo stesso, uno solo al singolare
P10 = progetto("p10", TRE)
segno(P10, "a_b_c")
controlla(lancia(P10, "a/b c") == ZITTO, "session_id con caratteri strani → stesso segno del lanciatore (a_b_c)", lancia(P10, "a/b c"))
r = lancia(progetto("p11", ["foto-check.py", 7, ""]))
controlla("manca 1 regola automatica (foto-check). Dillo" in r[1], "un nome solo, scritto con «.py» → singolare, senza «.py»", r)
shutil.rmtree(CART, ignore_errors=True)
print(f"ok {ok_n} controlli · ERRORI: 0")
