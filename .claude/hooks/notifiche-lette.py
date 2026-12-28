#!/usr/bin/env python3
"""Notifiche lette prima di chiudere il turno (hook Stop, E357: Principale 572 il 10/11 ha rifatto a Mario una domanda
a cui aveva già risposto, perché un messaggio di un'altra chat aspettava in coda e non aveva chiamato ReadNotifications).
C9-13 P4 (14/12): una notifica fatta SOLO di sveglie («scheduled trigger», le mie send_later) non conta: arriva comunque
come turno nuovo e non porta risposte di Mario (4 blocchi falsi su 4 nel registro 12-14/12). Accanto a qualunque altra
voce (altre chat, GitHub, formato nuovo) blocca come prima: sbaglia dalla parte sicura.

Blocca la fine del turno UNA volta (uscita 2, una riga su stderr) se nella trascrizione l'ultima notifica messa in coda
(riga `queue-operation` «enqueue» con `queued-remote-notifications`: messaggi di altre chat, GitHub, sveglie) è più nuova
dell'ultima chiamata a `ReadNotifications`. Le notifiche aspettano la fine del turno: senza questo controllo il messaggio
a Mario parte senza saperle.
Sveglie che falliscono quando suonano (Mario 28/12: quella delle 07:13 di RVC Main respinta due giorni, ACCESS_DENIED, e
nessuno glielo ha detto; `da-solo.py` vede solo il rifiuto quando la sveglia viene MESSA). Una sveglia messa da questa chat,
con l'ora passata da 10 minuti e mai arrivata: ferma la fine del turno e fa leggere `get_trigger` (una voce sola); se dice
che è fallita o mai partita, vuole la riga a Mario. Al massimo 4 volte per la stessa sveglia (`.git/sveglie-mancate.json`).
Una chat che nessuno apre non se ne accorge: quelle le guarda chi legge ogni mattina i giri di tutte.
Secondo giro (`stop_hook_active`), trascrizione assente o illeggibile, qualunque errore: silenzio, uscita 0.
Prova: python3 -I tools/test-notifiche-lette.py
"""
import datetime
import json
import os
import re
import sys

SEGNO_CODA = "queued-remote-notifications"
STRUMENTO = "ReadNotifications"
RIASSUNTO = re.compile(r"<summary>(.*?)</summary>", re.S)


def solo_sveglie(contenuto):
    """C9-13 P4: True se la notifica in coda è fatta solo di sveglie («scheduled trigger (…): N»)."""
    m = RIASSUNTO.search(contenuto)
    if not m or "scheduled trigger" not in m.group(1):
        return False
    resto = re.sub(r"scheduled trigger \([^)]*\):\s*\d+", "", m.group(1))
    return not re.search(r"[A-Za-z][^():,]*:\s*\d+", resto)


def ultimi_orari(percorso):
    """→ (ora dell'ultima notifica in coda, ora dell'ultima ReadNotifications), testi ISO o ''."""
    coda = letta = ""
    with open(percorso, encoding="utf-8", errors="replace") as f:
        for riga in f:
            if '"queue-operation"' in riga and SEGNO_CODA in riga:
                d = json.loads(riga)
                testo = str(d.get("content", ""))
                if d.get("type") == "queue-operation" and d.get("operation") == "enqueue" \
                        and SEGNO_CODA in testo and not solo_sveglie(testo):
                    coda = max(coda, str(d.get("timestamp", "")))
            elif STRUMENTO in riga and '"tool_use"' in riga and '"assistant"' in riga:
                d = json.loads(riga)
                contenuto = (d.get("message") or {}).get("content")
                if d.get("type") == "assistant" and isinstance(contenuto, list) and any(
                        isinstance(x, dict) and x.get("type") == "tool_use"
                        and str(x.get("name", "")).endswith(STRUMENTO) for x in contenuto):
                    letta = max(letta, str(d.get("timestamp", "")))
    return coda, letta


METTE = ("send_later", "create_trigger", "update_trigger")
LEGGE = ("get_trigger", "list_triggers")
ARRIVATA = re.compile(r"\(trigger_id: (trig_\w+)\)")
MARGINE, INDIETRO, VOLTE = datetime.timedelta(minutes=10), datetime.timedelta(days=3), 4
PERCHE = {"ACCESS_DENIED": "la chat accetta solo i dispositivi fidati di Mario, nessuna sveglia la raggiunge: quel lavoro si fa al suo "
                           "primo messaggio, o lo prende un'altra chat del progetto; una chat nuova solo se la sceglie lui"}


def data(iso):
    try:
        d = datetime.datetime.fromisoformat(re.sub(r"(\.\d{6})\d+", r"\1", str(iso)).replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        return None


def ultima_cron(cron, dopo, fino):
    """L'ultima volta che una sveglia ripetuta doveva suonare fra `dopo` e `fino`; None = nessuna, o cron che non so leggere."""
    try:
        m = re.fullmatch(r"(?:CRON_TZ=(\S+)\s+)?(\S+) (\S+) (\S+) (\S+) (\S+)", cron.strip())
        from zoneinfo import ZoneInfo
        fuso = ZoneInfo(m[1] or "UTC")

        def valori(campo, a, b):
            fuori = set()
            for pezzo in campo.split(","):
                corpo, _, passo = pezzo.partition("/")
                da, _, al = ("%d-%d" % (a, b) if corpo == "*" else corpo).partition("-")
                fuori |= set(range(int(da), int(al or (b if passo else da)) + 1, int(passo or 1)))
            return fuori
        minuti, ore, giorni, mesi, sett = (valori(m[i], a, b) for i, a, b in ((2, 0, 59), (3, 0, 23), (4, 1, 31), (5, 1, 12), (6, 0, 7)))
        t = fino.replace(second=0, microsecond=0)
        while t > dopo:
            q = t.astimezone(fuso)
            g, s = q.day in giorni, q.isoweekday() % 7 in {v % 7 for v in sett}
            if q.minute in minuti and q.hour in ore and q.month in mesi and ((g or s) if "*" not in (m[4], m[6]) else (g and s)):
                return t
            t -= datetime.timedelta(minutes=1)
    except Exception:  # noqa: BLE001
        pass
    return None


def voci(testo):
    """Le sveglie dentro la risposta di uno strumento (una sola, un elenco, o la forma corta di send_later)."""
    try:
        d = json.loads(testo[testo.index("{"):testo.rindex("}") + 1])
    except ValueError:
        return []
    d = d.get("trigger") if isinstance(d.get("trigger"), dict) else d
    return [v for v in (d["data"] if isinstance(d.get("data"), list) else [d]) if isinstance(v, dict)]


def sveglie_mancate(percorso, adesso, finale=""):
    """→ [(id, ora attesa, cosa fare)]: sveglie messe da questa chat, ora passata, mai arrivate e non ancora dette a Mario."""
    s, chi, coda, letta = {}, {}, "", ""
    with open(percorso, encoding="utf-8", errors="replace") as f:
        for riga in f:
            if SEGNO_CODA in riga and '"enqueue"' in riga:
                coda = max(coda, str(json.loads(riga).get("timestamp", "")))
            if not ("trig_" in riga or "_trigger" in riga or "send_later" in riga or STRUMENTO in riga or "veglia" in riga):
                continue
            d = json.loads(riga)
            if d.get("isSidechain") or d.get("type") not in ("user", "assistant", "attachment"):
                continue
            q, c = str(d.get("timestamp", "")), (d.get("message") or {}).get("content")
            if d["type"] == "assistant":
                for b in c if isinstance(c, list) else []:
                    if b.get("type") == "text" and d["message"].get("stop_reason") == "end_turn" and re.search(r"svegli", b.get("text", ""), re.I):
                        for v in s.values():
                            v["detto"] = q
                    if b.get("type") != "tool_use":
                        continue
                    nome, inp = str(b.get("name")).rsplit("__", 1)[-1], b.get("input") or {}
                    if nome == STRUMENTO:
                        letta = max(letta, q)
                    if nome in METTE + LEGGE:
                        chi[b.get("id")] = (nome, inp)
                    if nome == "delete_trigger" or nome == "update_trigger" and inp.get("enabled") is False:
                        s.pop(str(inp.get("trigger_id")), None)
                continue
            for i in ARRIVATA.findall(riga):
                if i in s:
                    s[i]["vista"] = q
            for b in c if isinstance(c, list) else []:
                if not isinstance(b, dict) or b.get("tool_use_id") not in chi or b.get("is_error"):
                    continue
                (nome, inp), t = chi[b["tool_use_id"]], b.get("content")
                t = t if isinstance(t, str) else "\n".join(str(p.get("text", "")) for p in t or [] if isinstance(p, dict))
                for v in voci(t):
                    i = str(v.get("id") or v.get("trigger_id") or "")
                    if nome in METTE and i.startswith("trig_") and inp.get("enabled") is not False:
                        s[i] = {"nome": inp.get("name") or v.get("name") or (s.get(i) or {}).get("nome") or str(inp.get("message"))[:40],
                                "messa": q, "cron": v.get("cron_expression") or "",
                                "suona": v.get("fire_at") or v.get("run_once_at") or v.get("next_run_at") or ""}
                    elif nome in LEGGE and i in s:
                        s[i].update(letto=q, giro=v.get("last_run") or {}, fermo=v.get("suspension_reason") or v.get("ended_reason") or "")
    if coda > letta:
        return []  # una notifica ancora in coda può essere proprio la sveglia: si guarda al prossimo turno
    fuori = []
    for i, v in s.items():
        dopo = max(filter(None, (data(v["messa"]), adesso - INDIETRO)))
        attesa = ultima_cron(v["cron"], dopo, adesso - MARGINE) if v["cron"] else data(v["suona"])
        if not attesa or not dopo < attesa <= adesso - MARGINE or (data(v.get("vista")) or dopo) >= attesa:
            continue
        ora = ora_italiana(attesa.isoformat())
        if (data(v.get("letto")) or dopo) < attesa:
            fuori.append((i, attesa, f"SVEGLIA MANCATA: «{v['nome']}» doveva suonare alle {ora} e qui non è arrivata. Leggi com'è andata: get_trigger, trigger_id {i}."))
            continue
        giro = v["giro"]
        partita = data(giro.get("fired_at"))
        if partita and partita >= attesa - MARGINE and "FAILED" not in str(giro.get("status")):
            continue
        if max(v.get("detto", ""), v["letto"]) != v["letto"] or re.search(r"svegli", finale, re.I):
            continue
        motivo = str(giro.get("failure_reason") or "").replace("ROUTINE_RUN_FAILURE_REASON_", "") if partita and partita >= attesa - MARGINE else v["fermo"] or "non è mai partita"
        fuori.append((i, attesa, f"SVEGLIA FALLITA: «{v['nome']}» delle {ora}: {motivo}. Dillo a Mario in «⚠️ ATTENZIONE»: quale sveglia, perché, cosa "
                                 f"non è stato fatto e il rimedio" + (f" ({PERCHE[motivo]})" if motivo in PERCHE else "") + "."))
    return fuori


def da_dire(dati):
    """Le sveglie mancate da scrivere adesso, ognuna al massimo VOLTE volte."""
    trovate = sveglie_mancate(dati["transcript_path"], datetime.datetime.now(datetime.timezone.utc), str(dati.get("last_assistant_message") or ""))
    if not trovate:
        return []
    dove = os.path.join(os.environ.get("CLAUDE_PROJECT_DIR") or dati.get("cwd") or ".", ".git", "sveglie-mancate.json")
    try:
        with open(dove, encoding="utf-8") as f:
            conto = json.load(f)
    except (OSError, ValueError):
        conto = {}
    buone = []
    for i, attesa, testo in trovate:
        k = f"{i} {attesa.isoformat()} {testo[8:15]}"
        if conto.get(k, 0) < VOLTE:
            conto[k] = conto.get(k, 0) + 1
            buone.append(testo)
    try:
        with open(dove, "w", encoding="utf-8") as f:
            json.dump(conto, f)
    except OSError:
        pass
    return buone


def ora_italiana(iso):
    try:
        from zoneinfo import ZoneInfo
        quando = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return quando.astimezone(ZoneInfo("Europe/Rome")).strftime("%H:%M")
    except Exception:  # noqa: BLE001
        return iso[11:16] + " UTC"


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:  # noqa: BLE001
        return 0
    if dati.get("stop_hook_active") or not dati.get("transcript_path"):
        return 0
    mancate = da_dire(dati)
    if mancate:
        print("\n".join(mancate), file=sys.stderr)
        return 2
    coda, letta = ultimi_orari(dati["transcript_path"])
    if not coda or coda <= letta:
        return 0
    if os.environ.get("FORMA_FERMA") != "1":
        return 0  # C17 (21/12): la notifica fa ripartire da sola la chat appena il turno finisce; fermare fa solo un doppione
    print(f"Notifica non letta (in coda dalle {ora_italiana(coda)}: messaggio di un'altra chat o GitHub, E357): "
          "chiama ReadNotifications finché dice 0; se cambia qualcosa per Mario (domanda già risposta, lavoro già fatto), "
          "correggi il messaggio finale.", file=sys.stderr)
    return 2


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
