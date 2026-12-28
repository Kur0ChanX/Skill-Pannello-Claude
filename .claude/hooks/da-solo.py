#!/usr/bin/env python3
"""Modo «da solo» (C9, B14 = 2, Mario 14/12 16:10): con «continua da solo» lavoro senza aspettare un suo «vai avanti».

Dal 22/12 parte anche SENZA ordine (C16, Mario 01:42 «deve essere autonomo a capire cosa ha da fare»): se nel piano di
lavoro (tools/richieste.py prossima) c'è una voce di questa chat che si può fare senza di lui, il modo si accende da solo
per ORE_BASE ore dal suo ultimo messaggio, e la ripartenza nomina quella voce. «ferma» lo tiene spento fino a un ordine
o per ORE_BASE ore.

Come riparto: finito un pezzo, PRIMA del messaggio finale metto una sveglia (`send_later`, 1 minuto). Così ogni
resoconto resta l'ultimo messaggio del suo turno e i messaggi di Mario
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
  stop (Stop): chiede a `decidi` e, se la chat deve ripartire e manca la sveglia, ferma la fine del turno UNA volta.

UN POSTO SOLO (C24-zj, 24/12): `decidi` dice se finito il turno la chat riparte o aspetta Mario, e lo chiedono tutti: lo Stop,
tools/fine-turno.py PRIMA del messaggio (sveglia, titolo, domande in fondo), domande-chiare.py, nota-turno.py e titolo-giallo.py. Prima ognuno
aveva i suoi criteri e lo Stop leggeva le PAROLE del messaggio: la chat doveva scrivere a Mario, dopo il finale, frasi che servivano
solo al programma. Adesso contano i fatti: lavori in sottofondo, sveglia, piano, una domanda NUOVA nel messaggio.
      LAVORA   un aiutante al lavoro, la sveglia entro un'ora, o un comando in sottofondo con altro da fare
      RIPARTE  c'è da fare senza Mario (o senza piano non si sa) e manca la sveglia: va messa
      CONTINUA c'è una voce libera ma in questa chat la piattaforma rifiuta la sveglia (C24-zt, C24-yr): si prosegue nello stesso turno (C30,
               Mario 27/12 «perché ti sei fermato.?»: nove lavori in coda e il programma taceva). Lo Stop lo richiede solo se dalla volta
               prima è cambiata la voce in testa o c'è un commit nuovo: mai un giro a vuoto
      CERCA    ordine di Mario e nel piano niente di libero: prima di fermarsi cerca altro (Mario 20/12: «Si ferma dopo che ha fatto
               l'ultimo suo compitino, … non ragiona da solo in quello che manca»). Non ce n'è: `fine-turno.py --cercato "…"`, detto al
               programma e non a lui; vale finché Mario non chiede altro (una domanda o un «grazie» no) o nel piano entra una voce libera
      FERMA    aspetta Mario: ha una domanda nuova (❓ DOMANDE o 🛑; Mario 21/12) e niente da fare senza la risposta (22/12), ha cercato,
               oppure il modo è spento o al tetto
      👉 DA FARE TU, domande riproposte «🔁», 🔎 DA PROVARE e ⚠️ ATTENZIONE non fermano: restano in sospeso.
      Tetto: MAX_GIRI ripartenze di fila senza un messaggio di Mario; scadenza (ora detta, al massimo ORE_MAX ore
      dopo l'ultimo messaggio di Mario; senza ora ORE_BASE). Lì lo Stop chiede UNA volta di dirlo a Mario con una notifica: il
      modo non si ferma mai in silenzio (20/12).
      Legge anche i messaggi di Mario arrivati a metà turno (in coda), una volta sola ciascuno.
Messaggi degli aiutanti (agent_id) e testi di sistema: ignorati. Secondo giro (`stop_hook_active`) e qualunque errore:
silenzio, uscita 0. «Si ferma …», «fermati solo per …», «aspetta però X prima di Y» non spengono (prova del 20/12).
Ora finta per le prove: variabile DA_SOLO_ORA (ISO). Prova: python3 -I tools/test-da-solo.py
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
RISPOSTA = re.compile(r"^\s*(?:risposta\s+)?(?:[A-Z]{1,2}\d+\s*[:.]?\s*)?\d+\b|^\s*📮", I)
SALUTO = re.compile(r"^\W*(?:ok|okay|grazie|ok grazie|fatto|fatto salvato|sì|si|no|va bene|perfetto|bene)\W*$", I)
SISTEMA = re.compile(r"^\s*(?:<|\[(?!AVVIO\])|This session is being continued|Another Claude|Da Mod |Permission granted for this exact command)")

# Blocco che chiede a Mario, solo come intestazione a inizio riga (C9, difetto C). Riga uguale in spreco-token.py
# (prova B4 di tools/test-spreco-token.py). da-solo non lo usa per fermare: dal 21/12 ferma solo il blocco ❓ DOMANDE
# dell'ultimo messaggio (DOMANDA_FINE, aspetta_mario); 👉 DA FARE TU resta in sospeso e il modo va avanti.
DOMANDA_FINE = re.compile(r"(?m)^[\s>*_#]*❓\s*\**\s*DOMANDE")
TESTA_DOMANDA = re.compile(r"^[\s>*_#🔁]*DOMANDA\s+(?:[A-Z]{1,2})?\d")
ASPETTA = re.compile(r"(?m)^[\s>*_#]*(?:❓\s*DOMANDE|👉\s*DA FARE TU)")
# 🛑 nuova: una riga con 🛑 e «DOMANDA» o una scelta numerata; o «🛑 Ora metti Opus»: Fable ha finito e si ferma del tutto (Mario 25/12).
DECISIVA = re.compile(r"(?m)^(?=.*🛑)(?:.*\bDOMANDA\b|[\s*_]*\d+\s*[.·)]|[\s>*_#]*🛑[\s*_]*Ora metti Opus)")
ORA_OPUS = re.compile(r"(?m)^[\s>*_#]*🛑[\s*_]*Ora metti Opus")  # ferma anche con lavoro libero nel piano: quel lavoro tocca a Opus
SVEGLIA_NOMI = ("mcp__claude-code-remote__send_later",)
SVEGLIA_VIA = "mcp__claude-code-remote__delete_trigger"
# C24-zt (NZXT r33 e Concierge r52 di RVC, 23-24/12): una chat nata da troppe chat in fila («lineage depth 8 (limit 8)») non può mettersi
# sveglie, la piattaforma le rifiuta sempre. Visto il rifiuto, in quella chat la sveglia non si chiede più.
# C24-yr: anche «salvata, ma non parte»: la chat che può svegliare solo un dispositivo fidato di Mario (`wake_warning`).
RIFIUTO = re.compile(r"lineage[ _]depth|wake_warning.{0,60}won.t run", re.I)
SENZA_SVEGLIA = ("in questa chat la sveglia non si può mettere (la piattaforma la rifiuta): finché nel piano c'è lavoro libero vai avanti nello "
                 "stesso turno (te lo dice tools/fine-turno.py); mai chiudere facendoti scrivere da Mario di andare avanti")
LIMITE = (" Guarda prima `get_session` → `rate_limit_info.status`: se non è `allowed` finisci solo il pezzo iniziato, "
          "niente sveglia, e a Mario una riga (limite settimanale vicino; per proseguire «continua da solo»).")
SFONDO_NOMI = ("Workflow", "Monitor")
AIUTANTI = ("Agent", "Task")
FINITO = re.compile(r"<status>\s*(?:completed|failed|killed|stopped|cancell?ed|error)", I)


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


def memoria(dati, f, segna=True):
    """La memoria del modo; se il contenitore è nuovo e non c'è più, rifatta dal registro della chat (C21, giro del kit 23/12: di
    notte il contenitore moriva, la sveglia lo riapriva e il modo era spento senza una parola)."""
    if os.path.exists(f) or str(dati.get("session_id")) not in os.path.basename(str(dati.get("transcript_path"))):
        return leggi(f)  # il registro di un'altra sessione non conta: ogni chat ha il suo ordine
    try:
        s = dal_registro(dati["transcript_path"], adesso(), "prompt" in dati)
        if s:
            if not s.get("attivo"):
                dal_piano(s, voce_del_piano(dati), adesso())
            if segna:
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
    # Mario ha scritto: niente più attesa. La ricerca di altro lavoro fatta PRIMA vale ancora solo se non ha chiesto niente di nuovo
    s = dict(s, giri=0, ultimo_mario=ora.isoformat(), visto=ora.isoformat(), in_attesa=False, tetto_detto=False)
    grazie = "grazie" in testo.lower() and len(testo.split()) <= 3
    if (data(s.get("cercato")) or MAI) <= ora and not (tipo == "DOMANDA" or tipo == "NEUTRO" and grazie):
        s.pop("cercato", None)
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
    if s and acceso(s, adesso()) and not s.get("in_attesa") and voce_del_piano(dati) != "":
        if s.get("senza_sveglia"):
            return f"\n\n{SEGNO} acceso: {SENZA_SVEGLIA}."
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
                     f"Finito il pezzo, PRIMA del messaggio finale la sveglia (send_later, delay_minutes 1), se tools/fine-turno.py la chiede.")
        voce = voce_del_piano(dati) if acceso(s, ora) and not s.get("in_attesa") else ""
        if voce:
            if s.get("dal_piano") and k % OGNI_LIMITE == 1:  # il limite settimanale lo vede solo la chat, non un programma
                testo += LIMITE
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
              else SENZA_SVEGLIA + "." if n.get("senza_sveglia")
              else "metti la sveglia (send_later, delay_minutes 1) prima del messaggio finale, se tools/fine-turno.py la chiede."), giorno)
    elif quale and aperti:  # C19 T1bis P8 (F3): come lo Stop, niente sveglia
        di(f"{SEGNO} acceso fino alle {ora_roma(fine_modo(n))} ({chi_lo_vuole(n)}). "
           f"{aperti} lavori in sottofondo ancora aperti (aiutanti o comandi): niente sveglia finché "
           f"non finiscono, la loro notifica fa ripartire il turno. Domande di Mario, ❓ e 👉 restano in "
           f"sospeso: vai avanti col lavoro che non ne dipende.", giorno)
    elif quale and n.get("senza_sveglia"):
        di(f"{SEGNO} acceso fino alle {ora_roma(fine_modo(n))} ({chi_lo_vuole(n)}): {SENZA_SVEGLIA}.", giorno)
    elif quale:
        di(f"{SEGNO} acceso fino alle {ora_roma(fine_modo(n))} ({chi_lo_vuole(n)}). "
           f"Finito un pezzo: PRIMA del messaggio finale metti la sveglia "
           f"(send_later, delay_minutes 1, messaggio «{SVEGLIA_TESTO}»). Vale anche se Mario ti chiede "
           f"qualcosa (rispondi e continui) e se gli lasci un 👉 DA FARE TU (resta in sospeso). Niente sveglia solo "
           f"se nel messaggio finale fai TU una domanda a lui (❓ DOMANDE o 🛑: va per ultima, dopo tutto il lavoro "
           f"che non ne dipende) o se non resta niente da fare senza di lui: te lo dice tools/fine-turno.py.", giorno)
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
    righe = []
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # con -I la cartella dell'hook non c'è
    from fondo_registro import righe_dal_fondo
    for r in righe_dal_fondo(percorso):
        righe.append(r)
        if '"user"' not in r:
            continue
        d = jl(r)
        tipo = inizio_turno(d)
        if tipo:
            return righe[::-1], tipo, str(d.get("uuid") or d.get("timestamp") or "")
    return righe[::-1], None, ""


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


def decisiva(testi):
    """Una 🛑 nuova nel turno (quelle del blocco «⚠️ Aspettano te» sono vecchie e non contano; C16, E58: neanche le
    righe «🔁 te la ripropongo» di tools/riproponi.py, già chieste prima)."""
    return any(DECISIVA.search("\n".join(r for r in senza_aspettano(t).splitlines() if "🔁" not in r)) for t in testi)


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
    """Una ❓ DOMANDE nuova nell'ultimo messaggio (Mario 21/12) o una 🛑 nuova: la chat ha bisogno della sua risposta."""
    return decisiva(testi) or (bool(testi) and domanda_nuova(testi[-1]))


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
    """Legge il turno e aggiorna `s`: lavori in sottofondo aperti e sveglia che deve suonare. → (s, testi, inizio, chiave,
    passo = l'ultimo strumento usato nel turno)."""
    righe, inizio, chiave = turno(dati["transcript_path"])
    aperti = dict(s.get("aperti") or {})  # lavori in sottofondo: id → ora del lancio (anche fra un turno e l'altro)
    nomi = dict(s.get("nomi") or {})  # nome del lavoro in sottofondo (lo usa TaskStop) → id del lancio
    lanci, letture, finiti = {}, set(), set()  # id del lancio → ora; id delle ReadNotifications; id finiti
    agenti = set(s.get("agenti") or [])  # i lanci che sono aiutanti
    testi, passo = [], ""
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
                if tid in sveglie and RIFIUTO.search(testo_di(x.get("content"))):  # rifiutata per sempre (C24-zt)
                    s["senza_sveglia"] = True
                    sveglie.pop(tid)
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
                    passo = tid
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
    return s, testi, inizio, chiave, passo


def ultimo_commit(dati):
    """Il commit di adesso: uno nuovo vuol dire che la chat ha finito un pezzo. '' se non si sa."""
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=dati.get("cwd") or None, capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        return ""


LAVORA, RIPARTE, CONTINUA, CERCA, FERMA = "lavora", "riparte", "continua", "cerca", "ferma"


def stato(dati, s, ora, voce, testi):
    """Finito questo turno la chat riparte da sola? L'UNICO criterio (vedi in testa al file); nel dubbio FERMA: una domanda in più,
    mai una persa. Un server acceso non finisce mai e un promemoria lontano non è lavoro: da soli non bastano (C24-n)."""
    motore = dati.get("background_tasks")
    motore = motore if isinstance(motore, list) else None
    if s.get("agenti") and motore != []:  # quando finisce la sveglia lui
        return LAVORA
    if not acceso(s, ora) or s.get("in_attesa") or testi and ORA_OPUS.search(testi[-1]):
        return FERMA
    if in_volo(s, ora):
        return LAVORA if data(s["sveglia_fino"]) < ora + D.timedelta(hours=1, minutes=5) else FERMA
    sfondo = bool(s.get("aperti") if motore is None else motore)
    basta = aspetta_mario(testi) or bool(s.get("cercato"))
    if voce or (voce is None and not basta):  # Mario 22/12 20:01: «prima fa tutto quello che non c'è bisogno che rispondo io»
        return LAVORA if sfondo else RIPARTE if not s.get("senza_sveglia") else CONTINUA if voce else FERMA
    return FERMA if basta or sfondo else CERCA


NIENTE = ("`python3 -I tools/fine-turno.py --cercato \"<dove hai guardato e perché resta solo lavoro di Mario>\"`: lo dici al programma, "
          "nel messaggio per lui non va scritto")
SENNO = "Se quella voce non si può fare adesso, scrivilo nel piano: `richieste.py riga … aspetta` (Mario) o `dopo` (un'altra voce), poi rilancia tools/fine-turno.py."


def decidi(dati, segna=True):
    """→ {stato, riparte, sveglia (il testo da darle), senno (cosa fare se non serve), motivo (cosa manca, per la chat; '' = niente),
    finito (si ferma perché ha finito)}.
    `segna=False` guarda e non scrive: chi chiede prima del messaggio, o insieme allo Stop, riceve la stessa risposta dello Stop."""
    f = None if dati.get("agent_id") else file_memoria(dati)
    s, ora = memoria(dati, f, segna) if f else {}, adesso()
    prima = json.dumps(s, sort_keys=True)
    s, testi, inizio, chiave, passo = conta(dati, s, ora)
    if inizio == "sveglia" and s.get("attivo") and s.get("contato") != chiave:
        s["giri"], s["contato"] = s.get("giri", 0) + 1, chiave
    voce = voce_del_piano(dati)
    dal_piano(s, voce, ora)
    if voce:
        s.pop("cercato", None)  # lavoro nuovo: finito quello, si cerca di nuovo
    finito = bool(s.get("cercato")) and acceso(s, ora) and not s.get("in_attesa")
    if voce == "" and s.get("dal_piano") and s.get("attivo"):  # acceso dal piano, finite le voci libere: si ferma
        finito = acceso(s, ora) and not s.get("in_attesa")
        s.update(attivo=False, spento="piano senza voci libere")
    dove = stato(dati, s, ora, voce, testi)
    secondo = bool(dati.get("stop_hook_active"))
    if secondo and dove in (RIPARTE, CERCA):  # già detto e la sveglia non c'è: si ferma davvero, mai un secondo blocco (difetto A)
        dove = FERMA
    if dove == CONTINUA:
        qui = {"stop": [passo, testi[-1][-200:] if testi else ""], "voce": voce, "commit": ultimo_commit(dati)}
        prima_volta = s.get("continua") or {}
        if segna or prima_volta.get("stop") != qui["stop"]:  # gli altri controlli dello stesso Stop leggono la risposta già data
            if secondo and [prima_volta.get("voce"), prima_volta.get("commit")] == [voce, qui["commit"]]:
                dove = FERMA  # da quando gliel'ho chiesto non è andato avanti niente
            else:
                s["continua"], s["giri"] = qui, s.get("giri", 0) + 1
    chiede = aspetta_mario(testi)
    if dove == FERMA and acceso(s, ora) and (chiede or s.get("cercato")) and not in_volo(s, ora):
        s["in_attesa"] = True  # si riparte solo dopo un messaggio di Mario
    sveglia = senno = motivo = ""
    if dove == RIPARTE:
        sveglia = f"da solo, piano: {voce}" if voce else SVEGLIA_TESTO
        senno = (SENNO
                 if voce else f"Se senza di lui non resta niente da fare: {NIENTE}.")
        motivo = (f"{SEGNO} acceso fino alle {ora_roma(fine_modo(s))} ({chi_lo_vuole(s)}), ripartenze {s.get('giri', 0)} di {MAX_GIRI}: "
                  f"manca la sveglia per ripartire. Metti send_later (delay_minutes 1, messaggio «{sveglia}»), poi chiudi con UNA riga e "
                  f"il FONDO di tools/fine-turno.py, senza ripetere il messaggio. "
                  + ("La domanda va PER ULTIMA (Mario 22/12): resta scritta in «Aspetta Mario» e gliela fai quando il lavoro libero è finito. "
                     if chiede else "Un 👉 DA FARE TU resta in sospeso e la sveglia va messa lo stesso. ") + senno)
    elif dove == CONTINUA:
        senno = SENNO
        motivo = (f"{SEGNO} acceso fino alle {ora_roma(fine_modo(s))} ({chi_lo_vuole(s)}), ripartenze {s.get('giri', 0)} di {MAX_GIRI}: qui la sveglia è "
                  f"rifiutata, quindi non si chiude finché c'è lavoro libero. Nel piano: {voce}. Fallo adesso, nello stesso turno. A Mario intanto una "
                  f"riga su cosa è finito, o la risposta alla sua domanda; il resoconto intero quando ti fermi davvero. "
                  + ("La domanda va PER ULTIMA (Mario 22/12): resta scritta in «Aspetta Mario» e gliela fai quando il lavoro libero è finito. "
                     if chiede else "") + senno + (LIMITE if s.get("dal_piano") and s.get("giri", 0) % OGNI_LIMITE == 1 else ""))
    elif dove == CERCA:
        motivo = (f"{SEGNO}: nel piano non c'è più una voce libera. Prima di fermarti cerca altro lavoro da fare senza Mario (20/12: «non "
                  f"ragiona da solo in quello che manca»): passi aperti dei lavori, docs/DA-FARE.md, buchi, conflitti, "
                  f"prove mancanti. Trovato: scrivilo nel piano e vai avanti, o la sveglia (send_later, "
                  f"delay_minutes 1). Funzioni nuove e migliorie: le proponi, non le fai. Niente: {NIENTE}. Se il messaggio è già scritto, chiudi con UNA riga senza ripeterlo.")
    elif (dove == FERMA and s.get("attivo") and (not secondo or s.get("continua")) and not s.get("tetto_detto") and data(s.get("fino"))
            and not acceso(s, ora)
            and (s.get("giri", 0) >= MAX_GIRI or fine_modo(s) > ora - D.timedelta(hours=1))):
        s["tetto_detto"] = True  # Mario 20/12: «mi ritrovo sempre la chat ferma … senza un motivo»
        perche = (f"{s.get('giri', 0)} ripartenze di fila senza un messaggio di Mario" if s.get("giri", 0) >= MAX_GIRI
                  else f"ora di fine {ora_roma(fine_modo(s))}")
        if not (testi and FERMO_DETTO.search(testi[-1])):  # già detto nel messaggio: chiederlo ancora lo faceva scrivere due volte (C24-n)
            motivo = (f"{SEGNO} al tetto ({perche}): il modo si ferma qui. Scrivi a Mario UNA riga (perché ti fermi; per "
                      f"riprendere basta «continua da solo») e mandagli una notifica (PushNotification); niente sveglia.")
    if segna and f and json.dumps(s, sort_keys=True) != prima:
        scrivi(f, s)
    return {"stato": dove, "riparte": dove in (LAVORA, RIPARTE, CONTINUA), "sveglia": sveglia, "senno": senno, "motivo": motivo,
            "finito": finito and dove == FERMA}


def lavora_ancora(dati):
    """Finito questo turno la chat riparte da sola? (`decidi`, senza scrivere); nel dubbio no."""
    try:
        return decidi(dati, segna=False)["riparte"]
    except Exception:  # noqa: BLE001
        return False


def segna_cercato(dati, dove):
    """`tools/fine-turno.py --cercato "…"`: altro lavoro senza Mario non ce n'è. → '' preso (o modo spento: non serve), sennò cosa manca."""
    if len(" ".join(str(dove).split())) < 30:
        return "--cercato: scrivi dove hai guardato e perché non resta niente (almeno 30 lettere)"
    f, ora = file_memoria(dati), adesso()
    s = memoria(dati, f) if f else {}
    if acceso(s, ora):
        scrivi(f, dict(s, cercato=ora.isoformat()))
    return ""


FERMO_DETTO = re.compile(r"\b(?:mi fermo|sono ferma|basta\W{0,4}continua da solo|scrivi\W{0,4}continua da solo)", re.I)  # non «il lavoro continua da solo»
MAI = D.datetime(2000, 1, 1, tzinfo=D.timezone.utc)


def main():
    modo = sys.argv[1]
    dati = json.load(sys.stdin)
    if modo == "prompt":
        return su_prompt(dati)
    motivo = "" if dati.get("agent_id") or not file_memoria(dati) else decidi(dati)["motivo"]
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
