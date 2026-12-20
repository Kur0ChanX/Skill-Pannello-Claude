#!/usr/bin/env python3
"""C572 (Mario 04/12 16:26: «non usiamo piú la bachecca … ora c'è cose da fare»): il prossimo numero «B<n>» libero per una
scheda della pagina «Da fare per Mario» (skill `domande` «Scheda della pagina»). Il più alto fra:
- i segni «📮 B<n>» e i «B<n>» scritti in `docs/DA-FARE.md` e `docs/DA-FARE-FATTE.md`;
- le schede vecchie della 📌 Bacheca (`atlante/bacheca.json` o, dopo C572 P4, `archivio/C572/bacheca.json`: `_ultimo` e chiavi).
- i numeri già presi (C19 T1 D4): `docs/misure/numeri-scheda/<sessione>.txt`, un file per chat coi numeri presi, uno per riga (E53: così l'hook `domande-chiare.py` riconosce le domande nuove della chat).
Poi +1. La pagina rifiuta un `doc_id` che c'è già (`set` senza `if_version`): in quel caso il numero dopo.
C19 T1 D4 (19/12, F7/F33/E40: B14 dato due volte il 15/12, B349 ridato il 19/12): chiamarlo PRENDE il numero, cioè lo scrive
nel conto, così non torna più anche se la riga esce da DA-FARE.md o la domanda non parte (un numero saltato non costa
niente). Un file per chat: due chat sullo stesso ramo non vanno mai in conflitto di git. Il file del conto va nel commit.
Un numero non preso da qui non si scrive in piani e documenti: una domanda futura resta senza numero.
Uso: python3 -I tools/numero-scheda.py [--guarda] [cartella del progetto]  → stampa «B<n>» (`--guarda`: non lo prende)."""
import json
import os
import re
import sys

# «B248», «📮 B248», «(B48, C544)»; non «MB520» (nome di un router) né «B2B»: prima niente lettere o cifre, dopo niente lettere.
NUMERO = re.compile(r"(?<![A-Za-z0-9])B(\d{1,4})(?![A-Za-z0-9])")
DOCUMENTI = ("docs/DA-FARE.md", "docs/DA-FARE-FATTE.md")
SCHEDE_VECCHIE = ("atlante/bacheca.json", "archivio/C572/bacheca.json")
LAVORI = "docs/lavori-in-corso"
CONTO = "docs/misure/numeri-scheda"
NEI_LAVORI = re.compile(r"(?:📮 |[a-z0-9]--)B(\d{1,4})(?![A-Za-z0-9])")


def piu_alto(radice):
    alto = 0
    for nome in DOCUMENTI:
        try:
            with open(os.path.join(radice, nome), encoding="utf-8") as f:
                alto = max([alto] + [int(n) for n in NUMERO.findall(f.read())])
        except OSError:
            pass
    # 15/12 (Mod Claude, B14 data due volte): una scheda chiusa esce da DA-FARE.md e il suo numero resta solo nei file
    # del lavoro. Lì si contano solo i segni sicuri («📮 B18», «mod-claude--B18»): un «B333 di un altro progetto» no.
    cartella = os.path.join(radice, LAVORI)
    try:
        nomi = sorted(os.listdir(cartella))
    except OSError:
        nomi = []
    for nome in nomi:
        if not nome.endswith(".md"):
            continue
        try:
            with open(os.path.join(cartella, nome), encoding="utf-8") as f:
                alto = max([alto] + [int(n) for n in NEI_LAVORI.findall(f.read())])
        except OSError:
            pass
    for nome in SCHEDE_VECCHIE:
        try:
            with open(os.path.join(radice, nome), encoding="utf-8") as f:
                dati = json.load(f)
        except (OSError, ValueError):
            continue
        ultimo = dati.get("_ultimo") if isinstance(dati, dict) else None
        if isinstance(ultimo, int):
            alto = max(alto, ultimo)
        schede = dati.get("schede") if isinstance(dati, dict) else None
        for chiave in (schede or {}):
            m = re.fullmatch(r"B(\d+)", str(chiave))
            if m:
                alto = max(alto, int(m.group(1)))
    return max(alto, presi(radice))


def presi(radice):
    """C19 T1 D4: il numero più alto già preso da una chat qualunque (file `<sessione>.txt` con un numero solo)."""
    alto, cartella = 0, os.path.join(radice, CONTO)
    try:
        nomi = os.listdir(cartella)
    except OSError:
        return 0
    for nome in nomi:
        if not nome.endswith(".txt"):
            continue
        try:
            with open(os.path.join(cartella, nome), encoding="utf-8") as f:
                alto = max([alto] + [int(x) for x in f.read().split()])
        except (OSError, ValueError):
            pass
    return alto


def prendi(radice, numero):
    """Aggiunge il numero in fondo al file di QUESTA chat (12 caratteri della sessione, come la scorta; senza sessione «locale»)."""
    chi = (os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID") or "").split("_", 1)[-1][:12]
    chi = re.sub(r"[^A-Za-z0-9]", "", chi) or "locale"
    cartella = os.path.join(radice, CONTO)
    os.makedirs(cartella, exist_ok=True)
    with open(os.path.join(cartella, f"{chi}.txt"), "a", encoding="utf-8") as f:
        f.write(f"{numero}\n")


if __name__ == "__main__":
    argomenti = [a for a in sys.argv[1:] if a != "--guarda"]
    radice = argomenti[0] if argomenti else "."
    nuovo = piu_alto(radice) + 1
    if "--guarda" not in sys.argv[1:]:
        try:
            prendi(radice, nuovo)
        except OSError as e:
            print(f"numero-scheda: conto non scritto ({e}): il numero B{nuovo} può tornare", file=sys.stderr)
    print(f"B{nuovo}")
