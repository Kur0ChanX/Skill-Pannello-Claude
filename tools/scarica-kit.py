#!/usr/bin/env python3
# Scarica il kit dalla sua casa pubblica (C17 K10, P3): il repo Kur0ChanX/kit-ynoy, ramo
# claude/kit-ramo-definitivo. Legge prima `casa/pubblicata.json` dalla cima del ramo (dice l'ultimo numero pubblicato e
# il suo commit), poi tutto il resto da QUEL commit: così una pubblicazione a metà non si scarica mai.
# Il repo è pubblico: nessuna chiave, mai (nessuna intestazione Authorization). Scarica soltanto: non scrive mai .claude/
# né i file del progetto; l'installazione la fa tools/installa-kit.py (K12).
# Fonte: variabile KIT_URL (o il vecchio nome RVC_KIT_URL; le prove ci mettono un server finto), sennò raw.githubusercontent.com.
# Uso:
#   python3 -I tools/scarica-kit.py --versione          → stampa la riga di VERSIONE del kit pubblicato (la usa kit-check.py)
#   python3 -I tools/scarica-kit.py --cambiati --cartella <dir>
#                                                       → in <dir> (fuori dal progetto, di solito la scratchpad) i file del
#                                                         kit con sha256 diversa da quella del progetto, ognuno al suo
#                                                         percorso, più MANIFESTO.json, pubblicata.json e IMPRONTE.txt
#   python3 -I tools/scarica-kit.py --leggi <percorso>  → stampa quel file dalla cima del ramo della fonte
# Uscita: 0 riuscito · 3 rete o fonte che non risponde («Kit della fonte: non raggiungibile»), o casa non ancora aperta
#         («Kit della fonte: non ancora pronto») · 5 un file non ha la sha256 del manifesto («KIT ROTTO: <file>»: niente
#         scritto) · 1 uso sbagliato · con --leggi: 4 il file non c'è (404).
import hashlib, json, os, re, shutil, subprocess, sys, urllib.error, urllib.request

RAMO = "claude/kit-ramo-definitivo"
FONTE = (os.environ.get("KIT_URL") or os.environ.get("RVC_KIT_URL")
         or "https://raw.githubusercontent.com/Kur0ChanX/kit-ynoy").rstrip("/")
KP = "docs/kit-progetto"
NON_RAGGIUNGIBILE = "Kit della fonte: non raggiungibile"
NON_PRONTO = "Kit della fonte: non ancora pronto"
RE_NUMERO = re.compile(r"Kit (\d+) ·")
PERCORSO = re.compile(r"[\w.-]+(/[\w.-]+)*")


class Fonte(Exception):
    """La fonte non risponde, o risponde una cosa che non si legge: uscita 3."""


def scarica(rel):
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{FONTE}/{rel}"), timeout=8) as r:
            return r.read()
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise Fonte(rel) from e


def puntatore():
    """{numero, commit, …} da casa/pubblicata.json in cima al ramo; Fonte se manca o è rotto."""
    try:
        p = json.loads(scarica(f"{RAMO}/casa/pubblicata.json").decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        raise Fonte("pubblicata.json") from e
    if not isinstance(p, dict) or not isinstance(p.get("numero"), int) or isinstance(p.get("numero"), bool):
        raise Fonte("pubblicata.json")
    commit = p.get("commit")
    if commit is not None and not (isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit)):
        raise Fonte("pubblicata.json")
    return p


def numero_di_qui():
    """Il numero del kit di questo progetto (docs/kit-progetto/VERSIONE), o None."""
    try:
        with open(os.path.join(progetto(), KP, "VERSIONE"), encoding="utf-8") as f:
            m = RE_NUMERO.match(f.read().strip())
        return int(m[1]) if m else None
    except OSError:
        return None


def progetto():
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                       errors="surrogateescape")  # C24 F3: in una cartella col nome non UTF-8 dava la colpa alla rete
    return os.path.realpath(r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else os.getcwd())


def sha(dati):
    return hashlib.sha256(dati).hexdigest()


def cambiati(cartella):
    cartella = os.path.realpath(cartella)
    casa = progetto()
    if cartella == casa or cartella.startswith(casa + os.sep):
        print(f"La cartella {cartella} è dentro il progetto: scegline una fuori (es. la scratchpad).")
        return 1
    if os.path.exists(cartella) and (not os.path.isdir(cartella) or os.listdir(cartella)):
        print(f"La cartella {cartella} c'è già e non è vuota: scegline una nuova.")
        return 1
    p = puntatore()
    if p["commit"] is None:
        print(NON_PRONTO)
        return 3
    qui = numero_di_qui()
    if qui is not None and p["numero"] < qui:
        print(f"a posto: la fonte ha il Kit {p['numero']}, qui c'è il Kit {qui}. Niente scaricato.")
        return 0
    base = p["commit"]
    grezzo = scarica(f"{base}/{KP}/MANIFESTO.json")
    try:
        manifesto = json.loads(grezzo.decode("utf-8"))
        voci = manifesto["file"]
    except (UnicodeDecodeError, ValueError, KeyError, TypeError) as e:
        raise Fonte("MANIFESTO.json") from e
    presi = {}
    for v in voci:
        percorso, da, atteso = v.get("percorso", ""), v.get("da", ""), v.get("sha256", "")
        if not PERCORSO.fullmatch(percorso) or not PERCORSO.fullmatch(da) or ".." in percorso.split("/") + da.split("/"):
            print(f"KIT ROTTO: {percorso or da or '(voce senza percorso)'}")
            return 5
        try:
            with open(os.path.join(casa, *percorso.split("/")), "rb") as f:
                if sha(f.read()) == atteso:
                    continue  # uguale a quello del progetto: non serve
        except OSError:
            pass
        dati = scarica(f"{base}/{da}")
        if sha(dati) != atteso:
            print(f"KIT ROTTO: {percorso}")
            return 5
        presi[percorso] = dati
    presi["IMPRONTE.txt"] = scarica(f"{base}/{KP}/IMPRONTE.txt")
    presi["MANIFESTO.json"] = grezzo
    presi["pubblicata.json"] = json.dumps(p, ensure_ascii=False, indent=1).encode("utf-8") + b"\n"
    accanto = f"{cartella}.tmp-{os.getpid()}"
    for rel, dati in presi.items():
        dove = os.path.join(accanto, *rel.split("/"))
        os.makedirs(os.path.dirname(dove), exist_ok=True)
        with open(dove, "wb") as f:
            f.write(dati)
    if os.path.isdir(cartella):
        os.rmdir(cartella)  # vuota: controllato sopra
    os.rename(accanto, cartella)
    print(f"Scaricato il Kit {p['numero']} (commit {base[:12]}): {len(presi) - 3} file cambiati in {cartella}")
    return 0


def leggi(rel):
    if not PERCORSO.fullmatch(rel) or ".." in rel.split("/"):
        print("Uso: --leggi <percorso nel repo della fonte> (es. docs/kit-progetto/VERSIONE)")
        return 1
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{FONTE}/{RAMO}/{rel}"), timeout=8) as r:
            sys.stdout.write(r.read().decode("utf-8"))
        return 0
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f"{rel}: non c'è nella fonte (404).")
            return 4
        print(NON_RAGGIUNGIBILE)
        return 3
    except (urllib.error.URLError, OSError, ValueError, UnicodeDecodeError):
        print(NON_RAGGIUNGIBILE)
        return 3


def main(arg):
    try:
        if arg[:1] == ["--leggi"] and len(arg) == 2:
            return leggi(arg[1])
        if arg == ["--versione"]:
            p = puntatore()
            if p["commit"] is None:
                print(NON_PRONTO)
                return 3
            print(scarica(f"{p['commit']}/{KP}/VERSIONE").decode("utf-8").strip())
            return 0
        if len(arg) == 3 and arg[0] == "--cambiati" and arg[1] == "--cartella":
            return cambiati(arg[2])
        print("Uso: --versione · --cambiati --cartella <dir> · --leggi <percorso>")
        return 1
    except (Fonte, UnicodeDecodeError):
        print(NON_RAGGIUNGIBILE)
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
