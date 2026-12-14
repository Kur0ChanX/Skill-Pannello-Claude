#!/usr/bin/env python3
"""C9-16 · «Da solo» resta acceso (correzione del prototipo C9-13 P1).

Due modi, memoria PER SESSIONE in <git>/.git/da-solo/<session_id>.json:
  prompt (UserPromptSubmit): legge il messaggio di Mario e lo classifica:
      ORDINE  «continua da solo», «vai avanti», «fai un altro po'», «ti fermi alle 14» → acceso
      FERMA   «ferma», «fermati», «pausa», «aspetta», «basta», «stop», «non continuare» → spento
      DOMANDA una frase con «?» o che inizia con perché/come/cosa/...                   → spento
      ALTRO   una richiesta nuova                                                       → spento
      NEUTRO  risposta a una scelta («1», «B12: 2», «📮 Risposta…»), «ok», «grazie»,
              aggiunta al lavoro («anche…», «e…», «poi…», «in generale…»)            → resta com'è
      Conta l'ULTIMO comando del messaggio: «pausa pranzo, continua da solo» = acceso.
  stop (Stop): col modo acceso il turno riparte (decision block) se NON c'è:
      un ❓ DOMANDE, un 👉 DA FARE TU, una 🛑 nuova (quelle già in «⚠️ Aspettano te» non contano),
      una domanda a Mario nelle ultime righe, «LAVORO FINITO», una sveglia o lavoro in sottofondo.
      🔎 DA PROVARE e ⚠️ ATTENZIONE NON fermano (sono informazioni, il lavoro va avanti).
      Tetto: MAX_GIRI ripartenze di fila senza un messaggio di Mario; scadenza (ora detta, al massimo
      ORE_MAX ore dopo; senza ora ORE_BASE); stop se l'ultima ripartenza non ha usato nessuno strumento.
      Legge anche i messaggi di Mario arrivati a metà turno (in coda), una volta sola ciascuno.
Messaggi degli aiutanti (agent_id) e testi di sistema: ignorati. Qualunque errore: silenzio, uscita 0.
Ora finta per le prove: variabile DA_SOLO_ORA (ISO).
"""
import datetime as D, json, os, re, sys

ORE_BASE = 4      # senza ora detta: 4 ore dall'ordine (come C9-13; Mario non ha ancora scelto)
ORE_MAX = 8       # anche con un'ora detta, mai più di 8 ore dall'ultimo messaggio di Mario
MAX_GIRI = 10     # ripartenze di fila senza un messaggio di Mario (~10 turni da ≤20 min = ~3 h)
SEGNO = "Modo «da solo»"

I = re.I
APRI = r"(?:(?:ok|okay|sì|si|poi|e|ed|allora|bene|perfetto|dai|ora|adesso|no|vai|anzi|\d+)[\s,.!:]+)*"
ORDINI = [
    re.compile(r"\bvai\s+avanti\b", I),
    re.compile(r"^\s*" + APRI + r"(?:continua|prosegui|procedi)\b", I),
    re.compile(r"\b(?:vai|lavora|fai|continua|prosegui|procedi)\b[^.?!\n]{0,60}\bda\s+sol[oa]\b", I),
    re.compile(r"\bfai\s+(?:un\s+)?altro\s+po", I),
    re.compile(r"\bnon\s+(?:ti\s+fermare|fermarti)\b", I),
    re.compile(r"\b(?:avanti|vai)\s+tu\b", I),
]
NON_ORDINE = re.compile(r"\b(?:se|non|quando|perché)\s+(?:\w+\s+){0,2}$", I)  # «se vai avanti…», «non vai avanti»
ORA_FINE = re.compile(r"\b(?:fino\s+(?:alle|al\b[^.?!\n]{0,25}?\bdelle)|ti\s+fermi\s+alle|fermati\s+alle|smetti\s+alle)"
                      r"\s*(\d{1,2})(?:[:.](\d{2}))?", I)
FERMI = [
    re.compile(r"^\s*" + APRI + r"(?:ferma(?:ti)?|fermo|stop|basta(?!\s+che)|pausa|aspetta(?:mi)?|alt|stai\s+fermo)\b", I),
    re.compile(r"(?<!non )\bfermati\b(?!\s+alle)", I),
    re.compile(r"\bnon\s+(?:continuare|andare\s+avanti|proseguire|ripartire)\b", I),
]
# senza «?»: solo parole che chiedono sempre («perché», «come», «quando» possono anche spiegare: «perché con la domanda…»)
CHIEDE = re.compile(r"^\s*(?:ma\s+)?(?:cosa|che\s+cosa|come\s+mai|dove|quale|quali|quanto|quanti|pensi\s+che|si\s+può|"
                    r"è\s+vero)\b", I)
RISPOSTA = re.compile(r"^\s*(?:risposta\s+)?(?:B\d+\s*[:.]?\s*)?\d+\b|^\s*📮", I)
SALUTO = re.compile(r"^\W*(?:ok|okay|grazie|ok grazie|fatto|fatto salvato|sì|si|no|va bene|perfetto|bene)\W*$", I)
# aggiunta al lavoro: inizia con «e/poi/anche/in generale…», o è corta (≤8 parole) con «anche/pure/più aiutanti».
# Un messaggio lungo con «anche» dentro è una richiesta nuova («Vai una ricerca lunga… poi anche per…»).
AGGIUNTA = re.compile(r"^\s*(?:e|ed|poi|inoltre|anche|in\s+generale|da\s+ora\s+in\s+poi)\b", I)
AGGIUNTA_CORTA = re.compile(r"\b(?:anche|pure|in più|più aiutanti)\b", I)
SISTEMA = re.compile(r"^\s*(?:<|\[|This session is being continued|Another Claude|Da Mod )")

ASPETTA = re.compile(r"❓\s*DOMANDE|👉\s*DA FARE TU|LAVORO FINITO")
SVEGLIA = re.compile(r'"name":\s*"(?:mcp__claude-code-remote__send_later|Workflow|Monitor)"|"run_in_background":\s*true')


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
            out.append((f, "?" in f or bool(CHIEDE.search(f))))
    return out


def classifica(testo):
    """('ORDINE', fine|None) · ('FERMA',) · ('DOMANDA',) · ('ALTRO',) · ('NEUTRO',) · ('IGNORA',)"""
    t = (testo or "").strip()
    if not t or SISTEMA.search(t):
        return ("IGNORA", None)
    ultimo, pos, base = None, -1, 0
    domanda = False
    for f, chiede in frasi(t):
        domanda |= chiede
        if not chiede:
            for pezzo_m in re.finditer(r"[^,]+", f):  # anche dopo una virgola il comando è «a inizio frase»
                pezzo, p0 = pezzo_m.group(0), base + pezzo_m.start()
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
        m = ORA_FINE.search(t)
        return ("ORDINE", (int(m[1]), int(m[2] or 0)) if m and int(m[1]) < 24 and int(m[2] or 0) < 60 else None)
    if ultimo == "FERMA":
        return ("FERMA", None)
    if RISPOSTA.search(t) or SALUTO.search(t):
        return ("NEUTRO", None)
    if domanda:
        return ("DOMANDA", None)
    if AGGIUNTA.search(t) or (AGGIUNTA_CORTA.search(t) and len(t.split()) <= 8):
        return ("NEUTRO", None)
    return ("ALTRO", None)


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


def applica(s, testo, ora):
    tipo, fine = classifica(testo)
    if tipo == "IGNORA":
        return s
    s = dict(s, giri=0, ultimo_mario=ora.isoformat(), visto=ora.isoformat())
    if tipo == "ORDINE":
        s.update(attivo=True, fino=scadenza(fine, ora).isoformat(), frase=testo.strip()[:80])
    elif tipo in ("FERMA", "DOMANDA", "ALTRO"):
        s.update(attivo=False, spento=tipo, frase=testo.strip()[:80])
    return s


def su_prompt(dati):
    if dati.get("agent_id"):  # brief di un aiutante: non sono parole di Mario
        return 0
    f = file_memoria(dati)
    if f:
        s = leggi(f)
        n = applica(s, str(dati.get("prompt", "")), adesso())
        if n is not s:
            scrivi(f, n)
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


def turno(percorso):
    """Righe dall'ultimo messaggio vero di Mario (non risultati, non avvisi di hook, non aiutanti)."""
    with open(percorso, encoding="utf-8", errors="replace") as h:
        righe = h.read().splitlines()
    for i in range(len(righe) - 1, -1, -1):
        if '"user"' not in righe[i]:
            continue
        d = jl(righe[i])
        if d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain"):
            continue
        t = testo_di(d.get("message", {}).get("content"))
        if t and classifica(t)[0] != "IGNORA":
            return righe[i + 1:]
    return righe


def senza_aspettano(t):
    """Toglie la sezione «⚠️ Aspettano te» (righe vecchie che aspettano Mario, ripetute in ogni messaggio)."""
    out, salta = [], False
    for r in t.splitlines():
        if "Aspettano te" in r:
            salta = True
            continue
        if salta and (r.startswith("───") or r.startswith("#") or r.strip().startswith(("✅", "❓", "👉", "🔎", "💡"))):
            salta = False
        if not salta:
            out.append(r)
    return "\n".join(out)


def aspetta_mario(testi):
    for t in testi:
        t = senza_aspettano(t)
        if ASPETTA.search(t) or "🛑" in t:
            return True
    if testi:  # domanda a Mario senza blocco: una delle ultime 3 righe finisce con «?»
        righe = [r.strip() for r in senza_aspettano(testi[-1]).splitlines() if r.strip() and not r.startswith("```")]
        if any(r.rstrip("*_ )»").endswith("?") for r in righe[-3:]):
            return True
    return False


MAI = D.datetime(2000, 1, 1, tzinfo=D.timezone.utc)


def data(x):
    try:
        return D.datetime.fromisoformat(str(x).replace("Z", "+00:00"))
    except Exception:
        return None


def decidi(dati):
    if dati.get("agent_id"):
        return ""
    f = file_memoria(dati)
    if not f:
        return ""
    s, ora = leggi(f), adesso()
    prima = dict(s)
    righe = turno(dati["transcript_path"])
    testi, ultimo_rilancio, strumenti_dopo = [], None, 0
    for r in righe:
        d = jl(r)
        if d.get("isSidechain"):
            continue
        if d.get("type") == "attachment" and d.get("attachment", {}).get("type") == "queued_command":
            a = d["attachment"]
            ts = a.get("timestamp") or d.get("timestamp") or ""
            quando = data(ts)
            if a.get("origin", {}).get("kind") == "human" and quando and quando > (data(s.get("visto")) or MAI):
                s = applica(s, testo_di(a.get("prompt")), quando)
        elif d.get("type") == "user" and d.get("isMeta") and SEGNO in testo_di(d.get("message", {}).get("content")):
            ultimo_rilancio, strumenti_dopo, testi = True, 0, []
        elif d.get("type") == "assistant":
            for x in d.get("message", {}).get("content", []):
                if x.get("type") == "text" and x.get("text", "").strip():
                    testi.append(x["text"])
                elif x.get("type") == "tool_use":
                    strumenti_dopo += 1
    if s != prima:  # messaggi in coda applicati: salvo subito
        scrivi(f, s)
    if not s.get("attivo"):
        return ""
    fino = min(D.datetime.fromisoformat(s["fino"]),
               D.datetime.fromisoformat(s.get("ultimo_mario", s["fino"])) + D.timedelta(hours=ORE_MAX))
    if ora >= fino or s.get("giri", 0) >= MAX_GIRI:
        return ""
    if ultimo_rilancio and strumenti_dopo == 0:  # giro a vuoto: ripartito e non ha fatto niente
        return ""
    if aspetta_mario(testi):
        return ""
    if any(SVEGLIA.search(r) for r in righe if '"tool_use"' in r and '"isSidechain":true' not in r.replace(" ", "")):
        return ""
    s["giri"] = s.get("giri", 0) + 1
    scrivi(f, s)
    from zoneinfo import ZoneInfo
    h = fino.astimezone(ZoneInfo("Europe/Rome")).strftime("%H:%M")
    return (f"{SEGNO} acceso fino alle {h} (Mario: «{s.get('frase', '')[:50]}»), ripartenza {s['giri']} di {MAX_GIRI}. "
            f"Continua col prossimo passo del lavoro in corso, senza riscrivere il resoconto. "
            f"Se è davvero tutto finito, scrivi «LAVORO FINITO» nell'ultima riga.")


def main():
    try:
        modo = sys.argv[1]
        dati = json.load(sys.stdin)
        if modo == "prompt":
            return su_prompt(dati)
        motivo = decidi(dati)
        if motivo:
            print(json.dumps({"decision": "block", "reason": motivo}, ensure_ascii=False))
        return 0
    except Exception:
        return 0


if __name__ == "__main__":
    sys.exit(main())
