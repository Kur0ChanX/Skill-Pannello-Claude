#!/usr/bin/env python3
"""Modo «da solo» (C9, B14 = 2, Mario 14/12 16:10): con «continua da solo» lavoro senza aspettare un suo «vai avanti».

Come riparto: finito un pezzo, PRIMA del messaggio finale metto una sveglia (`send_later`, 1 minuto). Così ogni
resoconto resta l'ultimo messaggio del suo turno (l'app nasconde il testo fra gli strumenti) e i messaggi di Mario
entrano fra un turno e l'altro (aspettano la fine del turno: regola «turni brevi»). Mai un turno lungo ore.

Due modi, memoria PER SESSIONE in <git>/.git/da-solo/<session_id>.json:
  prompt (UserPromptSubmit): legge il messaggio di Mario:
      ORDINE  «continua da solo», «vai avanti», «fai un altro po'», «ti fermi alle 14» → acceso
      FERMA   «ferma», «fermati», «pausa», «aspetta», «basta», «stop», «non continuare» → spento
      DOMANDA una frase con «?» o che inizia con cosa/dove/quale/…                     → spento
      il resto (richiesta nuova, risposta a una scelta, «ok», aggiunte)               → resta com'è (B14 = 2)
      Conta l'ULTIMO comando del messaggio: «pausa pranzo, continua da solo» = acceso.
      Acceso: ricorda la sveglia con una riga di contesto.
  stop (Stop): acceso e nessuna sveglia in questo turno → ferma la fine del turno UNA volta e chiede la sveglia.
      Non chiede niente se nel turno c'è: ❓ DOMANDE, 👉 DA FARE TU, una 🛑 nuova (non quelle di «⚠️ Aspettano te»),
      una domanda a Mario nelle ultime righe, «LAVORO FINITO» (poi resta in attesa finché Mario scrive), oppure
      una sveglia o un lavoro in sottofondo ancora aperto (aiutante, Workflow, Monitor, comando in sottofondo).
      🔎 DA PROVARE e ⚠️ ATTENZIONE non fermano (sono informazioni, il lavoro va avanti).
      Tetto: MAX_GIRI ripartenze di fila senza un messaggio di Mario; scadenza (ora detta, al massimo ORE_MAX ore
      dopo l'ultimo messaggio di Mario; senza ora ORE_BASE); una ripartenza che non usa strumenti chiude il modo.
      Legge anche i messaggi di Mario arrivati a metà turno (in coda), una volta sola ciascuno.
Messaggi degli aiutanti (agent_id) e testi di sistema: ignorati. Secondo giro (`stop_hook_active`) e qualunque errore:
silenzio, uscita 0. Ora finta per le prove: variabile DA_SOLO_ORA (ISO). Prova: python3 -I tools/test-da-solo.py
Storia: prototipo e 81 casi veri in archivio/C9/rapporti/16-*; scelta della sveglia in docs/lavori-in-corso/C9-*.md.
"""
import datetime as D, json, os, re, sys

ORE_BASE = 4      # senza ora detta: 4 ore dall'ordine
ORE_MAX = 8       # anche con un'ora detta, mai più di 8 ore dall'ultimo messaggio di Mario
MAX_GIRI = 10     # ripartenze di fila senza un messaggio di Mario
SEGNO = "Modo «da solo»"
SVEGLIA_TESTO = "da solo: riprendi dal punto esatto del lavoro in corso"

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
# senza «?»: solo parole che chiedono sempre («perché», «come», «quando» possono anche spiegare)
CHIEDE = re.compile(r"^\s*(?:ma\s+)?(?:cosa|che\s+cosa|come\s+mai|dove|quale|quali|quanto|quanti|pensi\s+che|si\s+può|"
                    r"è\s+vero)\b", I)
RISPOSTA = re.compile(r"^\s*(?:risposta\s+)?(?:B\d+\s*[:.]?\s*)?\d+\b|^\s*📮", I)
SALUTO = re.compile(r"^\W*(?:ok|okay|grazie|ok grazie|fatto|fatto salvato|sì|si|no|va bene|perfetto|bene)\W*$", I)
SISTEMA = re.compile(r"^\s*(?:<|\[|This session is being continued|Another Claude|Da Mod )")

ASPETTA = re.compile(r"❓\s*DOMANDE|👉\s*DA FARE TU|LAVORO FINITO")
SVEGLIA_NOMI = ("mcp__claude-code-remote__send_later",)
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
            out.append((f, "?" in f or bool(CHIEDE.search(f))))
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
    s = dict(s, giri=0, ultimo_mario=ora.isoformat(), visto=ora.isoformat(), in_attesa=False)
    if tipo == "ORDINE":
        s.update(attivo=True, fino=scadenza(fine, ora).isoformat(), frase=testo.strip()[:80])
    elif tipo in ("FERMA", "DOMANDA"):
        s.update(attivo=False, spento=tipo, frase=testo.strip()[:80])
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


def su_prompt(dati):
    if dati.get("agent_id"):  # brief di un aiutante: non sono parole di Mario
        return 0
    f = file_memoria(dati)
    if not f:
        return 0
    s, ora = leggi(f), adesso()
    n = applica(s, str(dati.get("prompt", "")), ora)
    if n is not s:
        scrivi(f, n)
    if acceso(n, ora) and not n.get("in_attesa"):
        testo = (f"{SEGNO} acceso fino alle {ora_roma(fine_modo(n))} (Mario: «{n.get('frase', '')[:50]}»). "
                 f"Finito un pezzo, se non chiedi niente a Mario: PRIMA del messaggio finale metti la sveglia "
                 f"(send_later, delay_minutes 1, messaggio «{SVEGLIA_TESTO}»). "
                 f"Con ❓ DOMANDE, 🛑, 👉 DA FARE TU o «LAVORO FINITO» nell'ultima riga: niente sveglia.")
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": testo}},
                         ensure_ascii=False))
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
    if d.get("type") != "user" or d.get("isMeta") or d.get("isSidechain"):
        return None
    c = d.get("message", {}).get("content")
    if isinstance(c, list) and any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
        return None
    t = testo_di(c)
    if not t.strip():
        return None
    if t.lstrip().startswith("<task-notification>"):
        return "sveglia" if "scheduled trigger" in t else "notifica"
    return "mario" if classifica(t)[0] != "IGNORA" else None


def turno(percorso):
    """(righe del turno in corso, come è iniziato, chiave della riga d'inizio)."""
    with open(percorso, encoding="utf-8", errors="replace") as h:
        righe = h.read().splitlines()
    for i in range(len(righe) - 1, -1, -1):
        if '"user"' not in righe[i]:
            continue
        d = jl(righe[i])
        tipo = inizio_turno(d)
        if tipo:
            return righe[i + 1:], tipo, str(d.get("uuid") or d.get("timestamp") or i)
    return righe, None, ""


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


def decidi(dati):
    if dati.get("agent_id") or dati.get("stop_hook_active"):
        return ""
    f = file_memoria(dati)
    if not f:
        return ""
    s, ora = leggi(f), adesso()
    prima = dict(s)
    righe, inizio, chiave = turno(dati["transcript_path"])
    testi, strumenti, sveglia, lanciati, finiti = [], [], False, 0, 0
    for r in righe:
        d = jl(r)
        if d.get("isSidechain"):
            continue
        if d.get("type") == "attachment" and d.get("attachment", {}).get("type") == "queued_command":
            a = d["attachment"]
            p = testo_di(a.get("prompt"))
            quando = data(a.get("timestamp") or d.get("timestamp") or "")
            if a.get("origin", {}).get("kind") == "human" and quando and quando > (data(s.get("visto")) or MAI):
                s = applica(s, p, quando)
            elif "<task-notification>" in p and FINITO.search(p):
                finiti += 1
        elif d.get("type") == "user" and FINITO.search(testo_di(d.get("message", {}).get("content"))) \
                and "<task-notification>" in testo_di(d.get("message", {}).get("content")):
            finiti += 1
        elif d.get("type") == "assistant":
            for x in d.get("message", {}).get("content", []):
                if x.get("type") == "text" and x.get("text", "").strip():
                    testi.append(x["text"])
                elif x.get("type") == "tool_use":
                    nome, inp = x.get("name", ""), x.get("input") or {}
                    strumenti.append(nome)
                    if nome in SVEGLIA_NOMI:
                        sveglia = True
                    elif nome in SFONDO_NOMI or (nome in AIUTANTI and inp.get("run_in_background") is not False) \
                            or inp.get("run_in_background") is True:
                        lanciati += 1
    if inizio == "sveglia" and s.get("attivo") and s.get("contato") != chiave:
        s["giri"], s["contato"] = s.get("giri", 0) + 1, chiave
    if inizio == "sveglia" and not [n for n in strumenti if n not in GIRO_VUOTO_OK]:
        s["attivo"], s["spento"] = False, "giro a vuoto"  # ripartito e niente da fare: il modo si chiude
    if aspetta_mario(testi):
        s["in_attesa"] = True  # domanda, passo a mano o LAVORO FINITO: si riparte solo dopo un messaggio di Mario
    if s != prima:
        scrivi(f, s)
    if not acceso(s, ora) or s.get("in_attesa") or sveglia or lanciati > finiti:
        return ""
    return (f"{SEGNO} acceso fino alle {ora_roma(fine_modo(s))} (Mario: «{s.get('frase', '')[:50]}»), "
            f"ripartenze {s.get('giri', 0)} di {MAX_GIRI}: manca la sveglia per ripartire. Metti send_later "
            f"(delay_minutes 1, messaggio «{SVEGLIA_TESTO}»), poi rimanda intero il messaggio finale (quello di prima "
            f"resta nascosto fra gli strumenti). Se è tutto finito: «LAVORO FINITO» nell'ultima riga; se aspetti "
            f"Mario: la domanda nel blocco ❓ DOMANDE.")


MAI = D.datetime(2000, 1, 1, tzinfo=D.timezone.utc)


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
