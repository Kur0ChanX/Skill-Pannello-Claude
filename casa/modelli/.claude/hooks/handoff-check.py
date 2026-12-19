#!/usr/bin/env python3
# Protocollo di handoff di CLAUDE.md. Scatta con il contesto oltre SOGLIA_TOKENS
# (350k per tutte le catene dal C469 C1, Mario 09/11 «vai come consiglio»: token neutri, −40 % di passaggi, quiz 10/10 a 350k;
# prima 250k, Mario #149; soglia fissa, qualunque sia la finestra del modello) e lo ripete a OGNI messaggio:
# testo completo la prima volta, poi una riga corta (C81, #108). Regola dei 40 messaggi tolta da Mario nella #115:
# i token scattano sempre prima; i messaggi si contano solo per il testo dell'avviso.
# Con l'argomento «tool» (hook PostToolUse) controlla anche durante i turni lunghi: muto sotto soglia,
# avvisa una volta sola, mai dentro un aiutante (agent_id).
# Con l'argomento «compact» (hook SessionStart dopo una compressione) rimette l'obbligo nel contesto nuovo:
# la compressione cancella gli avvisi precedenti.
# C570 (03/12, Kit 72): la compressione automatica la decide «autoCompactWindow» (600000) in .claude/settings.json: nel
# cloud (80 % della finestra − 20k) scatta a 464k, 114k dopo la soglia per le consegne (con 500000 era 384k, la finestra
# «auto» da 400k ~367k); sul PC a ~567k; controllo all'avvio: kit-check.py.
import json, os, sys

SOGLIA_TOKENS = int(os.environ.get("CTX_SOGLIA", "350000"))


# C396 (Mario 01/11 ~22:50 «ok, fai quiz fatti bene»): prova misurata della soglia. Solo la sessione scritta nella riga
# della catena di docs/misure/prova-soglia.json in docs/CHI-FA-COSA.md («## Catene») lavora fino alla sua «soglia»
# (tetto 350k, anche più bassa), finché «fino_al» (AAAA-MM-GG) non è passato; le altre chat alla soglia di base (350k,
# C469 C1). Senza il file o a prova finita: la soglia di base. Il numero della sessione arriva da CLAUDE_CODE_REMOTE_SESSION_ID («cse_X» = «session_X»).
def soglia_prova():
    try:
        import datetime, re
        base = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
        try:  # C575 D1: senza prova-soglia.json vale lo stesso .claude/riassunto.json
            with open(os.path.join(base, "docs", "misure", "prova-soglia.json"), encoding="utf-8") as f:
                p = json.load(f)
        except (OSError, ValueError):
            p = {}
        mio = os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID", "").split("_", 1)[-1]
        if len(mio) < 10:
            return None
        with open(os.path.join(base, "docs", "CHI-FA-COSA.md"), encoding="utf-8") as f:
            righe = [l for l in f if l.startswith("| ")]
        # Una catena (le chiavi in cima: Principale) o più catene («catene», Mario 04/11 ~15:1x: Magazzini a 300k).
        oggi = datetime.date.today().isoformat()
        for c in ([p] if "catena" in p else []) + list(p.get("catene", [])):
            if oggi > str(c.get("fino_al", "2099-12-31")):
                continue
            riga = next((l for l in righe if l.startswith(f"| {c.get('catena', 'Principale')} |")), "")
            m = re.search(r"`session_([A-Za-z0-9]+)`", riga)
            if m and m.group(1) == mio:
                PROVA.update(c)
                soglia = max(250000, min(int(c.get("soglia", 0)), 350000))
                break
        else:
            soglia = None
        return metodo_della_catena(base, righe, mio, oggi) or soglia
    except Exception:
        return None


# C575 D1: interruttore unico .claude/riassunto.json. Metodo di una catena = catene[<catena>].metodo se c'è e «fino_al»
# non è passato, sennò «metodo» in cima. Col file, «senza_consegne» e «finestra» di prova-soglia.json non contano più
# (una fonte sola); senza il file vale prova-soglia.json come prima (progetto non aggiornato = consegne, lato sicuro).
# Metodo «riassunto»: niente consegne; la richiesta di «/compact» scatta a 0,8 × (finestra − 20000) + 25000 (325k, rete D16).
def metodo_della_catena(base, righe, mio, oggi):
    import re
    try:
        with open(os.path.join(base, ".claude", "riassunto.json"), encoding="utf-8") as f:
            rj = json.load(f)
    except (OSError, ValueError):
        return None
    for k in ("senza_consegne", "finestra"):
        PROVA.pop(k, None)
    catena = next((l.split("|")[1].strip() for l in righe
                   if (lambda m: m and m.group(1) == mio)(re.search(r"`session_([A-Za-z0-9]+)`", l))), "")
    c = (rj.get("catene") or {}).get(catena) or {}
    metodo = c.get("metodo") if c.get("metodo") and oggi <= str(c.get("fino_al", "2099-12-31")) else rj.get("metodo", "consegne")
    fin = int(rj.get("finestra") or 0)
    PROVA.update(metodo=metodo, finestra=fin, da_fermo=bool(rj.get("da_fermo")), catena=catena or PROVA.get("catena", ""),
                 preavvisi=[int(x) for x in (rj.get("preavvisi") or [])][:2])
    if metodo != "riassunto" or fin < 100000:
        return soglia_consegne_corta(base)
    PROVA["senza_consegne"] = True
    if c.get("rete", rj.get("rete")) == "consegne":  # C575 B301 (Mario 10/12 «non voglio rompere nulla»): catena passata al riassunto fuori
        PROVA["rete"] = "consegne"  # dalla prova. Se il riassunto a ~300k non parte (finestra letta solo dalla ripartenza della
        return RETE_DA              # macchina), il metodo di prima: consegne da RETE_DA, mai «/compact» a mano.
    return int(0.8 * (fin - 20000) + 25000)


# C3 Mod Claude (Mario 12/12 09:47 «perché chat nuova?!?!»; ok 10:3x «1 sì, correggi rete del riassunto»): la rete partiva
# a 320k (350k − 30k), ma il motore può riassumere più tardi: get_session della Principale r2 diceva «autocompact_state.threshold»
# 345000 con la finestra 395000 (r3: 300000). Ferma in giallo a ~330k, la rete l'ha mandata alle consegne PRIMA del riassunto.
# Ora la rete parte solo da RETE_DA (345k visti + 10k di margine), con le consegne subito: ~20k di consegne stanno nei 395k.
RETE_DA = 355000


def soglia_consegne_corta(base):
    """C575 P2 (Mario 10/12 «tutte le sessioni con compattazione ottimizzata»): con la finestra di .claude/settings.json
    a 395000, cioè riassunto automatico a 0,8 × (395000 − 20000) = 300000. Una catena tornata alle consegne (sorveglianza,
    o scelta di Mario) deve passare la mano PRIMA: soglia = riassunto − 100000 (200k con 395000: lo spazio delle consegne, come
    MARGINE_CONSEGNE di kit-check.py); con 600000 resta 350k."""
    try:
        with open(os.path.join(base, ".claude", "settings.json"), encoding="utf-8") as f:
            fin = int(json.load(f).get("autoCompactWindow") or 0)
    except (OSError, ValueError, TypeError, AttributeError):
        return None
    if fin < 100000:
        return None
    scatta = int(0.8 * (fin - 20000))
    return scatta - 100000 if scatta - 100000 < 350000 else None


PROVA = {}
if "CTX_SOGLIA" not in os.environ:
    SOGLIA_TOKENS = soglia_prova() or SOGLIA_TOKENS
# C575 (Mario 08/12 «si nzxt», B261: 1): prova «senza consegne» della catena con "senza_consegne" in prova-soglia.json.
# Alla soglia niente consegne: Claude chiede a Mario «/compact» (il riassunto a mano). Dopo il riassunto niente consegne:
# si rileggono i messaggi di Mario e «Aspettano te» e si continua. Dettagli vecchi cercati nel registro, mai a memoria
# (studio arXiv 2611.39334, 29/11/2026: col solo riassunto 22-35 % di risposte giuste, col registro e la ricerca 81-94 %). "finestra": autoCompactWindow scritto in
# .claude/settings.local.json (solo in questo contenitore, fuori da GitHub) se manca; se la chat lo legge, il riassunto
# parte da solo a ~0,8 × (finestra − 20k). Rete di sicurezza: il riassunto automatico di .claude/settings.json (464k).
SENZA = bool(PROVA.get("senza_consegne"))


# C575 (NZXT 132, Mario 08/12 18:3x «deve farlo a 300.000»): il 2° riassunto è partito a 232k, non a 300k. Causa provata
# (registro: `trigger: auto`, `precomputed: true`, dopo ~45 minuti di pausa; guida settings-reference, letta l'08/12):
# il «riassunto da fermo» (idleCompaction) riassume dopo circa un'ora ferma ogni chat sopra i 200k. Nella catena in prova
# si spegne ("idleCompaction": false), così il riassunto parte solo a 300k. Chiavi che mancano: aggiunte senza toccare
# le altre; file illeggibile: lasciato com'è (mai sovrascrivere a caso).
def finestra_locale():
    try:
        fin = int(PROVA.get("finestra") or 0)
        if fin < 100000:
            return
        base = os.environ.get("CLAUDE_PROJECT_DIR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
        p = os.path.join(base, ".claude", "settings.local.json")
        dati = {}
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                dati = json.load(f)
            if not isinstance(dati, dict):
                return
        prima = dict(dati)
        if PROVA.get("metodo") == "consegne":  # C575 D1: tornata alle consegne → via le chiavi scritte qui
            if dati.get("autoCompactWindow") == fin:
                dati.pop("autoCompactWindow")
            dati.pop("idleCompaction", None)
        else:
            dati["autoCompactWindow"] = fin
            if PROVA.get("da_fermo") is True:  # C575 D1: riassunto «da fermo» acceso (chiave tolta)
                if dati.get("idleCompaction") is False:
                    dati.pop("idleCompaction")
            else:  # da_fermo falso, o prova-soglia.json senza il file nuovo: spento
                dati["idleCompaction"] = False
        if dati != prima:
            with open(p, "w", encoding="utf-8") as f:
                json.dump(dati, f, indent=2)
    except Exception:
        pass

AZIONE = ("Prima di qualsiasi altro lavoro: rispondi in breve al messaggio, poi le consegne a stampo (C352, skill «consegne»): "
          "1) python3 -I tools/consegne.py fatti --id <id di questa sessione> --motore <id del motore> --catena <N di lineage> "
          "--prossimo \"<argomento>\" scrive da solo le righe di fatto e docs/PROSSIMA-SESSIONE.md e stampa i messaggi di Mario "
          "da confrontare con docs/DA-FARE.md; 2) tu scrivi in docs/PASSAGGIO-CONSEGNE.md SOLO le parti di giudizio (3 righe fisse, "
          "ultimo messaggio di Mario parola per parola, prossimi passi, fatti nuovi, domande aperte; ~1.000 parole, tetto 1.750) e "
          "l'impegno in .claude/settings.json; 3) commit e push; 4) python3 -I tools/consegne.py controlla: con tutti VERO apri tu "
          "la nuova sessione con create_session (catena sotto 8; a 8 o al cambio account dai a Mario link, repo, ramo e il testo da "
          "incollare), titolo «🟢 <ICONA> Principale NN · <cosa fa>» (sempre verde, E245; cosa fa: max 3 parole), e rinomina questa in «🔴 <ICONA> Principale NN · <cosa ha fatto>» (🔴 = chiusa; le altre catene col loro segno, docs/CHI-FA-COSA.md «## Catene»); un FALSO → fermati e "
          "scrivi a Mario. Non iniziare lavori nuovi in questa sessione.")

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
evento = ("SessionStart" if "compact" in sys.argv[1:] else "PostToolUse" if "tool" in sys.argv[1:]
          else "Stop" if "stop" in sys.argv[1:] else "PreToolUse" if "sveglia" in sys.argv[1:] else "UserPromptSubmit")
if data.get("agent_id") and evento != "UserPromptSubmit":
    sys.exit(0)  # C575 A1: anche il riassunto di un aiutante (contava come della chat). C469 fase 2 (rapporto 14 voce 3): al secondo giro dello Stop sì (il giallo arriva spesso dopo un blocco)
if evento == "PostToolUse" and str(data.get("tool_use_id") or "").startswith("toolu_plugin_"):
    sys.exit(0)  # C560: chiamata di un mod (pannello «Sessioni»), non del modello: non sposta i token della chat
sid = str(data.get("session_id") or "x").replace("/", "_")
state_dir = os.path.join(os.path.expanduser("~"), ".claude", "handoff-check")
os.makedirs(state_dir, exist_ok=True)
state_file = os.path.join(state_dir, sid + ".json")
try:
    with open(state_file) as f:
        st = json.load(f)
except Exception:
    st = {"n": 0}


def esci(why):
    if evento == "PostToolUse" and st.get("avvisato"):
        sys.exit(0)
    corto = evento == "UserPromptSubmit" and st.get("avvisato")
    st["avvisato"] = 0 if evento == "SessionStart" else 1
    with open(state_file, "w") as f:
        json.dump(st, f)
    testo = (f"PROTOCOLLO DI HANDOFF ancora da fare ({why}): passaggio di consegne SUBITO, come da CLAUDE.md."
             if corto else f"PROTOCOLLO DI HANDOFF (CLAUDE.md) OBBLIGATORIO: {why}. {AZIONE}")
    print(json.dumps({
        "systemMessage": f"Soglia {SOGLIA_TOKENS // 1000}k: {why}. Claude deve fare il passaggio di consegne.",
        "hookSpecificOutput": {"hookEventName": evento, "additionalContext": testo}
    }))
    sys.exit(0)


if SENZA or PROVA.get("metodo") == "consegne":
    finestra_locale()
# C575 D3: dopo il riassunto il testo corto T-DOPO; niente contatore (il numero lo dà il diario dei riassunti, C3) e
# niente più quiz o righe a mano (il diario si scrive da solo). Lo stato riparte: via anche i preavvisi del tratto (D2).
T_DOPO = ("RIASSUNTO FATTO: NIENTE consegne, si continua qui. Leggi il PONTE DEL RIASSUNTO qui accanto (parti A e B) e "
          "riprendi dal punto in cui eri. Se il ponte non c'è: python3 -I .claude/hooks/ponte-riassunto.py dopo --a-mano")
if SENZA and evento == "SessionStart":
    st = {"n": st.get("n", 0)}
    with open(state_file, "w") as f:
        json.dump(st, f)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": evento, "additionalContext": T_DOPO}}, ensure_ascii=False))
    sys.exit(0)
if evento == "SessionStart":
    st["compattata"] = st.get("compattata", 0) + 1
    with open(state_file, "w") as f:
        json.dump(st, f)
    # C469 rapporto 12 voce 11: la compressione riassume i messaggi di Mario: prima di tutto si rileggono interi (C575 A5: ora li rimette interi il ponte)
    esci("la conversazione è stata compressa perché il contesto era pieno; le ultime parole dell'utente sono nel PONTE "
         "qui accanto (l'elenco intero solo se serve: python3 -I tools/consegne.py miei)")  # C575 A5

if evento == "UserPromptSubmit":
    st["n"] += 1
    with open(state_file, "w") as f:
        json.dump(st, f)

ctx = 0
tp = data.get("transcript_path")
lines = []
if tp and os.path.exists(tp):
    with open(tp, "rb") as f:
        f.seek(max(0, os.path.getsize(tp) - 2_000_000))
        lines = f.read().decode("utf-8", "ignore").splitlines()
# C455 (Mario 04/11: «arriva a 250.000 … mi sono dimenticato di scrivere una cosa, la scrivo, poi lui non la passa nella nuova
# sessione»): sessione già chiusa (ultimo titolo rosso, skill consegne fase 6) → il messaggio di Mario va passato alla nuova
# (fase 8), non «rifai le consegne». La sessione nuova: l'ultima aperta con create_session in questa trascrizione.
ROSSI = ("🔴", "❤️", "❌", "🟥", "📕")
def chiusa(righe):
    import re
    titolo, nuova, attesa = "", "", {}
    for line in righe:
        try:
            v = json.loads(line)
        except Exception:
            continue
        c = (v.get("message") or {}).get("content")
        if not isinstance(c, list):
            continue
        for b in c:
            if not isinstance(b, dict):
                continue
            if b.get("type") == "tool_use" and str(b.get("name", "")).endswith("set_session_title"):
                titolo = str((b.get("input") or {}).get("title") or "")
            elif b.get("type") == "tool_use" and str(b.get("name", "")).endswith("create_session"):
                attesa[b.get("id")] = 1
            elif b.get("type") == "tool_result" and b.get("tool_use_id") in attesa and not b.get("is_error"):
                m = re.search(r"session_[A-Za-z0-9]{20,}", json.dumps(b.get("content"), ensure_ascii=False))
                nuova = m.group(0) if m else nuova
    return titolo.lstrip().startswith(ROSSI), nuova, titolo
if evento == "UserPromptSubmit" and lines:
    fatto, nuova, _ = chiusa(lines)
    if fatto:
        dove = (f"con send_message alla sessione nuova {nuova}" if nuova else
                "alla sessione nuova con send_message (id in docs/CHI-FA-COSA.md «## Catene»; se non c'è, la apre Mario: diglielo)")
        print(json.dumps({"hookSpecificOutput": {"hookEventName": evento, "additionalContext": (
            "MESSAGGIO DOPO L'HANDOFF (skill consegne, fase 8): questa sessione è chiusa. Il messaggio di Mario NON si perde: "
            f"1) mandalo parola per parola {dove}, chiedendole di rifare fetch e merge; 2) se cambia le consegne, aggiornale "
            "(docs/PASSAGGIO-CONSEGNE.md, docs/DA-FARE.md), commit e push; 3) a Mario una riga: «passato alla sessione nuova». "
            "Nessun altro lavoro qui, niente consegne rifatte da capo.")}}, ensure_ascii=False))
        sys.exit(0)
# C575 (NZXT 132, 08/12 16:36): dopo un riassunto, finché Claude non risponde, l'ultima misura nel registro è quella di
# PRIMA (396k): l'hook richiedeva «/compact» appena fatto. Ci si ferma al confine del riassunto e vale la misura di dopo.
for line in reversed(lines):
    try:
        v = json.loads(line)
        u = (v.get("message") or {}).get("usage")
    except Exception:
        continue
    if v.get("subtype") == "compact_boundary":
        ctx = int((v.get("compactMetadata") or {}).get("postTokens") or 0)
        break
    if u:
        ctx = sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        break

# C575: catena in prova «senza consegne»: alla soglia, invece delle consegne, la richiesta a Mario di «/compact» (testo
# intero una volta per giro, poi una riga corta a ogni suo messaggio); niente attesa (C455) né sveglie negate (C528):
# senza consegne non c'è una sessione nuova da aspettare.
# C575 D2: col metodo «riassunto» (.claude/riassunto.json) due preavvisi prima del riassunto, una volta per tratto
# (st["p1"], st["p2"], azzerati dall'evento compact); se il primo controllo è già oltre il secondo, solo T-P2.
# Mod Claude C6 13-4a (presa il 15/12): tolta la frase sulla pausa di un'ora, una promessa non provata (0 su 4 nel
# rapporto 13; dopo il 13/12 2 su 2, ma dipende dal processo: ipotesi).
T_P1 = ("📝 {ctx}k (riassunto, 1° avviso): da ora, PRIMA di chiudere ogni turno: commit e push, e nel file del lavoro il punto esatto e il prossimo passo "
        "(2-3 righe). Nient'altro adesso.")
T_P2 = ("⏳ {ctx}k (riassunto, 2° avviso): fra circa 30k token la chat si riassume da sola. ADESSO, in poche righe (è un "
        "appunto, non le consegne): 1) commit e push; 2) nel file del lavoro (docs/lavori-in-corso/…): le decisioni col "
        "perché non ancora scritte, anche quelle solo pensate; le conclusioni degli aiutanti non ancora su file; i vincoli "
        "d'ordine del prossimo passo («prima X, poi Y»); il punto esatto e il prossimo passo; aiutanti e comandi in "
        "sottofondo aperti e cosa aspetti da ognuno; 3) niente aiutanti nuovi né lavori lunghi nuovi fino al riassunto. "
        "Poi continua.")
PV = PROVA.get("preavvisi") or []
RETE = PROVA.get("rete") == "consegne" and ctx >= SOGLIA_TOKENS  # B301: riassunto non partito → metodo di prima (C3: da RETE_DA)
if SENZA and not RETE and len(PV) == 2 and evento in ("UserPromptSubmit", "PostToolUse") and ctx < SOGLIA_TOKENS:
    avviso = None
    if ctx >= PV[1] and not st.get("p2"):
        st["p1"] = st["p2"] = 1
        avviso = T_P2
    elif PV[0] <= ctx < PV[1] and PROVA.get("da_fermo") and not st.get("p1"):
        st["p1"] = 1
        avviso = T_P1
    if avviso:
        with open(state_file, "w") as f:
            json.dump(st, f)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": evento, "additionalContext": avviso.format(ctx=ctx // 1000)}},
                         ensure_ascii=False))
        sys.exit(0)
if SENZA and not RETE:
    if evento in ("UserPromptSubmit", "PostToolUse") and ctx >= SOGLIA_TOKENS:
        if evento == "PostToolUse" and st.get("chiesto"):
            sys.exit(0)
        primo = not st.get("chiesto")
        st["chiesto"] = 1
        with open(state_file, "w") as f:
            json.dump(st, f)
        testo = (f"SOGLIA {SOGLIA_TOKENS // 1000}k (C575, prova «senza consegne»): NIENTE consegne. Chiudi il pezzo in corso "
                 "(commit e push), poi in fondo al messaggio a Mario, nel blocco «👉 DA FARE TU»: «A cosa serve: fare il "
                 "riassunto della chat al punto giusto (prova C575). 1. Scrivi qui: /compact». Titolo giallo se ti fermi."
                 if primo else
                 f"C575: contesto circa {ctx // 1000}k e il riassunto non c'è ancora: ricorda a Mario «/compact» in una riga.")
        print(json.dumps({"hookSpecificOutput": {"hookEventName": evento, "additionalContext": testo}}, ensure_ascii=False))
    sys.exit(0)

# C528 (Mario 20/11 «1 si»; dati di C497 E2, 13-20/11: 47 ripartenze a freddo = 11,7 % della spesa, a inizio turno oltre
# 250k e dopo 60 minuti o più = 4,5 %): una sveglia (send_later, hook PreToolUse «sveglia») di 60 minuti o più con la chat
# oltre SVEGLIA trova la memoria veloce scaduta (~1 ora) e riscrive tutto a prezzo pieno → PRIMA le consegne, la sveglia la
# mette la sessione nuova. Una volta per sessione, come l'attesa di C455: la stessa sveglia rifatta passa (8 di 8, cambio account).
SVEGLIA = 250000


def minuti_sveglia(inp):
    import datetime, re
    if inp.get("delay_minutes") is not None:
        return float(inp["delay_minutes"])
    at = str(inp.get("at") or "").strip()
    m = re.fullmatch(r"(.+?)\[([A-Za-z0-9_+\-/]+)\]", at)  # «2026-04-20T09:00:00[Europe/Rome]»: ora locale di quel fuso
    try:
        if m:
            from zoneinfo import ZoneInfo
            quando = datetime.datetime.fromisoformat(m.group(1)).replace(tzinfo=ZoneInfo(m.group(2)))
        else:
            quando = datetime.datetime.fromisoformat(at)
        if quando.tzinfo is None:
            quando = quando.replace(tzinfo=datetime.timezone.utc)
        return (quando - datetime.datetime.now(datetime.timezone.utc)).total_seconds() / 60
    except Exception:
        return None  # illeggibile: mai bloccare per sbaglio


if evento == "PreToolUse":
    minuti = minuti_sveglia(data.get("tool_input") or {})
    if ctx >= SVEGLIA and minuti is not None and minuti >= 60 and not st.get("sveglia"):
        st["sveglia"] = 1
        with open(state_file, "w") as f:
            json.dump(st, f)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": evento, "permissionDecision": "deny", "permissionDecisionReason": (
            f"Sveglia fra {round(minuti)} minuti con il contesto a {ctx // 1000}k (oltre {SVEGLIA // 1000}k, C528): alla sveglia "
            "la memoria veloce è scaduta (~1 ora) e la chat riscrive tutto a prezzo pieno. PRIMA le consegne (skill consegne, "
            "tutte le fasi): nei «Prossimi passi» l'ora della sveglia e cosa controllare; la mette la sessione nuova appena parte. "
            "Rifai questa sveglia qui solo se le consegne non si possono fare (8 di 8 con Mario assente, cambio account), con "
            "una riga a Mario col perché.")}}, ensure_ascii=False))
    sys.exit(0)

# C455 (Mario 04/11 «1 1, 2 1»): (a) a PREAVVISO un avviso, una volta: chiudi il pezzo, le consegne restano alla soglia;
# (b) Stop con titolo giallo (ferma ad aspettare Mario) oltre ATTESA: prima le consegne, così la risposta di Mario trova una
# sessione nuova leggera invece di riscrivere tutto il contesto nella memoria veloce scaduta (~1 ora). Una volta per sessione.
PREAVVISO = SOGLIA_TOKENS - 30000
ATTESA = 180000
GIALLI = ("🟡", "🟨", "💛", "✴️", "📒")
if evento == "Stop":
    _, _, titolo = chiusa(lines)
    if ctx >= ATTESA and titolo.lstrip().startswith(GIALLI) and not st.get("attesa"):
        st["attesa"] = 1
        with open(state_file, "w") as f:
            json.dump(st, f)
        print(f"Ti fermi ad aspettare Mario con il contesto a {ctx // 1000}k (oltre {ATTESA // 1000}k, C455): fai PRIMA le consegne "
              "(skill consegne, tutte le fasi; nella sessione nuova la riga in «Aspetta Mario» e le sue domande). NON riscrivere "
              "il messaggio a Mario: aggiungi solo una riga «consegne fatte, rispondi pure qui o nella nuova».", file=sys.stderr)
        sys.exit(2)
    sys.exit(0)
if PREAVVISO <= ctx < SOGLIA_TOKENS and not st.get("preavviso") and not st.get("compattata"):
    st["preavviso"] = 1
    with open(state_file, "w") as f:
        json.dump(st, f)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": evento, "additionalContext": (
        f"PREAVVISO DELLA SOGLIA (C455): contesto circa {ctx // 1000}k, le consegne a {SOGLIA_TOKENS // 1000}k. Chiudi il pezzo in "
        "corso (commit e push), niente lavori nuovi lunghi né aiutanti; poi le consegne all'avviso.")}}, ensure_ascii=False))
    sys.exit(0)
n = st["n"]
if ctx >= SOGLIA_TOKENS or st.get("compattata"):
    parti = [f"{n} messaggi in questa sessione"]
    if ctx:
        parti.append(f"contesto circa {ctx // 1000}k token (soglia {SOGLIA_TOKENS // 1000}k)")
    if st.get("compattata"):
        parti.append("conversazione già compressa")
    esci(", ".join(parti))
