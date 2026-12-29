#!/usr/bin/env python3
# Prova di tools/prevolo.py (C19 T4 S3): i controlli di fine turno che guardano il TESTO, fatti girare sulla bozza PRIMA
# del messaggio, con i moduli veri degli hook (copiati in un progetto finto) e senza toccare lo stato del progetto.
# Uso: python3 -I tools/test-prevolo.py
import hashlib, importlib.util, json, os, re, shutil, subprocess, sys, tempfile, time

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(QUI)
ATTREZZO = os.path.join(QUI, "prevolo.py")
TMP = tempfile.mkdtemp()
CASA = os.path.join(TMP, "casa")  # HOME finta: niente registri veri in ~/.claude/projects
OGGI = "19/12"
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra[-1500:])
        sys.exit(1)
    ok_n += 1


def progetto(nome, righe):
    """Progetto finto: hook e impostazioni veri (copie), Da fare con la sezione 0, git con la memoria degli hook."""
    p = os.path.join(TMP, nome)
    shutil.copytree(os.path.join(RADICE, ".claude", "hooks"), os.path.join(p, ".claude", "hooks"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(os.path.join(RADICE, ".claude", "settings.json"), os.path.join(p, ".claude", "settings.json"))
    os.makedirs(os.path.join(p, "docs"))
    with open(os.path.join(p, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n" + "".join(f"- {r}\n" for r in righe) + "\n## 1. Claude da solo\n")
    with open(os.path.join(p, "docs", "CHI-FA-COSA.md"), "w", encoding="utf-8") as f:
        f.write("# Chi fa cosa\n\n## Catene\n| Catena | Forma | Segni | Numero | Sessione | Chiusa il |\n|---|---|---|---|---|---|\n"
                "| Casa del Kit | libri | 📗 📒 📕 📓 | r9 | session_PROVA | — |\n")
    subprocess.run(["git", "init", "-q", p], check=True)
    with open(os.path.join(p, ".git", "promesse-viste.json"), "w", encoding="utf-8") as f:
        json.dump(["0123456789abcdef"], f)
    return p


def impronta(cartella):
    """Impronta di ogni file (percorso, contenuto, ora) sotto la cartella: lo stato «vero» del progetto finto."""
    h = hashlib.sha256()
    for base, cartelle, file in os.walk(cartella):
        cartelle.sort()
        for n in sorted(file):
            p = os.path.join(base, n)
            h.update(p.encode())
            with open(p, "rb") as f:
                h.update(f.read())
            h.update(str(os.stat(p).st_mtime_ns).encode())
    return h.hexdigest()


def registro(nome, voci):
    r = os.path.join(TMP, nome + ".jsonl")
    with open(r, "w", encoding="utf-8") as f:
        for v in voci:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    return r


def titolo(t):
    return {"type": "assistant", "message": {"role": "assistant", "content": [
        {"type": "tool_use", "id": "t", "name": "mcp__claude-code-remote__set_session_title", "input": {"session_id": "s", "title": t}}]}}


def utente(testo):
    return {"type": "user", "message": {"role": "user", "content": testo}}


def lancia(*argomenti, bozza=None, progetto_dir=None):
    amb = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", "CLAUDE_CODE_REMOTE_SESSION_ID")}
    amb.update(HOME=CASA, CLAUDE_CODE_REMOTE_SESSION_ID="cse_PROVA", TITOLO_GIALLO_OGGI=OGGI)
    if progetto_dir:
        amb["CLAUDE_PROJECT_DIR"] = progetto_dir
    t = time.monotonic()
    r = subprocess.run([sys.executable, "-I", ATTREZZO, *argomenti], input=bozza, capture_output=True, text=True,
                       timeout=60, env=amb)
    return r.returncode, r.stdout, r.stderr, time.monotonic() - t


def file_bozza(nome, testo):
    p = os.path.join(TMP, nome + ".md")
    with open(p, "w", encoding="utf-8") as f:
        f.write(testo)
    return p


# La domanda fermata il 19/12 alle 11:59 (B350): scelte «1. … 2. …» su righe separate, l'hook vuole «1 · … · 2 · …».
FERMATA = """✅ FATTO
- Sono passato alla tappa 2, il trasloco del kit.

───
❓ DOMANDE

**DOMANDA B350**

📌 Di cosa parliamo: il testo delle regole del kit, unito fra le nostre e quelle dell'altro progetto. Cambiano 5 punti.

A cosa serve: senza questa risposta il trasloco non parte.

1. Sì: metti il testo unito com'è, col blocco dell'altro progetto.
2. Sì al resto, ma il blocco 🔒 resta il nostro.
3. Aspetta: voglio cambiare una frase (scrivimi quale).

💡 Consiglio: la 1. Qui lavoriamo già così.

Rispondi «B350: 1» (o 2, o 3).
"""
GIUSTA = FERMATA.replace("1. Sì: metti", "1 · Sì: metti").replace("2. Sì al resto", "2 · Sì al resto").replace(
    "3. Aspetta", "3 · Aspetta")
SENZA_PUNTINA = GIUSTA.replace("📌 Di cosa parliamo: ", "")

P = progetto("p", [f"{OGGI} · 📒 Casa del Kit r9 · 📮 B350 · ❓ regole unite: 1 · sì (consiglio) · 2 · no"])
REG = registro("reg", [utente("vai"), titolo("📒 🧩 Casa del Kit r9 ❓1 · regole unite")])
PRIMA = impronta(P)

# 1. La domanda di oggi fermata: il pre-volo la prende, col nome del controllo e cosa correggere.
c, out, err, s = lancia(file_bozza("fermata", FERMATA), "--progetto", P, "--registro", REG)
controlla(c == 1 and "domande-chiare:" in out and "scelte numerate" in out, "domanda del 19/12 con «1. …»: ferma", out + err)
controlla(len(out.strip().splitlines()) <= 15, "uscita corta (al massimo 15 righe)", out)
controlla(s < 10, "veloce: sotto i 10 secondi", f"{s:.1f} s")

# 2. La stessa corretta passa (titolo giallo nel turno, riga di oggi in «0. Aspetta Mario»).
c, out, err, s = lancia(file_bozza("giusta", GIUSTA), "--progetto", P, "--registro", REG)
controlla(c == 0 and "domande-chiare:" not in out and "tutto bene" in out, "la stessa corretta «1 · …»: passa", out + err)

# 2b. C24-y (difetto C17): numero preso da questa chat e nessuna scheda nel registro → lo dice il pre-volo, non lo Stop dopo.
P_S = progetto("scheda", [f"{OGGI} · 📒 Casa del Kit r9 · 📮 B350 · ❓ regole unite: 1 · sì (consiglio) · 2 · no"])
os.makedirs(os.path.join(P_S, "docs", "misure", "numeri-scheda"))
with open(os.path.join(P_S, "docs", "misure", "numeri-scheda", "PROVA.txt"), "w", encoding="utf-8") as f:
    f.write("350\n")
c, out, err, s = lancia(file_bozza("giusta", GIUSTA), "--progetto", P_S, "--registro", REG)
controlla("Scheda della pagina mancante" in out and "tutto bene" not in out, "domanda nuova senza scheda: il pre-volo lo dice", out + err)

# 3. Senza «📌 Di cosa parliamo».
c, out, err, s = lancia(file_bozza("senza", SENZA_PUNTINA), "--progetto", P, "--registro", REG)
controlla(c == 1 and "domande-chiare:" in out and "📌" in out, "blocco senza «📌»: ferma", out + err)

# 4. La bozza anche da stdin; un messaggio in inglese lo prende lingua-check.
c, out, err, s = lancia("--progetto", P, "--registro", REG,
                        bozza="I will update the file and then we will check that the tests are green.\n")
controlla(c == 1 and "lingua-check:" in out, "bozza da stdin in inglese: ferma lingua-check", out + err)

# 5. Una promessa senza voce 👁: ferma ogni volta (la memoria «già vista» è una copia, non quella vera).
PROMESSA = "✅ FATTO\n- Ho preparato il pulsante nuovo.\n\nDomani caricherò la foto del pulsante nuovo nella pagina dei test.\n"
for giro in (1, 2):
    c, out, err, s = lancia(file_bozza("promessa", PROMESSA), "--progetto", P, "--registro", REG)
    controlla(c == 1 and "promesse:" in out, f"promessa senza 👁, giro {giro}: ferma", out + err)

# 6. Una domanda col titolo NON dato nel turno: lo dice titolo-giallo (il blocco che arriverebbe allo Stop).
REG_SENZA = registro("reg-senza", [utente("vai")])
c, out, err, s = lancia(file_bozza("giusta", GIUSTA), "--progetto", P, "--registro", REG_SENZA)
controlla(c == 1 and "titolo-giallo:" in out and "domande-chiare:" not in out, "domanda senza titolo nel turno: titolo-giallo", out + err)

# 7. Niente effetti: lo stato del progetto (Da fare, .git con promesse-viste) è identico.
controlla(impronta(P) == PRIMA, "stato del progetto identico prima e dopo (impronta di tutti i file)")
controlla(not os.path.exists(CASA), "niente scritto nella HOME finta", str(os.path.exists(CASA)))

# 8. Registro della chat che non si trova: titolo-giallo «non controllato», mai un «tutto bene» falso.
c, out, err, s = lancia(file_bozza("giusta", GIUSTA), "--progetto", P)
controlla(c == 1 and "non controllato" in out and "titolo-giallo" in out and "tutto bene" not in out,
          "registro assente: non controllato, esce 1", out + err)

# 9. Hook rotto: chi si rompe dentro main e chi non si importa → «non controllato», esce 1.
ROTTO = progetto("rotto", [])
with open(os.path.join(ROTTO, ".claude", "hooks", "domande-chiare.py"), "a", encoding="utf-8") as f:
    f.write("\n\ndef difetti(testo):\n    raise RuntimeError('rotto per prova')\n")
c, out, err, s = lancia(file_bozza("giusta", GIUSTA), "--progetto", ROTTO, "--registro", REG)
controlla(c == 1 and "non controllato" in out and "domande-chiare" in out and "rotto per prova" in out,
          "hook che si rompe dentro: non controllato", out + err)
with open(os.path.join(ROTTO, ".claude", "hooks", "lingua-check.py"), "a", encoding="utf-8") as f:
    f.write("\ndef (\n")
c, out, err, s = lancia(file_bozza("giusta", GIUSTA), "--progetto", ROTTO, "--registro", REG)
controlla(c == 1 and "non controllato" in out and "lingua-check" in out, "hook che non si importa: non controllato", out + err)
os.remove(os.path.join(ROTTO, ".claude", "hooks", "promesse.py"))
c, out, err, s = lancia(file_bozza("giusta", GIUSTA), "--progetto", ROTTO, "--registro", REG)
controlla(c == 1 and "promesse" in out and "non controllato" in out, "hook che manca: non controllato", out + err)

# Hook che non finisce: fermato dal tetto di tempo, «non controllato», e il pre-volo resta sotto i 10 s.
with open(os.path.join(ROTTO, ".claude", "hooks", "titolo-giallo.py"), "a", encoding="utf-8") as f:
    f.write("\n\ndef main():\n    while True:\n        pass\n")
c, out, err, s = lancia(file_bozza("giusta", GIUSTA), "--progetto", ROTTO, "--registro", REG)
controlla(c == 1 and "titolo-giallo" in out and "Scaduto" in out and s < 10, "hook che non finisce: non controllato, sotto i 10 s",
          f"{s:.1f} s · " + out + err)

# 10. Un hook nuovo dello Stop che il pre-volo non conosce: lo dice ed esce 1.
NUOVO = progetto("nuovo", [])
with open(os.path.join(NUOVO, ".claude", "settings.json"), encoding="utf-8") as f:
    imp = json.load(f)
imp["hooks"]["Stop"][0]["hooks"].append({"type": "command", "command": 'python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/sconosciuto.py"'})
with open(os.path.join(NUOVO, ".claude", "settings.json"), "w", encoding="utf-8") as f:
    json.dump(imp, f)
c, out, err, s = lancia(file_bozza("giusta", GIUSTA), "--progetto", NUOVO, "--registro", REG)
controlla("non classificato" not in out and "sconosciuto" not in out, "hook Stop solo del progetto (B379): non è un difetto del kit, niente rosso", out + err)
c, out, err, s = lancia("--elenco", "--progetto", NUOVO)
controlla(c == 0 and re.search(r"del progetto: .*\bsconosciuto\b", out), "… e l'elenco lo chiama «del progetto»", out + err)
os.makedirs(os.path.join(NUOVO, "casa"))
open(os.path.join(NUOVO, "casa", "elenco.txt"), "w").close()
c, out, err, s = lancia(file_bozza("giusta", GIUSTA), "--progetto", NUOVO, "--registro", REG)
controlla(c == 1 and "sconosciuto" in out and "non classificato" in out, "nella casa del kit: hook Stop non classificato, lo dice", out + err)

# 11. Le impostazioni vere: ogni hook dello Stop è classificato (dentro o fuori), nessuno sconosciuto.
c, out, err, s = lancia("--elenco", "--progetto", RADICE)
controlla(c == 0 and "dentro:" in out and "fuori:" in out and "non classificato" not in out,
          "impostazioni vere: tutti gli hook dello Stop classificati", out + err)

# 12. Progetto con la variabile CLAUDE_PROJECT_DIR (senza --progetto): stessa risposta.
c, out, err, s = lancia(file_bozza("fermata", FERMATA), "--registro", REG, progetto_dir=P)
controlla(c == 1 and "domande-chiare:" in out, "progetto da CLAUDE_PROJECT_DIR", out + err)
controlla(impronta(P) == PRIMA, "stato del progetto identico anche dopo tutte le prove")

# 13. C16 trappola 7 (21/12): la domanda già in un messaggio che Mario vede, dopo il suo ultimo → lo Stop vero passa: il
# pre-volo deve dire lo stesso (C24-n: si legge dal registro, niente memoria).
RIP = progetto("rip", [f"{OGGI} · 📒 Casa del Kit r9 · 📮 B351 · ❓ colore del tasto: 1 · verde (consiglio) · 2 · blu"])
TIT = {"type": "assistant", "message": {"role": "assistant", "content": [
    {"type": "tool_use", "id": "t9", "name": "mcp__claude-code-remote__set_session_title",
     "input": {"session_id": "session_PROVA", "title": "📒 🧩 Casa del Kit r9 ❓1 · colore"}}]}}
REG_RIP = registro("reg-rip", [utente("vai"), TIT])
os.makedirs(os.path.join(RIP, "tools"))
shutil.copy(os.path.join(RADICE, "tools", "riproponi.py"), os.path.join(RIP, "tools", "riproponi.py"))
SEGNO = os.path.join(RIP, ".git", "scorta-msg.md")
with open(SEGNO, "w", encoding="utf-8") as f:
    f.write("messaggio di Mario\n")
FATTO = file_bozza("fatto", "✅ FATTO\n- Prove verdi.\n")
c, out, err, s = lancia(FATTO, "--progetto", RIP, "--registro", REG_RIP)
controlla(c == 1 and "rimaste indietro" in out, "riproposta non ancora fatta: il pre-volo la chiede, come lo Stop", out + err)
VISTA = {"type": "assistant", "timestamp": "2026-12-24T08:43:00Z", "message": {"role": "assistant", "content": [
    {"type": "text", "text": "❓ DOMANDE\n**DOMANDA B351**\n📌 Di cosa parliamo: il colore del tasto.\n1 · verde\n2 · blu"}]}}
REG_RIP = registro("reg-rip-2", [utente("vai"), TIT, VISTA, utente("<task-notification><summary>x</summary></task-notification>")])
c, out, err, s = lancia(FATTO, "--progetto", RIP, "--registro", REG_RIP)
controlla(c == 0 and "rimaste indietro" not in out, "riproposta già fatta per questo messaggio di Mario: passa, come lo Stop",
          out + err)

# 14. C16 trappola 7: il secondo giro dello Stop (stop_hook_active) si legge dal registro: dopo un blocco dello Stop gli
# hook non ripetono i controlli del primo giro (domande-chiare: niente blocco delle domande); prima era sempre False.
BLOCCO = {"type": "user", "isMeta": True, "hookFeedback": {"event": "Stop"},
          "message": {"role": "user", "content": "Stop hook feedback:\n[command hook 7]: riscrivi il blocco."}}
ESITO = {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "t", "content": "ok"}]}}
REG_2 = registro("reg-2", [utente("vai"), titolo("📒 🧩 Casa del Kit r9 ❓1 · regole unite"), BLOCCO, ESITO])
c, out, err, s = lancia(file_bozza("fermata", FERMATA), "--progetto", P, "--registro", REG_2)
controlla("domande-chiare:" not in out, "dopo un blocco dello Stop (secondo giro): domande-chiare zitto, come lo Stop vero",
          out + err)
REG_3 = registro("reg-3", [utente("vai"), BLOCCO, titolo("📒 🧩 Casa del Kit r9 ❓1 · regole unite"), utente("e allora?")])
c, out, err, s = lancia(file_bozza("fermata", FERMATA), "--progetto", P, "--registro", REG_3)
controlla(c == 1 and "domande-chiare:" in out, "messaggio nuovo dopo il blocco: di nuovo primo giro", out + err)
controlla(impronta(P) == PRIMA, "stato del progetto identico anche dopo le prove della trappola 7")

# Kit 145: la chat riparte da sola → niente domande intere né titolo giallo, come lo Stop vero (28/12: «2 fermano» su un messaggio poi passato tre volte)
SOLO = progetto("da-solo", [OGGI + " · 📒 Casa del Kit r9 · 📮 B5 · ❓ il colore: 1 · Blu · 2 · Rosso"])
MIO = titolo("📗 🧩 Casa del Kit r9 ❓1 · regole unite")
MIO["message"]["content"][0]["input"]["session_id"] = "session_PROVA"
REG_S = registro("REGSOLO", [utente("vai avanti da solo"), MIO])
LAVORO = "✅ **FATTO**\nIl primo pezzo è provato e salvato.\n\n📮 Domande aperte: 1 · quando mi fermo: B5"
c, out, err, s = lancia(file_bozza("lavoro", LAVORO), "--progetto", SOLO, "--registro", REG_S)
controlla(c == 1 and "titolo-giallo:" in out, "chat che si ferma: il titolo giallo serve ancora", out + err)
MODO = {"attivo": True, "fino": "2099-01-01T00:00:00+00:00", "ultimo_mario": "2098-12-31T23:00:00+00:00", "giri": 0}
os.makedirs(os.path.join(SOLO, ".git", "da-solo"))
for che, stato, voce in (("modo acceso", MODO, ""), ("cercato, ma nel piano c'è una voce libera", dict(MODO, cercato=True), "coda")):
    with open(os.path.join(SOLO, ".git", "da-solo", "REGSOLO.json"), "w", encoding="utf-8") as f:
        json.dump(stato, f)
    if voce:
        os.makedirs(os.path.join(SOLO, "docs", "richieste"))
        shutil.copytree(os.path.join(RADICE, "tools"), os.path.join(SOLO, "tools"), ignore=shutil.ignore_patterns("__pycache__", "test-*", "giro-*"))
        with open(os.path.join(SOLO, "docs", "richieste", "2026-12-PROVA.md"), "w", encoding="utf-8") as f:
            f.write("2026-12-13 09:10 · PROVA · 1/1 · coda · «metti il logo nuovo» · p1\n")
    veri = lambda: [impronta(os.path.join(SOLO, x)) for x in (".git", "docs")]
    prima = veri()
    c, out, err, s = lancia(file_bozza("lavoro", LAVORO), "--progetto", SOLO, "--registro", REG_S)
    controlla(c == 0, "da solo, " + che + ": nessun falso fermo", out + err)
    controlla(veri() == prima, "da solo, " + che + ": la memoria vera non cambia")

# C24 F3: progetto in una cartella col nome non UTF-8: la memoria di git non si trovava, in silenzio
_s = importlib.util.spec_from_file_location("prevolo_f3", ATTREZZO)
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)
strano = os.path.join(TMP, os.fsdecode(b"caff\xe8"))
subprocess.run(["git", "init", "-q", strano], check=True)
controlla(_m.cartella_git(strano) == os.path.join(os.path.realpath(strano), ".git"), "F3: cartella col nome non UTF-8", ascii(_m.cartella_git(strano)))

print(f"ok {ok_n} controlli · ERRORI: 0")
