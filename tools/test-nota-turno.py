#!/usr/bin/env python3
# Prova di .claude/hooks/nota-turno.py (C17, Mario 21/12 «un messaggio solo»): i difetti di sola forma non fermano lo Stop,
# tornano come nota al messaggio dopo; le cose gravi fermano ancora. Uso: python3 -I tools/test-nota-turno.py
import datetime, zoneinfo
import importlib.util, json, os, subprocess, sys, tempfile, time

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks")
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


P = tempfile.mkdtemp(prefix="nota-")
subprocess.run(["git", "init", "-q", P], check=True)
os.makedirs(os.path.join(P, "docs"))
NOTE = os.path.join(P, ".git", "note-turno.json")
OGGI = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Rome")).strftime("%d/%m")  # come gli hook: in UTC era rossa dopo mezzanotte (E69)


def aspetta(*righe):
    with open(os.path.join(P, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(["# Da fare", "", "## 0. Aspetta Mario", "", *righe, "", "## 1. Altro", ""]))


def lancia(nome, messaggio="", *argomenti, sessione="S1", titolo=None, forma=False, extra=()):
    reg = os.path.join(P, "reg.jsonl")
    voci = [{"type": "user", "message": {"role": "user", "content": "vai"}}]
    if titolo:
        voci.append({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "mcp__x__set_session_title",
                                                                  "input": {"session_id": "session_S1", "title": titolo}}]}})
    voci += list(extra)
    with open(reg, "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps(v) for v in voci) + "\n")
    amb = {k: v for k, v in os.environ.items() if k not in ("FORMA_FERMA", "CLAUDE_CODE_REMOTE_SESSION_ID")}
    amb.update(CLAUDE_PROJECT_DIR=P, **({"FORMA_FERMA": "1"} if forma else {}))
    r = subprocess.run([sys.executable, "-I", os.path.join(HOOK, nome + ".py"), *argomenti], input=json.dumps(
        {"session_id": sessione, "transcript_path": reg, "cwd": P, "stop_hook_active": False,
         "last_assistant_message": messaggio}), capture_output=True, text=True, timeout=30, env=amb)
    return r.returncode, r.stdout, r.stderr


aspetta()
LINK = "✅ FATTO\n- Per vederlo apri la pagina delle impostazioni."
c, out, err = lancia("domande-chiare", LINK, forma=True)
controlla(c == 2 and "senza collegamento" in err and not os.path.exists(NOTE), "prima del messaggio (FORMA_FERMA): ferma e lo dice", err)
c, out, err = lancia("domande-chiare", LINK)
controlla(c == 0 and not err and os.path.exists(NOTE), "allo Stop vero: il turno finisce, la nota è scritta", f"{c} {err}")
c, out, err = lancia("domande-chiare", LINK)
controlla(len(json.load(open(NOTE))) == 1, "stesso difetto due volte: una nota sola", open(NOTE).read())
PROM = "✅ FATTO\n- Domani caricherò l'inventario nuovo della biancheria."
c, out, err = lancia("promesse", PROM)
controlla(c == 0 and len(json.load(open(NOTE))) == 2, "promessa senza voce: nota, non un fermo", f"{c} {err}")
c, out, err = lancia("nota-turno", "", "inizio", sessione="ALTRA")
controlla(c == 0 and out == "" and len(json.load(open(NOTE))) == 2, "note di un'altra sessione: non le tocco", out)
c, out, err = lancia("nota-turno", "", "inizio")
controlla("NON riscriverlo" in out and "senza collegamento" in out and "Promessa a Mario" in out and len(out) < 1300,
          "messaggio dopo: le note tornano, corte, e dicono di non riscrivere", out)
controlla(not os.path.exists(NOTE), "… una volta sola")
c, out, err = lancia("nota-turno", "", "inizio")
controlla(c == 0 and out == "", "niente note: niente uscita", out)

DOM = "❓ DOMANDE\nDOMANDA B7\n📌 Di cosa parliamo: il colore.\n1 · Blu\n2 · Rosso"
c, out, err = lancia("titolo-giallo", DOM, titolo="📒 🧩 Prova r1 · domanda")
controlla(c == 2 and "Aspetta Mario" in err, "GRAVE: domanda senza la sua riga in «Aspetta Mario»: ferma (si perderebbe)", f"{c} {err}")
aspetta(f"- {OGGI} · 📒 Prova r1 · 📮 B7 · ❓ il colore: 1 · Blu · 2 · Rosso")
c, out, err = lancia("titolo-giallo", DOM)
controlla(c == 0 and not err and "titolo-giallo" in open(NOTE).read(), "manca solo il titolo: nota, non un fermo", f"{c} {err}")
c, out, err = lancia("lingua-check", "I have finished the work and it is all done, the tests are green and you will see it in the app.")
controlla(c == 2, "GRAVE: messaggio in inglese: ferma ancora", f"{c} {err}")

# notifica in coda: la piattaforma fa ripartire la chat da sola
CODA = [{"type": "queue-operation", "operation": "enqueue", "timestamp": "2026-12-21T20:16:21Z",
         "content": "<task-notification><task-type>queued-remote-notifications</task-type><summary>1 unread notification "
                    "(message from another Claude session: 1)</summary></task-notification>"}]
c, out, err = lancia("notifiche-lette", "ok", extra=CODA)
controlla(c == 0 and not err, "notifica non letta: lo Stop non ferma", f"{c} {err}")
c, out, err = lancia("notifiche-lette", "ok", extra=CODA, forma=True)
controlla(c == 2 and "ReadNotifications" in err, "… ma prima del messaggio (fine-turno.py) si vede", f"{c} {err}")

# doppioni: Mario non ha scritto, la chat è stata svegliata da un'altra (sue foto del 21/12 21:55)
UNO = ("✅ FATTO\n- Il ponte con l'app della Spa è in coda, parte dopo la versione nuova.\n- La stampa delle camere ora esce in "
       "ordine di piano.\n\n⚠️ **Aspettano te: 2**\n- 📗 · B5 · la vecchia domanda sul colore dei pulsanti\n- 📗 · B6 · la prova sul telefono")
detto = [{"type": "assistant", "message": {"content": [{"type": "text", "text": UNO}]}}]
SVEGLIA = {"type": "user", "message": {"role": "user", "content": "<task-notification><summary>1 unread notification</summary></task-notification>"}}
MARIO = {"type": "user", "message": {"role": "user", "content": "e la stampa?"}}
META = {"type": "attachment", "attachment": {"type": "queued_command", "prompt": [{"type": "text", "text": "e la stampa?"}]}}
META_MACCHINA = {"type": "attachment", "attachment": {"type": "queued_command", "prompt": SVEGLIA["message"]["content"]}}
VISTO = os.path.join(P, ".git", "fondo-visto.json")
if os.path.exists(NOTE):
    os.remove(NOTE)
c, out, err = lancia("nota-turno", UNO, "stop", extra=detto)
controlla(c == 0 and not out and not err and not os.path.exists(NOTE), "primo messaggio: niente nota (è lui stesso nel registro)", f"{c} {out} {err}")
controlla("Aspettano te: 2" in json.load(open(VISTO))["fondo"] and "B6" in json.load(open(VISTO))["fondo"], "ricorda il fondo mostrato, tutte le righe")
c, out, err = lancia("nota-turno", UNO.replace("è in coda", "resta in coda"), "stop", extra=[*detto, SVEGLIA])
controlla(c == 0 and not err and "doppione" in open(NOTE).read() and "già letto" in open(NOTE).read(),
          "svegliata da un'altra chat e ripete: nota, mai un fermo", f"{c} {err}")
os.remove(NOTE)
c, out, err = lancia("nota-turno", "La chat dell'altra app ha ricevuto la risposta che aspettava da ieri.", "stop", extra=[*detto, SVEGLIA])
controlla(c == 0 and not os.path.exists(NOTE), "svegliata e dice solo il nuovo: niente nota", err)
# C32 (E93 di Magic Cross): una domanda uscita in un messaggio di lavoro la fa riscrivere il fondo di fine-turno.py: le sue righe non sono un doppione
CHIEDE = ("\n\n───\n❓ DOMANDE\nDOMANDA B9 · Di che colore facciamo il pulsante della stampa?\n📌 Di cosa parliamo: il pulsante in fondo alla pagina.\n"
          "1 · **Blu, come gli altri.** 👍 Si riconosce subito fra gli altri pulsanti\n2 · **Rosso acceso.** 👍 Si vede da lontano, anche al sole\n"
          "💡 Consiglio la 1: chi lo usa oggi sa già dove toccare.")
lavoro = [{"type": "assistant", "message": {"content": [{"type": "text", "text": "Ho finito il primo pezzo." + CHIEDE}]}}]
c, out, err = lancia("nota-turno", "La chat dell'altra app ha ricevuto la risposta che aspettava da ieri." + CHIEDE, "stop", extra=[*lavoro, SVEGLIA])
controlla(c == 0 and not os.path.exists(NOTE), "C32: la domanda riscritta dal fondo non è un doppione", os.path.exists(NOTE) and open(NOTE).read())
c, out, err = lancia("nota-turno", UNO + CHIEDE, "stop", extra=[*detto, SVEGLIA])
controlla(os.path.exists(NOTE) and "doppione" in open(NOTE).read(), "C32: righe ripetute FUORI dalla domanda: doppione come prima", err)
os.remove(NOTE)
c, out, err = lancia("nota-turno", "- La stampa delle camere ora esce in ordine di piano." + CHIEDE, "stop", extra=[*detto, SVEGLIA])
controlla(not os.path.exists(NOTE), "C32: una riga già detta e una domanda nuova: il messaggio serve, niente nota", os.path.exists(NOTE) and open(NOTE).read())
c, out, err = lancia("nota-turno", UNO, "stop", extra=[*detto, MARIO])
controlla(not os.path.exists(NOTE), "Mario ha scritto in mezzo: ripetere si può", err)
c, out, err = lancia("nota-turno", UNO, "stop", extra=[*detto, SVEGLIA, META])
controlla(not os.path.exists(NOTE), "… anche se ha scritto a metà turno", err)
c, out, err = lancia("nota-turno", UNO, "stop", extra=[*detto, SVEGLIA, META_MACCHINA])
controlla(os.path.exists(NOTE), "una notifica a metà turno non è Mario", err)
os.remove(NOTE)
AIUTANTE = {"type": "user", "message": {"role": "user", "content": "Another Claude session sent a message:\n<agent-message from=\"a\">finito</agent-message>"}}
c, out, err = lancia("nota-turno", UNO, "stop", extra=[*detto, AIUTANTE])
controlla(os.path.exists(NOTE), "G2-12: il rapporto di un aiutante non è Mario", err)
os.remove(NOTE)
STRUMENTO = [{"type": "assistant", "message": {"content": [{"type": "text", "text": UNO}, {"type": "tool_use", "name": "Bash", "input": {}}]}}]
c, out, err = lancia("nota-turno", UNO, "stop", extra=[*STRUMENTO, SVEGLIA])
controlla(not os.path.exists(NOTE), "testo scritto a metà turno fra gli strumenti: non è un messaggio finale", err)
# 24/12 (video di Mario, 13:59): il finale fermato dallo Stop resta visibile anche se poi la chat usa uno strumento. Fino al 24/12 il kit
# credeva di no, e domande-chiare lo faceva riscrivere: Mario leggeva due volte le stesse cose
FERMO = {"type": "user", "isMeta": True, "message": {"role": "user", "content": "Stop hook feedback:\n[command hook 6]: Cose rimaste indietro"}}
USATO = {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {}}]}}
c, out, err = lancia("nota-turno", UNO, "stop", extra=[*detto, FERMO, FERMO, USATO, *detto])
controlla(os.path.exists(NOTE), "fermato da un controllo, poi strumenti: il primo si vede ancora, riscriverlo è un doppione", err)
os.remove(NOTE)
c, out, err = lancia("nota-turno", UNO, "stop", extra=[*detto, FERMO, *detto])
controlla(os.path.exists(NOTE), "fermato e ripetuto SENZA strumenti: Mario li vede tutti e due, è un doppione", err)
os.remove(NOTE)
c, out, err = lancia("nota-turno", UNO, "stop", extra=[*detto, FERMO, USATO, *detto, SVEGLIA, *detto])
controlla(os.path.exists(NOTE), "riscritto e poi ripetuto alla sveglia: doppione", err)
os.remove(NOTE)
# C24-n (Mario 24/12, B457 = 1): mentre la chat lavora e Mario non scrive basta una riga; il riassunto nel messaggio in cui si ferma
LUNGO = "✅ FATTO\n" + "\n".join(f"- Pezzo {k}: ho rifatto la prova {k} con il conto nuovo e l'ho scritta nel diario." for k in "ABCDE")
AIUTANTE = {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "toolu_a1", "name": "Agent", "input": {"prompt": "x", "run_in_background": True}}]}}
CONTO = "\n\n📮 Domande aperte: 2 (B15, B16) · intere quando mi fermo\n\n⚙️ Motore: resta"
def cronaca(testo, *extra):
    if os.path.exists(NOTE):
        os.remove(NOTE)
    c, out, err = lancia("nota-turno", testo, "stop", extra=list(extra))
    assert c == 0, err
    return os.path.exists(NOTE) and "cronaca" in open(NOTE, encoding="utf-8").read()
controlla(cronaca(LUNGO + CONTO, *detto, SVEGLIA, AIUTANTE), "svegliata, un aiutante al lavoro, cinque righe: nota")
controlla(cronaca("Pezzo finito. " + "Ho rifatto tutte le prove della parte toccata. " * 14 + CONTO, *detto, SVEGLIA, AIUTANTE), "una riga sola ma lunghissima: nota")
controlla(not cronaca("Pezzo finito e provato, vado avanti col prossimo della coda." + CONTO, *detto, SVEGLIA, AIUTANTE), "una riga e il conto: niente nota")
controlla(not cronaca(LUNGO, *detto, SVEGLIA), "niente la fa ripartire, è la fermata: il riassunto lungo va bene")
controlla(not cronaca(LUNGO, AIUTANTE), "risponde a Mario: lungo va bene, anche con un aiutante al lavoro")
controlla(not cronaca("Ho finito il pezzo.\n\n───\n❓ DOMANDE\nDOMANDA B16\n📌 Di cosa parliamo: " + "parola lunga " * 60 + "\n1 · Verde\n2 · Blu" + CONTO, *detto, SVEGLIA, AIUTANTE),
          "una domanda nuova non conta come cronaca")
s = importlib.util.spec_from_file_location("nt_c24", os.path.join(QUI, "..", ".claude", "hooks", "nota-turno.py"))
nt = importlib.util.module_from_spec(s)
s.loader.exec_module(nt)
controlla(nt.righe_piene(CONTO) == [], "la riga che conta le domande non è un doppione", nt.righe_piene(CONTO))
if os.path.exists(NOTE):
    os.remove(NOTE)

with open(NOTE, "w") as f:
    f.write("{rotto")
c, out, err = lancia("nota-turno", "", "inizio")
controlla(c == 0, "file delle note rotto: mai un errore", f"{c} {err}")
c, out, err = lancia("domande-chiare", LINK)
controlla(c == 0 and "senza collegamento" in open(NOTE).read(), "… e la nota dopo si scrive lo stesso", f"{c} {err}")
S = json.load(open(os.path.join(QUI, "..", ".claude", "settings.json"), encoding="utf-8"))
controlla(any("nota-turno.py" in h["command"] and "inizio" in h["command"] for b in S["hooks"]["UserPromptSubmit"] for h in b["hooks"]),
          "accesa in .claude/settings.json (UserPromptSubmit)")
controlla(any("nota-turno.py" in h["command"] and "stop" in h["command"] for b in S["hooks"]["Stop"] for h in b["hooks"]),
          "… e allo Stop")
# C24 F3: progetto in una cartella col nome non UTF-8
strano = os.path.join(P, os.fsdecode(b"caff\xe8"))
subprocess.run(["git", "init", "-q", strano], check=True)
try:
    nota = nt.percorso(strano)
except UnicodeDecodeError as e:
    nota = repr(e)
controlla(nota == os.path.join(os.path.realpath(strano), ".git", "note-turno.json"), "F3: cartella col nome non UTF-8", ascii(nota))
print(f"OK nota-turno: {ok_n} controlli")
