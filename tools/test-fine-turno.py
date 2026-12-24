#!/usr/bin/env python3
# Prova di tools/fine-turno.py (C17, Mario 21/12 «un messaggio solo»): un comando prima del messaggio finale dice cosa
# sistemare, il titolo giusto e le righe da copiare in fondo. Uso: python3 -I tools/test-fine-turno.py
import datetime, zoneinfo
import json, os, subprocess, sys, tempfile, time

QUI = os.path.dirname(os.path.abspath(__file__))
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


T = tempfile.mkdtemp(prefix="fine-turno-")
P, FUORI = os.path.join(T, "p"), os.path.join(T, "origine.git")
OGGI = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Rome")).strftime("%d/%m")  # come gli hook: in UTC era rossa dopo mezzanotte (E69)


def git(*cosa):
    r = subprocess.run(["git", "-C", P, "-c", "user.name=p", "-c", "user.email=p@p", *cosa], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


subprocess.run(["git", "init", "-q", "--bare", FUORI], check=True)
subprocess.run(["git", "init", "-q", "-b", "lavoro", P], check=True)
git("remote", "add", "origin", FUORI)
os.makedirs(os.path.join(P, "docs"))


def aspetta(*righe):
    with open(os.path.join(P, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(["# Da fare", "", "## 0. Aspetta Mario", "", *righe, "", "## 1. Altro", ""]))


def salva():
    git("add", "-A")
    git("commit", "-q", "--allow-empty", "-m", "prova")
    git("push", "-q", "origin", "lavoro")


REG = os.path.join(T, "SESS.jsonl")


def lancia(*extra, titolo="📗 🧩 Prova r1 · lavoro", voci=(), chat=""):
    with open(REG, "w", encoding="utf-8") as f:
        for v in [{"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "mcp__x__set_session_title", "input": {
                "session_id": "session_X", "title": titolo}}]}}, {"type": "user", "message": {"role": "user", "content": "vai"}}, *voci]:
            f.write(json.dumps(v) + "\n")
    amb = {k: v for k, v in os.environ.items() if k not in ("FORMA_FERMA", "CLAUDE_CODE_REMOTE_SESSION_ID", "CLAUDE_PROJECT_DIR")}
    amb.update({"CLAUDE_CODE_REMOTE_SESSION_ID": chat} if chat else {})
    r = subprocess.run([sys.executable, "-I", os.path.join(QUI, "fine-turno.py"), "--progetto", P, "--registro", REG, *extra],
                       capture_output=True, text=True, timeout=100, env=amb)
    return r.returncode, r.stdout, r.stderr


aspetta()
salva()
c, out, err = lancia()
controlla(c == 0 and "DA SISTEMARE" not in out and "TITOLO" not in out and "DOMANDA" not in out, "tutto salvato e niente in sospeso: niente da fare", out + err)
open(os.path.join(P, "nuovo.txt"), "w").write("x")
c, out, err = lancia()
controlla(c == 1 and "1 file non ancora in un commit (nuovo.txt)" in out, "file non salvato: lo dice col nome", out + err)
git("add", "-A"); git("commit", "-q", "-m", "x")
c, out, err = lancia()
controlla(c == 1 and "1 commit non ancora su GitHub" in out, "commit non mandato: lo dice", out + err)
# E73: nella casa del kit un motore nuovo senza prezzo si dice, così la chat lo aggiunge; negli altri progetti no
MOTORE = [{"type": "assistant", "message": {"model": "claude-ignoto-9", "content": [{"type": "text", "text": "x"}]}},
          {"type": "assistant", "message": {"model": "<synthetic>", "content": [{"type": "text", "text": "x"}]}}]
c, out, err = lancia(voci=MOTORE)
controlla("MOTORE SENZA PREZZO" not in out, "progetto che non è la casa: niente avviso sul prezzo", out + err)
os.makedirs(os.path.join(P, "casa"))
open(os.path.join(P, "casa", "elenco.txt"), "w").write("uguale  tools/x.py\n")
c, out, err = lancia(voci=MOTORE)
controlla("MOTORE SENZA PREZZO: claude-ignoto-9" in out, "nella casa: l'avviso col nome del motore", out + err)
c, out, err = lancia(voci=[{"type": "assistant", "message": {"model": "claude-opus-5-5[1m]", "content": []}}])
controlla("MOTORE SENZA PREZZO" not in out, "motore col prezzo (anche con [1m]): zitto", out + err)
os.remove(os.path.join(P, "casa", "elenco.txt")); os.rmdir(os.path.join(P, "casa"))
CODA = [{"type": "queue-operation", "operation": "enqueue", "timestamp": "2026-12-21T20:16:21Z",
         "content": "<task-notification><task-type>queued-remote-notifications</task-type><summary>1 unread notification "
                    "(message from another Claude session: 1)</summary></task-notification>"}]
c, out, err = lancia(voci=CODA)
controlla("ReadNotifications" in out, "notifica in coda: la dice PRIMA del messaggio", out + err)

VECCHIA = f"- 01/12 · 📒 Prova r1 · 📮 B5 · ❓ la vecchia: 1 · Sì · 2 · No"
NUOVA = f"- {OGGI} · 📒 Prova r1 · 📮 B9 · ❓ la nuova: 1 · Blu · 2 · Rosso"
aspetta(NUOVA, VECCHIA)
salva()
c, out, err = lancia("--domanda", "B9", "--cosa", "scegli il colore del tasto")
controlla(c == 1 and "TITOLO (set" not in out and "al massimo 3 parole" in out, "«cosa fa» troppo lungo: lo dice qui, non propone un titolo che titolo-forma.py rifiuta (23/12)", out + err)
c, out, err = lancia("--domanda", "B9", "--cosa", "scegli colore")
controlla(c == 1 and "TITOLO (set_session_title): 📒 🧩 Prova r1 ❓2 · scegli colore" in out, "domanda nuova: titolo giallo, col conto e il «cosa fa»", out + err)
controlla("🔁 DOMANDA B5" in out and "\n21 · Sì" in out and "DOMANDA B9 ·" not in out and "CONTROLLO B5" in out,
          "con la nuova torna la vecchia, da ricontrollare; la nuova non due volte", out + err)
controlla(out.index("🔁 DOMANDA B5") < out.index("Aspettano te"), "in fondo: domande, poi «Aspettano te»", out)
c, out2, err = lancia("--domanda", "B9", "--cosa", "scegli colore")
controlla(out2 == out, "rilanciato nello stesso turno: le stesse domande", out2)
aspetta(NUOVA)
salva()
c, out, err = lancia("--domanda", "B9")
controlla("B5" not in out, "vecchia superata e tolta: rilanciato, non c'è più", out + err)

# C19 (Mario 22/12): col modo «da solo» acceso la sveglia la dice QUESTO comando, non lo Stop dopo il messaggio; e le
# domande vecchie non tornano a metà lavoro. Con una domanda nuova: niente sveglia, e le vecchie tornano.
aspetta(NUOVA, VECCHIA)
salva()
SOLO = os.path.join(P, ".git", "da-solo", "SESS.json")
os.makedirs(os.path.dirname(SOLO), exist_ok=True)
ACCESO = {"attivo": True, "fino": "2099-01-01T00:00:00+00:00", "ultimo_mario": "2098-12-31T23:00:00+00:00", "giri": 0}
json.dump(ACCESO, open(SOLO, "w"))
c, out, err = lancia()
controlla("SVEGLIA (send_later, delay_minutes 1): «da solo" in out and "DA SISTEMARE" not in out, "da solo acceso senza sveglia: la dice prima", out + err)
controlla("DOMANDA B5" not in out, "da solo acceso: le domande vecchie aspettano la fine del lavoro", out + err)
controlla(json.load(open(SOLO)) == ACCESO, "guardare non cambia la memoria del modo «da solo»", open(SOLO).read())
c, out, err = lancia("--domanda", "B9")
controlla("SVEGLIA" not in out and "🔁 DOMANDA B5" in out, "da solo con una domanda nuova: niente sveglia, le vecchie tornano", out + err)
c, out, err = lancia(voci=[{"type": "assistant", "timestamp": "2098-12-31T23:30:00Z", "message": {"content": [
    {"type": "tool_use", "id": "S1", "name": "mcp__claude-code-remote__send_later", "input": {"delay_minutes": 1}}]}}])
controlla("SVEGLIA" not in out, "sveglia già messa: zitto", out + err)
# C19 G2-11 (22/12): «la domanda va PER ULTIMA» lo dice QUESTO comando, non lo Stop dopo il messaggio (Mario leggeva la domanda
# e subito dopo «vado avanti, te la rifaccio alla fine»); finito il lavoro libero le domande vecchie tornano intere.
CHAT = "cse_01AAAAAAAAAAxyz"      # le voci del piano sono della chat che le ha scritte
PIANO = os.path.join(P, "docs", "richieste", "2026-12-01AAAAAAAAAA.md")
os.makedirs(os.path.dirname(PIANO), exist_ok=True)
open(PIANO, "w", encoding="utf-8").write("2026-12-13 09:10 · 01AAAAAAAAAA · 1/1 · coda · «metti il logo nuovo» · p1\n")
salva()
c, out, err = lancia("--domanda", "B9", chat=CHAT)
controlla("SVEGLIA (send_later, delay_minutes 1): «da solo, piano:" in out and "metti il logo nuovo" in out and "B9 DOPO" in out
          and "📒" not in out.split("Aspettano te")[0] and "DOMANDA B5" not in out,
          "domanda nuova con una voce libera nel piano: prima il lavoro, titolo verde e sveglia", out + err)
open(PIANO, "w", encoding="utf-8").write("2026-12-13 09:10 · 01AAAAAAAAAA · 1/1 · aspetta · «scegli il colore» · B9\n")
salva()
c, out, err = lancia(chat=CHAT)
controlla("🔁 DOMANDA B5" in out, "da solo acceso ma niente più da fare senza Mario: le domande vecchie tornano intere", out + err)
c, out, err = lancia("--domanda", "B9", chat=CHAT)
controlla("SVEGLIA" not in out and "🔁 DOMANDA B5" in out and "B9 DOPO" not in out, "domanda nuova e piano senza voci libere: si aspetta Mario", out + err)
os.remove(PIANO)
os.remove(SOLO)
aspetta(NUOVA)
salva()

# il fondo una volta sola per messaggio di Mario, e «GIÀ DETTO» quando la chat la sveglia un'altra (foto di Mario 21/12 21:55)
MSG, NOTA = os.path.join(P, ".git", "scorta-msg.md"), os.path.join(QUI, "..", ".claude", "hooks", "nota-turno.py")
open(MSG, "w").write("vai")
os.utime(MSG, (1000, 1000))
c, out, err = lancia()
controlla("⚠️ Aspettano te: 1" in out and "(le stesse di prima)" not in out and "GIÀ DETTO" not in out, "primo messaggio dopo Mario: il fondo intero", out + err)
fondo = out[out.index("⚠️ Aspettano te"):].strip()
DETTO = "✅ FATTO\n- Il ponte con l'app della Spa è in coda, parte dopo la versione nuova.\n\n" + fondo
subprocess.run([sys.executable, "-I", NOTA, "stop"], input=json.dumps({"session_id": "S", "transcript_path": REG, "last_assistant_message": DETTO}),
               text=True, check=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=P))
SVEGLIATA = [{"type": "assistant", "message": {"content": [{"type": "text", "text": DETTO}]}},
             {"type": "user", "message": {"role": "user", "content": "<task-notification><summary>x</summary></task-notification>"}}]
c, out, err = lancia(voci=SVEGLIATA)
controlla("GIÀ DETTO" in out and "- Il ponte con l'app della Spa è in coda" in out and "Aspettano te" not in out,
          "svegliata da un'altra chat: dice cosa è già detto, niente fondo", out + err)
# C24-n (Mario 24/12, B457 = 1): domanda già intera in una fermata, la chat scrive ancora → una riga col numero e l'ora
def detta(testo):
    return [{"type": "assistant", "timestamp": "2026-12-24T07:30:00Z", "message": {"content": [{"type": "text", "text": testo}]}}, SVEGLIATA[1]]


B9 = "❓ DOMANDE\n**DOMANDA B9 · Che colore?**\n1 · Blu Pro: si vede\n2 · Rosso"
c, out, err = lancia(voci=detta(B9))
controlla(out.rstrip().endswith("📮 Domande aperte: 1 · nel messaggio delle 08:30: B9") and "1 · Blu" not in out, "domanda già detta: una riga, per ultima", out + err)
c, out, err = lancia()
controlla("📮 Domande aperte" not in out and "DOMANDA B9" in out, "primo messaggio dopo Mario: la domanda intera, non il conto", out + err)
c, out, err = lancia(voci=[detta(B9)[0], {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {}}]}}, SVEGLIATA[1]])
controlla("DOMANDA B9" in out and "nel messaggio delle" not in out, "scritta in un messaggio coperto dagli strumenti: Mario non l'ha vista, torna intera", out + err)
aspetta(NUOVA, f"- {OGGI} · 📒 Prova r1 · 📮 B14 · ❓ la seconda: 1 · Sì · 2 · No")
os.makedirs(os.path.join(P, "docs", "domande"), exist_ok=True)
VECCHIA = os.path.join(P, "docs", "domande", "B14.txt")
open(VECCHIA, "w").write("DOMANDA B14\n📌 Di cosa parliamo: la seconda.\n1 · Sì\n2 · No\n")
os.utime(VECCHIA, (900, 900))
salva()
c, out, err = lancia(voci=detta(B9))
controlla("DOMANDA B" not in out and "nel messaggio delle 08:30: B9 · per leggerle scrivi «aperte»: B14" in out, "più domande di quante ne stanno: la riga dice dove sono le altre", out + err)
os.utime(VECCHIA, (1100, 1100))
c, out, err = lancia(voci=detta(B9))
controlla("DOMANDA B14" in out and "DOMANDA B9" not in out and "nel messaggio delle 08:30: B9" in out, "nata dopo l'ultima fermata: torna intera solo lei", out + err)
aspetta(NUOVA)
salva()
ORA = datetime.datetime.now(datetime.timezone.utc).isoformat()
AIUTANTE = {"type": "assistant", "timestamp": ORA, "message": {"content": [{"type": "tool_use", "id": "toolu_a1", "name": "Agent", "input": {"prompt": "x", "run_in_background": True}}]}}
SERVER = {"type": "assistant", "timestamp": ORA, "message": {"content": [{"type": "tool_use", "id": "toolu_s1", "name": "Bash", "input": {"command": "npm run dev", "run_in_background": True}}]}}
SVEGLIA = {"type": "assistant", "timestamp": ORA, "message": {"content": [{"type": "tool_use", "id": "S1", "name": "mcp__claude-code-remote__send_later", "input": {"delay_minutes": 50}}]}}
c, out, err = lancia(voci=[AIUTANTE])
controlla(out.rstrip().endswith("· quando mi fermo: B9") and "Aspettano te" not in out and "DOMANDA B" not in out, "un aiutante al lavoro: solo il conto", out + err)
for voce, nome in ((SERVER, "un server acceso non sveglia nessuno"), (SVEGLIA, "un promemoria a modo spento")):
    c, out, err = lancia(voci=[voce])
    controlla("DOMANDA B9" in out and "quando mi fermo" not in out, f"{nome}: è una fermata, la domanda va intera", out + err)
os.utime(MSG, (2000, 2000))
c, out, err = lancia(voci=[*SVEGLIATA, {"type": "user", "message": {"role": "user", "content": "e poi?"}}])
controlla("GIÀ DETTO" not in out and "⚠️ Aspettano te: 1 (le stesse di prima)" in out and "- " not in out[out.index("⚠️ Aspettano te"):],
          "Mario ha scritto, lista uguale: una riga", out + err)
aspetta(NUOVA, f"- {OGGI} · 📒 Prova r1 · 📮 B12 · 👉 apri la pagina")
salva()
c, out, err = lancia(voci=[*SVEGLIATA, {"type": "user", "message": {"role": "user", "content": "e poi?"}}])
controlla("⚠️ Aspettano te: 2" in out and "le stesse" not in out and "B12" in out, "lista cambiata: di nuovo intera", out + err)
# C16: un messaggio di Mario senza esito si sistema PRIMA del messaggio; il piano delle richieste aperte in fondo, una volta
ADESSO = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Rome"))
QUANDO, CHIAVE = ADESSO.strftime("%Y-%m-%d %H:%M"), ADESSO.strftime("%d/%m %H:%M")
os.makedirs(os.path.join(P, "archivio", "messaggi-mario"))
with open(os.path.join(P, "archivio", "messaggi-mario", QUANDO[:7] + ".md"), "w", encoding="utf-8") as f:
    f.write(f"# Archivio\n\n## {QUANDO} · SESS\nvoglio il tasto verde in alto\n")
salva()
c, out, err = lancia()
controlla(c == 1 and f"messaggio di Mario senza esito: {CHIAVE} «voglio il tasto verde in alto…»" in out, "messaggio di Mario senza esito: da sistemare prima", out + err)
with open(os.path.join(P, "docs", "DA-FARE.md"), "a", encoding="utf-8") as f:
    f.write(f"- {CHIAVE} · tasto verde in alto\n")
r = subprocess.run([sys.executable, "-I", os.path.join(QUI, "richieste.py"), "--progetto", P, "riga", CHIAVE, "coda", "tasto verde in alto"],
                   capture_output=True, text=True, env=dict(os.environ, CLAUDE_CODE_REMOTE_SESSION_ID="cse_SESS"))
controlla(r.returncode == 0, "l'esito si scrive con richieste.py", r.stdout + r.stderr)
salva()
os.utime(MSG, (3000, 3000))
c, out, err = lancia()
controlla("senza esito" not in out and "📋 Piano di lavoro: 1 aperte (1 in coda)\n1. " in out and "«tasto verde in alto» · in coda" in out,
          "con l'esito: niente da sistemare, il piano in fondo", out + err)
c, out2, err = lancia()
controlla(out2 == out, "piano: rilanciato nello stesso turno, uguale", out2)
os.utime(MSG, (4000, 4000))
c, out, err = lancia()
controlla("📋 Piano di lavoro: 1 aperte (1 in coda) (le stesse di prima)" in out and "\n1. " not in out, "Mario ha scritto, coda uguale: una riga", out + err)
# G2-12 (23/12): il verde messo dall'hook a inizio turno non è una chiamata nel registro: fine-turno.py vedeva ancora il giallo
# di prima, diceva «a posto», e la chat restava verde con la domanda aperta
aspetta(NUOVA)
salva()
GIALLO_SUO = "📒 🧩 Prova r1 ❓1 · lavoro"
c, out, err = lancia(titolo=GIALLO_SUO, voci=detta(B9))  # la domanda Mario l'ha già davanti: è il messaggio dopo
controlla("TITOLO" not in out, "titolo già giallo con la domanda aperta: niente da cambiare", out + err)
os.environ["TITOLO_GIALLO_STATO"] = os.path.join(T, "stato")
os.makedirs(os.environ["TITOLO_GIALLO_STATO"])
json.dump({"registro": REG, "da": GIALLO_SUO, "titolo": "📗 🧩 Prova r1 ❓1 · lavoro", "byte": len(open(REG, "rb").readline())},
          open(os.path.join(os.environ["TITOLO_GIALLO_STATO"], "titolo-verde-SESS.json"), "w"))
c, out, err = lancia(titolo=GIALLO_SUO)
controlla("TITOLO (set_session_title): " + GIALLO_SUO in out, "G2-12: l'hook aveva messo il verde e la domanda è aperta: rimette il giallo", out + err)
del os.environ["TITOLO_GIALLO_STATO"]
# G2-13: tolta l'ultima cosa che aspettava Mario, il giallo finisce (una notifica non lo rimette verde da sola)
aspetta()
salva()
c, out, err = lancia(titolo="📒 🧩 Prova r1 ❓1 · lavoro")
controlla("TITOLO (set_session_title): 📗 🧩 Prova r1 · lavoro" in out, "niente aspetta più Mario: titolo verde", out + err)
c, out, err = lancia(titolo="🔴 🧩 Prova r1 · chiusa")
controlla("TITOLO" not in out, "chat chiusa: niente titolo", out + err)
print(f"OK fine-turno: {ok_n} controlli")
