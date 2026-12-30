#!/usr/bin/env python3
"""Riquadro «Sessioni» dove manca, e sempre aggiornato (C560 tappa 2, passi H2 e H7; Mario 01/12: «Voglio che si veda
dappertutto … non voglio che consumi token»).

SessionStart e Stop. Lo script dell'ambiente mette il riquadro in `~/.claude/skills/sessioni` solo nelle chat nate dopo di
lui: quelle nate prima, gli ambienti senza script e gli altri progetti restano senza. Qui, se la copia manca o è più
vecchia di quella pubblicata, la scarico dalla fonte del kit: `pubblicata.json` sul ramo dice versione e COMMIT, i file
si prendono da quel commit (una fotografia). Stessi controlli di `aggiornaDaSolo` in hooks/register.tsx: nome, numeri,
commit fisso, nomi dei file a regola, tetto, codice col numero giusto; prima tutto in memoria, poi si scrive, il
manifesto per ULTIMO (o tutto o niente); mai all'indietro.
Perché anche qui (H7, provato il 01/12): allora la fonte era un ramo privato e la rete del riquadro non passava dal proxy
che aggiunge la chiave (il motore non ha HTTPS_PROXY, gli hook sì): 404. Dalla v0.5.2 la fonte è pubblica; questo hook
resta per le chat dove la copia manca e come seconda via se il riquadro non si aggiorna.
Il motore legge le cartelle dei riquadri solo quando parte (E586) e non rilegge i file cambiati: copia e versione nuova
si vedono dal riavvio dopo del motore (riparte da solo più volte al giorno). Mai /reload-plugins: nel cloud è rifiutato.
Zero token: non stampa MAI niente, esce sempre con 0, al massimo TEMPO secondi. Con la copia presente guarda la fonte
una volta ogni OGNI secondi; dopo un tentativo fallito aspetta PAUSA.
Solo nel cloud (CLAUDE_CODE_REMOTE): sul PC e nelle prove d'insieme non fa niente. Una cartella che non è il riquadro
(una skill con lo stesso nome, un collegamento) non si tocca.
Prova: python3 -I tools/test-riquadro-sessioni.py
"""
import json
import os
import re
import signal
import sys
import time
import urllib.request

# C6 20-1: dalla v0.5.2 la fonte è il repo pubblico del pannello (come `sessioni/hooks/register.tsx`); prima il repo del kit, fermo alla 0.5.0.
FONTE = "https://raw.githubusercontent.com/Kur0ChanX/Skill-Pannello-Claude"
RAMO = "main"
CARTELLA_FONTE = "sessioni"  # dove sta il pannello dentro la fonte
CARTELLA = ".claude/skills/sessioni"  # dove sta la copia, sotto la casa
MANIFESTO = ".claude-plugin/plugin.json"
MODULO = "hooks/register.tsx"
TEMPO = 5.0           # secondi in tutto, rete compresa
PAUSA = 300           # secondi fra due tentativi falliti (senza rete o senza chiave: non a ogni fine turno)
TETTO_FILE = 200_000  # caratteri: un file più grande non è il riquadro
MAX_FILE = 12
SEGNO = ".riquadro-sessioni-tentativo"  # in ~/.claude: l'ora dell'ultimo tentativo non riuscito
CONTROLLO = ".riquadro-sessioni-controllo"  # in ~/.claude: l'ora dell'ultimo controllo riuscito della fonte
OGNI = 1800           # secondi fra due controlli della fonte quando la copia c'è già (una lettura da 230 byte, zero token)
DEL_RIQUADRO = {".claude-plugin", "hooks", "types"}
# Le stesse regole del riquadro, parola per parola (hooks/register.tsx, PERCORSO_BUONO): solo file suoi, dentro la sua
# cartella, mai «..» né un percorso che parte da «/». Che restino uguali lo controlla la prova del riquadro nella fonte.
PERCORSO_BUONO = re.compile(r"^(?:\.claude-plugin\/plugin\.json|hooks\/[a-z0-9][a-z0-9_-]*(?:\.[a-z0-9]+)*\.(?:json|tsx?)|types\/[a-z0-9][a-z0-9_-]*\.d\.ts)$")
VERSIONE_BUONA = re.compile(r"[0-9]{1,6}(?:\.[0-9]{1,6}){1,3}")
COMMIT_BUONO = re.compile(r"[0-9a-f]{40}")


class NienteRinvii(urllib.request.HTTPRedirectHandler):
    """Un rinvio a un altro indirizzo non si segue: i file arrivano dalla fonte o non arrivano."""

    def redirect_request(self, *argomenti, **altri):
        return None


def numeri(v):
    return tuple(int(x) for x in v.split(".")) if isinstance(v, str) and VERSIONE_BUONA.fullmatch(v) else None


def piu_nuova(remota, locale):
    """Vero solo se `remota` è più nuova di `locale`, a numeri (0.10.0 > 0.9.9). Una versione che non si capisce: falso."""
    r, l = numeri(remota), numeri(locale)
    if not r or not l:
        return False
    n = max(len(r), len(l))
    return r + (0,) * (n - len(r)) > l + (0,) * (n - len(l))


def versione_di(testo):
    try:
        j = json.loads(testo)
    except Exception:
        return ""
    return j["version"] if isinstance(j, dict) and j.get("name") == "sessioni" and numeri(j.get("version")) else ""


def stato(radice):
    """«manca» = da mettere; una versione = la copia del riquadro che c'è; None = non è il riquadro, non tocco niente."""
    if os.path.islink(radice) or any(os.path.islink(os.path.join(radice, d)) for d in DEL_RIQUADRO):
        return None
    manifesto = os.path.join(radice, *MANIFESTO.split("/"))
    if not os.path.lexists(manifesto):
        try:
            altro = set(os.listdir(radice)) - DEL_RIQUADRO
        except FileNotFoundError:
            return "manca"
        except OSError:
            return None
        return None if altro else "manca"  # dentro c'è altro (es. una skill con lo stesso nome): non è il riquadro
    try:
        with open(manifesto, encoding="utf-8") as f:
            v = versione_di(f.read(TETTO_FILE))
    except (OSError, ValueError):
        return None
    return v or None


def scarica(url, scadenza):
    resto = scadenza - time.monotonic()
    if resto < 0.3:
        raise TimeoutError(url)
    with urllib.request.build_opener(NienteRinvii).open(url, timeout=resto) as r:
        if getattr(r, "status", 200) != 200:
            raise ValueError(url)
        dati = r.read(4 * TETTO_FILE + 1)
    testo = dati.decode("utf-8")
    if not testo or len(testo) > TETTO_FILE:
        raise ValueError(url)
    return testo


def scrivi(percorso, testo):
    """Un file già uguale non si riscrive; gli altri arrivano interi o non arrivano (file provvisorio, poi il cambio)."""
    try:
        with open(percorso, encoding="utf-8", newline="") as f:
            if f.read() == testo:
                return
    except (OSError, ValueError):
        pass
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    provvisorio = f"{percorso}.{os.getpid()}.tmp"
    with open(provvisorio, "w", encoding="utf-8", newline="") as f:
        f.write(testo)
    os.replace(provvisorio, percorso)


def installa(radice, scadenza):
    """Mette o aggiorna la copia in `radice`. Vero se alla fine è a posto; un errore qualunque = niente scritto a metà."""
    locale = stato(radice)
    if locale is None:
        return True
    j = json.loads(scarica(f"{FONTE}/{RAMO}/{CARTELLA_FONTE}/pubblicata.json", scadenza))
    if not isinstance(j, dict) or j.get("nome") != "sessioni" or not numeri(j.get("versione")):
        return False
    if locale != "manca" and not piu_nuova(j["versione"], locale):
        return True  # la fonte ha risposto e la copia è già l'ultima (o più nuova: mai all'indietro)
    commit, nomi = j.get("commit"), j.get("file")
    if not isinstance(commit, str) or not COMMIT_BUONO.fullmatch(commit):
        return False
    if not isinstance(nomi, list) or len(nomi) > MAX_FILE:
        return False
    if not all(isinstance(n, str) and PERCORSO_BUONO.fullmatch(n) for n in nomi) or len(set(nomi)) != len(nomi):
        return False
    if MANIFESTO not in nomi or MODULO not in nomi:
        return False

    # Prima tutto in memoria e controllato; solo dopo si scrive.
    testi = {n: scarica(f"{FONTE}/{commit}/{CARTELLA_FONTE}/{n}", scadenza) for n in nomi}
    if versione_di(testi[MANIFESTO]) != j["versione"]:
        return False
    if "export const register" not in testi[MODULO] or f"VERSIONE = '{j['versione']}'" not in testi[MODULO]:
        return False
    if stato(radice) != locale:  # intanto l'ha messa lo script o un'altra chat: non ci scrivo sopra
        return True

    # Il codice penultimo e il manifesto per ULTIMO: una scrittura a metà lascia la copia «mancante» e si riprova.
    for n in sorted(x for x in nomi if x not in (MODULO, MANIFESTO)) + [MODULO, MANIFESTO]:
        scrivi(os.path.join(radice, *n.split("/")), testi[n])
    return True


def principale():
    if os.environ.get("CLAUDE_CODE_REMOTE") != "true" or not FONTE:
        return
    casa = os.path.expanduser("~")
    if not os.path.isabs(casa):
        return
    radice = os.path.join(casa, *CARTELLA.split("/"))
    locale = stato(radice)
    if locale is None:
        return
    segno = os.path.join(casa, ".claude", SEGNO)
    controllo = os.path.join(casa, ".claude", CONTROLLO)
    for file, attesa in ((segno, PAUSA),) + (((controllo, OGNI),) if locale != "manca" else ()):
        try:
            if 0 <= time.time() - os.path.getmtime(file) < attesa:
                return  # il caso di ogni fine turno: niente rete
        except OSError:
            pass
    # Il segno PRIMA del tentativo: anche se il tempo scade a metà, il prossimo fine turno non riprova subito.
    os.makedirs(os.path.dirname(segno), exist_ok=True)
    with open(segno, "w", encoding="utf-8"):
        pass
    try:
        riuscito = installa(radice, time.monotonic() + TEMPO)
    except Exception:  # senza rete, senza chiave (404), JSON rotto, disco pieno: resta il segno, si riprova dopo la pausa
        riuscito = False
    if riuscito:
        with open(controllo, "w", encoding="utf-8"):
            pass
        os.remove(segno)


if __name__ == "__main__":
    try:
        sys.stdout = sys.stderr = open(os.devnull, "w")
        if hasattr(signal, "setitimer"):  # la rete che non risponde più: fuori comunque, in silenzio
            signal.signal(signal.SIGALRM, lambda *_: os._exit(0))
            signal.setitimer(signal.ITIMER_REAL, TEMPO + 1)
        principale()
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
    except BaseException:
        pass
    os._exit(0)
