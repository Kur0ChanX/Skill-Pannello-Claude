#!/usr/bin/env python3
# Scarica il kit di regole più nuovo dal repo RVC (C259, Mario 23/10: «gli altri progetti si allineano da soli»).
# Serve la chiave di sola lettura su RVC («Kit RVC lettura»). Kit 58 (Mario 29/11): la chiave si salva col modulo sicuro
# (request_credential, host raw.githubusercontent.com, prefisso Token) e la mette il proxy in ogni richiesta, mai nelle
# variabili d'ambiente; la vecchia variabile RVC_KIT_TOKEN, se c'è ancora, si manda (il proxy la sostituisce con la sua).
# Passa da raw.githubusercontent.com: l'API di GitHub e git sono chiusi dal proxy per i repo fuori dalla sessione,
# e add_repo di RVC è vietato (spegne gli hook). Scarica soltanto: non scrive mai .claude/ né i file del progetto.
# Uso:
#   python3 -I tools/scarica-kit.py --versione          → stampa la riga di VERSIONE del kit su RVC (la usa kit-check.py)
#   python3 -I tools/scarica-kit.py --cartella <dir> [--indipendente]
#                                                       → scarica le parti del pacchetto in <dir> (di solito la scratchpad);
#                                                         poi la sessione segue la parte 1 (ok di Mario, estrai-kit.py --anche-claude, Write per quelli che restano)
#   python3 -I tools/scarica-kit.py --leggi <percorso> → stampa quel file del ramo di RVC (Kit 57, K2: la usa
#                                                         tools/atlante/posta.mjs per le risposte della 📌 Bacheca)
# Uscita: 0 riuscito · 2 RVC non letto per la chiave (401, 403 o 404: RVC è privato, senza una chiave che lo vede GitHub
#         risponde 404) · 3 rete, o pacchetto non trovato · con --leggi: 1 non letto · 4 il file non c'è (RVC leggibile).
import os, re, sys, urllib.error, urllib.request

RAMO = "claude/rvc-ramo-definitivo"
BASE = os.environ.get("RVC_KIT_URL") or f"https://raw.githubusercontent.com/RVC-Operation-by-YNOY-CORP/RVC/{RAMO}"
KIT = "docs/kit-progetto"
RE_PREF = re.compile(r"Preferenze v(\d+)")
RIFIUTI = (401, 403, 404)
PAGINA = ("la pagina della chiave su GitHub, https://github.com/settings/personal-access-tokens/new?name=Kit+RVC+lettura&"
          "target_name=RVC-Operation-by-YNOY-CORP&contents=read (Repository access → Only select repositories → RVC; "
          "Contents: Read-only, sola lettura)")


def chiave_vecchia():
    return os.environ.get("RVC_KIT_TOKEN", "").strip()


def scarica(rel):
    chiave = chiave_vecchia()
    richiesta = urllib.request.Request(f"{BASE}/{rel}", headers={"Authorization": f"token {chiave}"} if chiave else {})
    with urllib.request.urlopen(richiesta, timeout=8) as r:
        return r.read().decode("utf-8")


def rifiuto(codice):
    """Kit 58: cosa fa la sessione quando RVC non si legge (la chiave non si stampa mai)."""
    if chiave_vecchia():
        return (f"CHIAVE DEL KIT senza RVC: RVC risponde {codice} alla chiave della variabile RVC_KIT_TOKEN. Prima {PAGINA}, "
                "poi il modulo sicuro (request_credential, host raw.githubusercontent.com, prefisso Token) al posto della variabile.")
    return (f"CHIAVE DEL KIT mancante: RVC risponde {codice} (nessuna chiave salvata, o una che non vede RVC). Modulo sicuro: "
            "request_credential, host raw.githubusercontent.com, prefisso Token, nome «Kit RVC lettura»; mai nelle variabili "
            "d'ambiente. A Mario: incolla la chiave GitHub «Kit RVC lettura» (comincia con github_pat_). Non ce l'ha, o "
            f"ancora {codice} dopo il modulo: prima {PAGINA}, poi di nuovo il modulo.")


def esiste(rel):
    try:
        scarica(rel)
        return True
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise


def leggi(arg):
    i = arg.index("--leggi")
    rel = arg[i + 1] if i + 1 < len(arg) else ""
    if not re.fullmatch(r"[\w.-]+(/[\w.-]+)*", rel) or any(x in (".", "..") for x in rel.split("/")):
        print("Uso: --leggi <percorso nel repo di RVC> (es. atlante/risposte-fuori/<proprietario>--<repo>.json)")
        return 1
    try:
        sys.stdout.write(scarica(rel))
        return 0
    except urllib.error.HTTPError as e:
        if e.code not in RIFIUTI:
            print(f"RVC ha rifiutato la lettura ({e.code}).")
            return 1
        codice = e.code
    except (urllib.error.URLError, OSError, ValueError) as e:
        print(f"RVC non raggiungibile ({type(e).__name__}).")
        return 1
    # Kit 58: senza una chiave che vede RVC anche un file che c'è risponde 404; manca davvero solo se RVC si legge.
    try:
        scarica(f"{KIT}/VERSIONE")
    except urllib.error.HTTPError as e:
        if e.code in RIFIUTI:
            print(rifiuto(e.code))
            return 2
        print(f"RVC ha rifiutato la lettura ({e.code}).")
        return 1
    except (urllib.error.URLError, OSError, ValueError) as e:
        print(f"RVC non raggiungibile ({type(e).__name__}).")
        return 1
    if codice == 404:
        print(f"{rel}: non c'è su RVC (404).")
        return 4
    print(f"RVC ha rifiutato la lettura ({codice}).")
    return 1


def main(arg):
    if "--leggi" in arg:
        return leggi(arg)
    try:
        versione = scarica(f"{KIT}/VERSIONE").strip()
        if "--versione" in arg:
            print(versione)
            return 0
        m = RE_PREF.search(versione)
        if not m or "--cartella" not in arg or arg.index("--cartella") + 1 >= len(arg):
            print("Uso: --versione oppure --cartella <dir> [--indipendente]; VERSIONE su RVC:", versione[:80])
            return 3 if not m else 1
        cartella = arg[arg.index("--cartella") + 1]
        nome = f"PACCHETTO-v{m.group(1)}-" + ("indipendente-" if "--indipendente" in arg else "")
        # Il numero delle parti sta nel nome del file (…-1di5.md): si cerca il primo che esiste.
        parti = next((k for k in range(1, 100) if esiste(f"{KIT}/pacchetto/{nome}1di{k}.md")), 0)
        if not parti:
            print(f"Pacchetto {nome}… non trovato su RVC (versione {versione}).")
            return 3
        # C6 16-2: prima tutte le parti in memoria e controllate, poi si scrive (tutto o niente): una parte che manca o
        # che è una pagina web lasciava un pacchetto a metà che l'estrazione installava come finito.
        testi = []
        for i in range(1, parti + 1):
            rel = f"{nome}{i}di{parti}.md"
            try:
                testo = scarica(f"{KIT}/pacchetto/{rel}")
            except urllib.error.HTTPError as e:
                testo, perche = "", f"risponde {e.code}"
            else:
                perche = "è vuota o è una pagina web"
            if not testo.strip() or testo.lstrip()[:1] == "<":
                print(f"Pacchetto incompleto alla fonte: la parte {i} di {parti} {perche}. Non ho scritto niente: riprova al prossimo avvio.")
                return 3
            testi.append((rel, testo))
        os.makedirs(cartella, exist_ok=True)
        for rel, testo in testi:
            with open(os.path.join(cartella, rel), "w", encoding="utf-8") as f:
                f.write(testo)
            print(os.path.join(cartella, rel))
        print(f"Scaricato: {versione}, {parti} parti. Ora la parte 1: «Come si applica».")
        return 0
    except urllib.error.HTTPError as e:
        if e.code in RIFIUTI:
            print(rifiuto(e.code))
            return 2
        print(f"RVC ha risposto {e.code}: riprova al prossimo avvio.")
        return 3
    except (urllib.error.URLError, OSError, ValueError) as e:
        print(f"RVC non raggiungibile ({type(e).__name__}: {str(e)[:80]}).")
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
