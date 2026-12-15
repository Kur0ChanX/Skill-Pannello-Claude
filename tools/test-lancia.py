#!/usr/bin/env python3
# Prova di kit/hooks/lancia.py (C10 C1): il lanciatore comune degli hook del plugin «kit».
# Progetto finto e kit finti in una cartella temporanea; hook finti che lasciano un file-spia accanto alla loro cartella.
# Uso: python3 -I tools/test-lancia.py
import hashlib, json, os, shutil, statistics, subprocess, sys, tempfile, time

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
KIT = os.path.join(RADICE, "kit")
LANCIA = os.path.join(KIT, "hooks", "lancia.py")
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


controlla(os.path.isfile(LANCIA), "kit/hooks/lancia.py c'è")

# L'hook-spia: segna argomenti e stdin (lunghezza e impronta dei byte), scrive su uscita ed errori, esce col codice 2.
SPIA = '''import hashlib, json, os, sys
dati = sys.stdin.buffer.read()
qui = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(qui, "spia.jsonl"), "a", encoding="utf-8") as f:
    f.write(json.dumps({"argv": sys.argv[1:], "lunghezza": len(dati), "impronta": hashlib.sha256(dati).hexdigest()}) + "\\n")
sys.stdout.write("fuori\\n")
sys.stderr.write("errore\\n")
sys.exit(2)
'''
CART = tempfile.mkdtemp(prefix="test-lancia-")


def progetto(nome, git=True):
    p = os.path.join(CART, nome)
    os.makedirs(os.path.join(p, ".claude", "hooks"))
    if git:
        os.makedirs(os.path.join(p, ".git"))
    return p


def kit(nome, hook=("spia",), testo=SPIA):
    k = os.path.join(CART, nome)
    os.makedirs(os.path.join(k, "hooks"))
    shutil.copy(LANCIA, os.path.join(k, "hooks", "lancia.py"))        # una copia vera del kit ha il suo lanciatore
    for h in hook:
        with open(os.path.join(k, "hooks", h + ".py"), "w", encoding="utf-8") as f:
            f.write(testo)
    return k


def lancia(proj, radice, argomenti, dati, lanciatore=LANCIA, cwd=None):
    amb = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", "CLAUDE_PLUGIN_ROOT")}
    if proj:
        amb["CLAUDE_PROJECT_DIR"] = proj
    if radice:
        amb["CLAUDE_PLUGIN_ROOT"] = radice
    r = subprocess.run([sys.executable, "-I", lanciatore, *argomenti], input=dati, capture_output=True, timeout=30, env=amb, cwd=cwd)
    return r.returncode, r.stdout, r.stderr


def spie(radice):
    f = os.path.join(radice, "spia.jsonl")
    if not os.path.isfile(f):
        return []
    with open(f, encoding="utf-8") as fh:
        return [json.loads(x) for x in fh]


giri = lambda radice: len(spie(radice))
evento = lambda sid="s1", **altro: json.dumps(dict({"session_id": sid, "hook_event_name": "PreToolUse"}, **altro),
                                              ensure_ascii=False).encode("utf-8")
zitto = (0, b"", b"")
della_sessione = lambda proj, sid, *pezzi: os.path.join(proj, ".git", "kit", sid, *pezzi)

# caso 1 · la copia del progetto c'è → l'hook del kit NON gira (è l'interruttore)
P1, K1 = progetto("p1"), kit("k1")
open(os.path.join(P1, ".claude", "hooks", "spia.py"), "w").close()
r = lancia(P1, K1, ["spia"], evento())
controlla(r == zitto and not spie(K1), "caso 1: copia nel progetto presente → l'hook del kit non gira, uscita 0 in silenzio", r)
controlla(os.path.isfile(della_sessione(P1, "s1", "visto")) and not os.path.exists(della_sessione(P1, "s1", "copie")),
          "caso 1: il segno «visto» nasce lo stesso (regola 0), nessun segno di copia (la regola 2 viene dopo)")

# caso 2 · copia assente → gira, e stdin, uscita, errori e codice 2 tornano uguali (300 KB: più del tubo da 64 KB)
P2, K2 = progetto("p2"), kit("k2")
grande = evento(tool_input={"content": "è€ " + "x" * 300000})
r = lancia(P2, K2, ["spia"], grande)
s = spie(K2)
controlla(r == (2, b"fuori\n", b"errore\n"), "caso 2: copia assente → gira; uscita, errori e codice 2 tornano uguali", r)
controlla(len(s) == 1 and s[0]["lunghezza"] == len(grande) and s[0]["impronta"] == hashlib.sha256(grande).hexdigest(),
          "caso 2: lo stesso stdin, byte per byte", s)

# caso 3 · due radici del kit nella stessa sessione: B chiama per prima e gira; A chiama e gira; da lì B tace sempre
P3, KA, KB = progetto("p3"), kit("ka"), kit("kb")
lancia(P3, KB, ["spia"], evento())
controlla(giri(KB) == 1, "caso 3: B chiama per prima e gira")
lancia(P3, KA, ["spia"], evento())
controlla(giri(KA) == 1, "caso 3: A chiama e gira")
for _ in range(3):
    r = lancia(P3, KB, ["spia"], evento())
controlla(giri(KB) == 1 and r == zitto, "caso 3: da lì B tace sempre", (giri(KB), r))
lancia(P3, KA, ["spia"], evento())
controlla(giri(KA) == 2, "caso 3: A continua a girare")
copie = della_sessione(P3, "s1", "copie")
segni = {open(os.path.join(copie, n), encoding="utf-8").read(): os.path.join(copie, n) for n in os.listdir(copie)}
controlla(set(segni) == {KA, KB}, "caso 3: un segno per copia, dentro il percorso del kit", sorted(segni))

# caso 4 · sessione diversa → conto separato
r = lancia(P3, KB, ["spia"], evento("s2"))
controlla(giri(KB) == 2 and r[0] == 2, "caso 4: sessione diversa → conto separato (B gira di nuovo)", r)


# In più (oltre il piano): un segno vale finché quella copia chiama ancora. Una copia sparita non spegne le altre.
def invecchia(percorso, secondi):
    t = time.time() - secondi
    os.utime(percorso, (t, t))


invecchia(segni[KA], 1000)      # A non chiama più da 1000 secondi
invecchia(segni[KB], 100)       # B ha chiamato dopo: 900 secondi senza A
lancia(P3, KB, ["spia"], evento())
controlla(giri(KB) == 3, "copia A che non chiama più → B riprende a girare")
invecchia(segni[KA], 5000)      # pausa lunga della chat: i due segni invecchiano insieme
invecchia(segni[KB], 5000)
r = lancia(P3, KB, ["spia"], evento())
controlla(giri(KB) == 3 and r == zitto, "pausa lunga, segni vecchi uguali → A è ancora viva, B tace", (giri(KB), r))
lancia(P3, KA, ["spia"], evento())
controlla(giri(KA) == 3, "pausa lunga → A gira")
PX, KC, KD = progetto("px"), kit("kc"), kit("kd")
lancia(PX, KD, ["spia"], evento())
lancia(PX, KC, ["spia"], evento())
shutil.rmtree(KC)               # la copia C viene tolta dal disco a metà sessione
lancia(PX, KD, ["spia"], evento())
controlla(giri(KD) == 2, "copia C tolta dal disco → D gira subito")

# caso 5 · progetto senza .git → gira (e la cartella .git non nasce); .git che è un file (worktree) → gira
P5, K5 = progetto("p5", git=False), kit("k5")
r = lancia(P5, K5, ["spia"], evento())
controlla(r[0] == 2 and giri(K5) == 1 and not os.path.exists(os.path.join(P5, ".git")), "caso 5: progetto senza .git → gira, e .git non nasce", r)
P5b = progetto("p5b", git=False)
with open(os.path.join(P5b, ".git"), "w") as f:
    f.write("gitdir: /altrove\n")
r = lancia(P5b, K5, ["spia"], evento())
controlla(r[0] == 2 and giri(K5) == 2, "caso 5: .git che è un file → gira", r)
P5c = progetto("p5c")
open(os.path.join(P5c, ".git", "kit"), "w").close()                 # .git/kit non si può usare come cartella
r = lancia(P5c, K5, ["spia"], evento())
controlla(r[0] == 2 and giri(K5) == 3, "caso 5: cartella dei segni non scrivibile → gira", r)

# caso 6 · hook del kit che manca → uscita 0 e riga in errori.txt
P6, K6 = progetto("p6"), kit("k6")
r = lancia(P6, K6, ["non-c-e"], evento())
ERR6 = os.path.join(P6, ".git", "kit", "errori.txt")
leggi = lambda f: open(f, encoding="utf-8").read() if os.path.isfile(f) else ""
controlla(r == zitto and "non-c-e" in leggi(ERR6) and leggi(ERR6).count("\n") == 1, "caso 6: hook del kit che manca → uscita 0 e una riga in errori.txt", (r, leggi(ERR6)))
controlla(not os.path.exists(della_sessione(P6, "s1", "copie")), "caso 6: chi non ha l'hook non lascia il segno di copia")

# caso 7 · gli argomenti dopo il nome arrivano all'hook
r = lancia(P2, K2, ["spia", "--prova", "due parole"], evento())
controlla(r[0] == 2 and spie(K2)[-1]["argv"] == ["--prova", "due parole"], "caso 7: gli argomenti dopo il nome arrivano all'hook", spie(K2)[-1])

# caso 8 · `lancia.py segno` → nasce «visto», nient'altro gira (nemmeno un hook che si chiama «segno»)
P8, K8 = progetto("p8"), kit("k8", hook=("spia", "segno"))
r = lancia(P8, K8, ["segno"], evento("s8"))
controlla(r == zitto and os.listdir(della_sessione(P8, "s8")) == ["visto"] and os.path.getsize(della_sessione(P8, "s8", "visto")) == 0
          and not spie(K8), "caso 8: `lancia.py segno` → nasce «visto» vuoto, nient'altro gira", (r, spie(K8)))
r = lancia(P8, K8, ["segno"], evento("s8"))
controlla(r == zitto and os.listdir(della_sessione(P8, "s8")) == ["visto"], "caso 8: `segno` due volte → niente di nuovo", r)

# In più: dati strani non fermano niente e non escono dalla cartella dei segni
P9, K9 = progetto("p9"), kit("k9")
r = lancia(P9, K9, ["spia"], b"non sono json")
controlla(r[0] == 2 and giri(K9) == 1 and not os.path.exists(os.path.join(P9, ".git", "kit")), "stdin che non è JSON → gira, senza segni", r)
r = lancia(P9, K9, ["spia"], b"")
controlla(r[0] == 2 and giri(K9) == 2, "stdin vuoto → gira", r)
r = lancia(P9, K9, ["spia"], evento("../../fuori/x"))
controlla(r[0] == 2 and not os.path.exists(os.path.join(CART, "fuori")) and not os.path.exists(os.path.join(P9, "fuori"))
          and not os.path.exists(os.path.join(P9, ".git", "fuori"))
          and all(n == "errori.txt" or os.path.isdir(os.path.join(P9, ".git", "kit", n)) for n in os.listdir(os.path.join(P9, ".git", "kit"))),
          "session_id con «../» → nessun file fuori da .git/kit", os.listdir(os.path.join(P9, ".git")))
for nome_strano in ("../spia", "hooks/spia", "", "spia;ls"):
    prima = giri(K6)
    r = lancia(P6, K6, [nome_strano] if nome_strano else [], evento())
    controlla(r == zitto and giri(K6) == prima, f"nome «{nome_strano}» non valido → uscita 0, niente gira", r)
controlla(leggi(ERR6).count("\n") == 5, "ogni guasto lascia la sua riga in errori.txt", leggi(ERR6))
r = lancia(P2, K2, ["spia.py"], evento())
controlla(r[0] == 2, "il nome con «.py» in fondo vale lo stesso", r)

# In più: senza CLAUDE_PLUGIN_ROOT la radice del kit è la cartella sopra il lanciatore; senza CLAUDE_PROJECT_DIR il progetto è la cartella corrente
P10, K10 = progetto("p10"), kit("k10")
r = lancia(None, None, ["spia"], evento("s10"), lanciatore=os.path.join(K10, "hooks", "lancia.py"), cwd=P10)
controlla(r[0] == 2 and giri(K10) == 1 and os.path.isfile(della_sessione(P10, "s10", "visto")),
          "senza le due variabili: kit = cartella sopra il lanciatore, progetto = cartella corrente", r)

# In più: un hook che si rompe torna com'è (codice 1 e traccia negli errori); un guasto del lanciatore no
K11 = kit("k11", hook=("rotto",), testo="raise RuntimeError('rotto apposta')\n")
r = lancia(P10, K11, ["rotto"], evento("s11"))
controlla(r[0] == 1 and b"rotto apposta" in r[2], "hook che si rompe → il suo codice 1 e la sua traccia tornano uguali", r)

# In più (E32): Python esce con 2 anche quando non riesce ad aprire il file dell'hook, e per Claude Code 2 è un blocco.
# Un hook sparito fra il controllo e il lancio non è una regola che blocca: guasto, uscita 0, riga in errori.txt
K12 = kit("k12", hook=("sparisce",), testo="import os, sys\nos.remove(os.path.abspath(__file__))\nsys.exit(2)\n")
r = lancia(P10, K12, ["sparisce"], evento("s12"))
ERR10 = os.path.join(P10, ".git", "kit", "errori.txt")
controlla(r[0] == 0 and os.path.isfile(ERR10) and "non leggibile" in leggi(ERR10), "codice 2 da un hook che non c'è più → guasto, uscita 0", r)

# I file del plugin
with open(os.path.join(KIT, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
    PJ = json.load(f)
controlla(PJ == {"name": "kit", "description": "Kit Ynoy: regole automatiche, skill e aiutanti uguali in tutti i progetti"},
          "plugin.json: nome, descrizione, niente `version`", PJ)
with open(os.path.join(KIT, "hooks", "hooks.json"), encoding="utf-8") as f:
    HJ = json.load(f)
avvio = [h["command"] for voce in HJ["hooks"].get("SessionStart", []) for h in voce.get("hooks", []) if h.get("type") == "command"]
controlla(len(avvio) == 1 and avvio[0].endswith('python3 -I "$f" segno') and '"${CLAUDE_PLUGIN_ROOT}/hooks/lancia.py"' in avvio[0],
          "hooks.json: all'avvio della chat una voce sola, `lancia.py segno`", avvio)
# il comando di hooks.json, lanciato come lo lancia la shell, con uno spazio nel percorso del kit: sia con la variabile
# d'ambiente sia col percorso già scritto al posto di ${CLAUDE_PLUGIN_ROOT}
KS = kit("kit con spazio")
for giro, comando in (("variabile", avvio[0]), ("testo", avvio[0].replace("${CLAUDE_PLUGIN_ROOT}", KS))):
    PS = progetto("ps-" + giro)
    amb = dict(os.environ, CLAUDE_PROJECT_DIR=PS, CLAUDE_PLUGIN_ROOT=KS)
    rs = subprocess.run(comando, shell=True, input=evento("s-" + giro), capture_output=True, timeout=30, env=amb)
    controlla(rs.returncode == 0 and rs.stdout == b"" and os.path.isfile(della_sessione(PS, "s-" + giro, "visto")),
              f"il comando di hooks.json regge uno spazio nel percorso ({giro})", (rs.returncode, rs.stderr[-300:]))

# Tempo aggiunto dal lanciatore (mediana): lo stesso hook muto, lanciato da solo e dal lanciatore
KT = kit("kt", hook=("muto",), testo="import sys\nsys.stdin.buffer.read()\n")
PT = progetto("pt")
amb = dict(os.environ, CLAUDE_PROJECT_DIR=PT, CLAUDE_PLUGIN_ROOT=KT)


def durata(comando):
    t = time.perf_counter()
    subprocess.run(comando, input=evento("st"), capture_output=True, env=amb, timeout=30)
    return (time.perf_counter() - t) * 1000


soli, col = [], []
for _ in range(15):
    soli.append(durata([sys.executable, "-I", os.path.join(KT, "hooks", "muto.py")]))
    col.append(durata([sys.executable, "-I", LANCIA, "muto"]))
aggiunto = statistics.median(col) - statistics.median(soli)
controlla(aggiunto < 400, "il lanciatore aggiunge meno di 400 millisecondi (atteso: sotto 80)", aggiunto)
shutil.rmtree(CART, ignore_errors=True)
print(f"ok {ok_n} controlli · ERRORI: 0 · tempo aggiunto dal lanciatore: {aggiunto:.0f} ms (mediana di 15; hook da solo {statistics.median(soli):.0f} ms)")
