#!/usr/bin/env python3
# Soglia del riassunto: il «come» della Compattazione Ynoy (regola 🔒 di REGOLE.md, skill `compattazione`).
# Nato il 21/12/2026 (C17 Q5) dalle sole parti del riassunto del vecchio hook della soglia. Argomento: nessuno = UserPromptSubmit · «tool» = PostToolUse · «compact» = SessionStart
# dopo un riassunto. Valori in .claude/riassunto.json (interruttore unico); senza il file valgono quelli del kit (VALORI).
# - Scrive «autoCompactWindow» (= «finestra») e «idleCompaction» in .claude/settings.local.json (solo in questo
#   contenitore, fuori da GitHub): la chat si riassume da sola a «riassunto_a» (300k). La finestra la calcola
#   finestra_per(): il programma parte a percentuale × (finestra − 20k), e la percentuale la mette il cloud
#   (CLAUDE_AUTOCOMPACT_PCT_OVERRIDE: 80 fino al 3/12, 92 il 22/12, e con 395000 fissi partiva a 345k). «da_fermo»
#   vero: anche dopo circa un'ora ferma sopra i 200k (chiave tolta); falso: spento («idleCompaction»: false). Chiavi che
#   mancano: aggiunte senza toccare le altre; file illeggibile: lasciato com'è (mai sovrascrivere a caso).
# - Due preavvisi («preavvisi», 200k e 270k), una volta per tratto: il file del lavoro sempre col punto esatto. Il primo
#   solo col riassunto da fermo acceso (può partire a ogni pausa lunga sopra i 200k).
# - Dopo il riassunto: T_DOPO (il ponte lo scrive ponte-riassunto.py).
# - Riassunto non partito oltre SOGLIA (la finestra si legge solo alla ripartenza della macchina): una riga, una volta per
#   tratto. La rete è il riassunto automatico di .claude/settings.json (autoCompactWindow 395000: a 300-345k),
#   quindi la chat continua; niente «/compact» a mano (B301, Mario 10/12).
# Mai dentro un aiutante (agent_id) né per le chiamate di una mod («toolu_plugin_», C560).
import json, os, sys

BASE = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
VALORI = {"riassunto_a": 300000, "da_fermo": True, "preavvisi": [200000, 270000]}
DI_SERIE = 395000  # la «finestra» scritta dal kit fino al 121 in .claude/riassunto.json: voleva dire 300k, si ricalcola


def finestra_per(token):
    """La finestra che fa partire il riassunto a `token`, con la percentuale che ha messo il cloud (kit-check.py, C570:
    il programma parte al minore fra percentuale × (finestra − 20k) e finestra − 33k)."""
    pct = os.environ.get("CLAUDE_AUTOCOMPACT_PCT_OVERRIDE", "").strip()
    pct = int(pct) if pct.isdigit() and 1 <= int(pct) <= 100 else 0
    f = max(token + 33000, token * 100 // pct + 20000 if pct else 0)
    return -(-f // 1000) * 1000


NOME = os.path.basename(__file__)  # preso qui: da Python 3.13 «__file__» non c'è più quando si scrive il guasto (C24-y)


def guasto(tipo, errore, _traccia):
    """Errore non previsto: resta scritto, lo mostra tools/controlli-rotti.py (B385). L'uscita resta quella di Python."""
    try:
        with open(os.path.join(os.environ["CLAUDE_PROJECT_DIR"], ".git", "hook-guasti.log"), "a", encoding="utf-8") as g:
            g.write(f"{NOME} · {tipo.__name__}: {errore}\n")
    except Exception:  # noqa: BLE001
        pass


sys.excepthook = guasto


def leggi_valori():
    try:
        with open(os.path.join(BASE, ".claude", "riassunto.json"), encoding="utf-8") as f:
            rj = json.load(f)
        return {**VALORI, **rj} if isinstance(rj, dict) else dict(VALORI)
    except (OSError, ValueError):
        return dict(VALORI)


V = leggi_valori()
try:
    A_MANO = int(V.get("finestra") or 0) if "finestra" in V else DI_SERIE
    RIASSUNTO_A = int(V.get("riassunto_a") or 0)
    FINESTRA = finestra_per(RIASSUNTO_A) if A_MANO == DI_SERIE else A_MANO  # un'altra finestra scelta a mano si rispetta
    if A_MANO != DI_SERIE:
        RIASSUNTO_A = FINESTRA - 33000
    PV = [int(x) for x in (V.get("preavvisi") or [])][:2]
except (TypeError, ValueError):
    FINESTRA, RIASSUNTO_A, PV = 0, 0, []
DA_FERMO = V.get("da_fermo") is True
SOGLIA = RIASSUNTO_A + 25000  # 25k dopo il riassunto atteso

T_DOPO = ("RIASSUNTO FATTO: si continua qui. Leggi il PONTE DEL RIASSUNTO qui accanto (parti A e B) e riprendi dal punto "
          "in cui eri. Se il ponte non c'è: python3 -I .claude/hooks/ponte-riassunto.py dopo --a-mano")
T_P1 = ("📝 {ctx}k (riassunto, 1° avviso): da ora, PRIMA di chiudere ogni turno: nel file del lavoro il punto esatto e il "
        "prossimo passo (2-3 righe), commit e push di quel file e dei pezzi finiti (il lavoro a metà lo salva la scorta). "
        "Nient'altro adesso.")
T_P2 = ("⏳ {ctx}k (riassunto, 2° avviso): fra circa {fra}k token la chat si riassume da sola. ADESSO, in poche righe: "
        "1) nel file del lavoro (docs/lavori-in-corso/…): le decisioni col perché non ancora scritte, anche quelle solo "
        "pensate; le conclusioni degli aiutanti non ancora su file; i vincoli d'ordine del prossimo passo («prima X, poi Y»); "
        "il punto esatto e il prossimo passo; aiutanti e comandi in sottofondo aperti e cosa aspetti da ognuno; 2) commit e "
        "push di quel file (solo lui: `git commit -m … -- <file>`) e dei pezzi finiti; un pezzo a metà resta alla scorta; "
        "3) niente aiutanti nuovi né lavori lunghi nuovi fino al riassunto. Poi continua.")
T_OLTRE = ("📝 {ctx}k: il riassunto non è ancora partito (la finestra si legge solo alla ripartenza della macchina). Continua "
           "qui: partirà da solo più avanti. ADESSO nel file del lavoro il punto esatto e il prossimo passo, commit e push; mai una "
           "chat nuova per continuare.")


def finestra_locale():
    try:
        p = os.path.join(BASE, ".claude", "settings.local.json")
        dati = {}
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                dati = json.load(f)
            if not isinstance(dati, dict):
                return
        prima = dict(dati)
        dati["autoCompactWindow"] = FINESTRA
        if DA_FERMO:
            if dati.get("idleCompaction") is False:
                dati.pop("idleCompaction")
        else:
            dati["idleCompaction"] = False
        if dati != prima:
            with open(p, "w", encoding="utf-8") as f:
                json.dump(dati, f, indent=2)
    except Exception:
        pass


def solo_qui():
    """Quel file è di questo computer: git non lo vede, anche dove il .gitignore del progetto non lo dice (C21)."""
    try:
        riga, p = ".claude/settings.local.json", os.path.join(BASE, ".git", "info", "exclude")
        if not os.path.isdir(os.path.join(BASE, ".git")):
            return
        prima = ""
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                prima = f.read()
        if riga not in prima.splitlines():
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "a", encoding="utf-8") as f:
                f.write(("\n" if prima and not prima.endswith("\n") else "") + riga + "\n")
    except Exception:
        pass


def misura(tp):
    """Contesto dell'ultima risposta; dopo un riassunto vale la misura di dopo (C575, 08/12: l'ultima misura nel
    registro resta quella di PRIMA finché Claude non risponde)."""
    if not tp or not os.path.exists(tp):
        return 0
    with open(tp, "rb") as f:
        f.seek(max(0, os.path.getsize(tp) - 2_000_000))
        righe = f.read().decode("utf-8", "ignore").splitlines()
    for riga in reversed(righe):
        try:
            v = json.loads(riga)
            u = (v.get("message") or {}).get("usage")
        except Exception:
            continue
        if v.get("subtype") == "compact_boundary":
            return int((v.get("compactMetadata") or {}).get("postTokens") or 0)
        if u:
            return sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    return 0


try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
evento = "SessionStart" if "compact" in sys.argv[1:] else "PostToolUse" if "tool" in sys.argv[1:] else "UserPromptSubmit"
if data.get("agent_id") and evento != "UserPromptSubmit":
    sys.exit(0)  # C575 A1: il riassunto o le chiamate di un aiutante non sono della chat
if evento == "PostToolUse" and str(data.get("tool_use_id") or "").startswith("toolu_plugin_"):
    sys.exit(0)  # C560: chiamata di una mod (pannello «Sessioni»), non del modello
if FINESTRA < 100000:
    sys.exit(0)
finestra_locale()
solo_qui()

sid = str(data.get("session_id") or "x").replace("/", "_")
cartella = os.path.join(os.path.expanduser("~"), ".claude", "soglia-riassunto")
os.makedirs(cartella, exist_ok=True)
stato = os.path.join(cartella, sid + ".json")
try:
    with open(stato) as f:
        st = json.load(f)
    st = st if isinstance(st, dict) else {}
except Exception:
    st = {}


def dici(testo, nuovo_stato):
    with open(stato, "w") as f:
        json.dump(nuovo_stato, f)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": evento, "additionalContext": testo}}, ensure_ascii=False))
    sys.exit(0)


if evento == "SessionStart":
    dici(T_DOPO, {})  # tratto nuovo: preavvisi e riga «oltre» ripartono
ctx = misura(data.get("transcript_path"))
if ctx >= SOGLIA:
    if not st.get("oltre"):
        dici(T_OLTRE.format(ctx=ctx // 1000), {**st, "oltre": 1, "p1": 1, "p2": 1})
    sys.exit(0)
if len(PV) == 2:
    if ctx >= PV[1] and not st.get("p2"):
        dici(T_P2.format(ctx=ctx // 1000, fra=max(5, round((RIASSUNTO_A - PV[1]) / 1000))), {**st, "p1": 1, "p2": 1})
    if PV[0] <= ctx < PV[1] and DA_FERMO and not st.get("p1"):
        dici(T_P1.format(ctx=ctx // 1000), {**st, "p1": 1})
sys.exit(0)
