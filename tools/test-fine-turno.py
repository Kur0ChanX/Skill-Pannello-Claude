#!/usr/bin/env python3
# Prova di tools/fine-turno.py (C17, Mario 21/12 «un messaggio solo»): un comando prima del messaggio finale dice cosa
# sistemare, il titolo giusto e le righe da copiare in fondo. Uso: python3 -I tools/test-fine-turno.py
import datetime, zoneinfo
import importlib.util, json, os, subprocess, sys, tempfile, time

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
controlla("git stash" not in out, "senza domanda: niente passi in più", out)
c, out, err = lancia("--domanda", "B1")
controlla(c == 1 and "git stash push" in out and "in-sospeso.patch" in out, "C19-f: domanda e file non salvati, dà la via d'uscita", out + err)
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
c, out, err = lancia("--domanda", "B9", titolo="📒 🧩 Prova r1 ❓2 · scegli il colore del tasto")
controlla("al massimo 3 parole" in out and "TITOLO (set" not in out, "Kit 145: titolo già dato e troppo lungo, senza --cosa: lo dice qui, non lo nega l'hook dopo (28/12)", out + err)
CATENE = os.path.join(P, "docs", "CHI-FA-COSA.md")
open(CATENE, "w").write("## Catene\n| Catena | Forma |\n|---|---|\n| Casa del Kit | libri |\n")
c, out, err = lancia("--domanda", "B9", "--cosa", "scegli il colore del tasto", titolo="📗 🧩 Casa del Kit r1 · lavoro")
controlla("al massimo 3 parole" in out and "TITOLO (set" not in out, "Kit 145: anche con una catena di più parole", out + err)
c, out, err = lancia("--domanda", "B9", "--cosa", "scegli colore", titolo="📗 🧩 Casa del Kit r1 · lavoro")
controlla("TITOLO (set_session_title):" in out and "Casa del Kit r1 · scegli colore" in out, "… e col «cosa fa» corto lo propone", out + err)
os.remove(CATENE)
c, out, err = lancia("--domanda", "B9", "--cosa", "scegli colore")
controlla(c == 1 and "TITOLO (set_session_title): 📒 🧩 Prova r1 ❓2 · scegli colore" in out, "domanda nuova: titolo giallo, col conto e il «cosa fa»", out + err)
controlla("🔁 B5 · la vecchia · 1 = Sì" in out and "1 · Sì" not in out.split("FONDO")[1] and "«5 1»" in out and "DOMANDA B9 ·" not in out and "CONTROLLO B5" in out,
          "con la nuova torna la vecchia in una riga con le scelte (Mario 28/12), da ricontrollare; la nuova non due volte", out + err)
controlla(out.index("Aspettano te") < out.index("🔁 B5 · "), "C24-zg: prima le liste, le domande per ultime (Mario 23/12: «in fondo, sennò così me le perdo»)", out)
controlla("⚠️ Aspettano te: 2, comprese le domande qui sotto" in out and not [x for x in out.split("Aspettano te")[1].split("───")[0].split("\n") if "B5" in x or "B9" in x],
          "C24-zg: una domanda già intera sotto non sta anche nella lista", out)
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
controlla("--cercato" in out, "progetto senza piano: come fermarsi quando non resta niente lo dice PRIMA del messaggio, non lo Stop dopo", out + err)
controlla(json.load(open(SOLO)) == ACCESO, "guardare non cambia la memoria del modo «da solo»", open(SOLO).read())
c, out, err = lancia("--domanda", "B9")
controlla("SVEGLIA" not in out and "🔁 B5 · " in out, "da solo con una domanda nuova: niente sveglia, le vecchie tornano", out + err)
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
controlla("--cercato" not in out and "richieste.py riga … aspetta" in out, "… e se quella voce non si può fare dice come scriverlo nel piano", out + err)
open(PIANO, "w", encoding="utf-8").write("2026-12-13 09:10 · 01AAAAAAAAAA · 1/1 · aspetta · «scegli il colore» · B5\n")
salva()
# C24-zj (prova di Mario in RVC, 24/12 13:59): qui diceva insieme «metti la sveglia» e «ecco le domande intere», e dopo il messaggio lo Stop faceva
# scrivere a Mario «Niente sveglia… Cercato… LAVORO FINITO». Adesso prima del messaggio una cosa sola: c'è altro lavoro? La risposta va al programma
c, out, err = lancia(chat=CHAT)
controlla(c == 1 and "cerca altro lavoro" in out and "--cercato" in out and "SVEGLIA (" not in out and "DOMANDA B5" not in out and "TITOLO" not in out,
          "da solo acceso, niente più di libero: prima si cerca, senza sveglia né domande insieme", out + err)
c, out, err = lancia("--cercato", "guardato", chat=CHAT)
controlla(c == 1 and "almeno 30 lettere" in out and "DOMANDA B5" not in out, "«cercato» senza dire dove: non basta", out + err)
DOVE = "passi dei lavori, Da fare, prove e buchi: resta solo ciò che aspetta la scelta di Mario"
c, out, err = lancia("--cercato", DOVE, chat=CHAT)
controlla("cerca altro lavoro" not in out and "SVEGLIA" not in out and "DOMANDA B9 · 🔁" in out and "🔁 B5 · " in out and "TITOLO (set_session_title): 📒" in out and DOVE[:20] not in out,
          "cercato: la chat si ferma, domande intere e titolo giallo, le parole di servizio non escono", out + err)
FINALE = "✅ FATTO\nLe due prove sono verdi.\n\n" + out[out.index("FONDO"):].split("\n", 1)[1]
for parole in (FINALE, "✅ FATTO\n\n📮 Domande aperte: 1 · nel messaggio delle 12:19: B9", "✅ FATTO"):
    r = subprocess.run([sys.executable, "-I", os.path.join(QUI, "..", ".claude", "hooks", "da-solo.py"), "stop"], capture_output=True, text=True, input=json.dumps(
        {"session_id": "SESS", "transcript_path": REG, "cwd": P, "last_assistant_message": parole}), env=dict(os.environ, CLAUDE_CODE_REMOTE_SESSION_ID=CHAT, CLAUDE_PROJECT_DIR=P))
    controlla(r.returncode == 0 and not r.stdout, "… e lo Stop dopo il messaggio tace: niente secondo messaggio", r.stdout + r.stderr)
json.dump(ACCESO, open(SOLO, "w"))
c, out, err = lancia("--domanda", "B9", chat=CHAT)
controlla("SVEGLIA" not in out and "🔁 B5 · " in out and "B9 DOPO" not in out, "domanda nuova e piano senza voci libere: si aspetta Mario", out + err)
aspetta()
salva()
c, out, err = lancia(chat=CHAT)
controlla(c == 1 and "SVEGLIA (send_later" in out and "«scegli il colore» · a metà: B5 ha già la risposta" in out,
          "E109 (Mario 26/12 «se ne deve accorgere»): risposta data alla B5, il lavoro che l'aspettava riparte da solo", out + err)
open(PIANO, "w", encoding="utf-8").write("2026-12-13 09:10 · 01AAAAAAAAAA · 1/1 · niente · «scegli il colore» · scelto il blu\n")
salva()
c, out, err = lancia("--cercato", DOVE, chat=CHAT)
controlla("Ho finito quello che potevo fare da solo" in out, "finito tutto e nessuna domanda aperta: la riga che dice a Mario perché si ferma", out + err)
aspetta(NUOVA, VECCHIA)
open(PIANO, "w", encoding="utf-8").write("2026-12-13 09:10 · 01AAAAAAAAAA · 1/1 · coda · «metti il logo nuovo» · p1\n")
salva()
json.dump(dict(ACCESO, attivo=False), open(SOLO, "w"))
c, out, err = lancia(chat=CHAT)
controlla("SVEGLIA (send_later" in out and "metti il logo nuovo" in out and "DOMANDA B5" not in out,
          "nessun ordine ma una voce libera: il piano accende da solo, sveglia e niente domande intere", out + err)
# C30 (Mario 27/12 18:52 «perché ti sei fermato.?»): nella chat dove la piattaforma rifiuta la sveglia, qui non usciva una parola sul lavoro libero
json.dump(dict(ACCESO, senza_sveglia=True), open(SOLO, "w"))
for extra in ((), ("--domanda", "B9")):
    c, out, err = lancia(*extra, chat=CHAT)
    controlla(c == 1 and "metti il logo nuovo" in out and "stesso turno" in out and "SVEGLIA (" not in out and "TITOLO" not in out and "FONDO" not in out,
              f"sveglia rifiutata e lavoro libero ({' '.join(extra) or 'nessuna domanda'}): dice di continuare, titolo e fondo dopo", out + err)
json.dump(dict(ACCESO, giri=29), open(SOLO, "w"))
RIPARTITA = {"type": "user", "uuid": "sv1", "origin": {"kind": "task-notification"}, "message": {"role": "user", "content":
             "<task-notification><summary>1 unread notification (scheduled trigger: 1)</summary></task-notification>"}}
c, out, err = lancia(voci=[RIPARTITA], chat=CHAT)
controlla("al tetto" in out and "SVEGLIA" not in out and "quando mi fermo" not in out, "ultima ripartenza: si ferma, le domande non restano nascoste", out + err)
os.remove(PIANO)
os.remove(SOLO)
aspetta(NUOVA)
salva()

# C24-zi (24/12, dal vero: turno con foto e aiutanti, 3 MB dopo l'ultimo titolo): il titolo non si trovava più e il comando diceva
# «niente da aggiungere», cioè perdeva la riga delle domande senza dirlo
PESO = [{"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "f", "content": "x" * 1_000_000}]}}] * 3
c, out, err = lancia(voci=PESO)
controlla("DOMANDA B9" in out, "C24-zi: 3 MB di foto dopo l'ultimo titolo: la domanda c'è ancora", out[-300:] + err)
c, out, err = lancia(titolo="")
controlla(c == 1 and "titolo della chat non trovato" in out, "C24-zi: titolo che non si trova: lo dice, mai «niente da aggiungere»", out + err)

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
controlla("DOMANDA B9" in out and "nel messaggio delle" not in out, "scritta a metà turno, fra gli strumenti: non è il messaggio in cui la chat si ferma, torna intera", out + err)
FERMATO = {"type": "user", "isMeta": True, "message": {"role": "user", "content": "Stop hook feedback:\n[command hook 6]: manca una cosa"}}
c, out, err = lancia(voci=[detta(B9)[0], FERMATO, {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {}}]}}])
controlla("nel messaggio delle 08:30: B9" in out and "1 · Blu" not in out,
          "messaggio finale fermato dallo Stop e poi uno strumento: Mario lo vede (video del 24/12 13:59), la domanda non si riscrive", out + err)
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
controlla("📒" not in out, "… e il titolo resta verde: sta lavorando (Mario 1/11)", out + err)
controlla("se togli la sveglia" in out and "rilancia" in out, "N2: la riga «📮» vale finché la chat riparte: tolta la sveglia va rilanciato, sennò lo Stop vuole la domanda intera dopo", out + err)
for voce, nome in ((SERVER, "un server acceso non sveglia nessuno"), (SVEGLIA, "un promemoria a modo spento")):
    c, out, err = lancia(voci=[voce])
    controlla("DOMANDA B9" in out and "quando mi fermo" not in out, f"{nome}: è una fermata, la domanda va intera", out + err)
os.utime(MSG, (2000, 2000))
c, out, err = lancia(voci=[*SVEGLIATA, {"type": "user", "message": {"role": "user", "content": "e poi?"}}])
controlla("GIÀ DETTO" not in out and "Aspettano te" not in out and "le stesse" not in out, "C24-yd: Mario ha scritto, lista uguale: niente", out + err)
aspetta(NUOVA, f"- {OGGI} · 📒 Prova r1 · 📮 B12 · 👉 apri la pagina")
salva()
c, out, err = lancia(voci=[*SVEGLIATA, {"type": "user", "message": {"role": "user", "content": "e poi?"}}])
controlla("⚠️ Aspettano te: 2" in out and "le stesse" not in out and "B12" in out, "lista cambiata: di nuovo intera", out + err)
# C24-zg (foto di Mario 24/12, RVC: «Aspettano te: 31» intera per la quarta volta): la chat ritocca le righe, e il messaggio con
# la lista corta cancellava le righe ricordate. Conta ciò che non cambia: il conto e i numeri.


def mostrato(testo):
    subprocess.run([sys.executable, "-I", NOTA, "stop"], input=json.dumps({"session_id": "S", "transcript_path": REG, "last_assistant_message": testo}),
                   text=True, check=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=P))


DOPO = [*SVEGLIATA, {"type": "user", "message": {"role": "user", "content": "e poi?"}}]
mostrato("✅ FATTO\n- x\n\n⚠️ **Aspettano te: 2**\n\n- [Prova r1 · B12: aprire la pagina](https://example.com/a), quando hai tempo\n- B9, il colore\n\n**DA FARE** niente B77")
os.utime(MSG, (2100, 2100))
c, out, err = lancia(voci=DOPO)
controlla("Aspettano te" not in out, "C24-zg: righe ritoccate dalla chat, stessi numeri: niente", out + err)
mostrato("✅ FATTO\n- y")
os.utime(MSG, (2200, 2200))
c, out, err = lancia(voci=DOPO)
controlla("Aspettano te" not in out, "C24-zg: … e al messaggio dopo ancora: non torna", out + err)
aspetta(NUOVA, f"- {OGGI} · 📒 Prova r1 · 📮 B13 · 👉 premi il pulsante")
salva()
c, out, err = lancia(voci=DOPO)
controlla("⚠️ Aspettano te: 2" in out and "le stesse" not in out and "B13" in out, "C24-zg: stesso conto ma un'altra voce: intera", out + err)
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
os.utime(MSG, (3500, 3500))
c, out, err = lancia()
controlla("(1 in coda)\n1. " in out, "C24-zg: il piano non era uscito in nessun messaggio: ancora intero", out + err)
mostrato("✅ FATTO\n- z\n\n" + out[out.index("📋 Piano"):].split("───")[0])
os.utime(MSG, (4000, 4000))
c, out, err = lancia()
controlla("Piano di lavoro" not in out, "C24-yd: Mario ha scritto, coda uguale: niente", out + err)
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
# C24 F3: ramo col nome non UTF-8 già su GitHub: diceva «il ramo «» non è su GitHub»
strano = os.fsdecode(b"caff\xe8")
git("checkout", "-q", "-b", strano)
git("push", "-q", "origin", strano)
_s = importlib.util.spec_from_file_location("ft_f3", os.path.join(QUI, "fine-turno.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
manca = _m.non_salvato(P)
controlla("ramo" not in manca, "F3: ramo col nome non UTF-8 salvato: niente falso allarme", ascii(manca))
print(f"OK fine-turno: {ok_n} controlli")
