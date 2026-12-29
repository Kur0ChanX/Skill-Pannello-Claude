#!/usr/bin/env python3
# Prova dell'hook .claude/hooks/domande-chiare.py (C233, E145): domande a Mario chiare e col contesto.
# Uso: python3 -I tools/test-domande-chiare.py
import json, os, subprocess, sys, tempfile, time

os.environ["FORMA_FERMA"] = "1"  # C17: qui il difetto si deve vedere; allo Stop vero è una nota (tools/test-nota-turno.py)

QUI = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(QUI, "..", ".claude", "hooks", "domande-chiare.py")
ok_n = 0
TMP = tempfile.mkdtemp()
subprocess.run(["git", "init", "-q", TMP], check=True)
GITDIR = os.path.join(TMP, ".git")
STORIA = os.path.join(TMP, "storia.jsonl")  # il registro della chat: da lì si legge cosa Mario ha già (C24-n)


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def stop(messaggio, attivo=False, grezzo=None, tieni=False, altro=None):
    if not tieni:
        open(STORIA, "w").close()  # ogni controllo parte senza domande di prima, salvo quelli della domanda ripetuta
    dati = grezzo if grezzo is not None else json.dumps({"session_id": "prova", "stop_hook_active": attivo,
                                                         "last_assistant_message": messaggio, "transcript_path": STORIA, **(altro or {})})
    r = subprocess.run([sys.executable, "-I", HOOK], input=dati, capture_output=True, text=True, timeout=30,
                       env=dict(os.environ, CLAUDE_PROJECT_DIR=TMP))
    if r.returncode == 0 and messaggio:  # passato: Mario lo vede, e la chat riparte per un avviso
        scrivi({"type": "assistant", "timestamp": "2026-12-24T08:43:00Z", "message": {"content": [{"type": "text", "text": messaggio}]}},
               {"type": "user", "message": {"content": "<task-notification><summary>x</summary></task-notification>"}})
    return r.returncode, r.stderr


def scrivi(*righe):
    with open(STORIA, "a", encoding="utf-8") as f:
        f.writelines(json.dumps(x) + "\n" for x in righe)


def blocca(messaggio, nome, motivo):
    c, err = stop(messaggio)
    controlla(c == 2 and "C233" in err and motivo in err, nome, f"{c} {err}")


def passa(messaggio, nome):
    c, err = stop(messaggio)
    controlla(c == 0 and not err, nome, f"{c} {err}")


BUONA = """✅ FATTO
- Prove verdi.

───
❓ DOMANDE
DOMANDA B77
📌 Di cosa parliamo: la striscia gialla in alto nella chat quando il server gratuito ha finito le scritture del giorno.
Che testo vuoi nella striscia (foto qui sopra)?
1 · «…partono alle 09:00» · 2 · «…fino alle 09:00: partono da soli»
Consiglio la 2: l'ora si legge subito.

───
⚠️ ATTENZIONE
La patch C200 entra nella v68 (E143)."""

# Messaggi senza domande: sempre zitto.
passa("✅ FATTO\n- C200 nel ramo, E143 rispettata, #263 chiusa.", "niente domande: le sigle nel resoconto vanno bene")
blocca(BUONA.replace("DOMANDA B77\n", ""), "domanda senza il codice B (Mario 25/12)", "manca il codice")
blocca("La riga resta da inviare. Aspetto il tuo sì.\n\n❓ Posso inviare su GitHub la riga del diario? **1** sì (consigliato) · **2** no, mi fermo qui",
       "permesso chiesto a mano, senza codice né contesto (foto di JONA, 25/12)", "manca il codice")
passa(BUONA, "domanda col contesto, scelte e versione v67: va bene; sigle dopo «───» non contano")
passa(BUONA.replace("📌 Di cosa parliamo:", "📌 Di cosa parliamo (v67):"), "la versione dell'app (v67) va bene")
GRASSETTO = BUONA.replace("1 · «…partono alle 09:00» · 2 · «…fino alle 09:00: partono da soli»",
                          "**1** · «…partono **alle 09:00**»\n**2** · «…fino alle 09:00: partono da soli»").replace("📌 Di cosa parliamo:", "📌 **Di cosa parliamo:**")
passa(GRASSETTO, "C24-yj (Mario 25/12, «sottolineandomi le parti più importanti»): scelte e parole in grassetto: va bene")
blocca(GRASSETTO.replace("**2** ·", "Oppure"), "una scelta sola, anche in grassetto: manca la seconda", "2")
passa("Confronta il blocco `❓ DOMANDE` delle regole.", "«❓» in mezzo alla riga (citato) non è un blocco")
passa("```\n❓ DOMANDE\n1 · C200\n```\nFatto.", "«❓» dentro un blocco di codice non conta")
passa("❓ DOMANDE\nDOMANDA B77\n📌 Di cosa parliamo: cancellare le prove vecchie.\nConfermi? 1 · Sì · 2 · No", "conferma «1 · Sì · 2 · No»")
# Mario 23/12 (B433 = 1): «Sempre 1, 2, 3 in ogni domanda», anche nella seconda e nella terza dello stesso messaggio
PRIMA_D, SECONDA_D = "DOMANDA B70\n📌 Di cosa parliamo: il bottone in alto.\n1 · Verde\n2 · Blu\n", "DOMANDA B71\n📌 Di cosa parliamo: la barra di sotto.\n1 · Si nasconde\n2 · Resta\n"
passa("❓ DOMANDE\n" + SECONDA_D, "la seconda domanda, sola nel suo messaggio")
# Mario 25/12 22:56 (foto: sotto la B496, con 1 e 2, «Resta aperta anche la B494 … 1 sì, 2 no»): un «1» deve dire a quale risponde
DUE_INSIEME, COME = "manca come si risponde", "\n\nPer rispondere: numero e scelta, per esempio «71 1». Un «1» da solo vale per la prima."
FOTO = ("❓ DOMANDA B496 · Faccio uscire il Kit 133?\n📌 Di cosa parliamo: il prossimo aggiornamento del kit.\n1 · **Sì, fallo uscire** (consiglio): vale come sì alla B495. "
        "Esce dalle 05:23, 12 ore dopo il 132.\n2 · **No, aspetta:** resta tutto nella copia.\n💡 Consiglio: 1, perché l'avviso si perde.\n\n")
blocca(FOTO + "Resta aperta anche la B494, il link fisso per la pagina: 1 sì, 2 no.", "la foto di Mario: due domande, e non si dice come rispondere", "«496 1»")
passa(FOTO + "🔁 B494 · il link fisso per la pagina · 1 = Sì · 2 = No" + COME, "Mario 28/12: la stessa, con l'altra in una riga e come si risponde")
blocca("❓ DOMANDE\n" + PRIMA_D + "\n" + SECONDA_D, "due domande nuove intere, senza dire come si risponde", DUE_INSIEME)
passa("❓ DOMANDE\n" + PRIMA_D + "\n" + SECONDA_D + COME, "Mario 28/12: due domande nuove intere, e come si risponde")
TERZA_D, QUARTA_D = SECONDA_D.replace("B71", "B73").replace("barra", "riga"), SECONDA_D.replace("B71", "B74").replace("barra", "foto")
passa("❓ DOMANDE\n" + PRIMA_D + "\n" + SECONDA_D + "\n" + TERZA_D + COME, "tre domande nuove intere: va bene")
blocca("❓ DOMANDE\n" + PRIMA_D + "\n" + SECONDA_D + "\n" + TERZA_D + "\n" + QUARTA_D + COME, "quattro domande: troppe", "al massimo 3")
blocca("❓ DOMANDE\n" + SECONDA_D + "\n🔁 DOMANDA B72 · una rimasta indietro\n📌 Il logo.\n1 · Sì\n2 · No", "una nuova accanto a una riproposta con le scelte", DUE_INSIEME)
blocca("❓ DOMANDE\n" + SECONDA_D + "\n🔁 B72 · il logo · 1 = Sì (consiglio) · 2 = No", "… anche con le scelte in una riga", DUE_INSIEME)
blocca("❓ DOMANDE\n🔁 B72 · il logo · 1 = Sì · 2 = No\n🔁 B73 · il bordo · 1 = Sì · 2 = No", "due già lette, tutte e due con le scelte", DUE_INSIEME)
passa("❓ DOMANDE\n🔁 B72 · il logo · 1 = Sì · 2 = No\n🔁 B73 · il bordo", "la prima già letta con le scelte, l'altra col nome")
passa("❓ DOMANDE\n" + SECONDA_D.replace("2 · Resta\n", "2 · Resta\n3 · Metà\n4 · Decidi dopo\n"), "quattro scelte: va bene")
blocca("❓ DOMANDE\n" + SECONDA_D.replace("2 · Resta\n", "2 · Resta\n3 · Metà\n4 · Dopo\n5 · Mai\n"), "cinque scelte (Mario 25/12: «solo 123 e 4»)", "più di 4 scelte")

# Domande poco chiare: blocca una volta.
SCELTE = "mancano le scelte numerate"
blocca("❓ DOMANDE\n" + SECONDA_D.replace("2 · Resta\n", ""), "«1 ·» da solo non è una scelta", SCELTE)
blocca("❓ DOMANDE\n" + SECONDA_D.replace("1 ·", "21 ·").replace("2 ·", "22 ·"), "numeri a due cifre: non sono scelte", SCELTE)
blocca("❓ DOMANDE\n" + PRIMA_D.replace("1 · Verde\n2 · Blu\n", "Verde o blu?\n") + "\n" + SECONDA_D, "le scelte della seconda non coprono la prima", SCELTE)
blocca("❓ DOMANDE\n" + PRIMA_D + "\n" + SECONDA_D.replace("1 · Si nasconde\n2 · Resta\n", "Si nasconde o resta?\n"), "… né quelle della prima la seconda", SCELTE)
blocca("❓ DOMANDE\nResta la domanda 2 di prima, sulla barra.\n1 · Si nasconde\n2 · Resta", "con le scelte è una domanda vera, non un promemoria", "manca la riga «📌")
blocca(BUONA.replace("📌 Di cosa parliamo: la striscia", "La striscia"), "manca il contesto", "📌")
blocca(BUONA.replace("1 · «…partono alle 09:00» · 2 · «…fino alle 09:00: partono da soli»", "La 1 o la 2?"),
       "mancano le scelte numerate", "scelte numerate")
blocca(BUONA.replace("Che testo vuoi", "Per la C231 della P18, che testo vuoi"), "sigle di lavoro e di sessione", "C231, P18")
blocca("**❓ DOMANDE**\n📌 Di cosa parliamo: i passi della #247.\n1 · Fatti · 2 · Non ancora", "sigla di sessione", "#247")
blocca("❓ Domanda 3\n📌 Di cosa parliamo: E140.\n1 · Sì · 2 · No", "domanda in testa senza blocco «DOMANDE»", "E140")

# Secondo giro e ingressi strani: silenzio.
c, err = stop(BUONA.replace("📌", ""), attivo=True)
controlla(c == 0 and not err, "secondo giro (stop_hook_active): mai bloccare due volte", f"{c} {err}")
for grezzo, nome in (("non json", "ingresso non JSON"), (json.dumps({"session_id": "x"}), "senza messaggio"),
                     (json.dumps({"last_assistant_message": 7}), "messaggio non testo")):
    c, err = stop(None, grezzo=grezzo)
    controlla(c == 0 and not err, nome, f"{c} {err}")

# Domanda ripetuta senza un messaggio di Mario in mezzo (Mario 27/10 «non rifarmi le stesse domande in loop»).
def mario_scrive():
    open(os.path.join(GITDIR, "scorta-msg.md"), "w").write("messaggio\n")
    t = time.time() + len(os.listdir(GITDIR))
    os.utime(os.path.join(GITDIR, "scorta-msg.md"), (t, t))
    scrivi({"type": "user", "message": {"content": "messaggio"}})


mario_scrive()
c, err = stop(BUONA)
controlla(c == 0, "prima volta: passa", err)
c, err = stop(BUONA.replace("Consiglio la 2", "Io consiglio la 2"), tieni=True)
controlla(c == 2 and "ripetuta" in err, "stessa domanda (riscritta) senza Mario in mezzo: blocca", f"{c} {err}")
c, err = stop("✅ FATTO\n- Aspetto la tua risposta.", tieni=True)
controlla(c == 0 and not err, "senza la domanda: passa", f"{c} {err}")
c, err = stop("❓ DOMANDE\nDOMANDA B901\n📌 Di cosa parliamo: il colore del tasto Salva nella scheda camere.\n1 · Verde · 2 · Blu",
              tieni=True)
controlla(c == 0 and not err, "domanda diversa: passa", f"{c} {err}")
# 23/12: domanda nuova con sotto le vecchie in breve, e quelle c'erano già nel blocco di prima: non è ripetuta
BREVI = "".join(f"\n**🔁 ANCORA APERTA · B{n} · la pagina delle camere e il suo tasto in alto, da mettere tutte nel giro di domani**\n" for n in (3, 4, 5))
stop("❓ DOMANDE\nDOMANDA B903\n📌 Di cosa parliamo: la foto in cima.\n1 · Grande · 2 · Piccola\n" + BREVI, tieni=True)
c, err = stop("❓ DOMANDE\nDOMANDA B902\n📌 Di cosa parliamo: il suono quando arriva un ordine nuovo in cucina.\n1 · Campanella · 2 · Voce\n" + BREVI, tieni=True)
controlla(c == 0 and not err, "domanda nuova con le vecchie nominate: passa", f"{c} {err}")
c, err = stop("❓ DOMANDE\nDOMANDA B902\n📌 Di cosa parliamo: il suono quando arriva un ordine nuovo in cucina.\n1 · Campanella · 2 · Voce", tieni=True)
controlla(c == 2 and "ripetuta" in err, "la stessa rifatta senza le vecchie sotto: blocca", f"{c} {err}")
c, err = stop(BUONA, tieni=True)
controlla(c == 2 and "ripetuta" in err, "torna la prima, con un'altra in mezzo: Mario ce l'ha già (C24-n), blocca", err)
mario_scrive()
c, err = stop(BUONA, tieni=True)
controlla(c == 0 and not err, "Mario ha scritto d'altro: la domanda si può rifare una volta", f"{c} {err}")
c, err = stop(BUONA.replace("📌", ""), tieni=True)
controlla(c == 2 and "ripetuta" in err, "ripetuta e anche senza contesto: vale la ripetuta", f"{c} {err}")
c, err = stop(BUONA.replace("📌 Di cosa parliamo: la striscia", "La striscia"), tieni=False)
c, err = stop(BUONA, attivo=True, tieni=True)
controlla(c == 0 and not err, "riscritta dopo il blocco del contesto: passa (secondo giro)", f"{c} {err}")
c, err = stop(BUONA, tieni=True)
controlla(c == 2 and "ripetuta" in err, "dopo la riscrittura è segnata: rifarla di nuovo blocca", f"{c} {err}")

# C24 F1e (23/12, dai fatti veri del 21/12: B373, B374, B375, B377): la stessa domanda rifatta INTERA col titolo «DOMANDA
# B<n> · 🔁 te la ripropongo», senza una parola di Mario in mezzo, è una ripetuta; in breve («🔁 ANCORA APERTA») no.
INTERA = ("❓ DOMANDE\nDOMANDA B7\n📌 Di cosa parliamo: il colore del tasto in alto nella pagina delle camere. A cosa serve: "
          "oggi si legge male.\n1 · Verde · 2 · Blu\n💡 Consiglio: la 1, perché si legge meglio.")
RIFATTA = INTERA.replace("DOMANDA B7", "DOMANDA B7 · 🔁 te la ripropongo")
IN_BREVE = "**🔁 ANCORA APERTA · B7 · il colore del tasto in alto nella pagina delle camere**\n- 1 · Verde (consiglio)\n- 2 · Blu"
mario_scrive()
c, err = stop(INTERA)
controlla(c == 0, "domanda col numero, prima volta: passa", f"{c} {err}")
c, err = stop(RIFATTA, tieni=True)
controlla(c == 2 and "ripetuta" in err, "rifatta intera col «🔁» nel titolo, senza Mario in mezzo: blocca", f"{c} {err}")
c, err = stop(RIFATTA.replace("DOMANDA B7 ·", "🛑 **DOMANDA B7** ·"), tieni=True)
controlla(c == 2 and "ripetuta" in err, "lo stesso col «🛑» e il grassetto davanti al titolo: blocca", f"{c} {err}")
c, err = stop(RIFATTA.replace("il colore del tasto in alto", "(corretta) la tinta del bottone"), tieni=True)
controlla(c == 2 and "ripetuta" in err, "rifatta intera con le parole cambiate, stesso numero: blocca", f"{c} {err}")
c, err = stop("✅ FATTO\n- Continuo.\n\n───\n❓ DOMANDE\n" + IN_BREVE, tieni=True)
controlla(c == 0 and not err, "la stessa in breve dentro il blocco: passa", f"{c} {err}")
mario_scrive()
c, err = stop(INTERA)
c, err = stop("❓ DOMANDE\nDOMANDA B8\n📌 Di cosa parliamo: il suono quando arriva un ordine nuovo in cucina. A cosa serve: oggi non si "
              "sente.\n1 · Campanella · 2 · Voce\n💡 Consiglio: la 1, perché è corta.\n\n" + IN_BREVE.split("\n")[0], tieni=True)
controlla(c == 0 and not err, "domanda nuova e la vecchia nominata sotto: passa", f"{c} {err}")
c, err = stop(INTERA.replace("DOMANDA B7", "DOMANDA B9"), tieni=True)
controlla(c == 2 and "ripetuta" in err, "la B7 tornata intera con un numero nuovo, con un'altra in mezzo: blocca", f"{c} {err}")
c, err = stop(INTERA.replace("DOMANDA B7", "DOMANDA B10"), tieni=True)
controlla(c == 2 and "ripetuta" in err, "stesso testo rifatto subito con un numero nuovo: blocca", f"{c} {err}")
# una domanda nuova scritta DOPO una riproposta si controlla lo stesso (prima il controllo guardava solo sopra il primo «🔁»)
mario_scrive()
c, err = stop("❓ DOMANDE\n🔁 DOMANDA B5 · una rimasta indietro\n📌 il suono degli ordini in cucina\n1 · Campanella\n2 · Voce\n\n"
              "DOMANDA B11\nChe colore per il tasto?")
controlla(c == 2 and "poco chiara" in err and "📌" in err, "domanda nuova sotto una riproposta: la forma si controlla", f"{c} {err}")
mario_scrive()
c, err = stop("❓ DOMANDE\n🔁 DOMANDA B5 · una rimasta indietro\n📌 il suono degli ordini in cucina\n1 · Campanella\n2 · Voce")
controlla(c == 0 and not err, "solo una riproposta corta: nessun controllo di forma", f"{c} {err}")
c, err = stop("❓ DOMANDE\n🔁 DOMANDA B5 · una rimasta indietro\n📌 il suono degli ordini in cucina\n1 · Campanella\n2 · Voce", tieni=True)
controlla(c == 2 and "ripetuta" in err, "la riproposta corta rifatta uguale senza Mario in mezzo: blocca", f"{c} {err}")
c, err = stop("❓ DOMANDE\nNel testo cito la riga «🔁 ANCORA APERTA» e la DOMANDA B5.\n📌 Di cosa parliamo: la forma del fondo. A cosa serve: "
              "si legge meglio.\n1 · Corta · 2 · Lunga\n💡 Consiglio: la 1, perché basta.", tieni=False)
controlla(c == 0 and not err, "«🔁» citato dentro una frase: la domanda è nuova e in forma, passa", f"{c} {err}")

# C24-n (Mario 24/12, B457 = 1): contano i messaggi in cui la chat si ferma, letti dal registro. Uno di lavoro e il testo scritto a metà
# turno non lo sono: la domanda torna intera nella fermata, una volta sola
AGENTE = {"type": "assistant", "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "message": {"content": [
    {"type": "tool_use", "id": "toolu_a1", "name": "Agent", "input": {"prompt": "x", "run_in_background": True}}]}}
mario_scrive()
scrivi(AGENTE)
c, err = stop(INTERA, tieni=True)
controlla(c == 0, "domanda nuova in un messaggio di lavoro: passa", f"{c} {err}")
c, err = stop(RIFATTA, tieni=True)
controlla(c == 0 and not err, "alla fermata torna intera: passa", f"{c} {err}")
c, err = stop(RIFATTA, tieni=True)
controlla(c == 2 and "ripetuta" in err, "dopo la fermata, ancora intera: blocca", f"{c} {err}")
mario_scrive()
scrivi(AGENTE)
stop(INTERA, tieni=True)
scrivi(AGENTE)
c, err = stop(RIFATTA, tieni=True)
controlla(c == 2 and "ripetuta" in err, "rifatta intera mentre un aiutante lavora ancora: blocca", f"{c} {err}")
mario_scrive()
scrivi({"type": "assistant", "message": {"content": [{"type": "text", "text": INTERA}]}},
       {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {}}]}})
c, err = stop(RIFATTA, tieni=True)
controlla(c == 0 and not err, "scritta a metà turno, fra gli strumenti: non è la fermata, torna intera", f"{c} {err}")
mario_scrive()
scrivi({"type": "assistant", "message": {"content": [{"type": "text", "text": "Le prove sono verdi.\n" + INTERA}]}},
       {"type": "user", "isMeta": True, "message": {"role": "user", "content": "Stop hook feedback:\n[command hook 6]: manca una cosa"}},
       {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {}}]}})
c, err = stop(RIFATTA, tieni=True)
controlla(c == 2 and "ripetuta" in err, "messaggio finale fermato e poi uno strumento: Mario lo vede ancora (video 24/12), rifatta intera è un doppione", f"{c} {err}")

# Foto e video (E240, E247; Mario 1/11 «mandami un video se mi devi mostrare qualcosa animata»).
def turno(*voci):
    """Scrive un transcript finto: voci = ("mario", testo) | ("sistema", testo) | ("file", [percorsi])."""
    righe = []
    for tipo, x in voci:
        if tipo == "file":
            righe.append({"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "SendUserFile", "input": {"files": x}}]}})
        elif tipo == "riga":
            righe.append(x)
        elif tipo == "pagina":
            righe.append({"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "ArtifactData", "input": {"collection": "domande", "doc_id": "prova--" + x}}]}})
        else:
            righe.append({"type": "user", "isMeta": tipo == "sistema", "message": {"content": x}})
    nome = os.path.join(TMP, "turno.jsonl")
    with open(nome, "w") as f:
        f.write("\n".join(json.dumps(r) for r in righe) + "\n")
    return nome


def stop_media(messaggio, voci, attivo=False, sessione="session_scorte", remoto=""):
    dati = json.dumps({"session_id": sessione, "stop_hook_active": attivo, "last_assistant_message": messaggio,
                       "transcript_path": turno(*voci)})
    r = subprocess.run([sys.executable, "-I", HOOK], input=dati, capture_output=True, text=True, timeout=30,
                       env=dict(os.environ, CLAUDE_PROJECT_DIR=TMP, CLAUDE_CODE_REMOTE_SESSION_ID=remoto))
    return r.returncode, r.stderr


MOSSA = "❓ DOMANDE\nDOMANDA B77\n📌 Di cosa parliamo: lo sblocco con l'impronta, con l'onda verde.\n1 · Va bene · 2 · Cambi"
c, err = stop_media(MOSSA, [("mario", "mandami un video")])
controlla(c == 2 and "E247" in err and "video" in err, "cosa che si muove senza video nel turno: blocca", f"{c} {err}")
c, err = stop_media(MOSSA, [("mario", "ok"), ("file", ["archivio/C359/sblocco.mp4"])])
controlla(c == 0 and not err, "video mandato nel turno: passa", f"{c} {err}")
c, err = stop_media(MOSSA, [("file", ["archivio/C359/sblocco.mp4"]), ("mario", "e il video?")])
controlla(c == 2 and "E247" in err, "video mandato in un turno di prima: blocca", f"{c} {err}")
c, err = stop_media(MOSSA, [("mario", "ok"), ("file", ["archivio/x.png"]), ("sistema", "Stop hook feedback")])
controlla(c == 2 and "video" in err, "solo una foto (e un messaggio del sistema dopo): blocca", f"{c} {err}")
c, err = stop_media(MOSSA, [("mario", "ok")], attivo=True)
controlla(c == 0 and not err, "secondo giro: mai due volte", f"{c} {err}")
c, err = stop_media(BUONA, [("mario", "ok")])
controlla(c == 0 and not err, "domanda su una cosa ferma senza video: passa", f"{c} {err}")
os.makedirs(os.path.join(TMP, "docs"), exist_ok=True)
os.makedirs(os.path.join(TMP, "archivio", "c1"), exist_ok=True)
open(os.path.join(TMP, "archivio", "c1", "colori.png"), "w").write("x")
open(os.path.join(TMP, "docs", "DA-FARE.md"), "w").write(
    "# Da fare\n## 0. Aspetta Mario\n- 01/11 · 💛 Scorte 70 · colori del tasto (foto `archivio/c1/colori.png`): 1 · 2.\n"
    "- 01/11 · 💛 Scorte 70 · foto `archivio/c1/manca.png` che non c'è.\n"
    "- 01/11 · 🟡 Principale 471 · foto `archivio/c1/colori2.png` (dell'altra catena).\n\n## 1. Altro\n")
open(os.path.join(TMP, "archivio", "c1", "colori2.png"), "w").write("x")
open(os.path.join(TMP, "docs", "CHI-FA-COSA.md"), "w").write(
    "## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n|---|---|---|---|---|---|\n"
    "| Principale | cerchi | 🟢 | 471 | `session_princ` | — |\n| Scorte | cuori | 💚 | 71 | `session_scorte` | — |\n")
RICORDO = "✅ FATTO\n- Avvio.\n───\n⏳ Aspettano te\n- Scorte 70: colori del tasto.\n- Principale 471: altro."
c, err = stop_media(RICORDO, [("mario", "[AVVIO]")])
controlla(c == 2 and "archivio/c1/colori.png" in err and "manca.png" not in err and "colori2" not in err,
          "promemoria: la foto vera della propria catena va rimandata (il file che non c'è e l'altra catena no)",
          f"{c} {err}")
c, err = stop_media(RICORDO, [("mario", "[AVVIO]"), ("file", ["/home/x/archivio/c1/colori.png"])])
controlla(c == 0 and not err, "foto rimandata (percorso intero): passa", f"{c} {err}")
c, err = stop_media("✅ FATTO\n- Principale 471 ha finito.", [("mario", "ok")])
controlla(c == 0 and not err, "riga senza foto vera: passa", f"{c} {err}")
# C469 fase 2 (rapporto 14 voce 1): in cloud l'ingresso ha l'id locale; la catena si trova con l'id dell'ambiente
# (cse_<id> → session_<id> della tabella).
c, err = stop_media(RICORDO, [("mario", "[AVVIO]")], sessione="c9c6a68f-locale", remoto="cse_scorte")
controlla(c == 2 and "archivio/c1/colori.png" in err, "cloud: catena dall'id dell'ambiente, foto da rimandare", f"{c} {err}")
c, err = stop_media(RICORDO, [("mario", "[AVVIO]")], sessione="c9c6a68f-locale", remoto="cse_altra")
controlla(c == 0 and not err, "cloud: sessione fuori dalla tabella = niente catena, passa", f"{c} {err}")
# Rodato dal vivo (09/11, Risparmio 10): righe «Catena N → M» (dopo un cambio account) e la riga corta «⚠️ Aspettano te».
open(os.path.join(TMP, "archivio", "c1", "logo.png"), "w").write("x")
with open(os.path.join(TMP, "docs", "DA-FARE.md"), "w") as f:
    f.write("# Da fare\n## 0. Aspetta Mario\n- 09/11 · 💛 Scorte 70 → 71 · colori del logo (`archivio/c1/logo.png`): 1 · 2.\n\n## 1. Altro\n")
c, err = stop_media("❓ DOMANDE\nDOMANDA B77\n📌 Di cosa parliamo: colori del logo (Scorte 71).\n1 · Va bene · 2 · No", [("mario", "?")])
controlla(c == 2 and "archivio/c1/logo.png" in err, "riga «Scorte 70 → 71» richiesta di nuovo col numero nuovo: foto da rimandare", f"{c} {err}")
c, err = stop_media("✅ FATTO\n- Avvio.\n───\n⚠️ Aspettano te: 1 · colori del logo (Scorte 70 → 71)", [("mario", "[AVVIO]")])
controlla(c == 0 and not err, "solo la riga corta «⚠️ Aspettano te» in fondo: passa (la foto va con la domanda intera)", f"{c} {err}")
# Rodato dal vivo (10/11, Risparmio 10 → 11): blocco «❓» seguito SENZA «───» dalla riga corta che nomina un video:
# la riga corta non fa parte del blocco (niente «manda un video», niente sigle, niente foto da rimandare).
FERMA_E_CORTA = ("❓ DOMANDE\nDOMANDA B77\n📌 Di cosa parliamo: la regola dei file vecchi, il controllo è pronto.\n"
                 "1 · Accendi (consiglio) · 2 · Resta spento\n⚠️ Aspettano te: 1 · video del logo C464 (Principale 471)")
c, err = stop_media(FERMA_E_CORTA, [("mario", "?")])
controlla(c == 0 and not err, "domanda ferma + riga corta che dice «video» senza «───»: passa", f"{c} {err}")
c, err = stop_media(FERMA_E_CORTA.replace("la regola dei file vecchi, il controllo è pronto", "quanto deve durare il manuale video"), [("mario", "?")])
controlla(c == 0 and not err, "C24-z n. 7: domanda che parla di un video ma niente si muove: passa", f"{c} {err}")
# kit 38.27 (Mario 11/11): il promemoria è un blocco, prima la propria catena poi le altre, una riga «- …» per catena.
BLOCCO = ("✅ FATTO\n- Avvio.\n───\n⚠️ Aspettano te: 2\n- Mia catena: Scorte 70 → 71 · colori del logo, va bene o no\n"
          "- Altre: Principale 471 · video del logo C464")
c, err = stop_media(BLOCCO, [("mario", "[AVVIO]")])
controlla(c == 0 and not err, "blocco «⚠️ Aspettano te» con le righe «- …» delle catene: passa (niente foto, niente video)", f"{c} {err}")
c, err = stop_media(BLOCCO + "\n\nPoi: colori del logo (Scorte 71) da rifare.", [("mario", "[AVVIO]")])
controlla(c == 2 and "archivio/c1/logo.png" in err, "il blocco finisce alla riga vuota: la catena nominata DOPO chiede ancora la foto", f"{c} {err}")

# kit 37.2 (da un altro progetto, Mario «regola per tutti i progetti»): «👉 DA FARE TU» parte da «A cosa serve»
SENZA = "✅ FATTO\n- ok\n───\n👉 DA FARE TU\n1. Apri la pagina https://esempio.test/\n2. Tocca Salva\n───\n⚠️ ATTENZIONE\n- niente"
CON = SENZA.replace("👉 DA FARE TU\n", "👉 DA FARE TU\nA cosa serve: così l'app vede la chiave.\n")
c, err = stop(SENZA)
controlla(c == 2 and "A cosa serve" in err, "«👉 DA FARE TU» senza «A cosa serve»: blocca una volta", f"{c} {err}")
c, err = stop(SENZA, attivo=True)
controlla(c == 0 and not err, "«👉 DA FARE TU» al secondo giro: passa", f"{c} {err}")
c, err = stop(CON)
controlla(c == 0 and not err, "«👉 DA FARE TU» con «A cosa serve»: passa", f"{c} {err}")
c, err = stop("✅ FATTO\n- ok\n───\n👉 DA FARE TU\n🔁 Te la ripropongo · B15 · incollare le Preferenze")
controlla(c == 0 and not err, "C16 t4: cosa riproposta («🔁») senza «A cosa serve»: passa (detto quando è nata)", f"{c} {err}")
c, err = stop("✅ FATTO\n- ok\n───\n👉 DA FARE TU\n1. passo\n───\nA cosa serve: in un altro blocco")
controlla(c == 2, "«A cosa serve» fuori dal blocco non conta", f"{c} {err}")

# Blocco falso (Risparmio 25, dati veri del 12/11 14:38): il promemoria di una domanda già fatta non è una domanda nuova
passa("✅ FATTO\n- Avvio.\n───\n❓ Resta la DOMANDA 1 del messaggio di prima: correzione del controllo delle promesse.",
      "promemoria di una domanda già fatta")
blocca("❓ DOMANDA 1\nVuoi il tasto verde nella scheda camere?", "domanda nuova senza contesto né scelte", "📌")
blocca("❓ Resta la DOMANDA 1: il tasto.\n1 · Verde · 2 · Blu", "promemoria con le scelte = domanda vera", "📌")
# kit 55 (E562; Mario 27/11 «quando mi dici vai lì, vai là, mandami il collegamento sempre»): caso vero del 27/11
VERO = ("✅ FATTO\n- ok\n───\n👉 DA FARE TU\nA cosa serve: esce la v169.\n1. Apri l'Atlante e tocca 🔄.\n"
        "2. Vai in «📌 Bacheca» › **B125**: rispondi «1».\n───\n⚠️ **Aspettano te: 34**\n- Principale 653 · 📌 Bacheca: apri "
        "l'Atlante, tocca 🔄\n- Le altre 31 sono tutte nell'Atlante")
c, err = stop(VERO)
controlla(c == 2 and "E562" in err and "Apri l'Atlante" in err and "Vai in «📌 Bacheca»" in err,
          "«Apri l'Atlante» e «Vai in «📌 Bacheca»» senza link: blocca una volta, con le due righe", f"{c} {err}")
controlla("tocca 🔄\n" not in err and "Principale 653" not in err, "il blocco «Aspettano te» (righe d'altri) non conta", err)
c, err = stop(VERO, attivo=True)
controlla(c == 0 and not err, "posto senza link al secondo giro: passa", f"{c} {err}")
GIUSTO = VERO.replace("1. Apri l'Atlante e tocca 🔄.", "1. Apri l'Atlante https://atlante.esempio.test/#bacheca e tocca 🔄.")
GIUSTO = GIUSTO.replace("2. Vai in «📌 Bacheca» › **B125**: rispondi «1».", "2. Vai in «📌 Bacheca» › **B125**:\n   https://atlante.esempio.test/#bacheca")
passa(GIUSTO, "link sulla stessa riga o sulla riga subito dopo: passa")
for frase in ("- A3 entra nella v170 e la v169 resta piccola.", "- La chat nuova la apri tu col nome della catena.",
              "- Vai col consiglio 1.", "- L'app si apre da sola.", "> Mario: «apri l'Atlante»",
              "```\napri la pagina\nvai su GitHub\n```", "Ho capito: vuoi che apra la Bacheca: apri l'Atlante.",
              "1. Apri la cartella «Prove» (è sul desktop).", "1. Apri «Prove - Stato» dall'icona sul PC.",
              "1. Apri il Terminale (sul tuo PC, senza link).",
              # falso del 27/11 (E414): una citazione fra virgolette basse non è un posto da aprire
              "- **Errore mio (E562):** stanotte ti ho scritto «Apri l'Atlante» senza collegamento.",
              # falsi veri del riconto 03/12 (C455): niente indirizzo o link già dato altrove
              "1. In questa chat apri il menu del motore e del pensiero.", "2. Apri il menu del motore e scegli **Opus**.",
              "3. In alto apri il menu dell'ambiente cloud e scegli **Modifica**.",
              "1. Apri la pagina dal link qui sopra e guarda il riquadro nuovo.",
              "1. Apri la pagina dei giri dal tuo link fisso.", "1. Apri la pagina dei giri dal link nell'icona «Prove».",
              "1. Apri il file che ti ho appena mandato qui in chat.",
              "- Sotto i 5 minuti resta dov'eri, per esempio se vai in chat a rispondere."):
    passa("✅ FATTO\n" + frase, f"non è un posto da aprire per Mario: {frase[:30]}")
# veri del riconto 03/12: bloccano ancora
for frase in ("1. Apri l'Atlante › 📌 Bacheca › B135.", "- Vai su 📌 Bacheca → progetto → scheda B184.",
              "2. Se va bene, apri l'Atlante: in basso c'è il tasto 📌 Bacheca."):
    c, err = stop("✅ FATTO\n" + frase)
    controlla(c == 2 and "E562" in err, f"posto senza link (vero del 03/12): blocca ({frase[:30]})", f"{c} {err}")
for frase in ("- Poi vai su GitHub › Settings.", "- Apri «Impostazioni» › Notifiche.", "- vai nell'app e tocca ⋯",
              "- Apri la pagina dei giri."):
    c, err = stop("✅ FATTO\n" + frase)
    controlla(c == 2 and "E562" in err, f"posto senza link: blocca ({frase[:30]})", f"{c} {err}")
# kit 56 (B123; Mario 27/11 «togli la regola che scegli tu»): il silenzio non è mai un «sì» al consiglio.
# Casi veri dalle risposte del ramo (4 su 1.725 messaggi dal 20/10, tutti giusti) e frasi simili.
for frase in ("- ⏭ vado col 1 (consiglio) finché non dici altro.", "Consiglio: 2. Se non rispondi, vado con la 2.",
              "DOMANDA 1 (non ti blocca: se non rispondi vado col consiglio)", "- Senza tua risposta scelgo io il 1.",
              "- Se non mi rispondi, procedo con la scelta 1.", "- ⏭ vado avanti col consiglio."):
    c, err = stop("✅ FATTO\n" + frase)
    controlla(c == 2 and "B123" in err, f"scelta al posto di Mario: blocca ({frase[:30]})", f"{c} {err}")
c, err = stop("✅ FATTO\n- Se non rispondi, scelgo io.", attivo=True)
controlla(c == 0 and not err, "scelta al posto di Mario al secondo giro: passa", f"{c} {err}")
for frase in ("- Ho tolto la regola «se non rispondi, scelgo io» da tutte le chat.", "- Hai scelto 1: vado col 1.",
              "- Se non rispondi, la domanda resta in «Aspettano te» e vado avanti con il resto.",
              "> Mario: «se non rispondo scegli tu, a me non mi va bene»", "```\nse non rispondi vado col 1\n```"):
    passa("✅ FATTO\n" + frase, f"non è una scelta al posto di Mario: {frase[:30]}")
# C18 (Mario 18/12 «Casa del Kit»): riga di «Aspetta Mario» di una catena di più parole
r = subprocess.run([sys.executable, "-I", "-c", "import importlib.util as u, sys; s = u.spec_from_file_location('h', sys.argv[1]); m = u.module_from_spec(s); s.loader.exec_module(m); "
                    "x = m.RIGA_CATENA.match(sys.argv[2]); print(x and (x.group(1), x.group(2)))", HOOK,
                    "- 18/12 · 📒 Casa del Kit r2 · scegli strada"], capture_output=True, text=True, timeout=30)
controlla(r.stdout.strip() == "('Casa del Kit', 'r2')", "C18: riga di Aspetta Mario di una catena di più parole", r.stdout + r.stderr)
# E53 (20/12, B358 = 1): domanda nuova della chat senza la scheda della pagina «Stato Avanzamento Progetti»
NUMERI = os.path.join(TMP, "docs", "misure", "numeri-scheda")
os.makedirs(NUMERI, exist_ok=True)
with open(os.path.join(NUMERI, "PAGINAPAGINA.txt"), "w") as f:
    f.write("357\n358\n")
SCHEDA = "❓ DOMANDE\nDOMANDA B358 · 📌 Di cosa parliamo: il colore dei pulsanti dell'app.\n1 · Blu (consiglio) · 2 · Verde"
c, err = stop_media(SCHEDA, [("mario", "ok")], remoto="cse_PAGINAPAGINA")
controlla(c == 2 and "E53" in err and "B358" in err, "E53: domanda nuova senza scheda della pagina: blocca", f"{c} {err}")
c, err = stop_media(SCHEDA, [("mario", "ok"), ("pagina", "B358")], remoto="cse_PAGINAPAGINA")
controlla(c == 0, "E53: scheda scritta (strumento della pagina con B358 nel registro): passa", f"{c} {err}")
c, err = stop_media(SCHEDA + " (non è nella pagina «Da fare»: qui lo strumento manca)", [("mario", "ok")], remoto="cse_PAGINAPAGINA")
controlla(c == 0, "E53: strumento mancante detto a Mario: passa", f"{c} {err}")
CERCATA = {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "toolu_c1", "name": "ToolSearch", "input": {"query": "select:ArtifactData"}}]}}
for esito, giusto, nome in (("No matching deferred tools found", 0, "strumento cercato e non trovato: passa, a Mario niente"),
                            ("<functions>ArtifactData</functions>", 2, "strumento cercato e trovato: la scheda ci vuole")):
    c, err = stop_media(SCHEDA, [("mario", "ok"), ("riga", CERCATA), ("riga", {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": "toolu_c1", "content": esito}]}})], remoto="cse_PAGINAPAGINA")
    controlla(c == giusto, "C24-yd: " + nome, f"{c} {err}")
c, err = stop_media(SCHEDA.replace("B358", "B200"), [("mario", "ok")], remoto="cse_PAGINAPAGINA")
controlla(c == 0, "E53: domanda vecchia rifatta (numero di un'altra chat): passa", f"{c} {err}")
c, err = stop_media(SCHEDA.replace("DOMANDA B358 ·", "DOMANDA B358 · 🔁 te la ripropongo ·"), [("mario", "ok")],
                   remoto="cse_PAGINAPAGINA")
controlla(c == 0, "C16 t5: domanda riproposta («🔁») senza scheda nel registro: passa (decisa quando è nata)", f"{c} {err}")
c, err = stop_media(SCHEDA, [("mario", "ok")], attivo=True, remoto="cse_PAGINAPAGINA")
controlla(c == 0, "E53: secondo giro: passa", f"{c} {err}")
# B386 (Mario 22/12): il progetto dichiara che la pagina è di un altro account → nessuna scheda da chiedere
IMPOSTAZIONI = os.path.join(TMP, ".claude", "progetto.json")
os.makedirs(os.path.dirname(IMPOSTAZIONI), exist_ok=True)
for valore, atteso in (('{"pagina_da_fare": "altro account"}', 0), ('{"pagina_da_fare": true}', 2), ('{rotto', 2)):
    with open(IMPOSTAZIONI, "w", encoding="utf-8") as f:
        f.write(valore)
    c, err = stop_media(SCHEDA, [("mario", "ok")], remoto="cse_PAGINAPAGINA")
    controlla(c == atteso, f"B386: progetto.json {valore}: esce {atteso}", f"{c} {err}")
os.remove(IMPOSTAZIONI)
# C16 pezzo 4 (Mario 20/12 «trovare un modo che non vengano scordate»): a fine messaggio, UNA volta per messaggio di
# Mario, le domande e le cose da fare di QUESTA chat ancora aperte tornano in fondo (tools/riproponi.py)
c, err = stop("❓ DOMANDE\n**DOMANDA B14 · 🔁 te la ripropongo** · Quale colore?\n1 · Verde\n2 · Blu")
controlla(c == 0 and not err, "C16: domanda riproposta (🔁) già controllata quando è nata: niente «poco chiara»", f"{c} {err}")
oggi = __import__("datetime").datetime.now(__import__("zoneinfo").ZoneInfo("Europe/Rome")).strftime("%d/%m")  # E89
open(os.path.join(TMP, "docs", "DA-FARE.md"), "w").write(
    f"# Da fare\n## 0. Aspetta Mario\n- {oggi} · 📒 Prova r3 · 📮 B90 · ❓ C17, Che colore vuoi per il tasto? 1 · Verde · 2 · Blu\n")


def stop_rip(messaggio, titolo="📗 🧩 Prova r3 ❓1 · lavoro", bersaglio="session_PROVA", attivo=False, vero=False):
    """`vero`: come lo Stop vero, senza FORMA_FERMA (lì le domande lette si segnano)."""
    nome = os.path.join(TMP, "rip.jsonl")
    righe = [{"type": "user", "message": {"content": "ok"}}]
    for x in LETTI:  # i messaggi che Mario ha già davanti, poi un avviso ha fatto ripartire la chat
        righe += [{"type": "assistant", "timestamp": "2026-12-24T08:43:00Z", "message": {"content": [{"type": "text", "text": x}]}},
                  {"type": "user", "message": {"content": "<task-notification><summary>x</summary></task-notification>"}}]
    righe.append({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "mcp__x__set_session_title",
                                                                "input": {"session_id": bersaglio, "title": titolo}}]}})
    with open(nome, "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in righe)
    r = subprocess.run([sys.executable, "-I", HOOK], input=json.dumps(
        {"session_id": "s", "stop_hook_active": attivo, "last_assistant_message": messaggio, "transcript_path": nome}),
        capture_output=True, text=True, timeout=30, env=dict(
            {k: v for k, v in os.environ.items() if not vero or k != "FORMA_FERMA"}, CLAUDE_PROJECT_DIR=TMP, CLAUDE_CODE_REMOTE_SESSION_ID="cse_PROVA"))
    if r.returncode == 0:
        LETTI.append(messaggio)
    return r.returncode, r.stderr


LETTI = []


def mario_riscrive():
    """Mario scrive: i messaggi di prima non contano più."""
    LETTI.clear()
    t = time.time() + len(os.listdir(GITDIR))
    with open(os.path.join(GITDIR, "scorta-msg.md"), "w") as f:
        f.write("messaggio\n")
    os.utime(os.path.join(GITDIR, "scorta-msg.md"), (t, t))


FATTO = "✅ FATTO\n- Prove verdi."
mario_riscrive()
c, err = stop_rip(FATTO, attivo=True)
controlla(c == 0 and not err, "C16: secondo giro: mai la riproposta", f"{c} {err}")
c, err = stop_rip(FATTO, bersaglio="session_ALTRA")
controlla(c == 0 and not err, "C16: ultimo titolo dato a un'altra chat: le sue righe non sono mie", f"{c} {err}")
c, err = stop_rip(FATTO)
controlla(c == 2 and "C16" in err and "🔁" in err and "B90" in err and "CONTROLLO B90" not in err,
          "C16: righe mie aperte: in fondo al messaggio; la più recente, di oggi, senza CONTROLLO (Mario 21/12)", f"{c} {err}")
controlla("riscrivilo" not in err and "nasconde" not in err, "il messaggio di prima resta visibile: mai «riscrivilo» (video 24/12)", err)
c, err = stop_rip(FATTO)
controlla(c == 2 and "B90" in err, "C24-n: fermata, ma nel messaggio la domanda non è mai arrivata: si chiede ancora", f"{c} {err}")
stop_rip(FATTO + "\n───\n" + err[err.index("❓ DOMANDE"):], attivo=True)
c, err = stop_rip(FATTO)
controlla(c == 0 and not err, "C16: stesso messaggio di Mario (riavvio della sveglia): una volta sola", f"{c} {err}")
mario_riscrive()
c, err = stop_rip(FATTO)
controlla(c == 2 and "B90" in err, "C16: Mario scrive di nuovo: torna", f"{c} {err}")
mario_riscrive()
INTERA = FATTO + "\n───\n❓ DOMANDE\n**DOMANDA B90 · 🔁 te la ripropongo** · colore?\n1 · Verde\n2 · Blu"
c, err = stop_rip(INTERA)
controlla(c == 0 and not err, "C16: già riproposte nel messaggio: passa", f"{c} {err}")
controlla(not os.path.exists(os.path.join(GITDIR, "domande-lette.json")), "C24-yd: nelle prove (FORMA_FERMA) una domanda non si segna letta")
c, err = stop_rip(FATTO)
controlla(c == 0 and not err, "C16: … e segnate: niente doppione al riavvio dopo", f"{c} {err}")
# C24-yd (B483 = 1): la domanda letta per esteso in una fermata si segna; la volta dopo basta la sua riga
mario_riscrive()
c, err = stop_rip(INTERA, vero=True)
with open(os.path.join(GITDIR, "domande-lette.json"), encoding="utf-8") as f:
    controlla(json.load(f)["lette"].get("90") == "intera", "C24-yd: domanda letta per esteso: segnata")
mario_riscrive()
c, err = stop_rip(FATTO)
controlla(c == 2 and "🔁 B90 · " in err and " · 1 = " in err and "📌" not in err, "C24-yd: già letta oggi: torna in una riga", f"{c} {err}")
c, err = stop_rip(FATTO + "\n───\n" + err[err.index("❓ DOMANDE"):])
controlla(c == 0 and not err, "C24-yd: la riga sola nel messaggio basta", f"{c} {err}")
c, err = stop_rip(FATTO)
controlla(c == 0 and not err, "C24-yd: … e al riavvio dopo non torna", f"{c} {err}")
os.remove(os.path.join(GITDIR, "domande-lette.json"))
# video di Mario del 24/12 13:31 (RVC): domanda intera scritta «🔁 ANCORA APERTA · DOMANDA B<n>», presa per un accenno: usciva due volte
mario_riscrive()
ANCORA = ("\n───\n❓ DOMANDE\n🔁 ANCORA APERTA · DOMANDA B90 (non è nella pagina: qui lo strumento manca, rispondi in questa chat)\n"
          "📌 Di cosa parliamo: questa prova del kit. Appena rispondi tolgo le righe di prova e chiudo.\n"
          "Tengo questa prova o la butto?\n1 · Tenerla: resta una riga sola con l'esito\n2 · Buttarla: non resta niente (consiglio)")
c, err = stop_rip(FATTO + ANCORA)
controlla(c == 0 and not err, "domanda intera con «🔁 ANCORA APERTA» davanti: è già riproposta, non si riscrive", f"{c} {err}")
c, err = stop_rip(FATTO)
controlla(c == 0 and not err, "… e alla sveglia dopo nemmeno", f"{c} {err}")
mario_riscrive()
c, err = stop_rip(FATTO + "\n───\n🔁 ANCORA APERTA · DOMANDA B90 · il colore")
controlla(c == 2 and "B90" in err, "accenno senza spiegazione né scelte: la domanda intera si chiede ancora", f"{c} {err}")
mario_riscrive()
# C16 trappola 6 (21/12): il messaggio coi blocchi «🔁» fermato da un altro controllo e riscritto (secondo giro)
mario_riscrive()
c, err = stop_rip(FATTO + "\n───\n❓ DOMANDE\n**DOMANDA B90 · 🔁 te la ripropongo** · colore?\n1 · Verde\n2 · Blu", attivo=True)
controlla(c == 0 and not err, "C16 t6: secondo giro con «🔁»: passa", f"{c} {err}")
c, err = stop_rip(FATTO)
controlla(c == 0 and not err, "C16 t6: … e la riproposta è segnata: niente doppione al messaggio dopo", f"{c} {err}")
mario_riscrive()
c, err = stop_rip(FATTO, titolo="📗 🧩 Altra r1 · lavoro")
controlla(c == 0 and not err, "C16: chat senza righe sue: niente", f"{c} {err}")
# 22/12 (da leggi-video, visto anche qui con B383): una cosa da fare NUOVA, intera nel messaggio, tornava «rimasta indietro»
DAFARE = os.path.join(TMP, "docs", "DA-FARE.md")
con_b90 = open(DAFARE).read()
COSA = "👉 C17: creare la cartella del progetto · A cosa serve: ci va il kit"
open(DAFARE, "w").write(f"# Da fare\n## 0. Aspetta Mario\n- {oggi} · 📒 Prova r3 · 📮 B91 · {COSA}\n")
MOSTRATA = FATTO + "\n───\n👉 DA FARE TU\n**B91** · crea la cartella: https://esempio.test/nuova\nA cosa serve: ci va il kit."
mario_riscrive()
c, err = stop_rip(MOSTRATA)
controlla(c == 0 and not err, "cosa da fare nuova, già intera nel messaggio: non torna «rimasta indietro»", f"{c} {err}")
c, err = stop_rip(FATTO)
controlla(c == 0 and not err, "… e alla sveglia dopo nemmeno", f"{c} {err}")
mario_riscrive()
c, err = stop_rip(FATTO + "\n⚠️ Aspettano te: 1\n- Prova r3 · B91 · creare la cartella")
controlla(c == 2 and "B91" in err, "nominata solo nell'elenco «Aspettano te»: torna", f"{c} {err}")
open(DAFARE, "a").write(f"- {oggi} · 📒 Prova r3 · 📮 B90 · ❓ C17, Che colore vuoi per il tasto? 1 · Verde · 2 · Blu\n")
mario_riscrive()
c, err = stop_rip(MOSTRATA)
controlla(c == 2 and "B90" in err and "B91" not in err, "cosa mostrata e una domanda aperta: torna solo la domanda", f"{c} {err}")
open(DAFARE, "w").write(con_b90)
# C19 (Mario 22/12): col modo «da solo» acceso il messaggio non aspetta una risposta: le domande vecchie non lo fermano e
# non si segnano viste; con una domanda NUOVA, o a modo spento, tornano come prima
SOLO = os.path.join(GITDIR, "da-solo", "s.json")
os.makedirs(os.path.dirname(SOLO), exist_ok=True)
mario_riscrive()
json.dump({"attivo": True, "fino": "2099-01-01T00:00:00+00:00", "ultimo_mario": "2098-12-31T23:00:00+00:00"}, open(SOLO, "w"))
c, err = stop_rip(FATTO)
controlla(c == 0 and not err, "C19: da solo acceso: niente riproposta", f"{c} {err}")
c, err = stop_rip(BUONA)
controlla(c == 2 and "B90" in err, "C19: da solo acceso ma domanda nuova: la riproposta c'è", f"{c} {err}")
json.dump({"attivo": False, "fino": "2099-01-01T00:00:00+00:00"}, open(SOLO, "w"))
mario_riscrive()
c, err = stop_rip(FATTO)
controlla(c == 2 and "B90" in err, "C19: da solo spento: la riproposta torna", f"{c} {err}")
os.remove(SOLO)
# C17 (Mario 21/12 21:43, «in fondo … le domande nuove per priorità … la seconda … e la terza una vecchia»): messaggio con
# una domanda NUOVA e altre aperte: tornano anche le altre, corte; supera la trappola 7 di C16
mario_riscrive()
c, err = stop_rip(BUONA)
controlla(c == 2 and "🔁 B90 · " in err and "1 = Verde" in err and "«90 1»" in err and "CONTROLLO B90" in err,
          "C17: domanda nuova: con lei torna la più importante fra le altre, in una riga con le scelte, con CONTROLLO", f"{c} {err}")
c, err = stop_rip(BUONA.replace("\n───", "\n\n🔁 B90 · che colore\n\n───", 1))
controlla(c == 0 and not err, "nuova con le scelte e l'altra nominata: passa al primo colpo", f"{c} {err}")
c, err = stop_rip(FATTO)
controlla(c == 0 and not err, "C16 t7: … e alla sveglia dopo niente riproposta", f"{c} {err}")
mario_riscrive()
c, err = stop_rip(FATTO)
controlla(c == 2 and "B90" in err, "C16 t7: Mario scrive di nuovo: la riproposta torna", f"{c} {err}")
mario_riscrive()
c, err = stop_rip(BUONA.replace("DOMANDA B77\n", ""), attivo=True)  # senza numero, come prima del 25/12
controlla(c == 0 and not err, "C16 t7: domanda nuova riscritta dopo un altro blocco (secondo giro): passa", f"{c} {err}")
c, err = stop_rip(FATTO)
controlla(c == 2 and "B90" in err, "C24-n: … ma la vecchia Mario non l'ha ancora letta: torna", f"{c} {err}")
mario_riscrive()
c, err = stop_rip("❓ DOMANDE\nDOMANDA B91\n1 · Verde\n2 · Blu\n\n🔁 DOMANDA B90 · una rimasta indietro\n📌 Che colore?\n1 · Sì")
controlla(c == 2 and "manca la riga «📌" in err, "C17: con una riproposta accanto, la domanda nuova si controlla lo stesso", f"{c} {err}")
# C24 F3: progetto in una cartella col nome non UTF-8: la memoria delle domande non si trovava, in silenzio
strano = os.path.join(TMP, os.fsdecode(b"caff\xe8"))
subprocess.run(["git", "init", "-q", strano], check=True)
r = subprocess.run([sys.executable, "-I", "-c", "import importlib.util as u, sys; s = u.spec_from_file_location('h', sys.argv[1]); m = u.module_from_spec(s); "
                    "s.loader.exec_module(m); print(ascii(m.cartella_git()))", HOOK], capture_output=True, text=True, timeout=30,
                   env=dict(os.environ, CLAUDE_PROJECT_DIR=strano))
controlla(r.stdout.strip() == ascii(os.path.join(os.path.realpath(strano), ".git")), "F3: cartella col nome non UTF-8", r.stdout + r.stderr)
# C25 (29/12): allo Stop vero la domanda rimasta indietro la mostra il programma a Mario (systemMessage, visto da lui: B21 = 1 del 25/12).
# Prima fermava la chat e Mario leggeva due messaggi finali (6 volte su 43 chiusure il 28/12).
NOTE = os.path.join(GITDIR, "mostrato-s.json")  # un file suo: i controlli dello Stop corrono insieme e in note-turno.json si coprirebbero


def stop_vero(messaggio, dopo=(), registro="vero.jsonl"):
    """Lo Stop com'è dal vivo, senza FORMA_FERMA. `dopo`: righe del registro già lì. → (uscita, cosa vede Mario, errori)"""
    nome = os.path.join(TMP, registro)
    with open(nome, "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in [{"type": "user", "message": {"content": "ok"}}, *dopo, {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "mcp__x__set_session_title", "input": {"session_id": "session_PROVA", "title": "📗 🧩 Prova r3 ❓1 · lavoro"}}]}}])
    r = subprocess.run([sys.executable, "-I", HOOK], input=json.dumps(
        {"session_id": "s", "stop_hook_active": False, "last_assistant_message": messaggio, "transcript_path": nome}), capture_output=True, text=True,
        timeout=30, env=dict({k: v for k, v in os.environ.items() if k != "FORMA_FERMA"}, CLAUDE_PROJECT_DIR=TMP, CLAUDE_CODE_REMOTE_SESSION_ID="cse_PROVA"))
    try:
        return r.returncode, json.loads(r.stdout).get("systemMessage", "") if r.stdout.strip() else "", r.stderr
    except ValueError:
        return r.returncode, "NON È JSON: " + r.stdout, r.stderr


if os.path.exists(NOTE):
    os.remove(NOTE)
mario_riscrive()
c, visto, err = stop_vero(FATTO)
controlla(c == 0 and not err, "C25: dal vivo la domanda rimasta indietro non ferma più la chat", f"{c} {err}")
controlla("B90" in visto and "1 · " in visto and "CONTROLLO" not in visto, "C25: … la vede Mario, con le scelte, senza le istruzioni per la chat", visto)
with open(NOTE, encoding="utf-8") as f:
    nota = json.load(f)
controlla(len(nota) == 1 and visto.strip("─\n ") in nota[0]["testo"], "C25: … e la chat la riceve intera al messaggio dopo", nota)
r = subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(HOOK), "nota-turno.py"), "inizio"], input=json.dumps({"session_id": "s", "prompt": "1"}),
                   capture_output=True, text=True, timeout=30, env=dict(os.environ, CLAUDE_PROJECT_DIR=TMP))
controlla("B90" in r.stdout and "tu non lo vedevi" in r.stdout and "solo forma" not in r.stdout, "C25: se Mario risponde «1» la chat sa a cosa", r.stdout + r.stderr)
controlla(not os.path.exists(NOTE), "C25: … e lo legge una volta sola")
GIA = [{"type": "assistant", "timestamp": "2026-12-29T03:00:00Z", "message": {"content": [{"type": "text", "text": FATTO}]}},
       {"type": "attachment", "timestamp": "2026-12-29T03:00:01Z", "attachment": {"type": "hook_system_message", "hookEvent": "Stop", "content": visto}},
       {"type": "user", "message": {"content": "<task-notification><summary>x</summary></task-notification>"}}]
c, di_nuovo, err = stop_vero(FATTO, GIA)
controlla(c == 0 and not di_nuovo, "C25: già mostrata e Mario non ha scritto: non esce due volte", di_nuovo)
c, di_nuovo, err = stop_vero(FATTO, GIA + [{"type": "user", "origin": {"kind": "human"}, "message": {"content": "parliamo d'altro"}}])
controlla(c == 0 and "B90" in di_nuovo, "C25: Mario scrive d'altro: torna", di_nuovo)
print(f"OK domande-chiare: {ok_n} controlli")
