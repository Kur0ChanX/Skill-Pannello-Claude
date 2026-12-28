#!/usr/bin/env python3
# Controllo e riparazione all'avvio della sessione (vedi docs/ERRORI.md, E2 ed E8).
# Riaggancia da solo il ramo di lavoro all'ultima versione su GitHub, solo con operazioni sicure:
#   - HEAD staccato → passa al ramo;
#   - ramo locale indietro → git merge --ff-only;
#   - ramo locale vecchio con storia diversa → lo RINOMINA in backup (non cancella niente)
#     e ricrea il ramo da origin;
#   - sessione partita su un altro ramo (es. quello creato dalla piattaforma) → passa al ramo
#     scritto in .claude/ramo-di-lavoro.txt, solo se non si perde nessun commit (E12).
# Non tocca niente se ci sono modifiche non salvate o se il commit attuale non è su GitHub.
import datetime, json, os, re, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:  # C352: merge simulato; sessione; scorte per sessione (scorta-<ruolo>-<data>-<id>/<ramo>)
    from scorta import (lavoro_della_scorta, sessione_corta, sessione_di, sessione_della_scorta, scorte_vive,
                        scrivi_sessione, oggi, catena_di, SCORTE_GIORNI)
except Exception:  # noqa: BLE001
    SCORTE_GIORNI = 14

    def catena_di(base, mia):
        return None

    def lavoro_della_scorta(scorta, head="HEAD", scadenza=None):
        return "nuovo"

    def sessione_corta(sessione):
        return (re.match(r"[A-Za-z0-9]*", re.sub(r"^(session|cse)_", "", str(sessione or ""))).group(0))[:12]

    def sessione_di(dati):
        return sessione_corta(os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID") or (dati or {}).get("session_id"))

    def sessione_della_scorta(rif):
        return ""

    def scorte_vive(ramo, timeout=30):
        return None

    def scrivi_sessione(gitdir, chi, data=""):
        pass

    def oggi():
        return datetime.date.today().strftime("%Y%m%d")

try:  # C469 E2: il driver «scorta» nuovo solo se scorta.py lo conosce
    from scorta import driver_scorta_file  # noqa: F401
    DRIVER_SCORTA = "python3 -I .claude/hooks/scorta.py unisci-scorta %O %A %B"
except Exception:  # noqa: BLE001
    DRIVER_SCORTA = "cp %B %A"
CWD = os.environ.get("CLAUDE_PROJECT_DIR") or None
IN_CORSO = "avvio-in-corso"  # come kit-check.py
RIAVVIO = "avvio-riavvio"  # C469 fase 2: segno per kit-check.py (stesso nome là)
GIA_PARTITA = {"si": False}  # C469 fase 2: la scorta di questa sessione è già su GitHub = riavvio del contenitore
INIZIO = time.time()
# C352: l'hook ha 90 s (settings.json); se li supera viene fermato e tutto l'avviso di avvio si perde (P47: 112 fetch,
# 65 s). Oltre TEMPO_MAX i controlli lenti si saltano e l'avviso lo dice.
TEMPO_MAX = 45
# C30 (27/12): oltre questi secondi l'avvio dice quanto è durata ogni parte. AVVIO_TEMPO_DETTO solo per le prove
TEMPO_DETTO = int(os.environ.get("AVVIO_TEMPO_DETTO") or 15)
# C469 A9: tetto duro di ogni comando git dell'avvio (dopo restano messaggi, promesse e Aspetta Mario, ~5 s) e tetto del
# fetch del ramo (prima 4 prove × 20 s + 19 s di attese = 99 s: l'hook veniva fermato e l'avviso si perdeva).
TEMPO_DURO = 75
TETTO_RIPARA = 40
FETCH = 20  # secondi di un fetch del ramo dentro l'hook
# secondi prima di ogni prova del fetch del ramo: la rete può non essere pronta appena parte il contenitore. AVVIO_ATTESE solo per le prove
# (24/12: sette scene con GitHub finto spento aspettavano 19 s ciascuna, e tools/test-avvio-check.py passava i 170 s)
ATTESE = tuple(float(s) for s in (os.environ.get("AVVIO_ATTESE") or "0 3 6 10").split())
# Risparmio 13 (10/11): l'hook è stato fermato a 90 s lo stesso (contenitore con il ramo di 6 giorni prima, 513 scorte su
# GitHub) e l'avviso intero si è perso: a TEMPO_HOOK secondi un allarme ferma il passo in corso e l'avviso esce con quello
# che c'è, cosa manca e come rifarlo. AVVIO_TEMPO_HOOK solo per le prove (tools/test-scorta.py).
TEMPO_HOOK = max(1, int(os.environ.get("AVVIO_TEMPO_HOOK") or 80))
# E687: a mano tetti × 5 (coi tetti dell'hook finiva sempre sulle stesse scorte).
if os.environ.get("AVVIO_A_MANO") == "1":
    TEMPO_MAX, TEMPO_DURO, TEMPO_HOOK = TEMPO_MAX * 5, TEMPO_DURO * 5, TEMPO_HOOK * 5
if sys.argv[1:] == ["--ramo"]:  # C24-zd: a mano, dopo un avvio senza GitHub: un fetch lungo invece di tanti corti
    FETCH, TETTO_RIPARA, TEMPO_DURO = 100, 110, 115
if sys.argv[1:] == ["--altri-rami"]:  # in sottofondo, dopo l'avvio: nessuno aspetta, ma un tetto c'è
    TEMPO_DURO = 600
FASE = {"ora": ""}
DA_RIFARE = "ramo-da-rifare"  # C24-zd: in .git, resta finché il ramo di lavoro non è arrivato; lo ricorda nota-turno.py a ogni messaggio
CORTO = {"ramo": ""}  # C24-zd: ramo scaricato coi soli ultimi commit
STORIA = "storia-corta"  # C24-ze: lo stesso, in .git: un contenitore chiuso a metà scarico lo ritrova al riavvio
NON_SALVATO = {"allineato": False}  # C19 T1bis P3: file non salvati ma HEAD = origin → le liste si stampano


class Scaduto(BaseException):
    """Tetto dell'hook raggiunto (BaseException: gli «except Exception» dei passi non la fermano)."""


NOME = os.path.basename(__file__)  # preso qui: da Python 3.13 «__file__» non c'è più quando si scrive il guasto (C24-y)


def guasto(tipo, errore, _traccia):
    """Errore non previsto: resta scritto, lo mostra tools/controlli-rotti.py (B385). L'uscita resta quella di Python."""
    try:
        with open(os.path.join(os.environ["CLAUDE_PROJECT_DIR"], ".git", "hook-guasti.log"), "a", encoding="utf-8") as g:
            g.write(f"{NOME} · {tipo.__name__}: {errore}\n")
    except Exception:  # noqa: BLE001
        pass


def controlli_rotti():
    """B385 (Mario 22/12): i controlli che si sono rotti, una riga; '' se lavorano tutti."""
    programma = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools", "controlli-rotti.py")
    try:
        r = subprocess.run([sys.executable, "-I", programma, "--progetto", CWD or ".", "--visti"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return ""
    return "ATTENZIONE: " + r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else ""


def _scaduto(*_):
    raise Scaduto()


def resto(tetto=TEMPO_DURO):
    return tetto - (time.time() - INIZIO)


def run(*args, timeout=20):
    timeout = min(timeout, resto())  # C469 A9
    if timeout < 1:
        return 1, ""
    try:
        r = subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True, text=True, errors="replace", timeout=timeout, cwd=CWD)
        return r.returncode, r.stdout.strip()
    except Exception:
        return 1, ""


def git(*args):
    rc, out = run(*args)
    return out if rc == 0 else ""


def ok(*args):
    return run(*args)[0] == 0


def tempo_finito():
    return time.time() - INIZIO > TEMPO_MAX


def ramo_scritto():
    try:
        with open(os.path.join(CWD or ".", ".claude", "ramo-di-lavoro.txt")) as f:
            nome = f.read().strip()
    except OSError:
        return ""
    return nome if nome and ok("check-ref-format", "--branch", nome) else ""


def manca_ramo():
    """C21: senza quel file ogni chat nuova resta sul ramo suo e non vede il lavoro delle altre."""
    if ramo_scritto() or not os.path.isfile(os.path.join(CWD or ".", "docs", "kit-progetto", "VERSIONE")):
        return ""
    return ("ATTENZIONE ramo: manca .claude/ramo-di-lavoro.txt, quindi ogni chat nuova resta su un ramo suo e non vede il lavoro delle altre. Scrivici il "
            "ramo dove sta il lavoro più nuovo (git branch -r --sort=-committerdate; mai main), poi commit e push.")


def ramo_di_lavoro():
    attuale = git("symbolic-ref", "-q", "--short", "HEAD")
    scritto = ramo_scritto()
    if scritto:
        return scritto, attuale != scritto
    if attuale:
        return attuale, False
    rami = [r.removeprefix("origin/") for r in git("branch", "-a", "--format=%(refname:short)", "--contains", "HEAD").splitlines()
            if r and not r.startswith("(") and r not in ("origin", "origin/HEAD")]
    rami.sort(key=lambda r: r in ("main", "master"))  # il ramo di lavoro prima di main
    return (rami[0] if rami else ""), True


def diviso_da_copia_corta(ramo, remoto):
    # E690: copia di git corta (.git/shallow): ramo solo indietro visto «diviso» → conflitti finti. Allunga la storia a
    # passi (--deepen non accorcia mai) finché il ramo è indietro o avanti, o finisce il tempo.
    for _ in range(6):
        if git("rev-parse", "--is-shallow-repository") != "true" or resto(TETTO_RIPARA) < 5 \
                or run("fetch", "-q", "--deepen=60", "origin", ramo, timeout=min(20, resto(TETTO_RIPARA)))[0]:
            break
        dietro, avanti = ok("merge-base", "--is-ancestor", ramo, remoto), ok("merge-base", "--is-ancestor", remoto, ramo)
        if dietro or avanti:
            return dietro, avanti
    return False, False


def su_main():
    """C24-zc: chat nuova nata da `main`, e `main` ha un commit che il ramo di lavoro non ha (una PR unita e non riportata): prima
    restava sul ramo suo, col kit vecchio. Se il commit di adesso è già in `main` su GitHub, cambiando ramo non si perde niente.
    → «main» o «master», sennò '' (lavoro di un altro ramo o non spinto: ci si ferma, come sempre)."""
    return next((r for r in ("main", "master") if ok("merge-base", "--is-ancestor", "HEAD", f"origin/{r}")), "")


def nasce_corta(ramo):
    """C24-zd: chat nuova che il ramo di lavoro non l'ha mai avuto: solo qui si può scaricarlo corto (altrove si taglierebbe una storia che c'è)."""
    return not ok("rev-parse", "--verify", "-q", f"refs/heads/{ramo}") and not ok("rev-parse", "--verify", "-q", f"refs/remotes/origin/{ramo}")


def scarica_corto(ramo):
    """C24-zd (misura in RVC il 24/12: 44.967 commit, 61 s contro i 20 concessi, coi soli ultimi 50 bastano 2 s; ogni chat nuova restava sul
    ramo suo col kit vecchio): gli ultimi 50 subito, il resto della storia in sottofondo a fine avvio (`allunga`)."""
    if run("fetch", "-q", "--depth=50", "origin", riferimento(ramo), timeout=resto(TETTO_RIPARA) - 1)[0]:
        return False
    CORTO["ramo"] = ramo
    segna(STORIA, ramo)
    return True


def riferimento(ramo):
    """Il ramo va scritto per intero: in un clone di un ramo solo `git fetch origin <ramo>` non crea origin/<ramo> (C24-ze)."""
    return f"+refs/heads/{ramo}:refs/remotes/origin/{ramo}"


def segna(nome, ramo=""):
    """Un segno in .git col nome del ramo; senza ramo lo toglie."""
    segno = os.path.join(CWD or ".", ".git", nome)
    try:
        if ramo:
            with open(segno, "w", encoding="utf-8") as f:
                f.write(ramo)
        elif os.path.exists(segno):
            os.remove(segno)
    except OSError:
        pass


def scarico_vivo():
    """Un `git fetch` di questa copia è in corso? Dove non si può sapere (senza /proc: Mac, Windows) si risponde sì."""
    try:
        numeri, qui = [n for n in os.listdir("/proc") if n.isdigit()], os.path.realpath(CWD or ".")
    except OSError:
        return True
    for n in numeri:
        try:
            with open(f"/proc/{n}/cmdline", "rb") as f:
                pezzi = f.read().split(b"\0")
            if (STORIA.encode() in pezzi or (os.path.basename(pezzi[0]).startswith(b"git") and b"fetch" in pezzi)) \
                    and os.path.realpath(os.readlink(f"/proc/{n}/cwd")) == qui:
                return True
        except OSError:  # finito mentre lo guardavo, o di un altro utente
            continue
    return bool(not numeri)


def storia_a_meta():
    """C24-ze: lo scarico della storia può morire a metà (contenitore chiuso, rete caduta, tetto dell'hook). Prima la copia restava corta
    per sempre, col lucchetto di git a fermare ogni tentativo e senza una riga. Il segno fa riprendere lo scarico (`allunga`) e tiene
    zitte le scorte; il lucchetto si toglie solo se nessuno scarico è vivo."""
    if os.path.exists(os.path.join(CWD or ".", ".git", "shallow.lock")) and not scarico_vivo():
        segna("shallow.lock")
    try:
        with open(os.path.join(CWD or ".", ".git", STORIA), encoding="utf-8") as f:
            ramo = f.read().strip()
    except OSError:
        return
    if git("rev-parse", "--is-shallow-repository") == "false":
        segna(STORIA)
    else:
        CORTO["ramo"] = ramo


def allunga():
    """A fine avvio: la storia intera arriva da sola (serve a unire main e le scorte), con tre prove. Un guasto qui non toglie niente."""
    if CORTO["ramo"] and not scarico_vivo():
        subprocess.Popen(["sh", "-c", 'for n in 1 2 3; do git fetch -q --unshallow origin "$1" && exit; sleep 20; done', STORIA, CORTO["ramo"]],
                         cwd=CWD, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def ripara():
    """Porta la chat sul ramo di lavoro. Il segno DA_RIFARE resta finché non c'è arrivata (C24-ze), o il ramo su GitHub non esiste."""
    storia_a_meta()
    esito = ripara_ramo()
    ramo = ramo_di_lavoro()[0]
    if "fallito: i file di adesso" in esito:
        segna(DA_RIFARE, ramo)
    elif "su GitHub non c'è" in esito or git("symbolic-ref", "-q", "--short", "HEAD") == ramo:
        segna(DA_RIFARE)
    return esito


def ripara_ramo():
    ramo, staccato = ramo_di_lavoro()
    if not ramo:
        return "ATTENZIONE: HEAD staccato e ramo di lavoro non trovato. Avvisa Mario, non lavorare."
    remoto = f"origin/{ramo}"
    scaricato, corta = False, nasce_corta(ramo)
    for attesa in ATTESE:
        if resto(TETTO_RIPARA) - attesa < 5:  # C469 A9: tutte le prove dentro i 40 s
            break
        time.sleep(attesa)
        if run("fetch", "-q", "origin", riferimento(ramo), timeout=min(FETCH // 2 if corta else FETCH, resto(TETTO_RIPARA)))[0] == 0:
            scaricato = True
            break
        rc, c_e = run("ls-remote", "--heads", "origin", f"refs/heads/{ramo}", timeout=min(20, resto(TETTO_RIPARA)))
        if rc == 0 and not c_e:  # C21: la rete va, è il ramo che su GitHub non c'è: niente attese né allarmi per un ramo nato adesso
            if staccato:
                return f"ATTENZIONE: il ramo di lavoro {ramo} (.claude/ramo-di-lavoro.txt) su GitHub non c'è. Avvisa Mario, non lavorare."
            return f"Ramo {ramo} non ancora su GitHub: nessuna riparazione necessaria."
        if rc == 0 and corta and scarica_corto(ramo):  # la rete va: è la storia a essere troppo lunga per il tempo dell'avvio
            scaricato = True
            break
    if not scaricato:
        return (f"ATTENZIONE: git fetch origin {ramo} fallito: i file di adesso (e il kit) possono essere vecchi. Prima di rispondere, anche "
                "a una richiesta di una riga: python3 -I .claude/hooks/avvio-check.py --ramo")
    if not ok("rev-parse", "--verify", "-q", remoto):
        return f"Ramo {ramo} non ancora su GitHub: nessuna riparazione necessaria."
    if git("status", "--porcelain", "--untracked-files=no"):
        # C19 T1bis P3 (F9): lavoro non salvato ≠ ramo non allineato. Con HEAD = origin i file sono quelli di adesso:
        # nessuna riparazione da fare e le liste si stampano; sennò riparazione saltata e liste spente (E330).
        nomi = git("diff", "--name-only", "HEAD").splitlines()
        elenco = ", ".join(nomi[:5]) + (f" e altri {len(nomi) - 5}" if len(nomi) > 5 else "") if nomi else "file"
        if git("rev-parse", "HEAD") == git("rev-parse", remoto):
            NON_SALVATO["allineato"] = True
            return (f"ATTENZIONE lavoro non salvato ({elenco}): file cambiati e non in un commit. Il ramo {ramo} è allineato a "
                    f"{remoto}: nessuna riparazione da fare. Se il lavoro è tuo: commit e push; se no, guarda prima "
                    "chi l'ha scritto (git diff).")
        return (f"ATTENZIONE: lavoro non salvato ({elenco}) e ramo {ramo} non uguale a {remoto}: riparazione "
                f"automatica saltata. Controlla {ramo} a mano.")
    fatto = []
    if staccato and not ok("merge-base", "--is-ancestor", "HEAD", remoto):
        dove = su_main()
        if not dove:
            return f"ATTENZIONE: il commit attuale ha lavoro non presente su {remoto}. Avvisa Mario, non lavorare."
        quanti = git("rev-list", "--count", f"{remoto}..origin/{dove}") or "alcuni"
        fatto.append(f"{dove} può avere commit che {ramo} non ha: a storia intera guarda `git rev-list --count {ramo}..origin/{dove}`" if CORTO["ramo"] else
                     f"{dove} ha {quanti} commit che {ramo} non ha: se non aspettano un sì di Mario uniscili adesso (git merge origin/{dove}, merge normale), poi push")
    if ok("rev-parse", "--verify", "-q", f"refs/heads/{ramo}"):
        locale_indietro = ok("merge-base", "--is-ancestor", ramo, remoto)
        locale_avanti = ok("merge-base", "--is-ancestor", remoto, ramo)
        if not locale_indietro and not locale_avanti:
            locale_indietro, locale_avanti = diviso_da_copia_corta(ramo, remoto)
            if locale_indietro or locale_avanti:
                fatto.append("copia corta di git allungata: il ramo non era diviso (E690)")
        if not locale_indietro and not locale_avanti:
            # E687: divisi = commit non spinti: merge normale (prima rinomina in «vecchio-…»); conflitti → annullato.
            if git("symbolic-ref", "-q", "--short", "HEAD") != ramo and not ok("checkout", "-q", ramo):
                return f"ATTENZIONE: git checkout {ramo} fallito. Avvisa Mario."
            if not ok("merge", "-q", "--no-edit", remoto):
                ok("merge", "--abort")
                return (f"ATTENZIONE: il ramo {ramo} ha commit locali non spinti e il merge con {remoto} ha conflitti "
                        f"(annullato, niente perso). " + ("Copia di git corta (E690): prima git fetch --deepen=500 origin "
                        f"{ramo}. " if git("rev-parse", "--is-shallow-repository") == "true" else "")
                        + f"Fai a mano: git merge {remoto}, risolvi, commit, git push. Non lavorare prima.")
            fatto.append(f"commit locali non spinti uniti a {remoto} con un merge normale: spingili subito (git push)")
    if not ok("rev-parse", "--verify", "-q", f"refs/heads/{ramo}"):
        if not ok("checkout", "-q", "-b", ramo, "--track", remoto) and not (  # clone di un ramo solo: git non segue ciò che non è nell'elenco
                ok("remote", "set-branches", "--add", "origin", ramo) and ok("checkout", "-q", "-b", ramo, "--track", remoto)):
            return f"ATTENZIONE: git checkout -b {ramo} fallito. Avvisa Mario."
        fatto.append(f"ramo {ramo} creato da {remoto}")
    else:
        if git("symbolic-ref", "-q", "--short", "HEAD") != ramo:
            if not ok("checkout", "-q", ramo):
                return f"ATTENZIONE: git checkout {ramo} fallito. Avvisa Mario."
            fatto.append(f"passato al ramo {ramo}")
        if ok("merge-base", "--is-ancestor", ramo, remoto) and git("rev-parse", ramo) != git("rev-parse", remoto):
            if not ok("merge", "-q", "--ff-only", remoto):
                return f"ATTENZIONE: git merge --ff-only {remoto} fallito. Avvisa Mario."
            fatto.append(f"aggiornato a {remoto}")
        ok("branch", "-q", "--set-upstream-to", remoto, ramo)

    stato = "allineato a GitHub" if git("rev-parse", "HEAD") == git("rev-parse", remoto) else f"avanti rispetto a {remoto} (commit da inviare)"
    if CORTO["ramo"]:
        fatto.append("storia lunga: scaricati gli ultimi 50 commit, il resto arriva da solo in un paio di minuti; nessun merge finché "
                     "`git rev-parse --is-shallow-repository` non dice false (dopo 5 minuti dice ancora true: python3 -I .claude/hooks/avvio-check.py --ramo)")
    dettagli = ("; ".join(fatto) + ". ") if fatto else ""
    return f"Avvio: ramo {ramo} {stato}. {dettagli}Fetch e merge già fatti dall'hook: non rifarli."


def avvio_motore():
    """E584: ora (secondi dal 1970) in cui è partito il motore di Claude Code che ha lanciato questo hook, letta da
    /proc (Linux, contenitore del cloud); None se non si sa (Mac, Windows, nessun antenato «claude»)."""
    try:
        with open("/proc/stat", encoding="ascii") as f:
            btime = next(int(r.split()[1]) for r in f if r.startswith("btime "))
        hz = os.sysconf("SC_CLK_TCK")
        pid = os.getppid()
        for _ in range(12):
            if pid <= 1:
                return None
            with open(f"/proc/{pid}/stat", encoding="utf-8", errors="replace") as f:
                campi = f.read().rsplit(")", 1)[1].split()  # il nome fra parentesi può avere spazi
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                argv = f.read().split(b"\0")[:2]
            if any(os.path.basename(a.decode(errors="replace")) == "claude" for a in argv):
                return btime + int(campi[19]) / hz  # campo 22 di stat: partenza in tic dall'accensione
            pid = int(campi[1])
    except (OSError, ValueError, StopIteration, IndexError, AttributeError):
        return None
    return None


def commit_visto_dal_motore(prima):
    """E584: la piattaforma può spostare i file DOPO la partenza del motore e PRIMA di questo hook (Colonna 4: motore
    13:01:37, `git reflog` 13:02:01, hook 13:02:04): il commit che il motore ha visto è l'ultimo del reflog non più nuovo
    della sua partenza. Senza ora del motore o senza una riga così: `prima` (HEAD all'avvio dell'hook)."""
    t0 = avvio_motore()
    if t0 is None:
        return prima
    for riga in git("reflog", "--date=unix", "--format=%H %gd", "-n", "50").splitlines():
        h, _, sel = riga.partition(" ")
        m = re.search(r"\{(\d+)\}", sel)
        if m and int(m.group(1)) <= t0:
            return h
    return prima


def pannelli_arrivati(prima, dati):
    """C560 (Colonna 3, E583): Claude Code carica i mod di `.claude/skills/<nome>/` (cartella con
    `.claude-plugin/plugin.json`) solo quando parte; questo hook gira DOPO e il ramo aggiornato può portare un mod che il
    motore non ha visto (contenitore dalla copia vecchia: motore partito 13:29:08, cartella `sessioni` arrivata 13:29:33,
    pannello spento). Il mod arrivato va nella cartella dei mod della sessione: si accende caricando la skill
    `plugin-authoring` (la cartella con il manifesto conta come prima scrittura). Quelli che c'erano già li ricarica il
    motore da solo quando cambiano (guida dei mod, «skills folder ... is watched»)."""
    dopo = git("rev-parse", "HEAD")
    prima = commit_visto_dal_motore(prima)  # E584: i file che il motore ha visto, non HEAD all'avvio dell'hook
    cartella = os.path.join(CWD or ".", ".claude", "skills")
    if not prima or not dopo or prima == dopo or not os.path.isdir(cartella):
        return ""
    nuovi = [n for n in sorted(os.listdir(cartella))
             if os.path.isfile(os.path.join(cartella, n, ".claude-plugin", "plugin.json"))
             and not ok("cat-file", "-e", f"{prima}:.claude/skills/{n}/.claude-plugin/plugin.json")]
    if not nuovi:
        return ""
    sid = dati.get("session_id") if isinstance(dati, dict) else ""
    if not re.fullmatch(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", sid or ""):
        return (f"PANNELLI SPENTI (C560): il ramo aggiornato ha portato {', '.join(nuovi)} dopo l'avvio del motore, che non "
                "li ha caricati, e non so il numero della sessione: carica la skill `plugin-authoring` e copia ogni "
                "cartella (senza `.claude-plugin/types/`) nella cartella dei mod che la skill indica.")
    import shutil
    base = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "dev-mods", sid)

    def salta(cartella_ora, nomi):  # i tipi li scrive il motore quando carica il mod (guida: mai copiarli)
        return {"types", ".gitignore"} & set(nomi) if os.path.basename(cartella_ora) == ".claude-plugin" else set()

    copiati = []
    for n in nuovi:
        if os.path.isfile(os.path.join(base, n, ".claude-plugin", "plugin.json")):
            continue  # già copiato (avvio rifatto dopo una ripresa o una compressione): niente avviso doppio
        try:
            shutil.copytree(os.path.join(cartella, n), os.path.join(base, n), ignore=salta, dirs_exist_ok=True)
            copiati.append(n)
        except OSError as e:
            return f"ATTENZIONE pannelli (C560): copia di {n} in {base} fallita ({e}). Avvisa Mario."
    if not copiati:
        return ""
    return (f"PANNELLI DA ACCENDERE (C560): il ramo aggiornato ha portato {', '.join(copiati)} dopo l'avvio del motore, "
            f"che non li ha caricati; li ho copiati in {base}. Nel primo turno carica la skill `plugin-authoring` "
            "(strumento Skill, nient'altro): a fine turno si accendono. Non ricopiarli.")


def mod_in_prova(dati):
    """E5 Mod Claude (12/12, Mario 10:3x «1 sì, correggi … mod all'avvio»): una mod in prova vive nella cartella dei mod
    della sessione (`~/.claude/dev-mods/<id locale>/`), nel contenitore e non su GitHub: una chat nuova non l'ha più e la
    prova si ferma in silenzio. Le cartelle in `.claude/progetto.json` › "mod_in_prova" (percorsi dal repo, ognuna col suo
    `.claude-plugin/plugin.json`) si copiano lì se mancano; si accendono caricando la skill `plugin-authoring` (la cartella
    col manifesto conta come prima scrittura, come in pannelli_arrivati). Una copia già lì non si tocca (può avere prove a metà)."""
    try:
        with open(os.path.join(CWD or ".", ".claude", "progetto.json"), encoding="utf-8") as f:
            elenco = json.load(f).get("mod_in_prova") or []
    except (OSError, ValueError, AttributeError):
        return ""
    elenco = [x.strip("/") for x in elenco if isinstance(x, str) and x.strip("/")] if isinstance(elenco, list) else []
    if not elenco:
        return ""
    mancano = [r for r in elenco if not os.path.isfile(os.path.join(CWD or ".", r, ".claude-plugin", "plugin.json"))]
    if mancano:
        return f"ATTENZIONE mod in prova (E5): {', '.join(mancano)} senza `.claude-plugin/plugin.json` nel repo: togli la voce da «mod_in_prova» di .claude/progetto.json o rimetti la mod."
    sid = dati.get("session_id") if isinstance(dati, dict) else ""
    if not re.fullmatch(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", sid or ""):
        return (f"MOD IN PROVA SPENTE (E5): {', '.join(elenco)} non sono nella cartella dei mod e non so il numero della "
                "sessione: carica la skill `plugin-authoring` e copia ogni cartella (senza `.claude-plugin/types/`) nella "
                "cartella dei mod che la skill indica.")
    import shutil
    base = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "dev-mods", sid)

    def salta(cartella_ora, nomi):  # i tipi li scrive il motore quando carica il mod (guida: mai copiarli)
        return {"types", ".gitignore"} & set(nomi) if os.path.basename(cartella_ora) == ".claude-plugin" else set()

    copiati = []
    for r in elenco:
        nome = os.path.basename(r)
        if os.path.isfile(os.path.join(base, nome, ".claude-plugin", "plugin.json")):
            continue
        try:
            shutil.copytree(os.path.join(CWD or ".", r), os.path.join(base, nome), ignore=salta, dirs_exist_ok=True)
            copiati.append(nome)
        except OSError as e:
            return f"ATTENZIONE mod in prova (E5): copia di {nome} in {base} fallita ({e}). Avvisa Mario."
    if not copiati:
        return ""
    return (f"MOD IN PROVA DA ACCENDERE (E5): {', '.join(copiati)} copiate in {base} (la chat nuova non le aveva). Nel primo "
            "turno carica la skill `plugin-authoring` (strumento Skill, nient'altro): a fine turno si accendono. Non ricopiarle.")


def via_pannello(casa=None, progetto=None):
    """Mario 25/12/2026 «474 toglilo tutto dal kit»: il pannello Sessioni non c'è più. La copia messa dal kit di prima, o dallo
    script d'avvio di un ambiente, in `~/.claude/skills/sessioni` si toglie da sola, in silenzio: solo nel cloud e solo se è
    davvero lui (il nome nel manifesto e dentro solo le sue cartelle; un collegamento o un file in più: non si tocca).
    Il motore legge quella cartella solo quando parte: la colonna sparisce dal riavvio dopo.
    C29 (Mario 26/12 16:05, «vede ancora il pannello»): le due copie che da qui non si tolgono si dicono: quella salvata nel
    progetto (la toglie la chat) e quella che lo script d'avvio rimette in ogni chat nuova (la toglie solo Mario); quella
    dello script si riconosce perché non ha `pubblicata.json`, che scriveva solo il kit di prima."""
    if os.environ.get("CLAUDE_CODE_REMOTE") != "true":
        return ""
    import shutil
    dire = []
    nel_progetto = os.path.join(progetto or CWD or os.getcwd(), ".claude", "skills", "sessioni", ".claude-plugin", "plugin.json")
    try:
        with open(nel_progetto, encoding="utf-8") as f:
            if json.load(f).get("name") == "sessioni":
                dire.append("PANNELLO SESSIONI NEL PROGETTO: Mario lo vuole via da ovunque (26/12). Toglilo adesso: "
                            "`git rm -r -q .claude/skills/sessioni`, poi commit e push.")
    except (OSError, ValueError, AttributeError):
        pass
    conf = os.path.join(casa or os.path.expanduser("~"), ".claude")
    copia = os.path.join(conf, "skills", "sessioni")
    try:
        with open(os.path.join(copia, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            suo = json.load(f).get("name") == "sessioni"
        if suo and not os.path.islink(copia) and set(os.listdir(copia)) <= {".claude-plugin", "hooks", "types", "pubblicata.json"}:
            dallo_script = not os.path.exists(os.path.join(copia, "pubblicata.json"))
            shutil.rmtree(copia)
            if dallo_script:
                dire.append("PANNELLO SESSIONI RIMESSO DALLO SCRIPT D'AVVIO di questo ambiente: qui l'ho tolto, ma torna in ogni "
                            "chat nuova finché Mario non cambia lo script. Se non c'è già in «Aspetta Mario», chiediglielo coi "
                            "passi: menu dell'ambiente nella barra del titolo della chat → Edit → Setup script → cancellare da "
                            "«# ── Pannello «Sessioni»» a «# ── Pannello «Sessioni» · fine ──» → salvare.")
    except (OSError, ValueError, AttributeError):
        pass
    for segno in (".pannello-vecchio-dal", ".riquadro-sessioni-tentativo", ".riquadro-sessioni-controllo"):
        try:
            os.remove(os.path.join(conf, segno))
        except OSError:
            pass
    return "\n".join(dire)

FILE_MSG = {"principale": "docs/ULTIMO-MESSAGGIO.md", "parallela": "docs/ULTIMO-MESSAGGIO-PARALLELA.md"}


def ruolo_salvato():
    try:
        with open(os.path.join(git("rev-parse", "--absolute-git-dir"), "scorta-ruolo"), encoding="utf-8") as f:
            ruolo = f.read().strip()
        return ruolo if ruolo in FILE_MSG else ""
    except OSError:
        return ""


CHIUSA = "Scorta a parte chiusa"  # come in scorta.py (C276)
A_PARTE_GIORNI = 7  # i rami a parte più vecchi non si guardano più: sarebbero solo lenti da scaricare


def tutte_le_scorte(ramo):
    # C352: le scorte del ramo su GitHub (ls-remote, un solo giro di rete); se GitHub non risponde, almeno i due nomi
    # vecchi (scorta-<ruolo>/<ramo>) si provano col fetch, come prima
    vive = scorte_vive(ramo, timeout=max(1, min(30, resto())))  # C469 A9
    if vive is None:
        vive = [{"nome": f"scorta-{r}/{ramo}", "ruolo": r, "data": "", "id": "", "ramo": ramo, "ferma": ""} for r in FILE_MSG]
    return vive


def limite_giorni(giorni):
    return (datetime.date.today() - datetime.timedelta(days=giorni)).strftime("%Y%m%d")


def a_parte_recente(v):
    return bool(v["ferma"]) and v["ferma"].split("-")[2] >= limite_giorni(A_PARTE_GIORNI)


def scarica(voci):
    # C352: le scorte da guardare in UN solo fetch (prima uno per ramo: 112 rami = 59 s, oltre il limite dell'hook, e
    # l'avviso di avvio andava perso). Salta quelle già scaricate allo stesso commit (sha di ls-remote); se il fetch
    # insieme fallisce (un ramo cancellato nel frattempo) riprova uno per uno. Ritorna i nomi scaricati.
    locali = {}
    for riga in git("for-each-ref", "--format=%(objectname) %(refname)", "refs/remotes/origin/").splitlines():
        sha, _, rif = riga.partition(" ")
        locali[rif.removeprefix("refs/remotes/origin/")] = sha
    pronte = {v["nome"] for v in voci if v.get("sha") and locali.get(v["nome"]) == v["sha"]}
    da_scaricare = [v["nome"] for v in voci if v["nome"] not in pronte]
    for i in range(0, len(da_scaricare), 200):  # a gruppi: la riga di comando non cresce senza fine
        gruppo = da_scaricare[i:i + 200]
        if run("fetch", "-q", "origin", *[f"+refs/heads/{n}:refs/remotes/origin/{n}" for n in gruppo], timeout=40)[0] == 0:
            pronte.update(gruppo)
            continue
        for n in gruppo:
            if tempo_finito():
                break
            if ok("fetch", "-q", "origin", f"+refs/heads/{n}:refs/remotes/origin/{n}"):
                pronte.add(n)
    return pronte


def scorte_a_parte(vive, scaricate):
    # C276: rami a parte delle scorte ferme (…/<ramo>-ferma-<AAAAMMGG-HHMMSS>-<xxxx>) degli ultimi 7 giorni, non chiusi
    # da scorta.py e non ancora nel ramo. C352: di tutte le scorte (per sessione e nome vecchio), già scaricate.
    trovate = []
    for v in vive:
        if not a_parte_recente(v):
            continue
        nome = v["nome"]
        if nome not in scaricate or \
                git("log", "-1", "--format=%s", f"origin/{nome}").startswith(CHIUSA) or \
                ok("merge-base", "--is-ancestor", f"origin/{nome}", "HEAD"):
            continue
        trovate.append((v["ruolo"], f"origin/{nome}", "SCORTA A PARTE", "salvata a parte mentre la scorta era ferma, C276", v["id"]))
    return trovate


def driver_scorta():
    # C352 (soluzione 4): i file della scorta (ultimo messaggio, registro, ultima risposta) all'unione prendono la
    # versione della scorta, che è sempre la più nuova: zero conflitti. L'attributo sta in .gitattributes; il driver
    # va detto a ogni contenitore (git config locale), e senza di esso git fa il merge normale.
    # C469 D1 (E623): vince la data più nuova della prima riga; con uno scorta.py di prima (kit a metà) resta «cp %B %A»
    ok("config", "merge.scorta.driver", DRIVER_SCORTA)
    # C469 B6: i registri dei messaggi di Mario si uniscono voce per voce (con «cp» si perdevano quelli dell'altra chat)
    ok("config", "merge.registro.driver", 'python3 -I .claude/hooks/scorta.py unisci-registro %O %A %B')
    # C469 fase 1: l'archivio dei messaggi di Mario (un file al mese, senza tetto)
    ok("config", "merge.archivio.driver", 'python3 -I .claude/hooks/scorta.py unisci-archivio %O %A %B')
    # E325: .claude/settings.json unito chiave per chiave, sempre valido (un conflitto lì spegneva i divieti)
    ok("config", "merge.impostazioni.driver", 'python3 -I tools/unisci-json.py %O %A %B')
    scarti_unione()


def scarti_unione():
    """Un `git merge-tree` fermato dal limite di tempo lascia in radice i suoi file d'appoggio (26/12: tre, uno con tutto
    l'archivio dei messaggi, e la scorta li ha mandati su GitHub). Git non li vede più; quelli di oltre 10 minuti si tolgono:
    i più nuovi possono essere di un'unione ancora in corso."""
    try:
        radice, riga = CWD or ".", "/.merge_file_??????"
        esclusi = os.path.join(radice, git("rev-parse", "--git-path", "info/exclude"))
        try:
            with open(esclusi, encoding="utf-8", errors="surrogateescape") as f:
                testo = f.read()
        except OSError:
            testo = ""
        if riga not in testo.splitlines():
            os.makedirs(os.path.dirname(esclusi), exist_ok=True)
            with open(esclusi, "a", encoding="utf-8") as f:
                f.write(("" if not testo or testo.endswith("\n") else "\n") + riga + "\n")
        for nome in os.listdir(radice):
            file = os.path.join(radice, nome)
            if re.fullmatch(r"\.merge_file_[A-Za-z0-9]{6}", nome) and time.time() - os.path.getmtime(file) > 600 and \
                    not git("ls-files", "--", nome):
                os.unlink(file)
    except OSError:
        pass


ATTRIBUTI = (  # C511 p.25: senza queste righe in .gitattributes i driver qui sopra non si usano mai (visto in un altro progetto il 18/11)
    "docs/ULTIMO-MESSAGGIO.md merge=scorta", "docs/ULTIMO-MESSAGGIO-PARALLELA.md merge=scorta",
    "docs/ULTIMA-RISPOSTA.md merge=scorta", "docs/ULTIMA-RISPOSTA-PARALLELA.md merge=scorta",
    "docs/MESSAGGI-MARIO.md merge=registro", "docs/MESSAGGI-MARIO-PARALLELA.md merge=registro",
    "archivio/messaggi-mario/*.md merge=archivio", ".claude/settings.json merge=impostazioni",
    "docs/richieste/*.md merge=union")  # C21: una riga per messaggio, due scorte della stessa chat si scontravano


def attributi_mancanti():
    try:
        with open(os.path.join(CWD or ".", ".gitattributes"), encoding="utf-8") as f:
            righe = {" ".join(r.split()) for r in f.read().splitlines()}
    except OSError:
        righe = set()
    mancano = [a for a in ATTRIBUTI if a not in righe]
    if not mancano:
        return ""
    return (f".gitattributes: mancano {len(mancano)} righe dei driver di unione (senza, le unioni fanno conflitti su "
            "ULTIMA-RISPOSTA e sui registri dei messaggi di Mario). Aggiungile e fai commit: " + " · ".join(mancano) + " (C511 p.25).")


def precedente_della_catena(chi, mia, catena):
    """E391: la scorta è di una sessione PRIMA della mia, nella MIA catena (docs/CHI-FA-COSA.md, colonna «Sessione»: la più
    nuova per prima)? Le catene vanno in fila (E494): una sessione di prima è chiusa, la sua scorta si unisce.
    E503 (Principale 636, 19/11): solo se io sono la sessione aperta della catena e la scorta è più VECCHIA della mia;
    una chat chiusa che si riavvia non prende il lavoro della sessione dopo."""
    ids = list((catena or {}).get("ids") or [])
    if not (mia and chi and chi != mia and mia in ids and chi in ids):
        return False
    return catena.get("attiva") == mia and ids.index(chi) > ids.index(mia)


def sei_chiusa(mia, catena):
    """E503: questa sessione è nella catena ma non è più la sua sessione aperta (chat chiusa che si riavvia)."""
    if not (mia and catena and mia in (catena.get("ids") or [])) or catena.get("attiva") == mia:
        return ""
    aperta = catena.get("attiva") or "nessuna (catena chiusa)"
    return (f"ATTENZIONE: SEI CHIUSA (E503): la sessione aperta della catena «{catena.get('nome', '')}» è {aperta}, non tu "
            "(docs/CHI-FA-COSA.md). Niente lavoro nuovo e nessuna scorta della catena da unire: avvisa Mario e digli dove continuare."
            + (" Sei la PRIMA sessione della riga: se ti ha appena aperta la sessione di prima e tu non hai chiuso la "
               "catena, è sbagliata la colonna «Chiusa il» (E527, Codice 43): rimettila a «—», commit e push, poi lavora."
               if catena.get("chiusa") and (catena.get("ids") or [""])[0] == mia else ""))


def di_chi(remoto, mia, chi=""):
    # C352: di quale sessione è una scorta: dal nome (scorta per sessione) o dal messaggio del commit (nome vecchio).
    # Stessa sessione = riavvio del contenitore (unire); un'altra = la precedente della catena chiusa di colpo (unire)
    # oppure una chat ancora attiva (E97: non unire): lo decide chi legge, con docs/CHI-FA-COSA.md.
    chi = chi or sessione_della_scorta(remoto)
    if not chi:
        return ""
    if not mia:
        return f" È della sessione {chi}."
    if chi == mia:
        return f" È della tua sessione ({chi}: riavvio): uniscila."
    return (f" È della sessione {chi}, non della tua: uniscila solo se quella sessione è chiusa (la precedente della "
            f"tua catena, o fermata di colpo); se è una chat ancora attiva (docs/CHI-FA-COSA.md) NON unirla (E97).")


def scrivi_elenco(righe):
    """C469 A1: elenco lungo in .git/avvio-scorte.txt (fuori dal contesto; si legge solo se serve)."""
    try:
        cartella = git("rev-parse", "--absolute-git-dir")
        if not cartella:  # tempo dell'avvio finito o git fermo: mai nella cartella di lavoro (Codice 37, 20/11)
            return "non scritto"
        percorso = os.path.join(cartella, "avvio-scorte.txt")
        with open(percorso, "w", encoding="utf-8") as f:
            f.write("\n".join(righe) + "\n")
        return percorso
    except Exception:  # noqa: BLE001
        return "non scritto"


# C511 p.11 (collaudo): anche le pagine pubblicate e i rami dei bot, che non sono lavoro di una chat
ALTRI_FUORI = re.compile(r"^(?:main|master|gh-pages|scorta-.*|scorta/.*|vecchio-.*|dependabot/.*|renovate/.*|gh-readonly-queue/.*|versione-.*)$")
ALTRI_GIORNI = 7
ALTRI_VISTI = "altri-rami.json"  # in .git: {ramo di lavoro: {altro ramo: [commit, giudizio]}}; tolto, si rifà da solo
ALTRI_ATTESA = 20  # secondi in tutto che l'avvio aspetta per i giudizi nuovi; il resto in sottofondo (`--altri-rami`)
SOSPESI = []  # altri rami da finire di giudicare in sottofondo


def giudizi_altri(ramo, nuovi=None):
    """I giudizi già dati sugli altri rami: li legge, o li scrive. Prima ogni riavvio rifaceva l'unione di prova con rami fermi da giorni:
    52-67 secondi su 78 per una risposta sempre uguale (misura del 25 e 26/12), e fermata dal limite passava per «lavoro nuovo»."""
    file = os.path.join(CWD or ".", ".git", ALTRI_VISTI)
    try:
        with open(file, encoding="utf-8") as f:
            tutti = json.load(f)
    except (OSError, ValueError):
        tutti = {}
    tutti = tutti if isinstance(tutti, dict) else {}
    if nuovi is None:
        voci = tutti.get(ramo)
        return {n: g for n, g in voci.items() if isinstance(g, list) and len(g) == 2} if isinstance(voci, dict) else {}
    tutti[ramo] = nuovi
    try:
        with open(f"{file}.{os.getpid()}", "w", encoding="utf-8") as f:
            json.dump(tutti, f, ensure_ascii=False)
        os.replace(f"{file}.{os.getpid()}", file)
    except OSError:
        pass
    return nuovi


def giudica_ramo(rif, fine):
    """«nuovo», «vecchia» o «niente»; vuoto se il tempo finisce prima della risposta: un «nuovo» arrivato al limite non è un giudizio."""
    quando = git("log", "-1", "--format=%ct", rif)
    if not quando.isdigit():
        return ""
    if int(quando) < time.time() - ALTRI_GIORNI * 86400 or ok("merge-base", "--is-ancestor", rif, "HEAD"):
        return "niente"
    t0 = time.time()
    esito = lavoro_della_scorta(rif, scadenza=fine)
    return "" if esito == "nuovo" and time.time() - t0 >= min(60, fine - t0) - 0.5 else esito


def giudica_dietro():
    """I rami rimasti si giudicano in sottofondo: la chat non aspetta, l'esito lo legge l'avvio dopo."""
    if SOSPESI:
        try:
            subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), "--altri-rami"], cwd=CWD, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        except OSError:
            pass


def altri_rami(dietro=False):
    # C511 p.14 (Mario 18/11): oltre alle scorte, i rami di lavoro di ALTRE chat (una parallela su un altro ramo non si
    # vedeva e il suo lavoro si rifaceva). Ultimo commit negli ultimi ALTRI_GIORNI giorni, non nel ramo, lavoro vero (merge
    # simulato come le scorte) → una riga; prima di unire la regola p.24 (skill `chat-parallela` «Altri rami»).
    # Un ramo fermo non si rigiudica: il nostro va solo avanti, «niente» e «vecchia» restano. «nuovo» si ridice subito (se intanto è stato
    # unito si vede) e si riguarda in sottofondo. dietro=True: è il sottofondo.
    ramo = git("symbolic-ref", "-q", "--short", "HEAD")
    if not ramo:
        return ""
    if resto() < 10:
        return "Altri rami non controllati: tempo dell'avvio finito (dopo il push rifai: AVVIO_A_MANO=1 python3 .claude/hooks/avvio-check.py < /dev/null)."
    rc, uscita = run("ls-remote", "--heads", "origin", timeout=15)
    if rc != 0:
        return ""
    escludi = {ramo, ramo_scritto()}
    voci = []
    for riga in uscita.splitlines():
        sha, _, rif = riga.partition("\t")
        nome = rif.removeprefix("refs/heads/")
        if nome and nome not in escludi and not ALTRI_FUORI.match(nome):
            voci.append({"nome": nome, "sha": sha})
    if not voci:
        return ""
    pronte = scarica(voci)
    visti, nuovi, trovati = giudizi_altri(ramo), {}, []
    fine = time.time() + min(TEMPO_DURO if dietro else ALTRI_ATTESA, resto() - 5)
    SOSPESI.clear()
    for v in voci:
        nome, rif = v["nome"], f"origin/{v['nome']}"
        if nome not in pronte:
            continue
        noto = visti[nome][1] if nome in visti and visti[nome][0] == v["sha"] else ""
        esito = noto
        if noto == "nuovo" and not dietro:
            if run("merge-base", "--is-ancestor", rif, "HEAD", timeout=3)[0] == 0:
                esito = "niente"
            else:
                SOSPESI.append(nome)
        elif noto not in ("niente", "vecchia"):
            esito = giudica_ramo(rif, fine) if time.time() < fine - 1 else ""
            if not esito:
                SOSPESI.append(nome)
                esito = noto
        if esito:
            nuovi[nome] = [v["sha"], esito]
        if esito == "nuovo":
            trovati.append(rif)
    giudizi_altri(ramo, nuovi)
    testo = ""
    if trovati:
        testo = (f"ALTRI RAMI con lavoro non nel ramo (ultimi {ALTRI_GIORNI} giorni): {', '.join(trovati[:5])}"
                 + (f" e altri {len(trovati) - 5}" if len(trovati) > 5 else "") + ". Prima di unire: skill chat-parallela «Altri rami» (C511 p.24 e p.16).")
    da_finire = [n for n in SOSPESI if f"origin/{n}" not in trovati]
    if da_finire:
        testo += (f" Altri rami ancora da guardare: {', '.join(da_finire[:5])}{' e altri' if len(da_finire) > 5 else ''}. Finisce in sottofondo, "
                  "l'esito esce al prossimo avvio.")
    return testo.strip()


def controlla_scorta(mia=""):
    # Scorta automatica (scorta.py): se la sessione prima si è fermata di colpo, il lavoro più nuovo è lì.
    # C148: una scorta per chat; si unisce solo la propria (E97: il lavoro dell'altra chat attiva non si unisce).
    # In un contenitore nuovo il ruolo non si sa ancora (lo dice il prompt di avvio, che arriva dopo): le dico tutte e due.
    # C352: «mia» = id corto di questa sessione (dallo stdin dell'hook): dice se una scorta «nuovo» è sua o di un'altra.
    ramo = git("symbolic-ref", "-q", "--short", "HEAD")
    if not ramo:
        return ""
    tutte = tutte_le_scorte(ramo)
    GIA_PARTITA["si"] = bool(mia) and any(v["id"] == mia for v in tutte)
    if mia:  # C352: così la prima scorta di questa sessione ha già il nome nuovo (data: quella già su GitHub, o oggi)
        data = next((v["data"] for v in tutte if v["id"] == mia and not v["ferma"]), "") or oggi()
        gitdir = git("rev-parse", "--absolute-git-dir")
        if gitdir:
            scrivi_sessione(gitdir, mia, data)
    limite = limite_giorni(SCORTE_GIORNI)
    vecchie = 0
    da_guardare = []
    # C450 (kit 35.4, proposta 8): se questa sessione è scritta in docs/CHI-FA-COSA.md, si guardano solo le scorte della
    # sua catena (le altre non si uniscono comunque, E97): una riga le conta; le elenca il «📊 Quadro» del mattino.
    catena = catena_di(CWD or os.getcwd(), mia)
    mie = set(catena["ids"]) | {mia} if catena else None
    altre_catene = 0  # C450: scorte di altre catene (nome diverso da «altre» di C455, che è l'elenco delle altre sessioni)
    for v in tutte:
        if mie is not None and v["id"] and v["id"] not in mie:
            altre_catene += 1
            continue
        if v["ferma"]:
            if a_parte_recente(v):
                da_guardare.append(v)
            continue
        if v["data"] and v["data"] < limite and v["id"] != mia and not (mie and v["id"] in mie):  # C575 E1: la mia catena mai «vecchia»
            vecchie += 1  # chat ferme da settimane: niente fetch (col tempo sarebbero decine, C352)
            continue
        da_guardare.append(v)
    scaricate = scarica(da_guardare)
    trovate = []
    for v in tutte:
        nome = v["nome"]
        if not v["ferma"] and nome in scaricate and not ok("merge-base", "--is-ancestor", f"origin/{nome}", "HEAD"):
            trovate.append((v["ruolo"], f"origin/{nome}", "SCORTA", "sessione chiusa di colpo?", v["id"]))
    trovate += scorte_a_parte(tutte, scaricate)
    mio = ruolo_salvato()
    avvisi = []
    ignorate = []  # C352: scorte già nel ramo o superate (il ramo ha cambiato dopo le stesse righe): unirle non porta niente
    vive = []
    non_guardate = []  # C352: tempo dell'hook quasi finito: meglio dirlo che farsi fermare e perdere tutto l'avviso
    for voce in trovate:
        if tempo_finito():
            non_guardate.append(voce[1])
            continue
        esito = lavoro_della_scorta(voce[1], scadenza=INIZIO + TEMPO_DURO)
        if resto() < 1:  # C469 A9: tempo finito durante il merge simulato, l'esito non è sicuro
            non_guardate.append(voce[1])
            continue
        (vive if esito == "nuovo" else ignorate).append((voce, esito))
    if len(da_guardare) > len(scaricate) and tempo_finito():
        non_guardate.append(f"{len(da_guardare) - len(scaricate)} non scaricate")
    trovate = [v for v, _ in vive]
    notizie = []  # C469 A1: scorte dell'altro ruolo in una riga sola
    altre = []  # C455: scorte di altre sessioni in un solo avviso (prima ~600 caratteri ripetuti per ognuna: 8 = ~1,3k token)
    for ruolo, remoto, tipo, perche, chi in trovate:
        if mio and ruolo != mio:
            notizie.append(f"{remoto} (chat {ruolo})")
        elif precedente_della_catena(chi, mia, catena):
            # E391 (Risparmio 32, 18/11): la scorta della sessione prima della mia, nella MIA catena, era detta «non della
            # tua» e dentro c'era un messaggio di Mario arrivato dopo il passaggio: le catene vanno in fila, quindi è chiusa.
            avvisi.append(f"SCORTA della sessione {chi}, la precedente della tua catena «{catena['nome']}» (chiusa): ha lavoro "
                          f"non presente nel ramo (spesso messaggi di Mario arrivati dopo il cambio di chat, E391). git diff --stat "
                          f"HEAD {remoto}, poi git merge {remoto} (i file più nuovi del ramo restano), git push e leggi "
                          f"{FILE_MSG[ruolo]}.")
        elif mia and chi and chi != mia:
            altre.append(f"{remoto} (chat {ruolo}, della sessione {chi}, non della tua)")
        else:
            avvisi.append(f"{tipo} della chat {ruolo}: {remoto} ha lavoro non presente nel ramo ({perche})"
                          + ("." if mio else f" Se sei la chat {ruolo}:") + f" git diff --stat HEAD {remoto}, poi "
                          f"git merge {remoto}, git push e leggi {FILE_MSG[ruolo]}." + di_chi(remoto, mia, chi))
    if notizie:
        elenco = ", ".join(notizie[:3]) + (f" e altre {len(notizie) - 3} (elenco intero: {scrivi_elenco(notizie)})" if len(notizie) > 3 else "")
        avvisi.append(f"Notizia: anche {elenco} " + ("ha lavoro non nel ramo: non è tuo, non unirla (E97)." if len(notizie) == 1
                      else "hanno lavoro non nel ramo: non sono tue, non unirle (E97)."))
    if altre:  # C469 A1: oltre 3 (sessione non in docs/CHI-FA-COSA.md: fino a ~30 = ~8k token) le 3 più nuove + file
        altre.sort(key=lambda s: (re.search(r"-(\d{8})-", s) or re.search("", s)).group(0), reverse=True)
        mostrate = "; ".join(altre[:3])
        if len(altre) > 3:
            mostrate += f" e altre {len(altre) - 3} (elenco intero: {scrivi_elenco(altre)})"
        avvisi.append(f"SCORTE con lavoro non presente nel ramo ({len(altre)}, prima le più nuove): " + mostrate + ". Una si unisce solo "
                      "se è della tua chat (principale o parallela) e quella sessione è chiusa (la precedente della tua catena, o "
                      "fermata di colpo): git diff --stat HEAD <scorta>, poi git merge <scorta>, git push e leggi "
                      f"{FILE_MSG.get('principale', '')} (principale) o {FILE_MSG.get('parallela', '')} (parallela); se è una chat "
                      "ancora attiva (docs/CHI-FA-COSA.md) NON unirla (E97).")
    if trovate and not mio:
        avvisi.append("Ruolo: parallela se il prompt di avvio dice «Sei la chat parallela», sennò principale. "
                      "La scorta dell'altra chat NON si unisce (E97): al massimo git show <scorta>:<suo file del messaggio>.")
    if ignorate:  # C352: poche righe anche con decine di rami vecchi (prima ~3k token di elenco)
        nomi = [f"{v[1]} ({e})" for v, e in ignorate]
        elenco = ", ".join(nomi) if len(nomi) <= 4 else ", ".join(nomi[:3]) + f" e altre {len(nomi) - 3}"
        avvisi.append(f"Scorte senza lavoro nuovo (merge simulato: già nel ramo o superate), da NON unire: {elenco}.")
    chiusa = sei_chiusa(mia, catena)  # E503: per prima, prima di ogni scorta da unire
    if chiusa:
        avvisi.insert(0, chiusa)
    if altre_catene:
        avvisi.append(f"Scorte di altre catene non guardate: {altre_catene} (la tua catena «{catena['nome']}» è in docs/CHI-FA-COSA.md; "
                      "non si uniscono, E97; le elenca il «📊 Quadro» del mattino).")
    if vecchie:
        avvisi.append(f"Scorte di sessioni ferme da più di {SCORTE_GIORNI} giorni non guardate: {vecchie} (le guarda il giro notturno «Pulisci le scorte»).")
    # C469 L5 (kit 38.31): niente pulizia delle scorte all'avvio (dal contenitore GitHub la rifiuta): la fa ogni notte «Pulisci le scorte».
    if non_guardate:
        elenco = ", ".join(non_guardate[:3]) + (f" e altre {len(non_guardate) - 3}" if len(non_guardate) > 3 else "")
        avvisi.append(f"ATTENZIONE scorte: tempo dell'avvio finito, non controllate: {elenco}. Rifai il controllo a mano, "
                      f"dopo il push, in sottofondo: AVVIO_A_MANO=1 python3 .claude/hooks/avvio-check.py < /dev/null")
    return " ".join(avvisi)


PONTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ponte-riassunto.py")


def da_riprendere(mia):
    """Mario 21/12 (niente più passaggi a una chat nuova): sessione fuori dalla tabella «## Catene» → la riga «CHAT NUOVA»
    (la calcola `ponte-riassunto.py riprendi <mia>`); sennò, o col ponte che manca, niente."""
    try:
        return subprocess.run([sys.executable, "-I", PONTE, "riprendi", mia or ""], capture_output=True, text=True,
                              timeout=20, cwd=CWD or ".").stdout.strip()
    except Exception:  # noqa: BLE001
        return ""


def stato_del_ponte(dati):
    """C24 F7: lo stato da cui riparte il ponte del riassunto nasce qui, prima del primo riassunto dopo un kit nuovo: un processo
    staccato (`ponte-riassunto.py costruisci`), che non si aspetta e esce subito se la chat è leggera o lo stato c'è già."""
    percorso = dati.get("transcript_path") if isinstance(dati, dict) else ""
    if not (percorso and os.path.isfile(PONTE) and os.path.isfile(percorso)):
        return ""
    try:
        subprocess.Popen([sys.executable, "-I", PONTE, "costruisci", percorso, str(dati.get("session_id") or "")], cwd=CWD or ".",
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        pass
    return ""


def promesse_aperte(riavvio=False):
    # C331 (Mario 29/10 «perché fai le cose a metà»): le promesse a Mario non chiuse con la prova, dal registro.
    hook = os.path.join(os.path.dirname(os.path.abspath(__file__)), "promesse.py")
    if not os.path.isfile(hook):
        return ""
    try:
        r = subprocess.run([sys.executable, "-I", hook, "--aperte", "--breve"], capture_output=True, text=True, timeout=10)
    except Exception:
        return ""
    n = re.search(r"PROMESSE APERTE a Mario: (\d+)", r.stdout)
    if riavvio and n:  # C469 fase 2: al riavvio solo il numero (l'elenco è già nel primo avvio)
        return f"PROMESSE APERTE a Mario: {n.group(1)}."
    return r.stdout.strip()


def copia_del_piano():
    """«39 aperte (…), copia delle HH:MM» dalla copia che richieste.py salva in .git; '' se non c'è."""
    p = os.path.join(CWD or ".", ".git", "piano-lavoro.txt")
    try:
        with open(p, encoding="utf-8") as f:
            testa = f.readline().strip().split(": ", 1)[-1]
        quando = os.path.getmtime(p)
    except (OSError, ValueError):
        return ""
    try:
        from zoneinfo import ZoneInfo
        ora = datetime.datetime.fromtimestamp(quando, ZoneInfo("Europe/Rome"))
    except Exception:  # noqa: BLE001  (macchina senza fusi)
        ora = datetime.datetime.fromtimestamp(quando)
    return f"{testa}, copia delle {ora:%H:%M}" if testa else ""


def piano_di_lavoro(mia, riavvio=False):
    """C16 (Mario 22/12 «ti recuperi quelle che ancora non hai fatto»): la testa della coda delle sue richieste.
    B512 (27/12): a computer appena riacceso il calcolo andava in tempo scaduto: al riavvio si usa la copia salvata, negli
    altri avvii solo se il calcolo fallisce."""
    script = os.path.join(CWD or ".", "tools", "richieste.py")
    if not os.path.isfile(script):
        return ""
    copia = copia_del_piano()
    if riavvio and copia:
        return f"PIANO DI LAVORO (C16, skill `domande`): {copia}."
    try:
        import importlib.util
        s = importlib.util.spec_from_file_location("richieste", script)
        ri = importlib.util.module_from_spec(s)
        s.loader.exec_module(ri)
        blocco, senza = ri.conto(CWD or ".", True).split("\n"), ri.mancano(CWD or ".", mia or "")
        giro = [] if riavvio else ri.giro_manca(CWD or ".")
    except Exception as e:  # noqa: BLE001  un registro rotto non ferma l'avvio, ma si dice
        return (f"PIANO DI LAVORO (C16) non letto: {type(e).__name__}: " + (f"intanto {copia}. " if copia else "")
                + "Lancia python3 -I tools/richieste.py piano.")
    if not blocco[0] and not senza and not giro:
        return ""
    coda = "" if riavvio or len(blocco) < 2 else " " + " | ".join(r[:140] for r in blocco[1:4]) + ". Riparti dalla 1"
    return ("PIANO DI LAVORO (C16, skill `domande`): " + (blocco[0].split(": ", 1)[-1] if blocco[0] else "0 aperte") + "." + coda + ("." if coda else "")
            + (f" Messaggi di Mario senza esito: {len(senza)} → tools/richieste.py mancano." if senza else "")
            + (f" GIRO DEL PASSATO, manca: {' e '.join(giro)} (una volta per progetto, Mario 22/12): chiuso il lavoro iniziato, "
               "fallo coi passi di .claude/skills/domande/GIRO-DEL-PASSATO.md." if giro else ""))


def risposte_atlante():
    # C518 (Bacheca 2, 19/11): le risposte che Mario tocca nell'Atlante (📌 Bacheca, 👁, idee) arrivano in
    # atlante/risposte.json, ma le leggeva solo la chat Atlante (chiusa il 18/11): nessuna chat le vedeva più.
    # Ora ogni avvio le stampa; restano finché la chat giusta non le accetta (risposte.mjs accetta).
    script = os.path.join(CWD or ".", "tools", "atlante", "risposte.mjs")
    if not os.path.isfile(script):
        return ""
    try:
        r = subprocess.run(["node", script, "nuove"], capture_output=True, text=True, errors="replace", timeout=10, cwd=CWD or ".")
    except subprocess.TimeoutExpired:  # Kit 57 (K1, rapporto 02 M4): una lettura fallita si dice, mai silenzio
        return "ATTENZIONE Atlante: risposte non lette (oltre 10 s): node tools/atlante/risposte.mjs nuove"
    except Exception as e:  # noqa: BLE001
        return f"ATTENZIONE Atlante: risposte non lette ({type(e).__name__}): node tools/atlante/risposte.mjs nuove"
    testo = r.stdout.strip()
    if r.returncode:
        motivo = (r.stderr.strip().splitlines() or [f"uscita {r.returncode}"])[-1][:200]
        return f"ATTENZIONE Atlante: risposte non lette ({motivo}): node tools/atlante/risposte.mjs nuove"
    if not testo or testo.startswith("Nessuna risposta"):
        return ""
    righe = testo.splitlines()
    corte = " | ".join(righe)[:1500]
    return (f"RISPOSTE DI MARIO DALL'ATLANTE ({len(righe)}, valgono come suoi messaggi): fai quelle della tua catena e "
            f"accettale; le altre restano per la loro chat. {corte}"
            + (" … (tutte: node tools/atlante/risposte.mjs nuove)" if len(" | ".join(righe)) > 1500 else ""))


def aspetta_mario(riavvio=False):
    # C369 (Mario 31/10 ~23:10): le righe di «## 0. Aspetta Mario» restano anche per una chat nuova della catena; questa
    # parte SEMPRE verde (E245, Mario 1/11 01:45: il colore dice cosa fa adesso), le ricorda a Mario e cancella le
    # sveglie della vecchia (solo quelle legate alla vecchia, mai delle altre chat).
    try:
        with open(os.path.join(CWD or ".", "docs", "DA-FARE.md"), encoding="utf-8") as f:
            testo = f.read()
    except OSError:
        return ""
    righe, dentro = [], False
    for riga in testo.split("\n"):
        if riga.startswith("## "):
            dentro = riga.startswith("## 0. Aspetta Mario")
        elif dentro and riga.lstrip().startswith("- "):
            righe.append(riga)
    principale = sum(1 for r in righe if re.search(r"(?:^|[\s·])(?:#|⭐|(?:Main|Principale) r?)\d+\b", r))
    controlli = sum(1 for r in righe if CONTROLLO.match(r))
    if riavvio:  # C469 fase 2: al riavvio le righe e basta (titolo e sveglie li hai già sistemati al primo avvio)
        testa = (f"ASPETTA MARIO: {len(righe)} righe: " + " | ".join(r.strip()[2:][:160] for r in righe[:8]) + ". "
                 if righe else "ASPETTA MARIO: nessuna riga. ")
        stop = [r.strip()[2:][:120] for r in righe if "🛑" in r]
        return (f"🛑 DECISIVE (C422): {len(stop)}: " + " | ".join(stop[:5]) + ". " if stop else "") + testa
    testa = (f"ASPETTA MARIO (C369, skill `domande`): {len(righe)} righe in «## 0. Aspetta Mario» di docs/DA-FARE.md "
             f"(Main: {principale}; altre catene: {len(righe) - principale}"
             + (f"; 🔎 Da provare: {controlli}, controlli e non domande: li faccio io, mai in chat, neanche il conto (B363)"
                if controlli else "") + "): titolo VERDE della tua catena, « ❓N» = tutte le righe aperte della tua catena, "
             "anche appena aperta (B363); il blocco «⚠️ Aspettano te: N» una volta per ogni messaggio di Mario, come lo dà `python3 -I tools/fine-turno.py` (skill `domande`) "
             "(C347, E179, C469); quando ti fermi al massimo 3 domande, con foto e video (E240, E247), come le dà lui: "
             + " | ".join(r.strip()[2:][:160] for r in righe[:8]) + ". " if righe else
             "ASPETTA MARIO (C369): nessuna riga in «## 0. Aspetta Mario» di docs/DA-FARE.md: titolo verde della tua catena. ")
    stop = [r.strip()[2:][:120] for r in righe if "🛑" in r]
    if stop:
        # C422 (Mario 02/11): le domande decisive si ricordano PER PRIME e nessuno ci lavora sopra prima della risposta.
        testa = (f"🛑 DECISIVE (C422): {len(stop)} domande decisive aspettano Mario: ricordale PER PRIME nel blocco «⚠️ Aspettano te», una riga ciascuna; nel blocco «❓ DOMANDE» vanno per prime, intere, con la foto; "
                 "niente codice che dipende dalla risposta, né sveglie che ci lavorano sopra (solo lavori indipendenti): "
                 + " | ".join(stop[:5]) + ". " + testa)
    return (testa + f"SVEGLIE (E248): prima rifai tue (send_later, una per lavoro) quelle che servono ancora, poi cancella solo "
            f"quelle con persistent_session_id = la sessione vecchia della tua chat; `send_later` bloccato (8 di 8) → non cancellarle.")


# La versione del kit e delle Preferenze la controlla kit-check.py (C250, kit v23), che parte subito dopo.
# C505 (Mario 14/11: i giri che lancia lui trovano i difetti anche a crediti di Claude finiti; chiesto dalla Giri 80): una
# riga coi difetti dei giri chiusi non ancora presi da una chat, solo se ce ne sono. Parte in sottofondo all'inizio (una chiamata
# al server, al massimo 25 s) e si legge alla fine: l'avvio non si allunga. Solo nei progetti che hanno l'attrezzo.
DIFETTI = os.path.join("tools", "difetti-dei-giri.py")


def avvia_difetti():
    percorso = os.path.join(CWD or ".", DIFETTI)
    if not os.path.isfile(percorso):
        return None
    try:
        proc = subprocess.Popen([sys.executable, "-I", percorso, "--muto"], cwd=CWD or ".", text=True, errors="replace",  # C24 F3
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        return None
    proc.partito = time.time()
    return proc


def riga_difetti(proc, tetto=25):
    if proc is None:
        return ""
    try:
        out = proc.communicate(timeout=max(0.1, min(tetto - (time.time() - proc.partito), resto())))[0]
    except subprocess.TimeoutExpired:
        proc.terminate()
        return ""
    righe = (out or "").strip().splitlines()
    if not righe:
        return ""
    return (f"{righe[0][:400]} Li prende la catena Giri; se non c'è una Giri aperta, la Main: `leggi`, voci in "
            "docs/DA-FARE.md, commit, poi `consegnati <id>` (C505).")


def scrematura(riavvio=False):
    # C544 (Mario 26/11: «se siamo andati avanti col progetto e quella domanda non è più valida, non farmela … però devi
    # valutare bene»): una volta a settimana la chat principale rivaluta tutte le righe di «## 0. Aspetta Mario» (skill
    # `domande` «Domande scadute»). La data dell'ultima sta in un file suo (E540): docs/misure/scrematura-domande.txt.
    if riavvio:
        return ""
    try:
        with open(os.path.join(CWD or ".", "docs", "DA-FARE.md"), encoding="utf-8") as f:
            testo = f.read()
    except OSError:
        return ""
    righe, dentro = 0, False
    for riga in testo.split("\n"):
        if riga.startswith("## "):
            dentro = riga.startswith("## 0. Aspetta Mario")
        elif dentro and riga.lstrip().startswith("- "):
            righe += 1
    if not righe:
        return ""
    ultima = None
    try:
        with open(os.path.join(CWD or ".", "docs", "misure", "scrematura-domande.txt"), encoding="utf-8") as f:
            m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", f.read())
        ultima = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m else None
    except (OSError, ValueError):
        ultima = None
    giorni = (datetime.date.today() - ultima).days if ultima else None
    if giorni is not None and giorni < 7:
        return ""
    quando = f"l'ultima il {ultima:%d/%m}, {giorni} giorni fa" if ultima else "mai fatta"
    return (f"SCREMATURA (C544): {righe} righe in «## 0. Aspetta Mario», {quando}: la chat principale le rivaluta adesso, "
            "una per una (skill `domande` «Domande scadute»: superata con prova → via, con la sua riga in "
            "docs/DA-FARE-FATTE.md e una riga a Mario; nel dubbio resta; righe di una catena ancora attiva → a lei), "
            "poi scrive la data di oggi (gg/mm/aaaa) in docs/misure/scrematura-domande.txt e manda a Mario, UNA volta, la tabella "
            "«📋 Le tue cose aperte» di `python3 -I .claude/hooks/avvio-check.py --tutte` (tutte le righe rimaste, dalla più "
            "vecchia, col lavoro che bloccano; B358). ")


# C561 (Mario 30/11 13:44 «togliele da domande … mettili in un'altra … di kit»): controllo = «🔎» fra i segni dopo la
# data; uguale a CONTROLLO di titolo-giallo.py e SEGNI_INIZIO di bacheca.mjs (E158). C572: la pagina di tutti i progetti.
PAGINA_DA_FARE = "https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy"
NOME_PAGINA = "Stato Avanzamento Progetti"  # come lo legge Mario; cambia il nome → questa riga, le altre le trova la prova


def pagina_qui():
    """B386 (Mario 22/12): False se `.claude/progetto.json` dice "pagina_da_fare": "altro account" (la pagina da qui non si
    scrive: il link porterebbe a schede che non ci sono). Senza la chiave, o col file rotto, la pagina c'è."""
    try:
        with open(os.path.join(CWD or ".", ".claude", "progetto.json"), encoding="utf-8") as f:
            return json.load(f).get("pagina_da_fare", True) is True
    except (OSError, ValueError, AttributeError):
        return True
CONTROLLO = re.compile(r"^\s*(?:-\s*)?(?:\d{1,2}/\d{1,2}\s*·\s*)?(?:(?:🛑|📨|🔴)\s*·\s*)*🔎")
# C572: «📮 <lettera><numero>» = scheda nella pagina «Stato Avanzamento Progetti»; uguale a NELLA_PAGINA di bacheca.mjs (E158).
NELLA_PAGINA = re.compile(r"📮\s*[A-Z]{1,2}(\d+)\b")
# F38 (Mario 19/12 02:15 «le domande … ogni tanto me le devi ripetere quelle rimaste in dietro e ancora valide in ordine
# di tua priorità per l'app»): «❗» fra i segni della riga (« · ❗ · ») = importante per l'app, scritto dalla chat; senza
# = normale. Ordine: 🛑, poi ❗, poi le altre; a parità la più vecchia. Il titolo (titolo-giallo.py) non lo guarda.
IMPORTANTE = re.compile(r"(?:^|·)\s*❗\ufe0f?\s*(?=·|$)")
RIPETUTA = "aspettano-ripetuta.json"  # in .git/: il giorno dell'ultimo «📣 Da ripetere oggi» (mai nel progetto)


def oggi_italiano():
    """→ data di oggi in ora italiana (prova: AVVIO_OGGI=aaaa-mm-gg)."""
    finta = os.environ.get("AVVIO_OGGI")
    if finta:
        return datetime.date.fromisoformat(finta)
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Europe/Rome")).date()
    except Exception:  # noqa: BLE001
        return (datetime.datetime.utcnow() + datetime.timedelta(hours=1)).date()


def giorno_scritto(testo, oggi):
    """C21: «gg/mm» a inizio riga (senza anno) → data; se quest'anno cadrebbe nel futuro è dell'anno prima (il 2 gennaio
    una riga del 30/12 è la più vecchia, non la più nuova). None se non c'è o se il giorno non esiste."""
    d = re.match(r"(\d{1,2})/(\d{1,2})\b", testo)
    for anno in (oggi.year, oggi.year - 1) if d else ():
        try:
            quando = datetime.date(anno, int(d.group(2)), int(d.group(1)))
        except ValueError:
            continue
        if quando <= oggi:
            return quando
    return None


def da_ripetere(voci):
    """F38: la prima volta in un giorno nuovo → «📣 Da ripetere oggi a Mario …» con la riga non di oggi più importante
    (🛑, poi ❗, poi la più vecchia; di qualunque catena), e il giorno segnato in .git/; poi '' fino a domani. Senza .git/
    o senza righe arretrate: '' e niente segnato. Il testo non lo giudica: «se vale ancora» lo controlla la chat."""
    cartella = os.path.join(CWD or ".", ".git")
    if not os.path.isdir(cartella):
        return ""
    giorno = oggi_italiano()
    try:
        with open(os.path.join(cartella, RIPETUTA), encoding="utf-8") as f:
            if json.load(f).get("giorno") == giorno.isoformat():
                return ""
    except (OSError, ValueError, AttributeError):
        pass
    vecchie = [v for v in voci if v[0][2] not in (giorno, datetime.date.max)]
    if not vecchie:
        return ""
    chiave, nome, numero, titolo, _ = min(vecchie, key=lambda v: v[0][1:])
    peso = {0: ", decisiva", 1: ", importante"}.get(chiave[1], "")
    riga = (f"📣 Da ripetere oggi a Mario (se vale ancora: intera): {' '.join(x for x in (nome, numero) if x)} · "
            f"{titolo.replace('🛑', '').strip()} (dal {chiave[2]:%d/%m}{peso})")
    try:
        with open(os.path.join(cartella, RIPETUTA), "w", encoding="utf-8") as f:
            json.dump({"giorno": giorno.isoformat(), "riga": riga}, f, ensure_ascii=False)
    except OSError:
        return ""  # senza il segno si ripeterebbe a ogni messaggio: meglio niente
    return riga


PAGELLA = "pagella-settimana.json"  # in .git/: la settimana ISO dell'ultimo «📊 Pagella» (C19 T5 P2; mai nel progetto)


def pagella_settimana():
    """C19 T5 P2: la prima volta in una settimana ISO nuova (ora italiana, come F38) → la riga che NOMINA la pagella;
    non la lancia (l'avvio ha un tetto di tempo). Nella Casa del Kit (c'è docs/novita-claude.md) nomina anche il giro delle
    novità di Claude, che lei legge per tutti i progetti (C31, B515). Senza .git/ o senza tools/registro.py (il kit vive anche in progetti
    che non ce l'hanno): '' e niente segnato. Segno non scritto → '' (sennò tornerebbe a ogni avvio)."""
    cartella = os.path.join(CWD or ".", ".git")
    if not os.path.isdir(cartella) or not os.path.isfile(os.path.join(CWD or ".", "tools", "registro.py")):
        return ""
    anno, numero, _ = oggi_italiano().isocalendar()
    settimana = f"{anno}-W{numero:02d}"
    try:
        with open(os.path.join(cartella, PAGELLA), encoding="utf-8") as f:
            if json.load(f).get("settimana") == settimana:
                return ""
    except (OSError, ValueError, AttributeError):
        pass
    try:
        with open(os.path.join(cartella, PAGELLA), "w", encoding="utf-8") as f:
            json.dump({"settimana": settimana}, f)
    except OSError:
        return ""
    giro = ("\n📰 Novità di Claude della settimana, le leggi tu per tutti i progetti: python3 -I tools/novita-claude.py --giro, poi i voti in "
            "docs/novita-claude.md e --segna (skill ricerca-aggiornata «Il giro del lunedì»)")
    casa = os.path.isfile(os.path.join(CWD or ".", "docs", "novita-claude.md"))
    return "📊 Pagella della settimana: python3 -I tools/registro.py pagella" + (giro if casa else "")


def freno():
    """C25 (B453): dopo due settimane di «caos» di fila (ultima riga della storia della pagella, la scrive registro.py) la chat della
    CASA del kit legge una riga per 7 giorni. Avviso, non blocco. Progetto ospite, dato mancante o rotto: ''."""
    if not os.path.isfile(os.path.join(CWD or ".", "casa", "elenco.txt")):
        return ""
    try:
        with open(os.path.join(CWD or ".", "docs", "misure", "pagella-storia.jsonl"), encoding="utf-8") as f:
            ultima = json.loads([r for r in f if r.strip()][-1])
        dal = datetime.date.fromisoformat(ultima["giorno"])
        if ultima["bilancio"]["caos_di_fila"] is not True or not 0 <= (oggi_italiano() - dal).days < 7:
            return ""
    except (OSError, ValueError, LookupError, TypeError):
        return ""
    return (f"🧹 FRENO DEL KIT (due settimane di «caos» di fila, pagella del {dal:%d/%m}): fino al {dal + datetime.timedelta(days=6):%d/%m} nel kit solo "
            "togliere, unire e correggere guasti; niente controlli, regole o funzioni nuove. È un avviso: se Mario chiede altro, vince lui.")


def ripeti_avvio():
    """F38: all'avvio la stessa riga di `--aspettano` (stesso segno del giorno), col rimando a «Domande scadute»."""
    prima = aspettano_te("", 3).split("\n", 1)[0]
    if not prima.startswith("📣"):
        return ""
    return (prima + ". Prima controlla che valga ancora (skill `domande` «Domande scadute»): vale → rifalla in chat, intera, "
            "con la scelta «non serve più»; superata → toglila. Oggi non torna più.")


def segni_conflitto():
    """15/12/2026 (E708): l'unione di una scorta del 04/12 aveva lasciato 4 segni di conflitto nell'archivio dei messaggi
    di Mario, trovati per caso 11 giorni dopo. Le prove li vedono nel codice (non si compila), non nei documenti: qui li
    cerco nei documenti del ramo (md, txt, json; circa 0,1 s). Ramo pulito = niente."""
    try:
        out = subprocess.run(["git", "-c", "core.quotepath=off", "grep", "-lE", "^(<{7}|>{7})( |$)", "HEAD", "--",
                              "*.md", "*.txt", "*.json"], cwd=CWD, capture_output=True, text=True, errors="replace",
                             timeout=15).stdout
    except Exception:  # noqa: BLE001  senza git o fuori tempo: l'avvio va avanti
        return ""
    file = [r.partition(":")[2] for r in out.splitlines() if r.strip()]
    if not file:
        return ""
    return (f"ATTENZIONE: segni di conflitto («<<<<<<<» o «>>>>>>>» a inizio riga) in {len(file)} file del ramo: "
            f"{', '.join(file[:5])}{' …' if len(file) > 5 else ''}. Un'unione finita male: togli i segni tenendo il testo "
            "giusto (nell'archivio dei messaggi: tutto il testo), poi commit e push (E708).")


def link_chat(nome, numero=""):
    """L'indirizzo della chat «Nome r<N>», dal contatore delle versioni (.claude/riassunti/<Nome>.json): la sessione che è
    arrivata a quel numero, sennò l'ultima; se poi una chat nuova ha ereditato le sue domande (`erede`), quella: la vecchia è
    chiusa (C34, 28/12). "" se il contatore non c'è (la voce resta scritta, mai un link sbagliato)."""
    try:
        with open(os.path.join(CWD or ".", ".claude", "riassunti", re.sub(r"\s+", "-", nome.strip()) + ".json"), encoding="utf-8") as f:
            sessioni = json.load(f)["sessioni"]
        coppie = sorted((int(v.get("r") or 0), k) for k, v in sessioni.items() if re.fullmatch(r"\w+", k))
        eredi = [c for c in coppie if sessioni[c[1]].get("erede") is True]
    except Exception:  # noqa: BLE001
        return ""
    n = int(numero[1:]) if re.fullmatch(r"r\d+", numero) else 0
    buone = [c for c in coppie if n and c[0] >= n] or coppie[-1:]
    buone = [c for c in eredi[-1:] if c > buone[0]] or buone
    return "https://claude.ai/code/session_" + buone[0][1] if buone else ""


def voce_coi_link(nome, numero, titolo):
    """C20 (Mario 22/12: «le domande cliccabili … anche nelle sessioni»): ogni voce ha il link alla sua chat. Un link
    apre la sessione, mai un messaggio preciso (guida di Claude «Open the Claude mobile app with a link», 06/05/2026).
    La domanda sta FUORI dal link: l'app al posto del testo del link mostra il titolo della chat, e due domande della stessa
    chat sembravano una riga doppia (foto di Mario, 24/12 19:03). Il numero «r<N>» della riga è quello di quando è nata: serve solo a trovare la
    chat, a Mario non si scrive (C24-yd, 25/12: «Concierge r35» quando la chat era alla r72)."""
    voce = " · ".join(x for x in (nome, titolo) if x)
    dove = link_chat(nome, numero) if nome else ""
    # E77 (video di Mario, 22/12 18:03): il link alla chat già aperta non fa niente, quello a una chat dell'altro account dà
    # «Impossibile caricare». L'inizio dell'id (7 segni) è lo stesso per le chat di un account (1.102 commit, 12-22/12).
    sua, mia = dove.rsplit("session_", 1)[-1], os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID", "").split("_", 1)[-1]
    if dove and mia and sua[:7] != mia[:7]:
        return voce + " · rispondi qui"
    if dove and sua == mia:
        return titolo + " · è in questa chat"
    return f"{titolo} · [{nome}]({dove})" if dove else voce


def aspettano_te(catena="", quante=3):
    # Mario 12/11 12:3x (Giri 49): «meno righe una volta che ne faccio una però ritorna una nuova che non si vedeva o
    # nuova appena uscita in ordine di sessione catena corrente poi le altre e di urgenza». Il blocco in fondo a ogni
    # messaggio mostra le righe di «## 0. Aspetta Mario»: prima la mia catena (tutte, Kit 69), poi le altre a turno
    # fino a `quante` righe in tutto;
    # in ognuna prima le 🛑, poi le più vecchie. Risposta a una → sale la successiva. Il resto: solo il conto.
    try:
        with open(os.path.join(CWD or ".", "docs", "DA-FARE.md"), encoding="utf-8") as f:
            testo = f.read()
    except OSError:
        return ""
    try:  # C511 p.13: senza CHI-FA-COSA.md (progetto appena installato) le righe ci sono lo stesso, tutte «altre»
        with open(os.path.join(CWD or ".", "docs", "CHI-FA-COSA.md"), encoding="utf-8") as f:
            tabella = f.read()
    except OSError:
        tabella = ""
    righe, dentro = [], False
    for riga in testo.split("\n"):
        if riga.startswith("## "):
            dentro = riga.startswith("## 0. Aspetta Mario")
        elif dentro and riga.lstrip().startswith("- "):
            righe.append(riga.strip()[2:])
    # C561: i controlli 🔎 fuori dalla lista delle domande; in fondo solo il loro conto, una riga (non si perdono).
    controlli = sum(1 for r in righe if CONTROLLO.match(r))
    righe = [r for r in righe if not CONTROLLO.match(r)]
    # C572 (Mario 04/12 16:26 «non usiamo piú la bachecca … ora c'è cose da fare»): domande e controlli di tutti i progetti
    # sono schede della pagina «Stato Avanzamento Progetti»; il link sempre (Mario 27/11: «mandami il collegamento sempre»).
    con_pagina = pagina_qui()
    riga_controlli = ("- 🔎 Da provare: " + str(controlli) + " (prove nell'app, non sono domande): "
                      + (f"pagina «{NOME_PAGINA}» (" + PAGINA_DA_FARE + ")" if con_pagina
                         else "le faccio io, sono in docs/DA-FARE.md")) if controlli else ""
    if not righe:
        return f"⚠️ Aspettano te: 0\n{riga_controlli}" if controlli else ""
    # C18 (18/12): nella colonna Numero anche la versione «r2» delle catene con la Compattazione Ynoy («Casa del Kit»)
    nomi = re.findall(r"^\| ([^|*`]+?) \| [^|]+ \| [^|]+ \| (?:\d+|r[1-9]\d*) \|", tabella, re.M) or ["Main"]
    capo = ("Main", "Principale")  # B378 (Mario 21/12): la chat capo, nome nuovo e vecchio: una catena sola
    nomi += [n for n in capo if set(capo) & set(nomi) and n not in nomi]

    def di_chi(r):
        primo = None
        for nome in nomi:
            m = re.search(r"(?:^|[\s·(«])" + re.escape(nome) + r"(?: (\d+(?:[–-]\d+)?|r[1-9]\d*)(?: → \d+)?)?(?=[\s·:)»,.]|$)", r)
            if m and (primo is None or m.start() < primo[0]):
                primo = (m.start(), nome, m.group(1) or "", m.end())
        if primo is None and re.search(r"(?:^|[\s·])[#⭐]\d+\b", r):
            m = re.search(r"[#⭐](\d+)\b", r)
            return "Principale", m.group(1), m.end()
        if primo is None:  # C20: catena di prima, che non è più fra i nomi («🟡 Principale r27 · …»): il nome è scritto lì
            m = re.search(r"·\s*[^\w\s]+\s+([^\W\d_][\w’' ]*?) (r[1-9]\d*)\s*(?=·|$)", r)
            return (m.group(1), m.group(2), m.end()) if m else ("", "", 0)
        return primo[1], primo[2], primo[3]

    def corto(r, fine):
        resto = r[fine:].lstrip(" ·")
        resto = re.sub(r"^[❓👉]\s*", "", resto)  # F38: la domanda di tools/domanda.py («📮 <lettera><numero> · ❓ …») senza il segno
        if resto.startswith("📌") or not resto.strip():
            m = re.search(r"Di cosa parliamo:\s*", resto)
            resto = resto[m.end():] if m else resto
        else:  # Bacheca 2: solo «📌 Di cosa parliamo» (la riga «La «📌 Bacheca» vera…» diventava «La «»)
            resto = re.split(r"📌\s*Di cosa parliamo", resto)[0]
        resto = re.sub(r"\(C\d+[^)]*\)", "", resto.replace("`", ""))
        resto = re.sub(r"^\s*C\d+\s*[:,]\s*", "", resto)
        for pezzo in re.split(r"[:(?]|\.\s", resto):
            if len(pezzo.split()) >= 3:
                resto = pezzo
                break
        parole = resto.replace("?", "").split()
        return " ".join(parole[:8]).rstrip(" .,;·") + ("…" if len(parole) > 8 else "")

    # C518: riga con scheda vecchia della 📌 Bacheca: B e titolo da bacheca.mjs --titoli (E158); senza, il testo corto.
    titoli = []
    script = os.path.join(CWD or ".", "tools", "atlante", "bacheca.mjs")
    if os.path.isfile(script):
        try:
            uscita = subprocess.run(["node", script, "--titoli"], capture_output=True, text=True, errors="replace", timeout=10,
                                    cwd=CWD or ".").stdout
            titoli = [p for p in (x.split("\t") for x in uscita.splitlines()) if len(p) == 3]
        except Exception:  # noqa: BLE001
            titoli = []

    def scheda(r):
        return next((f"{n} · {t}" for n, t, riga in titoli if r in riga), "")

    voci, oggi = [], oggi_italiano()
    for i, r in enumerate(righe):
        pagina = NELLA_PAGINA.search(r)
        if pagina:  # C572: <lettera><numero> dalla riga, il titolo corto dal resto
            r = (r[:pagina.start()] + r[pagina.end():].lstrip(" ·")).strip()
        nome, numero, fine = di_chi(r)
        quando = giorno_scritto(r, oggi) or datetime.date.max  # senza giorno: in fondo
        mia = 0 if catena and (nome == catena or (nome in capo and catena in capo)) else 1
        titolo = f"{'D' if len(pagina.group(1)) > 3 else 'B'}{pagina.group(1)} · {corto(r, fine)}" if pagina else (scheda(r) or corto(r, fine))
        peso = 0 if "🛑" in r else 1 if IMPORTANTE.search(r) else 2  # F38: 🛑, poi ❗, poi le altre
        voci.append(((mia, peso, quando, i), nome, numero, titolo, "🛑" in r))
    voci.sort(key=lambda v: v[0])
    ripeti = da_ripetere(voci)
    # Kit 69 (Mario 02/12, «fai un follow up… sennò rimane nel dimenticatoio»): le cose aperte della MIA catena le ho
    # chieste io e non si nascondono mai dietro «poi altre N»: tutte le mie, poi le altre fino a `quante` righe in tutto.
    quante = max(quante, sum(1 for v in voci if v[0][0] == 0))
    fuori = ([ripeti] if ripeti else []) + [f"⚠️ Aspettano te: {len(voci)}"]
    for chiave, nome, numero, titolo, stop in voci[:quante]:
        segno = "🛑 " if stop else "❗ " if chiave[1] == 1 else ""
        fuori.append("- " + segno + voce_coi_link(nome, numero, titolo))
    altre = voci[quante:]
    if altre:
        stop = sum(1 for v in altre if v[4])
        importanti = sum(1 for v in altre if v[0][1] == 1)
        conti = ", ".join(x for x in (f"{stop} decisive 🛑" if stop else "", f"{importanti} importanti ❗" if importanti else "") if x)
        dove = f": nella pagina «{NOME_PAGINA}» (" + PAGINA_DA_FARE + ")" if con_pagina else ": te le ripropongo in chat"
        fuori.append(f"- poi altre {len(altre)}" + (f" ({conti})" if conti else "") + dove)
    if riga_controlli:
        fuori.append(riga_controlli)
    return "\n".join(fuori)


MEMORIA_RIAVVIO = "avvio-riavvio-frasi.json"  # C6 01-3: in .git/, le frasi fisse già stampate intere in questa sessione
# C6 01-3: SOLO queste frasi si accorciano al riavvio (elenco chiuso: una frase nuova resta intera finché non entra qui).
# Mai SCORTA/SCORTE, ATTENZIONE, CHAT NUOVA, Aspetta Mario, né il ramo «avanti» (commit da inviare).
FISSE = re.compile(r"RIAVVIO del contenitore, stessa sessione: |Avvio: ramo \S+ allineato a GitHub\. Fetch e merge già fatti "
                   r"dall'hook: non rifarli\.$|PROMESSE APERTE a Mario: \S+\.$")
VISIBILE = 9000  # oltre ~10.000 caratteri Claude Code mostra solo l'inizio: una frase più in là non conta come «già detta»


def riassunti(dati):
    """C6 01-3: quanti riassunti (compattazioni) ha il registro della chat; None se non si legge (= niente tagli)."""
    try:
        with open(dati["transcript_path"], encoding="utf-8", errors="replace") as f:
            return sum(1 for r in f if '"isCompactSummary":true' in r or '"isCompactSummary": true' in r
                       or '"compact_boundary"' in r)
    except (OSError, KeyError, TypeError, ValueError):
        return None


def accorcia_riavvio(avvisi, mia, n_riassunti, percorso, ora=""):
    """C6 01-3: al RIAVVIO toglie le frasi FISSE già stampate uguali in questa sessione dopo l'ultimo riassunto e mette il
    rimando «il resto come al riavvio delle HH:MM»; tutto il resto passa intero. Sessione ignota o registro illeggibile:
    avvisi com'erano (nel dubbio si ripete)."""
    if not mia or n_riassunti is None:
        return avvisi
    if not ora:
        try:
            from zoneinfo import ZoneInfo
            ora = datetime.datetime.now(ZoneInfo("Europe/Rome")).strftime("%H:%M")
        except Exception:  # noqa: BLE001
            ora = time.strftime("%H:%M")
    try:
        with open(percorso, encoding="utf-8") as f:
            mem = json.load(f)
        viste = mem.get("frasi") if mem.get("sessione") == mia and mem.get("riassunti") == n_riassunti else {}
    except (OSError, ValueError, AttributeError):
        viste = {}
    if not isinstance(viste, dict):
        viste = {}
    fuori, frasi, ore, lung = [], {}, set(), 0
    for a in avvisi:
        if a and FISSE.match(a):
            if a in viste:
                frasi[a] = str(viste[a])
                ore.add(frasi[a])
                continue
            if lung + len(a) < VISIBILE:
                frasi[a] = ora
        fuori.append(a)
        lung += len(a) + 1 if a else 0
    if ore:
        fuori.insert(0, f"RIAVVIO del contenitore ({ora}): il resto come al riavvio delle {' e delle '.join(sorted(ore))}.")
    else:  # tutto intero: l'ora serve al rimando dei riavvii dopo
        fuori.insert(1 if fuori and FISSE.match(fuori[0] or "") else 0, f"Riavvio delle {ora}.")
    try:
        with open(percorso, "w", encoding="utf-8") as f:
            json.dump({"sessione": mia, "riassunti": n_riassunti, "frasi": frasi}, f, ensure_ascii=False)
    except OSError:
        pass
    return fuori


def tutte_aperte(voce=""):
    # B358 (Mario 20/12: «trovare un modo che non vengano scordate … una volta finita le funzioni sono parziali»): TUTTE
    # le righe di «## 0. Aspetta Mario», dalla più vecchia, coi giorni e il lavoro che bloccano (prima riga del suo file
    # in docs/lavori-in-corso/). Con `voce` («C17»): solo quel lavoro, prima di dire «fatto» (skill `nuova-funzione`) o
    # di pubblicare (skill `pr`): se c'è una riga, il lavoro è «a metà» (uscita 1 da riga di comando).
    try:
        with open(os.path.join(CWD or ".", "docs", "DA-FARE.md"), encoding="utf-8") as f:
            testo = f.read()
    except OSError:
        return ""
    lavori, cartella = {}, os.path.join(CWD or ".", "docs", "lavori-in-corso")
    for nome in sorted(os.listdir(cartella)) if os.path.isdir(cartella) else []:
        m = re.match(r"(C\d+)-.*\.md$", nome)
        if m:
            try:
                with open(os.path.join(cartella, nome), encoding="utf-8") as f:
                    lavori[m.group(1)] = re.sub(r"\s*\(\d{1,2}/\d{1,2}/\d{4}\)\s*$", "", f.readline().strip("# \n"))
            except OSError:
                pass
    oggi, righe, dentro = oggi_italiano(), [], False
    for riga in testo.split("\n"):
        if riga.startswith("## "):
            dentro = riga.startswith("## 0. Aspetta Mario")
        elif dentro and riga.lstrip().startswith("- "):
            r = riga.strip()[2:]
            c = re.search(r"\b(C\d+)\b", r)
            if voce and (not c or c.group(1) != voce):
                continue
            quando = giorno_scritto(r, oggi)
            b = re.search(r"📮\s*([A-Z]{1,2}\d+)", r)
            segno = next((s for s in ("🛑", "👉", "🔎") if s in r), "❓")
            cosa = re.split(r"📮\s*[A-Z]{1,2}\d+\s*·\s*", r, maxsplit=1)[-1]
            cosa = re.sub(r"^C\d+[,:]\s*", "", re.sub(r"^[❓👉🔎🛑\s·]+", "", cosa)).replace("|", "/")
            cosa = re.sub(r"https?://\S+", "(link)", cosa)  # un link tagliato non funziona: intero sta nella riga
            cosa = cosa if len(cosa) <= 90 else cosa[:89].rstrip() + "…"
            t = lavori.get(c.group(1), "") if c else ""
            lavoro = (t if t.startswith(c.group(1)) else (c.group(1) + " · " + t).rstrip(" ·")) if c else "—"
            righe.append(((oggi - quando).days if quando else -1, segno, b.group(1) if b else "", cosa, lavoro))
    if not righe:
        return f"Nessuna cosa di Mario aperta per {voce}: si può dire «fatto»." if voce else "📋 Le tue cose aperte: 0"
    righe.sort(key=lambda x: -x[0])
    n = len(righe)
    testa = (f"⚠️ {voce} è «a metà»: aspetta Mario su {n} {'cosa' if n == 1 else 'cose'}" if voce
             else f"📋 Le tue cose aperte: {n}, dalla più vecchia")
    corpo = [f"| {g if g >= 0 else '?'} | {s} {x + ' · ' if x else ''}{t} | {l} |" for g, s, x, t, l in righe]
    return "\n".join([testa, "| Giorni | Cosa | Lavoro che blocca |", "|---|---|---|"] + corpo)


if __name__ == "__main__":
    sys.excepthook = guasto
    if sys.argv[1:] == ["--ramo"]:  # C24-zd: GitHub non rispondeva all'avvio → solo il ramo, con più tempo; uscita 1 = non ancora
        esito = ripara()
        allunga()
        print(esito + ("" if esito.startswith("ATTENZIONE") else " Rileggi CLAUDE.md e docs/kit-progetto/REGOLE.md: possono essere cambiati."))
        sys.exit(1 if esito.startswith("ATTENZIONE") else 0)
    if sys.argv[1:] == ["--altri-rami"]:  # lo lancia `giudica_dietro`: al massimo 3 giri, poi ci riprova l'avvio dopo
        for _ in range(3):
            altri_rami(dietro=True)
            if not SOSPESI:
                break
            time.sleep(10)
        sys.exit(0)
    if len(sys.argv) > 1 and sys.argv[1] == "--tutte":  # B358: tutte le cose di Mario aperte, o di un lavoro (--tutte C17)
        uscita = tutte_aperte(sys.argv[2] if len(sys.argv) > 2 else "")
        print(uscita)
        sys.exit(1 if len(sys.argv) > 2 and "| " in uscita else 0)
    if len(sys.argv) > 1 and sys.argv[1] == "--aspettano":  # blocco «⚠️ Aspettano te» pronto (skill `domande`)
        print(aspettano_te(sys.argv[2] if len(sys.argv) > 2 else "",
                           int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 3))
        sys.exit(0)
    try:
        dati = {} if sys.stdin.isatty() else json.load(sys.stdin)  # C352: l'hook SessionStart porta session_id
    except Exception:  # noqa: BLE001
        dati = {}
    mia = sessione_di(dati if isinstance(dati, dict) else {})  # C352: variabile del cloud, sennò stdin
    # C352: kit-check.py parte insieme (gli hook dello stesso evento girano in parallelo) e aspetta questo segno per
    # leggere i file DOPO il merge (P47: «Kit 29.1» letto prima del merge, il ramo era già al 29.2)
    segno = os.path.join(CWD or ".", ".git", IN_CORSO)
    try:
        open(segno, "w").close()
    except OSError:
        segno = ""
    riavvio = False
    avvisi, tempi = [], []
    passi = ["ramo", "scorte", "altri rami", "chat nuova", "Aspetta Mario", "da ripetere", "scrematura", "promesse",
             "piano di lavoro", "risposte dell'Atlante", "pagella", "difetti dei giri"]  # lo stesso ordine delle fasi qui sotto
    difetti = avvia_difetti()  # C505: in sottofondo, letto alla fine

    def fase(nome, funzione, *argomenti):
        FASE["ora"], t0 = nome, time.time()
        risultato = funzione(*argomenti)
        tempi.append(f"{nome} {time.time() - t0:.0f} s")
        return risultato

    driver_scorta()  # prima di tutto: 3 righe di config locale; a fine avvio i comandi git possono essere già scaduti
    try:
        import signal
        signal.signal(signal.SIGALRM, _scaduto)
        signal.alarm(TEMPO_HOOK)
    except (ImportError, AttributeError, ValueError):  # senza SIGALRM (Windows) resta il tetto dei comandi git
        pass
    try:
        prima = git("rev-parse", "HEAD")  # C560: i file che il motore ha visto partendo (per pannelli_arrivati)
        avvisi.append(fase("ramo", ripara))
        stato_del_ponte(dati)  # C24 F7: dopo il ramo, così è il ponte appena arrivato
        avvisi.append(pannelli_arrivati(prima, dati))
        avvisi.append(mod_in_prova(dati))  # E5 Mod Claude
        avvisi.append(via_pannello())  # B474
        avvisi.append(attributi_mancanti())  # C511 p.25
        avvisi.append(controlli_rotti())  # B385
        if CORTO["ramo"]:  # C24-zd: senza la storia intera ogni scorta sembrerebbe lavoro non unito
            avvisi.append("Scorte e altri rami NON controllati (la storia di git sta ancora arrivando): quando `git rev-parse --is-shallow-repository` "
                          "dice false, AVVIO_A_MANO=1 python3 -I .claude/hooks/avvio-check.py < /dev/null")
        else:
            avvisi.append(fase("scorte", controlla_scorta, mia))
        avvisi.append(segni_conflitto())  # E708 (Kit 81 di RVC, preso con C17 K4): dopo le scorte, che sono unioni
        avvisi.append(manca_ramo())
        if not CORTO["ramo"]:
            avvisi.append(fase("altri rami", altri_rami))  # C511 p.14
            giudica_dietro()
        avvisi.append(fase("chat nuova", da_riprendere, mia))  # 21/12: sessione fuori da «## Catene» → riga «CHAT NUOVA»
        # C469 fase 2 (rapporto 14 voce 6): riavvio del contenitore = scorta di questa sessione già su GitHub, o «resume».
        # La conversazione c'è ancora: solo i dati di adesso, via le frasi fisse (~900 token a ogni riavvio).
        riavvio = GIA_PARTITA["si"] or (isinstance(dati, dict) and dati.get("source") == "resume")
        frase = ("RIAVVIO del contenitore, stessa sessione: le regole d'avvio le hai già; qui solo i dati di adesso."
                 if riavvio else
                 "Leggi docs/ERRORI.md (diario degli errori) prima di lavorare. Il punto esatto in coda al file del lavoro "
                 "(docs/lavori-in-corso/<C>.md) è un piano da ricontrollare, non un ordine: prima di ognuno l'occhio critico (già fatto? doppione? un file "
                 "o una voce che fa già quel lavoro? C333).")
        # C469 fase 3 (rapporto 11 voce 6): oltre ~10.000 caratteri Claude Code mostra solo l'inizio dell'avviso: prima
        # ATTENZIONE (ramo, scorta), poi messaggi di Mario e decisive, la frase fissa in fondo (al riavvio resta in testa)
        # E330 (rifatto 13/11, Giri 61): ramo non allineato (fetch fallito, ATTENZIONE) o diverso da quello di lavoro =
        # file vecchi: niente 🛑, «Aspetta Mario», promesse e messaggi letti da lì (ricordavano domande già risposte)
        attuale, scritto = git("rev-parse", "--abbrev-ref", "HEAD").strip(), ramo_scritto()
        # C19 T1bis P3 (F9): il motivo detto giusto, mai «ramo X non allineato a X»; file non salvati con HEAD = origin
        # non spengono le liste.
        diverso = bool(scritto and attuale != scritto)
        if (avvisi[0].startswith("ATTENZIONE") and not NON_SALVATO["allineato"]) or diverso:
            motivo = (f"ramo {attuale or '?'} diverso da quello di lavoro {scritto}" if diverso
                      else f"ramo {attuale or '?'} non allineato a origin/{scritto or attuale or '?'}")
            avvisi.append(f"LISTE NON STAMPATE (E330): {motivo}"
                          ": i file di adesso sono vecchi. Dopo fetch e merge riusciti rileggile: python3 -I "
                          ".claude/hooks/avvio-check.py --aspettano <tua catena> e python3 -I .claude/hooks/promesse.py "
                          "--aperte.")
        else:
            avvisi += [fase("Aspetta Mario", aspetta_mario, riavvio), fase("da ripetere", ripeti_avvio),
                       fase("scrematura", scrematura, riavvio),
                       fase("promesse", promesse_aperte, riavvio),
                       fase("piano di lavoro", piano_di_lavoro, mia, riavvio),
                       fase("risposte dell'Atlante", risposte_atlante)]
        avvisi.append(fase("pagella", pagella_settimana))  # C19 T5 P2: una volta a settimana, solo il comando
        avvisi.append(freno())  # C25
        avvisi.append(fase("difetti dei giri", riga_difetti, difetti))
        avvisi.insert(0, frase) if riavvio else avvisi.append(frase)
        if riavvio:  # C6 01-3: le frasi fisse già dette in questa sessione non si ripetono, resta il rimando
            avvisi = accorcia_riavvio(avvisi, mia, riassunti(dati), os.path.join(CWD or ".", ".git", MEMORIA_RIAVVIO))
        if time.time() - INIZIO > TEMPO_DETTO:  # quale passo è lento
            avvisi.append(f"Avvio lento ({time.time() - INIZIO:.0f} s): {', '.join(tempi)}.")
    except Scaduto:
        fatti = len(tempi)
        mancano = ", ".join(passi[fatti + 1:])
        avvisi.insert(0, f"ATTENZIONE avvio lento: oltre {TEMPO_HOOK} s ({', '.join(tempi + [FASE['ora'] + ' fermato'])})"
                         f"{'; non controllati: ' + mancano if mancano else ''}. Prima di lavorare rilancia: "
                         "AVVIO_A_MANO=1 python3 -I .claude/hooks/avvio-check.py < /dev/null dopo il push (la seconda volta è veloce: i rami sono già "
                         "scaricati); poi leggi docs/ERRORI.md e il punto esatto in coda al file del lavoro "
                         "(docs/lavori-in-corso/<C>.md).")
    finally:
        if difetti is not None and difetti.poll() is None:
            difetti.terminate()
        try:
            signal.alarm(0)
        except Exception:  # noqa: BLE001
            pass
        marca = os.path.join(CWD or ".", ".git", RIAVVIO)  # prima di togliere il segno: kit-check.py lo legge dopo
        try:
            if riavvio:
                open(marca, "w").close()
            elif os.path.exists(marca):
                os.remove(marca)
        except OSError:
            pass
        if segno:
            try:
                os.remove(segno)
            except OSError:
                pass
    allunga()  # dopo tutto il resto: due fetch insieme si pesterebbero
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                             "additionalContext": " ".join(a for a in avvisi if a)}}))
    sys.exit(0)
