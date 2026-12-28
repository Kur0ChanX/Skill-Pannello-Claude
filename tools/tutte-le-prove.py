#!/usr/bin/env python3
# Lancia le prove del kit (tools/test-*.py) quattro alla volta (C10 B3), le «test-giro-*» una alla volta. Stampa solo le rosse e il totale.
# Giro corto, da solo (Kit 144): se dall'ultimo giro intero verde sono cambiate solo le carte del lavoro (CARTE di tools/lavoro.py), girano le
# prove di PROVE_CARTE, quelle che le leggono; `--tutte` le fa girare tutte lo stesso. Negli altri progetti e sul robot di GitHub il giro è sempre intero.
# Uso: python3 -I tools/tutte-le-prove.py [--tutte] [--insieme 4] [--tempo 240] [--tetto 1800] [--cartella tools] [--tempi] [--pulisci]
# Esce 0 = tutte verdi · 1 = almeno una rossa (codice diverso da 0 o tempo scaduto) · 2 = uso sbagliato o nessuna
# prova trovata · 130 = interrotto. Ogni prova parte come a mano dalla radice (`python3 -I tools/test-x.py`),
# senza tastiera e in un gruppo di processi suo: a tempo scaduto si ferma tutto il gruppo, figli compresi (E27).
# Tempo scaduto (C24-d): dopo `--tempo` una prova che LAVORA va avanti; si ferma se non lavora più, se gira a vuoto o al `--tetto`.
# A giro finito l'esito va in .git/ (tools/lavoro.py): `lavoro.py firma` rifiuta il commit se è rosso o vecchio (E44).
# Le prove lavorano tutte dentro UNA cartella temporanea del giro, tolta a giro finito (B451); il giro vero, prima di
# partire, toglie anche quelle vecchie rimaste in giro (`--pulisci`: solo quello, senza limite di tempo).
import argparse
import atexit
import datetime
import glob
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import zoneinfo

try:
    import fcntl
except ImportError:  # Windows: niente lucchetto, per i giri morti conta l'età
    fcntl = None

QUI = os.path.dirname(os.path.abspath(__file__))
CODA = 5          # righe mostrate di una prova rossa
LARGA = 300       # caratteri al massimo per riga
_vivi = set()
_lucchetto = threading.Lock()
_basta = threading.Event()
# Prove lunghe per natura, col loro tetto minimo in secondi: test-pacchetto-nuovo installa il kit in un progetto
# nuovo e ne lancia tutte le prove (~270 s da sola, di più con 3 accanto). 18/12: scaduta a 240 s, verde a parte.
# test-prove-nel-finto rilancia nel progetto finto ogni prova cambiata: con un pacchetto grande (78 prove, 24/12) 258 s da sola.
LUNGHE = {"test-pacchetto-nuovo.py": 900, "test-prove-nel-finto.py": 900}
# Kit 144: le prove che aprono le carte vere del lavoro (Da fare, richieste, domande…), misurate il 28/12 guardando chi le apre mentre 101 prove
# girano. Le scene (test-giro-*) no: provano i programmi, che qui sono gli stessi dell'ultimo giro intero verde, e fanno quasi tutto il tempo.
# Una prova nuova che le legge si aggiunge qui; se manca, la prende il giro intero, sempre fatto prima di un'uscita.
PROVE_CARTE = ("test-archivio-messaggi.py", "test-guardia.py", "test-memoria-controlli.py", "test-pagina-kit.py",
               "test-promesse.py", "test-titolo-giallo.py")
# B451 (Mario 24/12): le prove lasciavano in giro le loro cartelle temporanee (29.811 in /tmp, disco al 98 %).
# C24-d (24/12): col computer occupato da altro 7 prove su 118 rosse solo perché lente. Tre tetti di tempo provati, nessuno basta: con
# l'orologio una prova lenta e una bloccata sono uguali. Il lavoro del processore invece le distingue.
FERMO = 60            # secondi: bloccata è chi in questo tempo, passato il suo `--tempo`, lavora meno di un centesimo
GIRO = "giro-prove-"  # la cartella temporanea di un giro; nome corto: con un percorso lungo un browser non parte
VECCHIA = 24 * 3600   # secondi: ferma da più di così, una cartella temporanea è di una prova finita da un pezzo
TETTO_PULIZIA = 15    # secondi al massimo per la pulizia prima di un giro: il resto al giro dopo


def ferma(p):
    """Ferma il gruppo di processi di una prova ancora viva (il gruppo è suo: `start_new_session`)."""
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def lavoro(capo):
    """(secondi di processore della prova coi suoi figli, quelli del processo che ne ha usati di più); None senza /proc.
    Figli = stessa sessione, o discesi da lei anche con una sessione loro."""
    processi = {}
    try:
        for nome in os.listdir("/proc"):
            if nome.isdigit():
                try:
                    with open(f"/proc/{nome}/stat", encoding="utf-8", errors="replace") as f:
                        campi = f.read().rsplit(")", 1)[1].split()
                except (OSError, IndexError):
                    continue  # finito in questo momento
                processi[int(nome)] = (int(campi[1]), int(campi[3]), int(campi[11]) + int(campi[12]), int(campi[13]) + int(campi[14]))
        tic = os.sysconf("SC_CLK_TCK")
    except (OSError, ValueError, AttributeError):
        return None
    if capo not in processi:
        return None
    suoi = {n for n, v in processi.items() if n == capo or v[1] == capo}
    prima = 0
    while len(suoi) != prima:
        prima = len(suoi)
        suoi |= {n for n, v in processi.items() if v[0] in suoi}
    return sum(processi[n][2] + processi[n][3] for n in suoi) / tic, max(processi[n][2] for n in suoi) / tic


def aspetta(p, tempo, tetto):
    """Aspetta la fine della prova → None, o il motivo per fermarla (C24-d)."""
    inizio = time.monotonic()
    fermo = min(FERMO, tempo)
    da = tempo - fermo  # la prima finestra finisce al suo `--tempo`: prima di quello nessuno la ferma
    passo, usati, prima = max(da, 0.01), 0.0, None
    while True:
        try:
            p.wait(timeout=passo)
            return None
        except subprocess.TimeoutExpired:
            pass
        ora, passo = time.monotonic() - inizio, min(1.0, fermo / 4)
        visto = lavoro(p.pid)
        if visto is None:  # niente /proc (Mac, Windows): resta l'orologio
            if ora >= tempo:
                return f"tempo scaduto dopo {round(ora)} s"
            continue
        usati += max(0.0, visto[0] - (visto[0] if prima is None else prima))  # un orfano che finisce porta via il suo: mai all'indietro
        prima = visto[0]
        if visto[1] > tempo:
            return f"gira a vuoto: un processo solo ha lavorato {round(visto[1])} s"
        if ora >= max(tetto, tempo):
            return f"tempo scaduto dopo {round(ora)} s: tetto di {max(tetto, tempo)} s"
        if ora - da >= fermo:
            if usati < (ora - da) / 100:
                return f"tempo scaduto dopo {round(ora)} s: da {round(ora - da)} s non lavora più"
            da, usati = ora, 0.0


def altro_giorno(ora=None):
    """Il fuso dove adesso NON è il giorno italiano. E89: «oggi» preso dall'orologio della macchina era rosso solo da
    mezzanotte alle 2, nei progetti; così è rosso qui, a ogni ora, prima che il kit esca."""
    ora = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Rome")).hour if ora is None else ora
    return "Etc/GMT+12" if ora < 12 else "Etc/GMT-14"


def nella_casa(radice):
    """Solo la casa del kit prova con l'orologio di un altro giorno: in un progetto le sue prove potrebbero cadere, e il kit
    si annullerebbe per colpa nostra (G2-13)."""
    return os.path.isfile(os.path.join(radice, "casa", "elenco.txt"))


def senza_riordino(ambiente):
    """Il riordino automatico di git spento in ogni prova: parte in sottofondo e sposta i file mentre un'altra prova li copia
    (C24 E). Si aggiunge una voce a quelle che l'ambiente ha già, non si riscrivono."""
    n = ambiente.get("GIT_CONFIG_COUNT") or "0"
    if not n.isdigit():  # storto di suo: non lo tocco
        return {}
    return {"GIT_CONFIG_COUNT": str(int(n) + 1), f"GIT_CONFIG_KEY_{n}": "gc.auto", f"GIT_CONFIG_VALUE_{n}": "0"}


def lancia(percorso, tempo, radice, tetto):
    inizio = time.monotonic()
    with tempfile.TemporaryFile() as uscita:
        p = subprocess.Popen([sys.executable, "-I", percorso], stdin=subprocess.DEVNULL, stdout=uscita,
                             stderr=subprocess.STDOUT, cwd=radice, start_new_session=True,
                             # senza la cartella del progetto vero: gli hook rotti apposta dalle prove non sporcano il suo
                             # .git/hook-guasti.log (B385), e il giro è uguale lanciato a mano o da un hook
                             env={**{k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"},
                                  **senza_riordino(os.environ),
                                  **({"TZ": altro_giorno()} if nella_casa(radice) else {})})
        with _lucchetto:
            _vivi.add(p)
        try:
            scaduto = aspetta(p, tempo, tetto)
            if scaduto:
                ferma(p)
            codice = p.wait()
        finally:
            with _lucchetto:
                _vivi.discard(p)
        uscita.seek(0)
        testo = uscita.read().decode("utf-8", "replace")
    righe = [r.rstrip()[:LARGA] for r in testo.splitlines() if r.strip()]
    # C24-y: una prova che esce 0 senza dire niente si è fermata prima di provare (successo il 24/12: l'hook importato chiudeva
    # tutto). Nella casa del kit è rossa; in un progetto, dove le prove possono essere sue, è un avviso.
    muta = not scaduto and codice == 0 and not righe
    perche = scaduto or ("esce 0 senza dire niente: si è fermata prima di provare?" if muta else f"esce {codice}")
    avvisi = [r for r in righe if r.startswith("AVVISO (file del progetto, non del kit) · ")]
    if muta and not nella_casa(radice):
        avvisi = [f"AVVISO (file del progetto, non del kit) · tools/{os.path.basename(percorso)}: {perche}"]
    return {"rossa": bool(scaduto) or codice != 0 or (muta and nella_casa(radice)), "perche": perche, "coda": righe[-CODA:],
            "avvisi": avvisi,
            "secondi": time.monotonic() - inizio}


def grande(percorso):
    """Le prove dei «giri» (solo nella casa del kit) usano già da sole tutti i posti di lavoro: quattro insieme si aspettavano a vicenda, e
    l'attesa contava nel loro tempo (24/12: una faceva 94 s da sola e scadeva a 240 nel giro)."""
    return os.path.basename(percorso).startswith("test-giro-")


def prossima(coda, grandi):
    """La prova da lanciare; '' = per questo lavoratore niente più: le grandi rimaste le fa, una dopo l'altra, chi ne ha una in mano."""
    with _lucchetto:
        scelta = next((p for p in coda if not (grandi and grande(p))), "")
        if scelta:
            coda.remove(scelta)
            if grande(scelta):
                grandi.append(scelta)
        return scelta


def lavoratore(coda, grandi, esiti, tempo, radice, tetto):
    while not _basta.is_set():
        percorso = prossima(coda, grandi)
        if not percorso:
            return
        nome = os.path.basename(percorso)
        suo = max(tempo, LUNGHE.get(nome, 0))
        esiti[nome] = lancia(percorso, suo, radice, tetto if suo == tempo else max(tetto, 3 * suo))
        if percorso in grandi:
            grandi.remove(percorso)


def strumento(radice, *argomenti, nome="lavoro.py", anche_no=False):
    """tools/lavoro.py (o «nome») accanto a questo file: dà l'impronta dei file e segna l'esito del giro in .git/ (E44).
    Se manca o non risponde il giro va lo stesso: senza esito la firma del commit chiede di rilanciare."""
    try:
        r = subprocess.run([sys.executable, "-I", os.path.join(QUI, nome), *argomenti], cwd=radice,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 or anche_no else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def conta(n, uno, tanti):
    return f"{n} {uno if n == 1 else tanti}"


def togli(d):
    """Toglie una cartella temporanea intera (mai un collegamento); quello che non si lascia togliere resta lì."""
    if os.path.islink(d) or not os.path.isdir(d):
        return False
    shutil.rmtree(d, ignore_errors=True)
    return not os.path.exists(d)


def cartella_del_giro():
    """B451: una cartella sola per tutto il giro. Le prove e i loro figli ci mettono le loro cartelle temporanee (TMPDIR), e
    all'uscita, comunque finisca, si toglie intera. Dentro, un lucchetto tenuto finché il giro vive: `pulisci` non tocca un
    giro in corso. Un giro lanciato da una prova (dentro un altro giro) la mette accanto, non dentro: il percorso resta corto."""
    base = tempfile.gettempdir()
    d = tempfile.mkdtemp(prefix=GIRO, dir=os.path.dirname(base) if os.path.basename(base).startswith(GIRO) else base)
    vivo = open(os.path.join(d, ".vivo"), "w")
    if fcntl:
        fcntl.flock(vivo, fcntl.LOCK_EX | fcntl.LOCK_NB)
    os.environ["TMPDIR"] = d
    atexit.register(lambda: (vivo.close(), togli(d)))
    return d


def giro_morto(d, ora):
    """Vero se la cartella è di un giro che non gira più: il suo lucchetto è libero, da almeno un minuto (un giro appena nato
    lo sta ancora prendendo). Senza un lucchetto che si legge conta l'età."""
    try:
        with open(os.path.join(d, ".vivo"), "rb") as f:
            if ora - os.fstat(f.fileno()).st_mtime < 60:
                return False
            if fcntl:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return True
    except BlockingIOError:
        return False
    except OSError:
        pass
    try:
        return ora - os.stat(d).st_mtime > VECCHIA
    except OSError:
        return False


def prefissi(cartella):
    """I prefissi che le prove e gli strumenti di `cartella` (e gli hook accanto) danno alle loro cartelle temporanee, letti
    dal codice (`prefix="nome-"`): almeno 4 caratteri, col trattino in fondo."""
    trovati = set()
    for f in (glob.glob(os.path.join(glob.escape(cartella), "*.py"))
              + glob.glob(os.path.join(glob.escape(os.path.dirname(cartella)), ".claude", "hooks", "*.py"))):
        try:
            with open(f, encoding="utf-8", errors="replace") as g:
                trovati.update(re.findall(r"""prefix\s*=\s*[A-Za-z]{0,2}["']([a-z0-9][a-z0-9-]{2,}-)["']""", g.read()))
        except OSError:
            pass
    return trovati


def in_uso(base):
    """I nomi, dentro `base`, delle cartelle dove un processo vivo sta lavorando o che ha fra i suoi argomenti (dove c'è /proc)."""
    nomi = set()
    for p in glob.glob("/proc/[0-9]*"):
        try:
            dove = [os.readlink(p + "/cwd")]
            with open(p + "/cmdline", "rb") as f:
                dove += f.read().decode("utf-8", "replace").split("\0")
        except OSError:
            continue
        for x in dove:
            k = x.find(base + os.sep)
            if k >= 0:
                nomi.add(x[k + len(base) + 1:].split(os.sep)[0])
    return nomi


def pulisci(cartella, tetto=None):
    """B451: toglie dalla cartella temporanea (1) le cartelle dei giri morti; (2) SOLO nel contenitore in cloud, dove la
    cartella temporanea è tutta della sessione e lo spazio è contato, quelle lasciate dalle prove lanciate una per una:
    nome di Python (`tmp` + 8 caratteri) o prefisso di una prova, mie, ferme da più di un giorno, e che nessun processo vivo
    sta usando. Sul PC e su GitHub le cartelle vecchie non si toccano. `tetto` = secondi al massimo. → (tolte, rimaste)"""
    base, ora = os.path.realpath(tempfile.gettempdir()), time.time()
    fine = None if tetto is None else time.monotonic() + tetto
    cloud = bool(os.environ.get("CLAUDE_CODE_REMOTE"))
    forma = re.compile("(?:" + "|".join(["tmp"] + sorted(re.escape(x) for x in prefissi(cartella))) + ")[a-z0-9_]{8}")
    occupate = in_uso(base) if cloud else set()
    scelte = []
    try:
        voci = list(os.scandir(base))
    except OSError:
        return 0, 0
    for e in voci:
        try:
            if not e.is_dir(follow_symlinks=False):
                continue
            s = e.stat(follow_symlinks=False)
        except OSError:
            continue
        if hasattr(os, "getuid") and s.st_uid != os.getuid():
            continue
        if e.name.startswith(GIRO):
            if giro_morto(e.path, ora):
                scelte.append(e.path)
        elif cloud and forma.fullmatch(e.name) and ora - s.st_mtime > VECCHIA and e.name not in occupate:
            scelte.append(e.path)
    tolte = 0
    for d in scelte:
        if fine is not None and time.monotonic() > fine:
            break
        tolte += togli(d)
    return tolte, len(scelte) - tolte


def dice_pulizia(tolte, rimaste):
    if not (tolte or rimaste):
        return ""
    return (f"pulizia: {conta(tolte, 'cartella temporanea vecchia tolta', 'cartelle temporanee vecchie tolte')}"
            + (f" · {rimaste} ancora lì (il resto: `python3 -I tools/tutte-le-prove.py --pulisci`)" if rimaste else ""))


def _fermato(*_):
    raise KeyboardInterrupt


def main():
    ap = argparse.ArgumentParser(description="Le prove del kit, più d'una alla volta: solo le rosse e il totale.")
    ap.add_argument("--insieme", type=int, default=4, help="quante prove insieme (4)")
    ap.add_argument("--tempo", type=int, default=240, help="secondi per prova (240); dopo, va avanti solo se lavora")
    ap.add_argument("--tetto", type=int, default=1800, help="secondi al massimo per prova, anche se lavora (1800)")
    ap.add_argument("--cartella", default=QUI, help="dove stanno le test-*.py (tools/)")
    ap.add_argument("--tutte", action="store_true", help="tutte, anche se sono cambiate solo le carte del lavoro")
    ap.add_argument("--tempi", action="store_true", help="in fondo, le 3 prove più lente")
    ap.add_argument("--pulisci", action="store_true", help="solo la pulizia delle cartelle temporanee vecchie, senza limite di tempo")
    a = ap.parse_args()
    if a.insieme < 1 or a.tempo < 1 or a.tetto < 1:
        print("uso sbagliato: --insieme, --tempo e --tetto partono da 1")
        return 2
    cartella = os.path.abspath(a.cartella)
    if not os.path.isdir(cartella):
        print(f"uso sbagliato: la cartella non c'è: {cartella}")
        return 2
    if a.pulisci:
        print(dice_pulizia(*pulisci(cartella)) or "pulizia: niente da togliere")
        return 0
    prove = sorted(glob.glob(os.path.join(glob.escape(cartella), "test-*.py")))
    if not prove:
        print(f"nessuna prova (test-*.py) in {cartella}")
        return 2
    # Solo il giro VERO (le prove accanto a questo file) lascia l'esito; l'impronta si prende PRIMA: un file cambiato
    # mentre le prove girano fa valere il giro per i file di prima, non per quelli nuovi (E43).
    vero = os.path.realpath(cartella) == os.path.realpath(QUI)
    impronta = strumento(os.path.dirname(cartella), "impronta") if vero else ""
    poche = [p for p in prove if os.path.basename(p) in PROVE_CARTE] if vero and not a.tutte and not os.environ.get("CI") and strumento(os.path.dirname(cartella), "solo-carte") == "si" else []
    if poche and len(poche) == len(PROVE_CARTE):  # ne manca una = altro progetto, con prove sue mai misurate: giro intero
        print(f"giro corto: {len(poche)} prove su {len(prove)}, dal giro intero verde sono cambiate solo le carte del lavoro (--tutte per farle tutte)", flush=True)
        prove = poche
    coda, grandi, esiti = sorted(prove, key=lambda p: not grande(p)), [], {}  # prima le grandi: la loro fila è la più lunga
    if vero:
        riga = dice_pulizia(*pulisci(cartella, TETTO_PULIZIA))
        if riga:
            print(riga, flush=True)
    signal.signal(signal.SIGTERM, _fermato)  # fermato da fuori (`timeout`): come Ctrl-C, ferma le prove e toglie la cartella
    cartella_del_giro()
    inizio = time.monotonic()
    fili = [threading.Thread(target=lavoratore, args=(coda, grandi, esiti, a.tempo, os.path.dirname(cartella), a.tetto), daemon=True)
            for _ in range(min(a.insieme, len(prove)))]
    for f in fili:
        f.start()
    try:
        for f in fili:
            while f.is_alive():
                f.join(0.5)
    except KeyboardInterrupt:
        _basta.set()
        with _lucchetto:
            for p in list(_vivi):
                if p.poll() is None:
                    ferma(p)
        print(f"interrotto: {len(esiti)} prove finite su {len(prove)}")
        return 130
    rosse = [(n, e) for n, e in sorted(esiti.items()) if e["rossa"]]
    if impronta:
        strumento(os.path.dirname(cartella), "prove", impronta, str(len(prove)), str(len(prove) - len(esiti) + len(rosse)), *(["corto"] if prove is poche else []))
    for nome, e in rosse:
        # C29 (26/12): il robot che pubblica il kit manda alla casa solo questa riga: ci va anche il perché
        detta = next((r.strip() for r in e["coda"] if r.strip().startswith(("FALLITA", "ROSSA"))), e["coda"][-1].strip() if e["coda"] else "")
        print(f"ROSSA {nome} · {e['perche']}" + (f" · {detta[:240]}" if detta else ""))
        for riga in e["coda"]:
            print("    " + riga)
    for r in sorted({r for e in esiti.values() if not e["rossa"] for r in e["avvisi"]}):
        print(r)  # B455: prova verde, ma un file di questo progetto è da sistemare
    print(f"{conta(len(esiti), 'prova', 'prove')} · {conta(len(esiti) - len(rosse), 'verde', 'verdi')} · "
          f"{conta(len(rosse), 'rossa', 'rosse')} · {round(time.monotonic() - inizio)} s ({a.insieme} alla volta)")
    if a.tempi:
        lente = sorted(esiti.items(), key=lambda x: -x[1]["secondi"])[:3]
        print("più lente: " + " · ".join(f"{n} {round(e['secondi'])} s" for n, e in lente))
    if rosse or len(esiti) != len(prove):
        return 1
    if vero and os.path.isfile(os.path.join(QUI, "uscita-kit.py")):  # solo nella casa del kit (E98): esce davvero col push?
        detto = strumento(os.path.dirname(cartella), "pronto", nome="uscita-kit.py", anche_no=True).split("\n")[-1]
        print(f"uscita del kit: {detto or 'NON SO, rilancia uscita-kit.py pronto'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
