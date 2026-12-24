#!/usr/bin/env python3
"""Modo «da solo» (C9, B14 = 2, Mario 14/12 16:10): con «continua da solo» lavoro senza aspettare un suo «vai avanti».

Dal 22/12 parte anche SENZA ordine (C16, Mario 01:42 «deve essere autonomo a capire cosa ha da fare»): se nel piano di
lavoro (tools/richieste.py prossima) c'è una voce di questa chat che si può fare senza di lui, il modo si accende da solo
per ORE_BASE ore dal suo ultimo messaggio, e la ripartenza nomina quella voce. «ferma» lo tiene spento fino a un ordine
o per ORE_BASE ore.

Come riparto: finito un pezzo, PRIMA del messaggio finale metto una sveglia (`send_later`, 1 minuto). Così ogni
resoconto resta l'ultimo messaggio del suo turno (l'app nasconde il testo fra gli strumenti) e i messaggi di Mario
entrano fra un turno e l'altro (aspettano la fine del turno: regola «turni brevi»). Mai un turno lungo ore.

Due modi, memoria PER SESSIONE in <git>/.git/da-solo/<session_id>.json:
  prompt (UserPromptSubmit): legge il messaggio di Mario:
      ORDINE  «continua da solo», «vai avanti», «fai un altro po'», «ti fermi alle 14», «devi andare avanti» → acceso
      FERMA   «ferma», «fermati», «pausa», «aspetta», «basta» (da solo, non «…, e basta, …»: E714), «stop», «non continuare» → spento
      DOMANDA una frase con «?», o corta (fino a 7 parole) che inizia con cosa/dove/…  → resta com'è (Mario 19/12:
              rispondo e continuo; prima del 19/12 spegneva). Un ordine vince sulla domanda: «si può … fai uno
              studio … vai avanti da solo» e «continua da solo, riesci a finire entro le 14?» = acceso (fino alle 14).
      il resto (richiesta nuova, risposta a una scelta, «ok», aggiunte)               → resta com'è (B14 = 2)
      Conta l'ULTIMO comando del messaggio: «pausa pranzo, continua da solo» = acceso.
      Acceso: ricorda la sveglia, o che non serve con lavori in sottofondo aperti (stessa regola dello Stop, C19 T1bis P8),
      solo quando cambia qualcosa (`cosa_dire`, C25), non a ogni messaggio; se la chat la dimentica, la chiede lo Stop.
  stop (Stop): acceso e nessuna sveglia in questo turno → ferma la fine del turno UNA volta e chiede la sveglia.
      Regola di Mario del 21/12 («sempre alla fine della chat, se c'è una domanda, non continuare … così almeno
      non si perdono domande»; prima, dal 19/12, solo la 🛑 fermava): non chiede niente se l'ultimo messaggio ha un
      blocco ❓ DOMANDE (non quelle di «⚠️ Aspettano te»), una 🛑 nuova o «LAVORO FINITO» (resta in attesa finché
      Mario scrive: niente ripartenze che riscrivono la domanda), oppure una sveglia o un lavoro in sottofondo
      ancora aperto (aiutante, Workflow, Monitor, comando in sottofondo). 👉 DA FARE TU, una domanda sciolta nelle
      ultime righe, 🔎 DA PROVARE e ⚠️ ATTENZIONE NON fermano: restano in sospeso e la sveglia si chiede lo stesso.
      Tetto: MAX_GIRI ripartenze di fila senza un messaggio di Mario; scadenza (ora detta, al massimo ORE_MAX ore
      dopo l'ultimo messaggio di Mario; senza ora ORE_BASE). Giro a vuoto (ripartenza che usa solo GIRO_VUOTO_OK):
      chiude il modo solo se dall'ultimo messaggio di Mario un turno ha scritto «LAVORO FINITO» (campo `finito`
      della memoria); sennò il modo resta acceso e il giro conta nel tetto.
      Legge anche i messaggi di Mario arrivati a metà turno (in coda), una volta sola ciascuno.
      Mario 20/12 («Si ferma dopo che ha fatto l'ultimo suo compitino, non continua, non ragiona da solo in quello che
      manca»): «LAVORO FINITO» vale solo con sopra la riga «Cercato: …» (dove ho cercato altro lavoro); senza, lo Stop
      chiede UNA volta di cercare. Al tetto (ore o ripartenze) lo Stop chiede UNA volta di dirlo a Mario con una
      notifica, così il modo non si ferma mai in silenzio. «Si ferma …», «fermati solo per …», «aspetta però X prima
      di Y» non spengono (prova del 20/12: spegnevano).
Messaggi degli aiutanti (agent_id) e testi di sistema: ignorati. Secondo giro (`stop_hook_active`) e qualunque errore:
silenzio, uscita 0. Ora finta per le prove: variabile DA_SOLO_ORA (ISO). Prova: python3 -I tools/test-da-solo.py
Storia: prototipo e 81 casi veri in archivio/C9/rapporti/16-*; scelta della sveglia in docs/lavori-in-corso/C9-*.md.
"""
import datetime as D, json, os, re, subprocess, sys

# B364 «1» (Mario 21/12 08:48): «Tetto lungo: 12 ore e 30 ripartenze, poi la notifica» (prima 4 ore, al massimo 8, e 10)
ORE_BASE = 12     # senza ora detta: 12 ore dall'ordine
ORE_MAX = 12      # anche con un'ora detta, mai più di 12 ore dall'ultimo messaggio di Mario
MAX_GIRI = 30     # ripartenze di fila senza un messaggio di Mario
OGNI_LIMITE = 5   # partito dal piano: alla 1ª, 6ª, 11ª… ripartenza la chat guarda il limite settimanale (~2 mila token)
ORE_SFONDO = 4    # un lavoro in sottofondo aperto da più di 4 ore senza notifica non conta più (prima era ORE_BASE)
SEGNO = "Modo «da solo»"
SVEGLIA_TESTO = "da solo: riprendi dal punto esatto del lavoro in corso"

I = re.I
APRI = r"(?:(?:ok|okay|sì|si|poi|e|ed|allora|bene|perfetto|dai|ora|adesso|no|vai|anzi|\d+)[\s,.!:]+)*"
# 20/12 («Si ferma dopo che ha fatto…», «Si ferma e basta»): «si» senza accento e senza punteggiatura è il «si» di «si
# ferma» (descrive), non un «sì»: per fermare vuole la virgola («si, ferma»).
APRI_F = APRI.replace("sì|si|", "sì|si(?=[,.!:])|")
ORDINI = [
    re.compile(r"\bvai\s+avanti\b", I),
    re.compile(r"^\s*" + APRI + r"(?:continua|continuiamo|prosegui|procedi)\b", I),
    re.compile(r"\b(?:vai|lavora|fai|continua|prosegui|procedi)\b[^.?!\n]{0,60}\bda\s+sol[oa]\b", I),
    re.compile(r"\bfai\s+(?:un\s+)?altro\s+po", I),
    re.compile(r"\bnon\s+(?:ti\s+fermare|fermarti)\b", I),
    re.compile(r"\b(?:avanti|vai)\s+tu\b", I),
    # E714 (Mario 18/12: «Devi andare avanti da solo e ti devi fermare solo se c'è una domanda»; «tu vai avanti da solo e ti
    # fermi solo per le domande»): «devi/puoi andare avanti» e «ti fermi solo per/se/quando» vogliono dire «vai avanti»
    re.compile(r"\b(?:devi|puoi|dovete|potete)\s+andare\s+avanti\b", I),
    re.compile(r"\bti\s+fermi\s+solo\s+(?:per|se|quando)\b", I),
    re.compile(r"\bfermati\s+(?:solo|soltanto)\s+(?:per|se|quando|in\s+caso)\b", I),  # 20/12, come E714
]
# «se vai avanti…», «non vai avanti», e le parole riportate: «devo sempre dirti vai avanti, …?»
NON_ORDINE = re.compile(r"\b(?:se|non|quando|perché|dire|dirti|dico|detto|scrivo|scrivere|scriverti)\s+(?:\w+\s+){0,2}$", I)
ORA_FINE = re.compile(r"\b(?:fino\s+(?:alle|al\b[^.?!\n]{0,25}?\bdelle)|ti\s+fermi\s+alle|fermati\s+alle|smetti\s+alle)"
                      r"\s*(\d{1,2})(?:[:.](\d{2}))?", I)
ORA_ENTRO = re.compile(r"\bentro\s+le\s*(\d{1,2})(?:[:.](\d{2}))?", I)  # ora di fine solo se c'è già un ordine
FERMI = [
    re.compile(r"^\s*" + APRI_F + r"(?:fermati|stop|pausa|alt|stai\s+fermo)\b(?!\s+(?:solo|soltanto)\b)", I),
    # «ferma», «fermo», «aspetta» fermano solo in un pezzo corto («aspetta un attimo che guardo»); «aspetta però il giro
    # delle prove prima di unire», dopo un ordine, è una condizione (20/12)
    re.compile(r"^\s*" + APRI_F + r"(?:ferma|fermo|aspetta(?:mi)?)\b(?=(?:\s+[^\s,]+){0,5}\s*[.!]*\s*$)", I),
    # E714: «basta» ferma solo come frase a sé («basta», «ok basta», «basta così»); «…, e basta, e poi continuiamo» = «tutto qui»
    re.compile(r"^\s*(?:(?:ok|okay|sì|si|allora|dai|ora|adesso|no|anzi)[\s,.!:]+)*basta(?:\s+così)?(?:\s+grazie)?\s*[.!]*\s*$", I),
    re.compile(r"(?<!non )\bfermati\b(?!\s+(?:alle|solo|soltanto)\b)", I),
    # «cambio account» (skill `cambio-account`): questa chat si chiude, una sveglia la riaprirebbe accanto alla nuova (C19 G2-11)
    re.compile(r"^\s*" + APRI_F + r"(?:cambio|cambia|cambiamo)\s+account\b(?=(?:\s+[^\s,?]+){0,5}\s*[.!]*\s*$)", I),
    re.compile(r"\bnon\s+(?:continuare|andare\s+avanti|proseguire|ripartire)\b", I),
]
# senza «?»: solo parole che chiedono sempre («perché», «come», «quando» possono anche spiegare)
CHIEDE = re.compile(r"^\s*(?:ma\s+)?(?:cosa|che\s+cosa|come\s+mai|dove|quale|quali|quanto|quanti|pensi\s+che|si\s+può|"
                    r"è\s+vero)\b", I)
# Senza «?» è una domanda solo una frase corta («cosa ci manca»). Misura del 14/12 su 98 messaggi veri di Mario: le 17
# domande vere hanno tutte il «?»; l'unica frase presa per domanda senza «?» era un ordine di 26 parole (18:35).
CORTA = 7
RISPOSTA = re.compile(r"^\s*(?:risposta\s+)?(?:B\d+\s*[:.]?\s*)?\d+\b|^\s*📮", I)
SALUTO = re.compile(r"^\W*(?:ok|okay|grazie|ok grazie|fatto|fatto salvato|sì|si|no|va bene|perfetto|bene)\W*$", I)
SISTEMA = re.compile(r"^\s*(?:<|\[(?!AVVIO\])|This session is being continued|Another Claude|Da Mod |Permission granted for this exact command)")

# Blocco che chiede a Mario, solo come intestazione a inizio riga (C9, difetto C). Riga uguale in spreco-token.py
# (prova B4 di tools/test-spreco-token.py). da-solo non lo usa per fermare: dal 21/12 ferma solo il blocco ❓ DOMANDE
# dell'ultimo messaggio (DOMANDA_FINE, aspetta_mario); 👉 DA FARE TU resta in sospeso e il modo va avanti.
DOMANDA_FINE = re.compile(r"(?m)^[\s>*_#]*❓\s*\**\s*DOMANDE")
TESTA_DOMANDA = re.compile(r"^[\s>*_#🔁]*DOMANDA\s+B?\d")
ASPETTA = re.compile(r"(?m)^[\s>*_#]*(?:❓\s*DOMANDE|👉\s*DA FARE TU)")
# 🛑 nuova: una riga con 🛑 e «DOMANDA» o una scelta numerata. «LAVORO FINITO» conta solo nell'ultima riga.
DECISIVA = re.compile(r"(?m)^(?=.*🛑)(?:.*\bDOMANDA\b|[\s*_]*\d+\s*[.·)])")
SVEGLIA_NOMI = ("mcp__claude-code-remote__send_later",)
SVEGLIA_VIA = "mcp__claude-code-remote__delete_trigger"
SFONDO_NOMI = ("Workflow", "Monitor")
AIUTANTI = ("Agent", "Task")
FINITO = re.compile(r"<status>\s*(?:completed|failed|killed|stopped|cancell?ed|error)", I)
GIRO_VUOTO_OK = ("ReadNotifications", "mcp__claude-code-remote__send_later", "ToolSearch")


def adesso():
    o = os.environ.get("DA_SOLO_ORA")
    return D.datetime.fromisoformat(o.replace("Z", "+00:00")) if o else D.datetime.now(D.timezone.utc)


# ---------------------------------------------------------------- classifica il messaggio di Mario
def frasi(testo):
    """(frase, è_domanda) in ordine; una frase finisce con . ! ? ; o a capo."""
    out = []
    for m in re.finditer(r"[^.!?;\n]+[.!?;]*", testo):
        f = m.group(0)
        if f.strip(" .!;,"):
            out.append((f, "?" in f or (bool(CHIEDE.search(f)) and len(f.split()) <= CORTA)))
    return out


def classifica(testo):
    """('ORDINE', fine|None) · ('FERMA',) · ('DOMANDA',) · ('NEUTRO',) · ('IGNORA',)"""
    t = (testo or "").strip()
    if not t or SISTEMA.search(t):
        return ("IGNORA", None)
    ultimo, pos, base = None, -1, 0
    domanda = False
    for f, chiede in frasi(t):
        domanda |= chiede
        if not chiede or "?" in f:
            for pezzo_m in re.finditer(r"[^,]+", f):  # anche dopo una virgola il comando è «a inizio frase»
                pezzo, p0 = pezzo_m.group(0), base + pezzo_m.start()
                if "?" in pezzo:
                    continue  # la domanda è il pezzo col «?»: un ordine prima della virgola resta un ordine
                for r in ORDINI:
                    for m in r.finditer(pezzo):
                        if not NON_ORDINE.search(pezzo[:m.start()]) and p0 + m.start() >= pos:
                            ultimo, pos = "ORDINE", p0 + m.start()
                m = ORA_FINE.search(pezzo)
                if m and int(m[1]) < 24 and p0 + m.start() >= pos:
                    ultimo, pos = "ORDINE", p0 + m.start()
                for r in FERMI:
                    for m in r.finditer(pezzo):
                        if p0 + m.start() > pos or (ultimo != "ORDINE" and p0 + m.start() >= pos):
                            if not ORA_FINE.match(pezzo[m.start():]):
                                ultimo, pos = "FERMA", p0 + m.start()
        base += len(f)
    if ultimo == "ORDINE":
        m = ORA_FINE.search(t) or ORA_ENTRO.search(t)
        return ("ORDINE", (int(m[1]), int(m[2] or 0)) if m and int(m[1]) < 24 and int(m[2] or 0) < 60 else None)
    if ultimo == "FERMA":
        return ("FERMA", None)
    if RISPOSTA.search(t) or SALUTO.search(t):
        return ("NEUTRO", None)
    if domanda:
        return ("DOMANDA", None)
    return ("NEUTRO", None)  # richiesta nuova o aggiunta: B14 = 2, il modo resta com'è


# ---------------------------------------------------------------- memoria per sessione
def cartella(cwd):
    d = os.path.abspath(cwd or ".")
    while True:
        if os.path.isdir(os.path.join(d, ".git")):
            return os.path.join(d, ".git", "da-solo")
        su = os.path.dirname(d)
        if su == d:
            return None
        d = su


def file_memoria(dati):
    sid = re.sub(r"[^\w-]", "", str(dati.get("session_id") or ""))[:80]
    c = cartella(dati.get("cwd"))
    return os.path.join(c, sid + ".json") if sid and c else None


def leggi(f):
    try:
        with open(f, encoding="utf-8") as h:
            return json.load(h)
    except Exception:
        return {}


def memoria(dati, f):
    """La memoria del modo; se il contenitore è nuovo e non c'è più, rifatta dal registro della chat (C21, giro del kit 23/12: di
    notte il contenitore moriva, la sveglia lo riapriva e il modo era spento senza una parola)."""
    if os.path.exists(f) or str(dati.get("session_id")) not in os.path.basename(str(dati.get("transcript_path"))):
        return leggi(f)  # il registro di un'altra sessione non conta: ogni chat ha il suo ordine
    try:
        s = dal_registro(dati["transcript_path"], adesso(), "prompt" in dati)
        if s:
            if not s.get("attivo"):
                dal_piano(s, voce_del_piano(dati), adesso())
            scrivi(f, s)
        return s
    except Exception:
        return {}  # senza registro è una chat che comincia adesso


def dal_registro(percorso, ora, comincia):
    """Le ultime 24 ore della chat rilette in fila: i messaggi di Mario, le ripartenze dopo l'ultimo, se una mia domanda lo aspetta.
    comincia = un turno comincia adesso: l'ultimo del registro è finito, anche se il messaggio nuovo non c'è ancora scritto."""
    s, inizio, chiave, testi, sveglia = {}, None, None, [], False
    da = (ora - D.timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M")

    def finito(s):
        if inizio == "sveglia" and testi:
            s = dict(s, giri=s.get("giri", 0) + 1, contato=chiave)
        return dict(s, in_attesa=True) if s and testi and not sveglia and aspetta_mario(testi) else s
    with open(percorso, encoding="utf-8", errors="replace") as h:
        for r in h:
            q = re.search(r'"timestamp": ?"(\d{4}-\d\d-\d\dT\d\d:\d\d)', r[-400:]) or re.search(r'"timestamp": ?"(\d{4}-\d\d-\d\dT\d\d:\d\d)', r)
            if not q or q[1] < da or not ('"user"' in r or '"assistant"' in r or "queued_command" in r):
                continue
            d = jl(r)
            quando, a = data(d.get("timestamp")) or ora, d.get("attachment") or {}
            if d.get("isSidechain"):
                continue
            if a.get("type") == "queued_command":
                if (a.get("origin") or {}).get("kind") == "human":
                    s, testi = applica(s, testo_di(a.get("prompt")), quando), []
                continue
            tipo = inizio_turno(d)
            if tipo:  # il turno di prima è finito: adesso si sa com'è andato
                s = finito(s)
                inizio, chiave, testi, sveglia = tipo, str(d.get("uuid") or d.get("timestamp") or ""), [], False
                if tipo == "mario":
                    s = applica(s, testo_di(d["message"].get("content")).strip() or "ok", quando)
            elif d.get("type") == "assistant":
                for x in d.get("message", {}).get("content", []):
                    if x.get("type") == "text" and x.get("text", "").strip():
                        testi.append(x["text"])
                    elif x.get("type") == "tool_use" and x.get("name") in SVEGLIA_NOMI:
                        sveglia = True
    return finito(s) if comincia else s


def scrivi(f, s):
    if os.environ.get("DA_SOLO_GUARDA") == "1":  # tools/fine-turno.py chiede prima del messaggio: guarda e non tocca
        return
    os.makedirs(os.path.dirname(f), exist_ok=True)
    tmp = f + ".tmp"
    with open(tmp, "w", encoding="utf-8") as h:
        json.dump(s, h, ensure_ascii=False)
    os.replace(tmp, f)  # mai un file a metà


def scadenza(fine, ora):
    tetto = ora + D.timedelta(hours=ORE_MAX)
    if not fine:
        return ora + D.timedelta(hours=ORE_BASE)
    from zoneinfo import ZoneInfo
    roma = ora.astimezone(ZoneInfo("Europe/Rome"))
    f = roma.replace(hour=fine[0], minute=fine[1], second=0, microsecond=0)
    if f <= roma:
        f += D.timedelta(days=1)
    return min(f.astimezone(D.timezone.utc), tetto)


def voce_del_piano(dati):
    """La prima voce del piano che questa chat può fare senza Mario («22/12 · «…» · in coda»); '' = nessuna libera, None = non si sa."""
    c = cartella(dati.get("cwd"))
    radice = os.path.dirname(os.path.dirname(c)) if c else ""
    if not os.path.isdir(os.path.join(radice, "docs", "richieste")):
        return None
    programma = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "richieste.py")
    try:
        r = subprocess.run([sys.executable, "-I", programma, "--progetto", radice, "prossima"], capture_output=True, text=True, timeout=15)
        return r.stdout.strip() if r.returncode == 0 else None
    except Exception:
        return None


def chi_lo_vuole(s):
    """Perché il modo è acceso: il piano di lavoro, o l'ordine di Mario con le sue parole."""
    return f"dal piano di lavoro: {ORE_BASE} ore dall'ultimo messaggio di Mario" if s.get("dal_piano") else f"Mario: «{s.get('frase', '')[:50]}»"


PIANO_FINITO = re.compile(r"piano finito|restano solo cose tue", re.I)


def dal_piano(s, voce, ora):
    """Accende il modo se c'è una voce libera e Mario non l'ha fermato; vale ORE_BASE ore dal suo ultimo messaggio."""
    mario, ferma = data(s.get("ultimo_mario")), data(s.get("ferma_il"))
    if not voce or s.get("attivo") or not mario or (ferma and mario < ferma + D.timedelta(hours=ORE_BASE)):
        return
    if s.get("spento") == "tetto" and s.get("tetto_detto"):
        return
    s.update(attivo=True, fino=(mario + D.timedelta(hours=ORE_BASE)).isoformat(), frase="piano di lavoro", dal_piano=True)


def applica(s, testo, ora):
    tipo, fine = classifica(testo)
    if tipo == "IGNORA":
        return s
    # Mario ha scritto: niente più attesa e «LAVORO FINITO» dimenticato (vale fino al suo messaggio dopo)
    s = dict(s, giri=0, ultimo_mario=ora.isoformat(), visto=ora.isoformat(), in_attesa=False, finito=False, tetto_detto=False)
    if s.get("attivo") and data(s.get("fino")) and not acceso(s, ora):
        s.update(attivo=False, spento="tetto")  # scaduto per l'ora: l'avviso a Mario c'è già stato (20/12)
    if tipo == "ORDINE":
        s.update(attivo=True, fino=scadenza(fine, ora).isoformat(), frase=testo.strip()[:80], dal_piano=False, ferma_il=None)
    elif tipo == "FERMA":
        s.update(attivo=False, spento=tipo, frase=testo.strip()[:80], ferma_il=ora.isoformat())
    elif s.get("attivo") and s.get("dal_piano"):  # acceso dal piano: le ore ripartono da ogni suo messaggio
        s["fino"] = scadenza(None, ora).isoformat()
    # DOMANDA (Mario 19/12): il modo resta com'è, come una richiesta nuova; rispondo e continuo
    return s


def data(x):
    try:
        return D.datetime.fromisoformat(str(x).replace("Z", "+00:00"))
    except Exception:
        return None


def fine_modo(s):
    return min(data(s["fino"]), data(s.get("ultimo_mario") or s["fino"]) + D.timedelta(hours=ORE_MAX))


def ora_roma(t):
    from zoneinfo import ZoneInfo
    return t.astimezone(ZoneInfo("Europe/Rome")).strftime("%H:%M")


def acceso(s, ora):
    return bool(s.get("attivo")) and data(s.get("fino")) is not None and ora < fine_modo(s) \
        and s.get("giri", 0) < MAX_GIRI


def acceso_ora(dati):
    """Il modo è acceso adesso in questa chat? Lo chiedono spreco-token.py, domande-chiare.py e tools/fine-turno.py."""
    f = file_memoria(dati)
    return bool(f) and acceso(memoria(dati, f), adesso())


def sveglia_arrivata(testo):
    t = (testo or "").lstrip()
    return t.startswith("<task-notification>") and "scheduled trigger" in t


def in_sottofondo(dati, s, ora, p=""):
    """C19 T1bis P8 (F3): quanti lavori in sottofondo sono ancora aperti, con la stessa regola dello Stop
    (`background_tasks` del motore se c'è, sennò la memoria `aperti` meno quelli di oltre ORE_SFONDO ore e quello che
    questa notifica dice finito)."""
    bt = dati.get("background_tasks")
    if isinstance(bt, list):
        return len(bt)
    vivi = {k for k, v in (s.get("aperti") or {}).items() if (data(v) or MAI) >= ora - D.timedelta(hours=ORE_SFONDO)}
    vivi.discard(id_finito(p))
    return len(vivi)


def riassunta(dati, s):
    """→ (la chat si è riassunta dopo l'ultima nota?, fin dove arriva adesso il registro). Legge solo la parte nuova."""
    try:
        with open(dati["transcript_path"], "rb") as h:
            fine = h.seek(0, 2)
            h.seek(min(s.get("registro") or fine, fine))
            return b'"compact_boundary"' in h.read(), fine
    except (KeyError, OSError, TypeError):
        return False, None


def cosa_dire(s, n, ora, aperti, p, riassunto):
    """C25 (B453, 24/12): la nota esce solo quando cambia qualcosa. s = memoria di prima, n = di adesso. → (quale nota, cosa sa la chat):
    «intera» acceso, ora di fine spostata da Mario, prima volta dopo un riassunto · «breve» cambia se la sveglia serve (primo lavoro in
    sottofondo, finito l'ultimo, fine di una pausa) · «spento» · '' niente di nuovo: il numero dei lavori aperti e l'ora che scorre da sola
    (acceso dal piano) sono ripetizione. `detto` = [fine, lavori in sottofondo sì/no] dell'ultima nota."""
    detto = s.get("detto") or []
    if n.get("in_attesa"):
        return "", detto
    if not acceso(n, ora):
        return "spento" if detto else "", []
    stato = ["piano" if n.get("dal_piano") else n["fino"], bool(aperti)]
    if riassunto or detto[:1] != stato[:1]:
        return "intera", stato
    finito_l_ultimo = not aperti and id_finito(p) in (s.get("aperti") or {})
    return "breve" if detto != stato or finito_l_ultimo or s.get("in_attesa") else "", stato


def solo_codice(dati):
    """Mario ha scritto solo il codice di una domanda («B400»): la chat gliela rifà, dal testo già
    scritto (domanda_codice.py). True = messaggio già servito: il modo «da solo» non lo conta."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # con -I la cartella dell'hook non c'è
        import domanda_codice
        r = domanda_codice.risposta(dati, os.environ.get("CLAUDE_PROJECT_DIR") or dati.get("cwd") or os.getcwd())
    except Exception:
        return False  # nel dubbio il messaggio arriva alla chat, come sempre
    if r:
        r["hookSpecificOutput"]["additionalContext"] += e_la_sveglia(dati)
        print(json.dumps(r, ensure_ascii=False))
    return bool(r)


def e_la_sveglia(dati):
    """Una domanda rifatta o la lista «aperte» non fermano chi stava lavorando da solo."""
    f = file_memoria(dati)
    s = memoria(dati, f) if f else None
    if s and acceso(s, adesso()) and not s.get("in_attesa"):
        return f"\n\n{SEGNO} acceso: PRIMA del messaggio la sveglia (send_later, delay_minutes 1, messaggio «{SVEGLIA_TESTO}»)."
    return ""


def cose_aperte(dati, quale):
    """La lista delle cose aperte e il controllo di chiusura (aperte.py, B426); '' = niente da dire."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import aperte
        return getattr(aperte, quale)(dati, os.environ.get("CLAUDE_PROJECT_DIR") or dati.get("cwd") or os.getcwd())
    except Exception:
        return ""  # nel dubbio il messaggio arriva alla chat, come sempre


def di(*testi):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": "\n\n".join(t for t in testi if t)}},
                     ensure_ascii=False))


def su_prompt(dati):
    if dati.get("agent_id"):  # brief di un aiutante: non sono parole di Mario
        return 0
    if len(str(dati.get("prompt", ""))) < 60 and solo_codice(dati):
        return 0
    if len(str(dati.get("prompt", ""))) < 60:
        lista = cose_aperte(dati, "risposta")
        if lista:
            di(lista + e_la_sveglia(dati))
            return 0
    f = file_memoria(dati)
    if not f:
        return 0
    s, ora = memoria(dati, f), adesso()
    p = str(dati.get("prompt", ""))
    if sveglia_arrivata(p):  # ripartenza: dice se è l'ultima o se il modo è chiuso (C9, difetto G)
        if not s:
            return 0
        k = s.get("giri", 0) + 1
        aperti = in_sottofondo(dati, s, ora)
        if not acceso(s, ora):  # `spento` resta dal «ferma» di prima: vale solo se il modo è spento davvero
            motivo = "tetto o scadenza" if s.get("attivo") else s.get("spento") or "tetto o scadenza"
            testo = f"{SEGNO} CHIUSO ({motivo}): finisci il pezzo e chiudi, niente sveglia nuova."
        elif s.get("in_attesa"):
            testo = f"{SEGNO} IN PAUSA: aspetta la risposta di Mario. Finisci il pezzo che non ne dipende e chiudi, niente sveglia nuova."
        elif k >= MAX_GIRI:
            testo = f"{SEGNO}: ripartenza {k} di {MAX_GIRI}, l'ultima: finisci il pezzo e chiudi, niente sveglia nuova."
        elif aperti:  # C19 T1bis P8: la notifica di chi è in volo fa ripartire il turno, come per lo Stop
            testo = (f"{SEGNO}: ripartenza {k} di {MAX_GIRI}, acceso fino alle {ora_roma(fine_modo(s))}. "
                     f"{aperti} lavori in sottofondo ancora aperti (aiutanti o comandi): niente sveglia, la loro "
                     f"notifica fa ripartire il turno.")
        else:
            testo = (f"{SEGNO}: ripartenza {k} di {MAX_GIRI}, acceso fino alle {ora_roma(fine_modo(s))}. "
                     f"Finito il pezzo, PRIMA del messaggio finale la sveglia (send_later, delay_minutes 1).")
        voce = voce_del_piano(dati) if acceso(s, ora) and not s.get("in_attesa") else ""
        if voce:
            if s.get("dal_piano") and k % OGNI_LIMITE == 1:  # il limite settimanale lo vede solo la chat, non un programma
                testo += (" Guarda prima `get_session` → `rate_limit_info.status`: se non è `allowed` finisci solo il pezzo iniziato, "
                          "niente sveglia, e a Mario una riga (limite settimanale vicino; per proseguire «continua da solo»).")
            testo += (f" Prima il pezzo già iniziato, poi la voce in testa al piano: {voce}. Un pezzo per turno; a Mario di' "
                      f"quale voce hai preso. Finita → `richieste.py riga … fatta` con la prova; ferma → `aspetta` (Mario) "
                      f"o `dopo` (un'altra voce), e passi alla prossima.")
        di(testo)
        return 0
    giorno = cose_aperte(dati, "del_giorno")
    n = applica(s, p if p.strip() else "ok", ora)  # foto sola: è Mario (difetto H)
    aperti = in_sottofondo(dati, n, ora, p)
    riassunto, registro = riassunta(dati, s)
    quale, detto = cosa_dire(s, n, ora, aperti, p, riassunto)
    if n is not s or quale:
        scrivi(f, dict(n, detto=detto, registro=registro))
    if quale == "spento":
        di(f"{SEGNO} spento ({'tetto o scadenza' if n.get('attivo') else n.get('spento') or 'tetto o scadenza'}).", giorno)
    elif quale == "breve":
        di(f"{SEGNO} acceso fino alle {ora_roma(fine_modo(n))}: "
           + (f"{aperti} lavori in sottofondo ancora aperti, niente sveglia." if aperti
              else "metti la sveglia (send_later, delay_minutes 1) prima del messaggio finale."), giorno)
    elif quale and aperti:  # C19 T1bis P8 (F3): come lo Stop, niente sveglia
        di(f"{SEGNO} acceso fino alle {ora_roma(fine_modo(n))} ({chi_lo_vuole(n)}). "
           f"{aperti} lavori in sottofondo ancora aperti (aiutanti o comandi): niente sveglia finché "
           f"non finiscono, la loro notifica fa ripartire il turno. Domande di Mario, ❓ e 👉 restano in "
           f"sospeso: vai avanti col lavoro che non ne dipende.", giorno)
    elif quale:
        di(f"{SEGNO} acceso fino alle {ora_roma(fine_modo(n))} ({chi_lo_vuole(n)}). "
           f"Finito un pezzo: PRIMA del messaggio finale metti la sveglia "
           f"(send_later, delay_minutes 1, messaggio «{SVEGLIA_TESTO}»). Vale anche se Mario ti chiede "
           f"qualcosa (rispondi e continui) e se gli lasci un 👉 DA FARE TU (resta in sospeso). Niente sveglia solo "
           f"se nel messaggio finale fai TU una domanda a lui (❓ DOMANDE o 🛑: va per ultima, dopo tutto il lavoro "
           f"che non ne dipende) o se scrivi «LAVORO FINITO» nell'ultima riga.", giorno)
    elif giorno:
        di(giorno)
    return 0


# ---------------------------------------------------------------- fine turno
def jl(r):
    try:
        return json.loads(r)
    except Exception:
        return {}


def testo_di(c):
    if isinstance(c, str):
        return c
    return " ".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type", "text") == "text")


def inizio_turno(d):
    """'mario', 'sveglia', 'notifica' (fine di un lavoro in sottofondo, altre chat) o None."""
    if d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain") or d.get("isCompactSummary"):
        return None
    c = d.get("message", {}).get("content")
    if isinstance(c, list) and any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
        return None
    t = testo_di(c)
    if not t.strip():  # foto sola di Mario (difetto H)
        immagine = isinstance(c, list) and any(isinstance(x, dict) and x.get("type") == "image" for x in c)
        return "mario" if immagine or (d.get("origin") or {}).get("kind") == "human" else None
    if t.lstrip().startswith("<task-notification>"):
        return "sveglia" if "scheduled trigger" in t else "notifica"
    return "mario" if classifica(t)[0] != "IGNORA" else None


def turno(percorso):
    """(righe del turno in corso, compresa quella d'inizio; come è iniziato; chiave della riga d'inizio)."""
    with open(percorso, encoding="utf-8", errors="replace") as h:
        righe = h.read().splitlines()
    for i in range(len(righe) - 1, -1, -1):
        if '"user"' not in righe[i]:
            continue
        d = jl(righe[i])
        tipo = inizio_turno(d)
        if tipo:
            return righe[i:], tipo, str(d.get("uuid") or d.get("timestamp") or i)
    return righe, None, ""


def senza_aspettano(t):
    """Toglie la sezione «⚠️ Aspettano te» (righe vecchie che aspettano Mario, ripetute in ogni messaggio)."""
    out, salta = [], False
    for r in t.splitlines():
        if "Aspettano te" in r:
            salta = True
            continue
        if salta and (not r.strip() or r.startswith("───") or r.startswith("#")
                      or r.strip().startswith(("✅", "❓", "👉", "💡"))):  # il blocco finisce alla prima riga vuota
            salta = False
        if not salta:
            out.append(r)
    return "\n".join(out)


# Righe di servizio in fondo al messaggio, che non contano come ultima riga: «_🧠 Sforzo: …_» della vecchia mod (E38,
# 16/12) e «⚙️ Motore: …» (Mario 21/12, ultima riga di ogni messaggio finale). Senza questo filtro «LAVORO FINITO» e
# le domande in fondo non erano mai le ultime righe.
RIGA_SFORZO = re.compile(r"^[\s_*]*(?:🧠\s*Sforzo:|⚙\ufe0f?\s*\**Motore\**\s*:)")


def decisiva(testi):
    """Una 🛑 nuova nel turno (quelle del blocco «⚠️ Aspettano te» sono vecchie e non contano; C16, E58: neanche le
    righe «🔁 te la ripropongo» di tools/riproponi.py, già chieste prima)."""
    return any(DECISIVA.search("\n".join(r for r in senza_aspettano(t).splitlines() if "🔁" not in r)) for t in testi)


def lavoro_finito(testi):
    """«LAVORO FINITO» nell'ultima riga dell'ultimo messaggio."""
    if not testi:
        return False
    # ultima riga vera: senza il blocco «⚠️ Aspettano te» e senza le righe «───» (prima si guardava la riga
    # grezza, che è quasi sempre del blocco: «LAVORO FINITO» non era mai riconosciuto)
    crude = [r.strip() for r in senza_aspettano(testi[-1]).splitlines() if r.strip() and not r.strip().startswith("───") and not RIGA_SFORZO.search(r)]
    grezze = [r.strip() for r in testi[-1].splitlines() if r.strip() and not RIGA_SFORZO.search(r)]
    return bool((crude and "LAVORO FINITO" in crude[-1]) or (grezze and "LAVORO FINITO" in grezze[-1]))


# Mario 20/12: prima di «LAVORO FINITO» cerco altro lavoro da fare da solo; la riga dice dove ho guardato.
CERCATO = re.compile(r"(?m)^[\s>*_•-]*(?:🔍\s*)?\**Cercato\**\s*:\s*\S.{30,}")


def cercato(testi):
    """La riga «Cercato: …» (almeno ~30 caratteri) nell'ultimo messaggio."""
    return bool(testi) and bool(CERCATO.search(senza_aspettano(testi[-1])))


def domanda_nuova(testo):
    """Il blocco ❓ DOMANDE ha una domanda mai chiesta prima. Con sole domande riproposte («🔁», tools/fine-turno.py) il modo
    va avanti: ciò che dipende da loro è già fermo (B380; Mario 21/12 20:07: «Ti fermi quando vedi una domanda importante»)."""
    testo = senza_aspettano(testo)
    m = DOMANDA_FINE.search(testo)
    if not m:
        return False
    teste = [r for r in testo[m.end():].splitlines() if TESTA_DOMANDA.search(r)]
    return not teste or any("🔁" not in r for r in teste)


def aspetta_mario(testi):
    """Una ❓ DOMANDE nuova nell'ultimo messaggio (Mario 21/12), una 🛑 nuova o «LAVORO FINITO» fanno aspettare Mario.
    👉 DA FARE TU e una domanda sciolta nelle ultime righe restano in sospeso: il modo va avanti."""
    return (decisiva(testi) or (bool(testi) and domanda_nuova(testi[-1]))
            or (lavoro_finito(testi) and cercato(testi)))


def chiuso(c):
    return bool(FINITO.search(c))


NOME_SFONDO = re.compile(r"(?:running in background with ID|agentId):\s*([\w-]+)")


def id_finito(c):
    m = re.search(r"<tool-use-id>\s*([\w-]+)\s*</tool-use-id>", c)
    return m.group(1) if m and chiuso(c) else None


def risposta_sveglia(testo):
    """La risposta di send_later: `fire_at` e `trigger_id` di QUESTA sveglia (dentro `other_reminders` ci sono le altre)."""
    try:
        d = json.loads(testo)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def riparte(s, fino):
    """Una sveglia fa ripartire il modo solo se suona prima della sua fine: un promemoria fra 2 giorni no (C19, 22/12)."""
    t = data(fino)
    return bool(t) and not (s.get("attivo") and data(s.get("fino")) and t > fine_modo(s) + D.timedelta(minutes=3))


def in_volo(s, ora):
    """C'è una sveglia che deve ancora suonare e che fa ripartire il modo?"""
    return riparte(s, s.get("sveglia_fino")) and data(s["sveglia_fino"]) > ora


def suonata(fino, quando):
    """La sveglia con quella scadenza (`sveglia_fino` = la sua ora + 3 minuti) a quell'ora era già suonata?"""
    return (data(fino) or MAI) <= quando + D.timedelta(minutes=3)


def conta(dati, s, ora):
    """Legge il turno e aggiorna `s`: lavori in sottofondo aperti e sveglia che deve suonare. → (s, testi, strumenti, inizio, chiave)."""
    righe, inizio, chiave = turno(dati["transcript_path"])
    aperti = dict(s.get("aperti") or {})  # lavori in sottofondo: id → ora del lancio (anche fra un turno e l'altro)
    nomi = dict(s.get("nomi") or {})  # nome del lavoro in sottofondo (lo usa TaskStop) → id del lancio
    lanci, letture, finiti = {}, set(), set()  # id del lancio → ora; id delle ReadNotifications; id finiti
    agenti = set(s.get("agenti") or [])  # i lanci che sono aiutanti
    testi, strumenti = [], []
    sveglie = {}  # id del lancio → [ora in cui suona + 3 minuti, id della sveglia]
    if inizio == "sveglia":
        partito = data(jl(righe[0]).get("timestamp")) or ora
        if suonata(s.get("sveglia_fino"), partito):  # quella che suona più tardi resta in volo (C19 G2-11)
            s.pop("sveglia_fino", None)
            s.pop("sveglia_id", None)
    for n, r in enumerate(righe):
        d = jl(r)
        if d.get("isSidechain"):
            continue
        quando = data(d.get("timestamp")) or ora
        if d.get("type") == "attachment" and d.get("attachment", {}).get("type") == "queued_command":
            a = d["attachment"]
            p = testo_di(a.get("prompt"))
            q = data(a.get("timestamp") or d.get("timestamp") or "")
            if (a.get("origin") or {}).get("kind") == "human" and q and q > (data(s.get("visto")) or MAI):
                s = applica(s, p, q)
                testi = []  # conta solo ciò che è scritto dopo il suo messaggio (difetto B)
            elif id_finito(p):
                finiti.add(id_finito(p))
        elif d.get("type") == "user":
            c = d.get("message", {}).get("content")
            t = testo_di(c)
            if id_finito(t):
                finiti.add(id_finito(t))
            for x in c if isinstance(c, list) else []:
                if not isinstance(x, dict) or x.get("type") != "tool_result":
                    continue
                tid = x.get("tool_use_id")
                if tid in lanci and x.get("is_error"):  # lancio rifiutato: niente in sottofondo (difetto E)
                    lanci.pop(tid)
                    aperti.pop(tid, None)
                if tid in sveglie and x.get("is_error"):  # sveglia rifiutata: non suona
                    sveglie.pop(tid)
                elif tid in sveglie:  # l'ora vera la dà la piattaforma, anche per una sveglia con l'orario (`at`)
                    detto = risposta_sveglia(testo_di(x.get("content")))
                    if data(detto.get("fire_at")):
                        sveglie[tid][0] = data(detto["fire_at"]) + D.timedelta(minutes=3)
                    sveglie[tid][1] = detto.get("trigger_id")
                nome_suo = NOME_SFONDO.search(testo_di(x.get("content"))) if tid in lanci else None
                if nome_suo:
                    nomi[nome_suo[1]] = tid
                # la sveglia è suonata a metà turno ed è stata letta (difetto I). «origin:» = l'intestazione della notifica:
                # «scheduled trigger» da solo c'è in OGNI lettura, nella parte fissa della piattaforma (C19 G2-11)
                if tid in letture and "origin: scheduled trigger" in json.dumps(x.get("content"), ensure_ascii=False):
                    sveglie = {k: v for k, v in sveglie.items() if not suonata(v[0].isoformat(), quando)}
                    if suonata(s.get("sveglia_fino"), quando):
                        s.pop("sveglia_fino", None)
                        s.pop("sveglia_id", None)
        elif d.get("type") == "assistant":
            for x in d.get("message", {}).get("content", []):
                if x.get("type") == "text" and x.get("text", "").strip():
                    testi.append(x["text"])
                elif x.get("type") == "tool_use":
                    nome, inp, tid = x.get("name", ""), x.get("input") or {}, str(x.get("id") or f"r{n}")
                    strumenti.append(nome)
                    if nome in SVEGLIA_NOMI:
                        try:
                            rit = float(inp.get("delay_minutes") or 1)
                        except Exception:
                            rit = 1
                        sveglie[tid] = [quando + D.timedelta(minutes=rit + 3), None]
                    elif nome == SVEGLIA_VIA:  # cancellata da me: non suona più
                        via = inp.get("trigger_id")
                        sveglie = {k: v for k, v in sveglie.items() if v[1] != via}
                        if via and s.get("sveglia_id") == via:
                            s.pop("sveglia_fino", None)
                            s.pop("sveglia_id", None)
                    elif nome == "TaskStop":  # fermato da me: la notizia «finito» non arriva mai (22/12, contato aperto 4 ore)
                        finiti.add(nomi.get(str(inp.get("task_id") or inp.get("shell_id") or "")))
                    elif nome == "ReadNotifications":
                        letture.add(tid)
                    elif nome in SFONDO_NOMI or (nome in AIUTANTI and inp.get("run_in_background") is not False) \
                            or inp.get("run_in_background") is True:
                        lanci[tid] = quando.isoformat()
                        if nome in AIUTANTI:
                            agenti.add(tid)
    aperti.update(lanci)
    for tid in finiti:
        aperti.pop(tid, None)
    for tid in [k for k, v in aperti.items() if (data(v) or MAI) < ora - D.timedelta(hours=ORE_SFONDO)]:
        aperti.pop(tid)  # mai visto finire: dopo 4 ore non conta più
    s["agenti"] = sorted(t for t in agenti if t in aperti)  # C24-n: un aiutante finisce e sveglia la chat; un server acceso no
    s["aperti"], s["nomi"] = aperti, {k: v for k, v in nomi.items() if v in aperti}
    buone = [v for v in sveglie.values() if riparte(s, v[0].isoformat())]
    if buone:
        s["sveglia_fino"], s["sveglia_id"] = buone[-1][0].isoformat(), buone[-1][1]
    ultimo = str(dati.get("last_assistant_message") or "").strip()
    if ultimo and (not testi or testi[-1].strip() != ultimo):
        testi.append(ultimo)  # il registro può non avere ancora l'ultimo messaggio
    return s, testi, strumenti, inizio, chiave


def lavora_ancora(dati):
    """C24-n (Mario 24/12, B457 = 1): finito questo turno è CERTO che la chat riparte da sola? Un aiutante al lavoro (quando finisce la
    sveglia), oppure il modo acceso: con la sveglia entro un'ora, o senza sveglia quando `decidi` qui sotto la farà mettere. Un comando in
    sottofondo da solo (un server acceso non finisce mai), un promemoria lontano o a modo spento = la chat si FERMA: solo lì le domande vanno intere
    (tools/fine-turno.py, domande-chiare.py, nota-turno.py). Legge e non scrive; nel dubbio no: una domanda in più, mai una persa."""
    bt = dati.get("background_tasks")
    try:
        ora = adesso()
        s, testi = conta(dati, leggi(file_memoria(dati)), ora)[:2]
        if s.get("agenti") and not (isinstance(bt, list) and not bt):
            return True
        if not acceso(s, ora) or s.get("in_attesa"):
            return False
        if in_volo(s, ora):
            return data(s["sveglia_fino"]) < ora + D.timedelta(hours=1, minutes=5)
        voce = voce_del_piano(dati)  # '' = niente da fare senza Mario, il modo si ferma; None = non si sa
        return bool(voce) or voce is None and not aspetta_mario(testi)
    except Exception:  # noqa: BLE001
        return False


def decidi(dati):
    if dati.get("agent_id"):
        return ""
    f = file_memoria(dati)
    if not f:
        return ""
    s, ora = memoria(dati, f), adesso()
    prima = json.dumps(s, sort_keys=True)
    s, testi, strumenti, inizio, chiave = conta(dati, s, ora)
    if inizio == "sveglia" and s.get("attivo") and s.get("contato") != chiave:
        s["giri"], s["contato"] = s.get("giri", 0) + 1, chiave
    secondo = bool(dati.get("stop_hook_active"))
    voce = None if secondo else voce_del_piano(dati)
    dal_piano(s, voce, ora)
    if voce == "" and s.get("dal_piano") and s.get("attivo"):  # finite le voci libere: si ferma e lo dice, una volta sola
        s.update(attivo=False, spento="piano senza voci libere")
        scrivi(f, s)
        if not PIANO_FINITO.search("\n".join(testi[-1:])) and not aspetta_mario(testi):
            return (f"{SEGNO}: nel piano di lavoro non c'è più una voce da fare senza Mario, il modo si ferma. Aggiungi UNA riga per lui: "
                    f"«Piano finito» se `python3 -I tools/richieste.py piano` è vuoto, sennò «Nel piano restano solo cose tue: <quali>»; "
                    f"niente sveglia, riparte quando scrive.")
    libera = not (decisiva(testi) or (testi and domanda_nuova(testi[-1])) or s.get("in_attesa")
                  or in_volo(s, ora))  # con una domanda aspetta Mario, con la sveglia riparte già
    if voce and lavoro_finito(testi) and acceso(s, ora) and libera:  # una voce libera nel piano: il lavoro non è finito
        scrivi(f, s)
        return (f"{SEGNO}: «LAVORO FINITO» non è vero, nel piano c'è una voce da fare senza Mario: {voce}. Metti la sveglia "
                f"(send_later, delay_minutes 1, messaggio «da solo, piano: {voce}») e chiudi con UNA riga e il FONDO di tools/fine-turno.py. Se non si può "
                f"fare adesso, scrivi perché nel piano: `richieste.py riga … aspetta` (Mario) o `dopo` (un'altra voce).")
    if voce and testi and acceso(s, ora) and not s.get("in_attesa") and not in_volo(s, ora) \
            and (decisiva(testi) or domanda_nuova(testi[-1])):
        # Mario 22/12 20:01: «prima fa tutto quello che non c'è bisogno che rispondo io», poi la domanda in fondo e si ferma.
        scrivi(f, s)
        return (f"{SEGNO}: la domanda va PER ULTIMA (Mario 22/12) e nel piano c'è ancora una voce da fare senza di lui: {voce}. "
                f"La domanda resta scritta in «Aspetta Mario» e gliela rifai quando il lavoro libero è finito. Metti la sveglia "
                f"(send_later, delay_minutes 1, messaggio «da solo, piano: {voce}») e chiudi con UNA riga e il FONDO di tools/fine-turno.py. Se quella voce aspetta "
                f"la risposta, scrivilo nel piano: `richieste.py riga … aspetta` (Mario) o `dopo` (un'altra voce).")
    if lavoro_finito(testi) and cercato(testi):
        s["finito"] = True  # vale fino al prossimo messaggio di Mario (applica lo azzera)
    if inizio == "sveglia" and s.get("finito") and not [n for n in strumenti if n not in GIRO_VUOTO_OK]:
        # ripartito dopo «LAVORO FINITO» e niente da fare: il modo si chiude. Senza «LAVORO FINITO» un giro a vuoto
        # lascia il modo acceso (Mario 19/12: «vai avanti fino a quanto puoi»); conta nel tetto dei giri qui sopra.
        s["attivo"], s["spento"] = False, "giro a vuoto dopo LAVORO FINITO"
    if aspetta_mario(testi) and not in_volo(s, ora):  # con la sveglia messa sta finendo il lavoro libero
        s["in_attesa"] = True  # 🛑 nuova o LAVORO FINITO: si riparte solo dopo un messaggio di Mario
    if json.dumps(s, sort_keys=True) != prima:
        scrivi(f, s)
    if (s.get("attivo") and not dati.get("stop_hook_active") and not s.get("tetto_detto") and data(s.get("fino"))
            and not acceso(s, ora)
            and (s.get("giri", 0) >= MAX_GIRI or fine_modo(s) > ora - D.timedelta(hours=1))):
        s["tetto_detto"] = True  # Mario 20/12: «mi ritrovo sempre la chat ferma … senza un motivo»
        scrivi(f, s)
        if testi and FERMO_DETTO.search(testi[-1]):
            return ""  # l'ha già detto nel messaggio: chiederlo ancora faceva scrivere il finale due volte (C24-n, video del 24/12)
        perche = (f"{s.get('giri', 0)} ripartenze di fila senza un messaggio di Mario" if s.get("giri", 0) >= MAX_GIRI
                  else f"ora di fine {ora_roma(fine_modo(s))}")
        return (f"{SEGNO} al tetto ({perche}): il modo si ferma qui. Scrivi a Mario UNA riga (perché ti fermi; per "
                f"riprendere basta «continua da solo») e mandagli una notifica (PushNotification); niente sveglia.")
    bt = dati.get("background_tasks")
    sfondo = bool(bt if isinstance(bt, list) else s.get("aperti"))
    if secondo or not acceso(s, ora) or s.get("in_attesa") or in_volo(s, ora) or sfondo:
        return ""  # secondo giro: memoria aggiornata, ma mai un secondo blocco (difetto A)
    if lavoro_finito(testi):  # «LAVORO FINITO» senza la riga «Cercato:» (Mario 20/12)
        return (f"{SEGNO}: «LAVORO FINITO» senza la riga «Cercato:» (Mario 20/12: «non ragiona da solo in quello che "
                f"manca»). Prima cerca altro lavoro da fare da solo: passi aperti del piano non bloccati, voci di "
                f"docs/DA-FARE.md che non aspettano Mario, buchi, conflitti, funzioni mancanti, migliorie, prove "
                f"mancanti (skill nuova-funzione). Trovato: fallo, poi la sveglia (send_later, delay_minutes 1). "
                f"Niente: sopra «LAVORO FINITO» la riga «Cercato: <dove hai guardato; perché resta solo lavoro di "
                f"Mario o di Fable>».")
    return (f"{SEGNO} acceso fino alle {ora_roma(fine_modo(s))} ({chi_lo_vuole(s)}), "
            f"ripartenze {s.get('giri', 0)} di {MAX_GIRI}: manca la sveglia per ripartire. Metti send_later "
            f"(delay_minutes 1, messaggio «{f'da solo, piano: {voce}' if voce else SVEGLIA_TESTO}»), poi chiudi con UNA riga e il FONDO di tools/fine-turno.py, senza ripetere il messaggio. "
            f"Un 👉 DA FARE TU resta in sospeso e la sveglia va messa lo stesso. Niente sveglia solo se nel messaggio finale fai "
            f"TU una domanda a Mario (❓ DOMANDE o 🛑 nuova) o, se è tutto finito, con «LAVORO FINITO» nell'ultima riga.")


FERMO_DETTO = re.compile(r"\b(?:mi fermo|sono ferma|basta\W{0,4}continua da solo|scrivi\W{0,4}continua da solo)", re.I)  # non «il lavoro continua da solo»
MAI = D.datetime(2000, 1, 1, tzinfo=D.timezone.utc)


def main():
    modo = sys.argv[1]
    dati = json.load(sys.stdin)
    if modo == "prompt":
        return su_prompt(dati)
    motivo = decidi(dati)
    if motivo:
        print(json.dumps({"decision": "block", "reason": motivo}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
        sys.exit(0)
