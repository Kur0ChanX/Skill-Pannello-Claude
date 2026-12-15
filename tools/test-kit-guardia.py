#!/usr/bin/env python3
# Prova «la seconda guardia, nel plugin» (C10 C3). La guardia del kit: risponde come quella del progetto su tutti i suoi
# casi; gira anche dove il progetto ha la sua (per lei l'interruttore del lanciatore non vale); con due copie del kit
# nella stessa chat ne lavora una sola; in avaria lascia passare e lo dice alla chat, una volta per sessione.
# Uso: python3 -I tools/test-kit-guardia.py
import json, os, re, shutil, statistics, subprocess, sys, tempfile, time

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
KIT = os.path.join(RADICE, "kit")
BASE = tempfile.mkdtemp(prefix="test-kit-guardia-")
VIETATO = "rm -rf x"
SEGNALE = "echo SEGNALE-C3-seconda-guardia"      # un comando innocuo: lo nega solo la guardia finta della prova
FINTA = '''import json, sys
d = json.load(sys.stdin)
if "SEGNALE-C3" in str((d.get("tool_input") or {}).get("command", "")):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": "segnale di prova della seconda guardia"}}))
'''
ROTTA = "raise RuntimeError('guardia rotta per prova')\n"
SPARISCE = "import os, sys\nos.remove(__file__)\nsys.exit(2)\n"     # Python uscirebbe con 2 anche da solo, se non apre il file (E32)
CODICI, ULTIMO = [], [""]
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


# 1 · la voce di hooks.json: una sola, registrata come la guardia del progetto, ma senza negare per conto suo
with open(os.path.join(KIT, "hooks", "hooks.json"), encoding="utf-8") as f:
    VOCI = [(g.get("matcher"), h) for g in json.load(f)["hooks"].get("PreToolUse", []) for h in g.get("hooks", [])
            if h.get("command", "").rstrip().endswith(" guardia")]
controlla(len(VOCI) == 1, "hooks.json: una voce sola per la guardia, su PreToolUse", VOCI)
MATCHER, VOCE = VOCI[0]
COMANDO = VOCE["command"]
with open(os.path.join(RADICE, ".claude", "settings.json"), encoding="utf-8") as f:
    PRIMA = [(g.get("matcher"), h) for g in json.load(f)["hooks"]["PreToolUse"] for h in g.get("hooks", [])
             if "/hooks/guardia.py" in h.get("command", "")]
controlla(len(PRIMA) == 1 and PRIMA[0][0] == MATCHER, "stesso `matcher` della guardia del progetto: le arrivano gli stessi strumenti",
          (MATCHER, [m for m, _ in PRIMA]))
controlla(VOCE.get("timeout") == PRIMA[0][1].get("timeout"), "stesso tempo massimo", (VOCE.get("timeout"), PRIMA[0][1].get("timeout")))
controlla("onFailure" not in VOCE and "deny" not in COMANDO,
          "la voce non nega per conto suo: fuori tempo o rotta, la seconda guardia lascia passare (la prima è quella del progetto)", VOCE)


def evento(comando, sessione=None):
    d = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": comando}}
    if sessione:
        d["session_id"] = sessione
    return json.dumps(d).encode()


def lancia(kit, progetto, comando, sessione=None, voce=None):
    """La voce vera di hooks.json, lanciata come fa Claude Code → (codice, risposta): «deny», «ask», «passa» (niente
    scritto), «avviso» (solo un testo per la chat) oppure «?…» se l'uscita non è una risposta valida."""
    amb = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", "CLAUDE_PLUGIN_ROOT")}
    r = subprocess.run(voce or COMANDO, shell=True, input=evento(comando, sessione), capture_output=True, timeout=30,
                       env=dict(amb, CLAUDE_PROJECT_DIR=progetto, CLAUDE_PLUGIN_ROOT=kit), cwd=progetto)
    CODICI.append(r.returncode)
    ULTIMO[0] = testo = r.stdout.decode("utf-8", "replace").strip()
    if not testo:
        return r.returncode, "passa"
    try:
        h = json.loads(testo)["hookSpecificOutput"]
    except (ValueError, KeyError, TypeError):
        return r.returncode, "?" + testo[:120]
    return r.returncode, h.get("permissionDecision") or ("avviso" if h.get("additionalContext") else "?" + testo[:120])


def kit_finto(nome, guardia):
    """Una copia del kit in una cartella sua: il lanciatore vero e, come guardia, il testo dato (None = nessuna)."""
    k = os.path.join(BASE, nome)
    os.makedirs(os.path.join(k, "hooks"))
    shutil.copy(os.path.join(KIT, "hooks", "lancia.py"), os.path.join(k, "hooks", "lancia.py"))
    if guardia is not None:
        with open(os.path.join(k, "hooks", "guardia.py"), "w", encoding="utf-8") as f:
            f.write(guardia)
    return k


def progetto_finto(nome, git=True, guardia_sua=False):
    p = os.path.join(BASE, nome)
    os.makedirs(os.path.join(p, ".claude", "hooks"))
    if git:
        os.makedirs(os.path.join(p, ".git"))
    if guardia_sua:
        open(os.path.join(p, ".claude", "hooks", "guardia.py"), "w").close()
    return p


with open(os.path.join(KIT, "hooks", "guardia.py"), encoding="utf-8") as f:
    VERA = f.read()

# 2 · per la guardia l'interruttore non vale: gira anche nel progetto che ha la sua («Già deciso» 13)
CON = progetto_finto("con-la-sua", guardia_sua=True)
controlla(lancia(KIT, CON, VIETATO, "s1") == (0, "deny"), "progetto che ha la sua guardia: quella del kit gira lo stesso e nega il comando vietato", ULTIMO[0])
controlla(lancia(KIT, CON, "ls", "s1") == (0, "passa"), "… e lascia passare un comando normale", ULTIMO[0])
controlla(os.path.isfile(os.path.join(CON, ".git", "kit", "s1", "visto")), "… lasciando il segno «il kit è caricato»")

# 3 · risponde la guardia di QUEL kit, non quella del progetto: un kit con una guardia finta che nega solo il segnale.
#     È la forma della prova dal vivo (un comando-segnale che la guardia del kit nega e quella del progetto no)
K_SEGNALE = kit_finto("kit-segnale", FINTA)
controlla(lancia(K_SEGNALE, CON, SEGNALE, "s2") == (0, "deny"), "guardia del kit che nega solo il segnale: il segnale torna negato", ULTIMO[0])
controlla(lancia(K_SEGNALE, CON, VIETATO, "s2") == (0, "passa"), "… e risponde lei sola: il comando vietato, per lei, passa", ULTIMO[0])
controlla(lancia(KIT, CON, SEGNALE, "s3") == (0, "passa"), "il segnale è innocuo: per la guardia vera passa", ULTIMO[0])

# 4 · due copie del kit nella stessa chat (account e cartella personale): una guardia del kit sola (regola 2)
K_A, K_B = kit_finto("kit-a", VERA), kit_finto("kit-b", VERA)
DUE = progetto_finto("due-copie")
primo_b = lancia(K_B, DUE, VIETATO, "s4")       # arriva per prima: l'altra non ha ancora lasciato il segno
primo_a = lancia(K_A, DUE, VIETATO, "s4")
poi_b = lancia(K_B, DUE, VIETATO, "s4")
poi_a = lancia(K_A, DUE, VIETATO, "s4")
controlla(primo_b == (0, "deny"), "due copie: la prima chiamata in assoluto risponde (mai un comando senza guardia)", primo_b)
controlla(primo_a == (0, "deny") and poi_a == (0, "deny"), "due copie: lavora quella col percorso che viene prima", (primo_a, poi_a))
controlla(poi_b == (0, "passa"), "due copie: l'altra tace, niente gira due volte", poi_b)

# 5 · avaria: il comando PASSA (la prima guardia è quella del progetto) e la chat lo sa, una volta per sessione
K_SENZA = kit_finto("kit-senza", None)
P = progetto_finto("avaria")
uno = lancia(K_SENZA, P, VIETATO, "s5")
controlla(uno == (0, "avviso") and "seconda guardia" in ULTIMO[0] and "Mario" in ULTIMO[0] and "permissionDecision" not in ULTIMO[0],
          "guardia del kit assente: il comando passa e la chat riceve l'avviso", (uno, ULTIMO[0]))
controlla(json.loads(ULTIMO[0])["hookSpecificOutput"]["hookEventName"] == "PreToolUse", "l'avviso porta il nome dell'evento")
controlla(lancia(K_SENZA, P, VIETATO, "s5") == (0, "passa"), "… l'avviso una volta sola per sessione", ULTIMO[0])
controlla(lancia(K_SENZA, P, "ls", "s6") == (0, "avviso"), "… in un'altra sessione di nuovo", ULTIMO[0])
with open(os.path.join(P, ".git", "kit", "errori.txt"), encoding="utf-8") as f:
    scritto = f.read()
controlla(scritto.count("hook del kit non trovato") == 3, "… e ogni volta una riga in errori.txt", scritto)

K_ROTTA = kit_finto("kit-rotta", ROTTA)
uno = lancia(K_ROTTA, P, VIETATO, "s7")
controlla(uno == (0, "avviso") and "codice 1" in ULTIMO[0], "guardia del kit che si rompe: il comando passa e la chat riceve l'avviso", (uno, ULTIMO[0]))
controlla(lancia(K_ROTTA, P, VIETATO, "s7") == (1, "passa"), "… poi esce col suo errore (1: non blocca), senza negare e senza ripetere", ULTIMO[0])

K_SPARISCE = kit_finto("kit-sparisce", SPARISCE)
controlla(lancia(K_SPARISCE, P, VIETATO, "s8") == (0, "avviso"), "guardia che sparisce a metà (Python uscirebbe con 2, un blocco): passa e avvisa", ULTIMO[0])

SENZA_GIT = progetto_finto("senza-git", git=False)
controlla(lancia(K_SENZA, SENZA_GIT, VIETATO, "s9") == (0, "passa"), "avaria senza un posto per i segni: passa in silenzio (mai un avviso a ogni comando)", ULTIMO[0])
controlla(lancia(KIT, SENZA_GIT, VIETATO, "s9") == (0, "deny"), "… ma lì la guardia sana lavora lo stesso", ULTIMO[0])
controlla(lancia(KIT, P, VIETATO) == (0, "deny"), "evento senza `session_id`: la guardia sana lavora lo stesso", ULTIMO[0])

# l'avviso alla chat è solo della guardia: un altro hook del kit che manca resta un guasto in silenzio
controlla(lancia(K_SENZA, P, "ls", "s10", voce=COMANDO[:-len("guardia")] + "ora-futura") == (0, "passa"),
          "un altro hook che manca: guasto in silenzio, nessun avviso alla chat", ULTIMO[0])
controlla(2 not in CODICI, "in nessun caso la voce esce con 2 (per Claude Code sarebbe un blocco)", CODICI)

# 6 · tutti i casi della guardia del progetto, contro quella del kit lanciata dal suo lanciatore: stesse risposte
r = subprocess.run([sys.executable, "-I", os.path.join(QUI, "test-guardia.py")], capture_output=True, text=True, timeout=300,
                   env=dict(os.environ, GUARDIA_DEL_KIT=KIT), cwd=RADICE)
ultima = (r.stdout.strip().splitlines() or [""])[-1]
m = re.match(r"(\d+)/(\d+) prove della guardia verdi · guardia del kit, dal lanciatore$", ultima)
controlla(r.returncode == 0 and m and m.group(1) == m.group(2) and int(m.group(2)) >= 200,
          "tutti i casi della guardia, contro quella del kit: stesse risposte", (ultima or r.stderr[-300:]))
controlla(not os.path.exists(os.path.join(KIT, "hooks", "__pycache__")),
          "nel plugin non ci sono file compilati: cancella `kit/hooks/__pycache__` (lo lascia `py_compile`, o un import del kit senza `sys.dont_write_bytecode`)")


# 7 · quanto costa a ogni comando (si legge, non ha un tetto: le macchine non sono tutte uguali)
def mediana(voce, volte=15):
    tempi = []
    for _ in range(volte):
        inizio = time.perf_counter()
        lancia(KIT, RADICE, "ls", voce=voce)
        tempi.append((time.perf_counter() - inizio) * 1000)
    return statistics.median(tempi)


prima, seconda = mediana(PRIMA[0][1]["command"]), mediana(COMANDO)
shutil.rmtree(BASE, ignore_errors=True)
print(f"ok {ok_n} controlli · ERRORI: 0 · casi della guardia contro il kit: {m.group(2)} · "
      f"seconda guardia: {seconda:.0f} ms a comando (mediana di 15; la prima da sola {prima:.0f} ms)")
