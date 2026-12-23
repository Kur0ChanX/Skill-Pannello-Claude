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
controlla(not os.path.exists(NOTE), "testo scritto fra gli strumenti: l'app lo nasconde, non è già letto", err)
# 22/12 03:09: domande-chiare ferma e dice «se hai usato strumenti riscrivilo», poi nota-turno sgridava perché riscritto
FERMO = {"type": "user", "isMeta": True, "message": {"role": "user", "content": "Stop hook feedback:\n[command hook 6]: Cose rimaste indietro"}}
USATO = {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {}}]}}
c, out, err = lancia("nota-turno", UNO, "stop", extra=[*detto, FERMO, FERMO, USATO, *detto])
controlla(not os.path.exists(NOTE), "fermato da un controllo, poi strumenti: il primo è nascosto, riscriverlo non è un doppione", err)
c, out, err = lancia("nota-turno", UNO, "stop", extra=[*detto, FERMO, *detto])
controlla(os.path.exists(NOTE), "fermato e ripetuto SENZA strumenti: Mario li vede tutti e due, è un doppione", err)
os.remove(NOTE)
c, out, err = lancia("nota-turno", UNO, "stop", extra=[*detto, FERMO, USATO, *detto, SVEGLIA, *detto])
controlla(os.path.exists(NOTE), "riscritto e poi ripetuto alla sveglia: doppione", err)
os.remove(NOTE)
# C20 (Mario 22/12 «la domanda mi interessa in fondo alla pagina»): domanda aperta e la chat scrive ancora → in breve, in fondo
GIT, FARE = os.path.join(P, ".git"), os.path.join(P, "docs", "DA-FARE.md")
prima_fare = open(FARE, encoding="utf-8").read() if os.path.exists(FARE) else None
os.makedirs(os.path.dirname(FARE), exist_ok=True)
open(FARE, "w", encoding="utf-8").write("## 0. Aspetta Mario\n- 22/12 · 🛑 · 📒 Prova r1 · 📮 B16 · ❓ C2, Pubblico?\n- 22/12 · 📒 Prova r1 · 📮 B15 · ❓ C2, In fondo?\n")
if not os.path.exists(os.path.join(GIT, "scorta-msg.md")):
    open(os.path.join(GIT, "scorta-msg.md"), "w").write("vai")
SEGNO = os.path.getmtime(os.path.join(GIT, "scorta-msg.md"))
CHIESTA = ("❓ **DOMANDE**\n**DOMANDA B16 🛑 · Pubblico il pannello con le domande da toccare?**\n📌 È la colonna Sessioni sul computer.\n"
           "- **1 · Sì, pubblicalo (consiglio).** Pro: arriva da solo ovunque. Contro: una freccetta in più.\n- **2 · Prima cambia qualcosa.** Contro: resta quello di oggi.\n\n"
           "**DOMANDA B15 · 🔁 te la ripropongo**\n📌 Di cosa parliamo: dove vuoi la domanda.\n21 · In fondo 👍 si vede 👎 torna\n22 · Una volta\n\n**DOMANDA B14 · Già risposta?**\n31 · Sì\n")
json.dump({"testo": CHIESTA, "segno": SEGNO}, open(os.path.join(GIT, "domande-ultime.json"), "w"))
s = importlib.util.spec_from_file_location("nt_c20", os.path.join(QUI, "..", ".claude", "hooks", "nota-turno.py"))
nt = importlib.util.module_from_spec(s)
s.loader.exec_module(nt)
BREVE = ("**🔁 ANCORA APERTA · B16 · Pubblico il pannello con le domande da toccare?**\n- 1 · Sì, pubblicalo (consiglio)\n- 2 · Prima cambia qualcosa\n\n"
         "**🔁 ANCORA APERTA · B15 · dove vuoi la domanda.**\n- 21 · In fondo\n- 22 · Una volta")
controlla(nt.ancora_aperte(GIT, P) == BREVE, "in breve: stessi numeri, senza pro e contro, senza quella già risposta", nt.ancora_aperte(GIT, P))
json.dump({"testo": CHIESTA.replace("**DOMANDA B16 🛑 · Pubblico il pannello con le domande da toccare?**",
           "**DOMANDA B16** (non è nella pagina «Da fare»: qui lo strumento manca)"), "segno": SEGNO}, open(os.path.join(GIT, "domande-ultime.json"), "w"))
controlla("B16 · È la colonna Sessioni sul computer" in nt.ancora_aperte(GIT, P), "in fondo c'è di cosa parla, non «non è nella pagina»", nt.ancora_aperte(GIT, P))
json.dump({"testo": CHIESTA, "segno": SEGNO}, open(os.path.join(GIT, "domande-ultime.json"), "w"))
# 23/12: due domande aperte, la seconda già in forma breve: perdeva la testa e le sue scelte sembravano della prima
DUE = ("❓ DOMANDE\n\nDOMANDA B16\n📌 Di cosa parliamo: " + "parola " * 20 + "fine.\n\n1 · Verde.\n2 · Blu.\n\n💡 Consiglio: la 2, perché si vede.\n\n"
       "**🔁 ANCORA APERTA · B15 · dove vuoi la domanda**\n- 1 · In fondo (consiglio)\n- 2 · Una volta\n")
json.dump({"testo": DUE, "segno": SEGNO}, open(os.path.join(GIT, "domande-ultime.json"), "w"))
controlla(nt.ancora_aperte(GIT, P) == "**🔁 ANCORA APERTA · B16 · " + "parola " * 14 + "parola…**\n- 1 · Verde\n- 2 · Blu (consiglio)\n\n"
          "**🔁 ANCORA APERTA · B15 · dove vuoi la domanda**\n- 1 · In fondo (consiglio)\n- 2 · Una volta",
          "due domande, una già in breve: ognuna con la sua testa e il suo consiglio", nt.ancora_aperte(GIT, P))
json.dump({"testo": CHIESTA, "segno": SEGNO}, open(os.path.join(GIT, "domande-ultime.json"), "w"))
NUOVO = "La chat dell'altra app ha ricevuto la risposta che aspettava da ieri."
c, out, err = lancia("nota-turno", NUOVO + "\n\n───\n⚠️ Aspettano te: 1\n- Prova r1 · B16 · Pubblico · è in questa chat", "stop", extra=[*detto, SVEGLIA])
controlla(c == 0 and "domanda-in-fondo" in open(NOTE).read() and "B16, B15" in open(NOTE).read(), "manca in fondo: nota (la lista non basta), mai un fermo", err)
os.remove(NOTE)
c, out, err = lancia("nota-turno", NUOVO + "\n\n───\n" + BREVE + "\n\n⚙️ Motore: resta", "stop",
                     extra=[{"type": "assistant", "message": {"content": [{"type": "text", "text": NUOVO.replace("altra app", "app di prima") + "\n\n" + BREVE}]}}, SVEGLIA])
controlla("ANCORA APERTA" not in "".join(nt.righe_piene(NUOVO + "\n\n" + BREVE)) and nt.righe_piene(BREVE) == [], "la forma breve non conta come doppione", err)
if os.path.exists(NOTE):
    os.remove(NOTE)
os.utime(os.path.join(GIT, "scorta-msg.md"), (SEGNO + 5, SEGNO + 5))
controlla(nt.ancora_aperte(GIT, P) == "", "Mario ha scritto dopo la domanda: niente forma breve", nt.ancora_aperte(GIT, P))
os.remove(os.path.join(GIT, "domande-ultime.json"))
if prima_fare is None:
    os.remove(FARE)
else:
    open(FARE, "w", encoding="utf-8").write(prima_fare)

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
print(f"OK nota-turno: {ok_n} controlli")
