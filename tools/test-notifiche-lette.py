#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/notifiche-lette.py (E357): notifiche in coda lette prima di chiudere il turno.
# Trascrizioni finte, scritte qui: nessun file vero del progetto. Uso: python3 -I tools/test-notifiche-lette.py
import json, os, subprocess, sys, tempfile

os.environ["FORMA_FERMA"] = "1"  # C17: qui il difetto si deve vedere; allo Stop vero è una nota (tools/test-nota-turno.py)

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "notifiche-lette.py")
ok_n = 0
CODA = ("<task-notification>\n<task-type>queued-remote-notifications</task-type>\n<status>pending</status>\n"
        "<summary>1 unread notification (message from another Claude session: 1)</summary>\n</task-notification>")


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def in_coda(ora, testo=CODA):
    return {"type": "queue-operation", "operation": "enqueue", "timestamp": ora, "sessionId": "s", "content": testo}


def letta(ora):
    return {"type": "assistant", "timestamp": ora, "message": {"role": "assistant", "content": [
        {"type": "tool_use", "id": "t1", "name": "ReadNotifications", "input": {}}]}}


def altro(ora):
    return {"type": "assistant", "timestamp": ora, "message": {"role": "assistant", "content": [
        {"type": "text", "text": "Uso ReadNotifications più tardi"}, {"type": "tool_use", "id": "t2", "name": "Bash",
                                                                     "input": {"command": "echo ReadNotifications"}}]}}


def stop(righe, attivo=False, tmp=None):
    percorso = os.path.join(tmp, "t.jsonl")
    with open(percorso, "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(r) + "\n" for r in righe))
    dati = json.dumps({"session_id": "prova", "stop_hook_active": attivo, "transcript_path": percorso})
    r = subprocess.run([sys.executable, "-I", HOOK], input=dati, capture_output=True, text=True, timeout=30)
    return r.returncode, r.stderr


with tempfile.TemporaryDirectory() as tmp:
    # 1. Il caso vero (Risparmio 21, 10/11): notifica in coda alle 17:11:57 UTC, turno chiuso senza leggerla
    c, err = stop([letta("2026-11-10T17:00:00.000Z"), in_coda("2026-11-10T17:11:57.751Z"), altro("2026-11-10T17:12:30.000Z")],
                  tmp=tmp)
    controlla(c == 2 and "E357" in err and "ReadNotifications" in err and "18:11" in err,
              "notifica in coda dopo l'ultima lettura → blocca, con l'ora italiana", f"{c} {err}")
    # 2. Letta dopo l'arrivo → passa
    c, err = stop([in_coda("2026-11-10T17:11:57.751Z"), letta("2026-11-10T17:17:11.000Z")], tmp=tmp)
    controlla(c == 0 and err == "", "notifica letta dopo l'arrivo → passa", f"{c} {err}")
    # 3. Mai lette e nessuna in coda → passa; altre righe in coda (aiutanti, prove) non contano
    c, err = stop([in_coda("2026-11-10T17:12:24.199Z", "<task-notification>\n<task-id>abc</task-id>\n"
                           "<status>completed</status>\n</task-notification>"), altro("2026-11-10T17:13:00.000Z")], tmp=tmp)
    controlla(c == 0 and err == "", "nessuna notifica remota in coda (solo aiutanti) → passa", f"{c} {err}")
    # 4. Il nome dentro un testo o un comando non vale come lettura
    c, err = stop([in_coda("2026-11-10T17:11:57.751Z"), altro("2026-11-10T17:20:00.000Z")], tmp=tmp)
    controlla(c == 2, "«ReadNotifications» scritto in un testo o comando non è una lettura", f"{c} {err}")
    # 5. Secondo giro: silenzio (niente giri infiniti)
    c, err = stop([in_coda("2026-11-10T17:11:57.751Z")], attivo=True, tmp=tmp)
    controlla(c == 0 and err == "", "stop_hook_active → silenzio", f"{c} {err}")
    # 6. Nuova notifica dopo una lettura vecchia → blocca di nuovo
    c, err = stop([in_coda("2026-11-10T17:11:57.751Z"), letta("2026-11-10T17:17:11.000Z"),
                   in_coda("2026-11-10T18:35:59.115Z")], tmp=tmp)
    controlla(c == 2 and "19:35" in err, "seconda notifica dopo la lettura → blocca", f"{c} {err}")
    # 7. Ingresso rotto, trascrizione mancante o riga illeggibile: silenzio
    r = subprocess.run([sys.executable, "-I", HOOK], input="non json", capture_output=True, text=True, timeout=30)
    controlla(r.returncode == 0 and r.stderr == "", "ingresso illeggibile → silenzio", r.stderr)
    r = subprocess.run([sys.executable, "-I", HOOK], input=json.dumps({"transcript_path": os.path.join(tmp, "manca.jsonl")}),
                       capture_output=True, text=True, timeout=30)
    controlla(r.returncode == 0 and r.stderr == "", "trascrizione mancante → silenzio", r.stderr)
    with open(os.path.join(tmp, "rotta.jsonl"), "w", encoding="utf-8") as f:
        f.write('{"type":"queue-operation" queued-remote-notifications ROTTA\n')
    r = subprocess.run([sys.executable, "-I", HOOK], input=json.dumps({"transcript_path": os.path.join(tmp, "rotta.jsonl")}),
                       capture_output=True, text=True, timeout=30)
    controlla(r.returncode == 0 and r.stderr == "", "riga rotta → silenzio", r.stderr)
    # 8. C9-13 P4: le MIE sveglie (send_later, «scheduled trigger») non fermano il turno: arrivano comunque come turno
    # nuovo (4 blocchi falsi su 4 nel registro del 12-14/12). Testo vero del registro.
    SVEGLIA = ("<task-notification>\n<task-type>queued-remote-notifications</task-type>\n<status>pending</status>\n"
               "<summary>1 unread notification (scheduled trigger (the stored prompt of a routine or task on this account): 1)"
               "</summary>\n</task-notification>")
    c, err = stop([letta("2026-12-13T00:00:00.000Z"), in_coda("2026-12-13T00:47:00.000Z", SVEGLIA)], tmp=tmp)
    controlla(c == 0 and err == "", "C9-13 P4: solo una mia sveglia in coda → passa", f"{c} {err}")
    MISTA = SVEGLIA.replace("account): 1)", "account): 1, message from another Claude session: 1)").replace("1 unread notification", "2 unread notifications")
    c, err = stop([letta("2026-12-13T00:00:00.000Z"), in_coda("2026-12-13T00:47:00.000Z", MISTA)], tmp=tmp)
    controlla(c == 2 and "E357" in err, "C9-13 P4: sveglia + messaggio di un'altra chat → blocca come prima", f"{c} {err}")
    c, err = stop([in_coda("2026-12-13T00:40:00.000Z"), in_coda("2026-12-13T00:47:00.000Z", SVEGLIA)], tmp=tmp)
    controlla(c == 2, "C9-13 P4: messaggio d'altra chat non letto, poi una sveglia → blocca ancora", f"{c} {err}")
    SENZA = CODA.replace("<summary>1 unread notification (message from another Claude session: 1)</summary>\n", "")
    c, err = stop([in_coda("2026-12-13T00:47:00.000Z", SENZA)], tmp=tmp)
    controlla("summary" not in SENZA and c == 2, "C24-y: notifica senza riassunto → blocca (sbaglia dalla parte sicura)", f"{c} {err}")
    STRANA = SVEGLIA.replace("account): 1)", "account): 1, something new: 1)")
    c, err = stop([in_coda("2026-12-13T00:47:00.000Z", STRANA)], tmp=tmp)
    controlla(c == 2, "C9-13 P4: formato nuovo accanto alla sveglia → blocca (sbaglia dalla parte sicura)", f"{c} {err}")

# Sveglie che falliscono quando suonano (Mario 28/12: quella delle 07:13 di RVC Main respinta due giorni, ACCESS_DENIED, senza
# che nessuno glielo dicesse). Le risposte sono quelle vere del servizio (get_trigger e send_later, 28/12), con le ore spostate.
import datetime
ORA = datetime.datetime.now(datetime.timezone.utc)
TRIG = "trig_01ProvaProvaProvaProva01"


def fa(ore):
    return (ORA - datetime.timedelta(hours=ore)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def usa(ore, nome, inp, ident):
    return {"type": "assistant", "timestamp": fa(ore), "message": {"role": "assistant", "stop_reason": "tool_use", "content": [
        {"type": "tool_use", "id": ident, "name": "mcp__claude-code-remote__" + nome, "input": inp}]}}


def torna(ore, dati, ident, errore=False):
    return {"type": "user", "timestamp": fa(ore), "message": {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": ident, "is_error": errore, "content": [{"type": "text", "text": json.dumps(dati)}]}]}}


def voce(suona, stato="", quando="", motivo="", **altro):
    giro = {"last_run": {"status": "ROUTINE_RUN_STATUS_" + stato, "fired_at": quando, "failure_reason": motivo}} if stato else {}
    return {"trigger": dict({"id": TRIG, "name": "Sveglia dei giri 07:13", "cron_expression": "", "enabled": True,
                             "run_once_at": suona, "suspension_reason": "", "ended_reason": ""}, **giro, **altro)}


def scritto(ore, testo):
    return {"type": "assistant", "timestamp": fa(ore), "message": {"role": "assistant", "stop_reason": "end_turn",
                                                                   "content": [{"type": "text", "text": testo}]}}


def arriva(ore):
    return {"type": "user", "timestamp": fa(ore), "message": {"role": "user", "content": f"Scheduled trigger fired (trigger_id: {TRIG})\nSVEGLIA DEI GIRI"}}


def fine(righe, finale="", volte=1):
    """Lo Stop in un progetto finto (il conto delle volte sta nella sua .git) → (uscita, testo) dell'ultima volta."""
    with tempfile.TemporaryDirectory() as casa:
        os.mkdir(os.path.join(casa, ".git"))
        percorso = os.path.join(casa, "t.jsonl")
        with open(percorso, "w", encoding="utf-8") as f:
            f.write("".join(json.dumps(r) + "\n" for r in righe))
        dati = json.dumps({"session_id": "prova", "transcript_path": percorso, "cwd": casa, "last_assistant_message": finale})
        for _ in range(volte):
            r = subprocess.run([sys.executable, "-I", HOOK], input=dati, capture_output=True, text=True, timeout=30,
                               env=dict(os.environ, CLAUDE_PROJECT_DIR=casa))
        return r.returncode, r.stderr


NEGATO = "ROUTINE_RUN_FAILURE_REASON_ACCESS_DENIED"
MESSA = [usa(30, "update_trigger", {"trigger_id": TRIG, "run_once_at": fa(5)}, "m1"), torna(30, voce(fa(5)), "m1")]
FALLITA = MESSA + [usa(1, "get_trigger", {"trigger_id": TRIG}, "g1"), torna(1, voce(fa(5), "FAILED", fa(5), NEGATO), "g1")]

c, err = fine(MESSA)
controlla(c == 2 and "SVEGLIA MANCATA" in err and "get_trigger" in err and TRIG in err, "sveglia passata e mai arrivata → la fa controllare", f"{c} {err}")
c, err = fine(FALLITA, "✅ FATTO: giri letti.")
controlla(c == 2 and "SVEGLIA FALLITA" in err and "ACCESS_DENIED" in err and "ATTENZIONE" in err and "primo messaggio" in err,
          "sveglia respinta (caso vero di RVC Main) → vuole la riga a Mario, col motivo e il rimedio", f"{c} {err}")
c, err = fine(FALLITA, "⚠️ ATTENZIONE: la sveglia delle 07:13 è stata respinta.")
controlla(c == 0 and err == "", "il messaggio a Mario ne parla → passa", f"{c} {err}")
c, err = fine(FALLITA + [scritto(0.5, "⚠️ ATTENZIONE: la sveglia delle 07:13 è stata respinta.")], "Altro lavoro.")
controlla(c == 0 and err == "", "già detta in un messaggio di prima → non si ripete", f"{c} {err}")
c, err = fine(FALLITA + [dict(scritto(0.5, "Guardo la sveglia."), message=dict(scritto(0.5, "Guardo la sveglia.")["message"], stop_reason="tool_use"))])
controlla(c == 2, "nominata solo fra gli strumenti → non vale come detta a Mario", f"{c} {err}")
c, err = fine(FALLITA, volte=5)
controlla(c == 0 and err == "", "dopo 4 volte smette: un controllo che sbaglia non tiene ferma la chat", f"{c} {err}")
c, err = fine(MESSA + [arriva(4.9)])
controlla(c == 0 and err == "", "sveglia arrivata → silenzio", f"{c} {err}")
c, err = fine(MESSA + [usa(1, "get_trigger", {"trigger_id": TRIG}, "g1"), torna(1, voce(fa(5), "SUCCEEDED", fa(4.99)), "g1")])
controlla(c == 0 and err == "", "il servizio dice riuscita → silenzio", f"{c} {err}")
c, err = fine(MESSA + [usa(1, "get_trigger", {"trigger_id": TRIG}, "g1"), torna(1, voce(fa(5), "SUCCEEDED", fa(29)), "g1")])
controlla(c == 2 and "non è mai partita" in err, "l'ultimo giro è di prima: questa non è mai partita → avvisa", f"{c} {err}")
c, err = fine(MESSA + [usa(20, "update_trigger", {"trigger_id": TRIG, "enabled": False}, "s1"), torna(20, voce(fa(5)), "s1")])
controlla(c == 0 and err == "", "sveglia spenta prima → silenzio", f"{c} {err}")
c, err = fine(MESSA + [usa(20, "delete_trigger", {"trigger_id": TRIG}, "s1"), torna(20, {}, "s1")])
controlla(c == 0 and err == "", "sveglia tolta prima → silenzio", f"{c} {err}")
c, err = fine([usa(1, "send_later", {"message": "riprendi", "delay_minutes": 5}, "m1"), torna(1, {"fire_at": fa(0.9), "trigger_id": TRIG}, "m1")])
controlla(c == 2 and "«riprendi»" in err, "anche una mia sveglia messa con send_later", f"{c} {err}")
c, err = fine([usa(0.2, "send_later", {"message": "riprendi", "delay_minutes": 5}, "m1"), torna(0.2, {"fire_at": fa(0.05), "trigger_id": TRIG}, "m1")])
controlla(c == 0 and err == "", "passata da meno di 10 minuti → aspetta", f"{c} {err}")
c, err = fine(MESSA + [in_coda(fa(4.9), SVEGLIA)])
controlla(c == 0 and err == "", "una notifica ancora da leggere può essere proprio lei → aspetta", f"{c} {err}")
c, err = fine([usa(30, "send_later", {"message": "x"}, "m1"), torna(30, {"error": TRIG}, "m1", errore=True)])
controlla(c == 0 and err == "", "sveglia rifiutata quando si mette: la vede già da-solo.py → qui silenzio", f"{c} {err}")
OGNI = (ORA - datetime.timedelta(hours=2)).strftime("%M %H * * *")
RIPETUTA = [usa(60, "create_trigger", {"name": "Ogni giorno", "cron_expression": OGNI}, "m1"), torna(60, voce("", cron_expression=OGNI), "m1")]
c, err = fine(RIPETUTA)
controlla(c == 2 and "Ogni giorno" in err, "sveglia ripetuta (cron): guarda l'ultima volta che doveva suonare", f"{c} {err}")
c, err = fine(RIPETUTA + [arriva(1.9)])
controlla(c == 0 and err == "", "sveglia ripetuta arrivata → silenzio", f"{c} {err}")

print(f"OK: {ok_n} controlli di notifiche-lette.py")
