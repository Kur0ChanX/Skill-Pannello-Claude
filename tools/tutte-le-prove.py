#!/usr/bin/env python3
# Lancia le prove del kit (tools/test-*.py) quattro alla volta (C10 B3). Stampa solo le rosse e il totale.
# Uso: python3 -I tools/tutte-le-prove.py [--insieme 4] [--tempo 240] [--cartella tools] [--tempi]
# Esce 0 = tutte verdi · 1 = almeno una rossa (codice diverso da 0 o tempo scaduto) · 2 = uso sbagliato o nessuna
# prova trovata · 130 = interrotto. Ogni prova parte come a mano dalla radice (`python3 -I tools/test-x.py`),
# senza tastiera e in un gruppo di processi suo: a tempo scaduto si ferma tutto il gruppo, figli compresi (E27).
# A giro finito l'esito va in .git/ (tools/lavoro.py): `lavoro.py firma` rifiuta il commit se è rosso o vecchio (E44).
import argparse
import datetime
import glob
import os
import queue
import signal
import subprocess
import sys
import tempfile
import threading
import time
import zoneinfo

QUI = os.path.dirname(os.path.abspath(__file__))
CODA = 5          # righe mostrate di una prova rossa
LARGA = 300       # caratteri al massimo per riga
_vivi = set()
_lucchetto = threading.Lock()
_basta = threading.Event()
# Prove lunghe per natura, col loro tetto minimo in secondi: test-pacchetto-nuovo installa il kit in un progetto
# nuovo e ne lancia tutte le prove (~270 s da sola, di più con 3 accanto). 18/12: scaduta a 240 s, verde a parte.
LUNGHE = {"test-pacchetto-nuovo.py": 900}


def ferma(p):
    """Ferma il gruppo di processi di una prova ancora viva (il gruppo è suo: `start_new_session`)."""
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def altro_giorno(ora=None):
    """Il fuso dove adesso NON è il giorno italiano. E89: «oggi» preso dall'orologio della macchina era rosso solo da
    mezzanotte alle 2, nei progetti; così è rosso qui, a ogni ora, prima che il kit esca."""
    ora = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Rome")).hour if ora is None else ora
    return "Etc/GMT+12" if ora < 12 else "Etc/GMT-14"


def nella_casa(radice):
    """Solo la casa del kit prova con l'orologio di un altro giorno: in un progetto le sue prove potrebbero cadere, e il kit
    si annullerebbe per colpa nostra (G2-13)."""
    return os.path.isfile(os.path.join(radice, "casa", "elenco.txt"))


def lancia(percorso, tempo, radice):
    inizio = time.monotonic()
    with tempfile.TemporaryFile() as uscita:
        p = subprocess.Popen([sys.executable, "-I", percorso], stdin=subprocess.DEVNULL, stdout=uscita,
                             stderr=subprocess.STDOUT, cwd=radice, start_new_session=True,
                             # senza la cartella del progetto vero: gli hook rotti apposta dalle prove non sporcano il suo
                             # .git/hook-guasti.log (B385), e il giro è uguale lanciato a mano o da un hook
                             env={**{k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"},
                                  **({"TZ": altro_giorno()} if nella_casa(radice) else {})})
        with _lucchetto:
            _vivi.add(p)
        scaduto = False
        try:
            codice = p.wait(timeout=tempo)
        except subprocess.TimeoutExpired:
            scaduto = True
            ferma(p)
            codice = p.wait()
        finally:
            with _lucchetto:
                _vivi.discard(p)
        uscita.seek(0)
        testo = uscita.read().decode("utf-8", "replace")
    righe = [r.rstrip()[:LARGA] for r in testo.splitlines() if r.strip()]
    perche = f"tempo scaduto dopo {tempo} s" if scaduto else f"esce {codice}"
    return {"rossa": scaduto or codice != 0, "perche": perche, "coda": righe[-CODA:],
            "secondi": time.monotonic() - inizio}


def lavoratore(coda, esiti, tempo, radice):
    while not _basta.is_set():
        try:
            percorso = coda.get_nowait()
        except queue.Empty:
            return
        nome = os.path.basename(percorso)
        esiti[nome] = lancia(percorso, max(tempo, LUNGHE.get(nome, 0)), radice)


def strumento(radice, *argomenti):
    """tools/lavoro.py accanto a questo file: dà l'impronta dei file e segna l'esito del giro in .git/ (E44).
    Se manca o non risponde il giro va lo stesso: senza esito la firma del commit chiede di rilanciare."""
    try:
        r = subprocess.run([sys.executable, "-I", os.path.join(QUI, "lavoro.py"), *argomenti], cwd=radice,
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def conta(n, uno, tanti):
    return f"{n} {uno if n == 1 else tanti}"


def main():
    ap = argparse.ArgumentParser(description="Le prove del kit, più d'una alla volta: solo le rosse e il totale.")
    ap.add_argument("--insieme", type=int, default=4, help="quante prove insieme (4)")
    ap.add_argument("--tempo", type=int, default=240, help="secondi al massimo per prova (240); scaduto = rossa")
    ap.add_argument("--cartella", default=QUI, help="dove stanno le test-*.py (tools/)")
    ap.add_argument("--tempi", action="store_true", help="in fondo, le 3 prove più lente")
    a = ap.parse_args()
    if a.insieme < 1 or a.tempo < 1:
        print("uso sbagliato: --insieme e --tempo partono da 1")
        return 2
    cartella = os.path.abspath(a.cartella)
    if not os.path.isdir(cartella):
        print(f"uso sbagliato: la cartella non c'è: {cartella}")
        return 2
    prove = sorted(glob.glob(os.path.join(glob.escape(cartella), "test-*.py")))
    if not prove:
        print(f"nessuna prova (test-*.py) in {cartella}")
        return 2
    coda = queue.Queue()
    for p in prove:
        coda.put(p)
    esiti = {}
    # Solo il giro VERO (le prove accanto a questo file) lascia l'esito; l'impronta si prende PRIMA: un file cambiato
    # mentre le prove girano fa valere il giro per i file di prima, non per quelli nuovi (E43).
    vero = os.path.realpath(cartella) == os.path.realpath(QUI)
    impronta = strumento(os.path.dirname(cartella), "impronta") if vero else ""
    inizio = time.monotonic()
    fili = [threading.Thread(target=lavoratore, args=(coda, esiti, a.tempo, os.path.dirname(cartella)), daemon=True)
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
        strumento(os.path.dirname(cartella), "prove", impronta, str(len(prove)), str(len(prove) - len(esiti) + len(rosse)))
    for nome, e in rosse:
        print(f"ROSSA {nome} · {e['perche']}")
        for riga in e["coda"]:
            print("    " + riga)
    print(f"{conta(len(esiti), 'prova', 'prove')} · {conta(len(esiti) - len(rosse), 'verde', 'verdi')} · "
          f"{conta(len(rosse), 'rossa', 'rosse')} · {round(time.monotonic() - inizio)} s ({a.insieme} alla volta)")
    if a.tempi:
        lente = sorted(esiti.items(), key=lambda x: -x[1]["secondi"])[:3]
        print("più lente: " + " · ".join(f"{n} {round(e['secondi'])} s" for n, e in lente))
    return 1 if rosse or len(esiti) != len(prove) else 0


if __name__ == "__main__":
    sys.exit(main())
