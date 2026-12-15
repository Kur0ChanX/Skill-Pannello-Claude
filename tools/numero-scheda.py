#!/usr/bin/env python3
"""C572 (Mario 04/12 16:26: «non usiamo piú la bachecca … ora c'è cose da fare»): il prossimo numero «B<n>» libero per una
scheda della pagina «Da fare per Mario» (skill `domande` «Scheda della pagina»). Il più alto fra:
- i segni «📮 B<n>» e i «B<n>» scritti in `docs/DA-FARE.md` e `docs/DA-FARE-FATTE.md`;
- le schede vecchie della 📌 Bacheca (`atlante/bacheca.json` o, dopo C572 P4, `archivio/C572/bacheca.json`: `_ultimo` e chiavi).
Poi +1. La pagina rifiuta un `doc_id` che c'è già (`set` senza `if_version`): in quel caso il numero dopo.
Uso: python3 -I tools/numero-scheda.py [cartella del progetto]  → stampa «B<n>»."""
import json
import os
import re
import sys

# «B248», «📮 B248», «(B48, C544)»; non «MB520» (nome di un router) né «B2B»: prima niente lettere o cifre, dopo niente lettere.
NUMERO = re.compile(r"(?<![A-Za-z0-9])B(\d{1,4})(?![A-Za-z0-9])")
DOCUMENTI = ("docs/DA-FARE.md", "docs/DA-FARE-FATTE.md")
SCHEDE_VECCHIE = ("atlante/bacheca.json", "archivio/C572/bacheca.json")
LAVORI = "docs/lavori-in-corso"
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
    return alto


if __name__ == "__main__":
    print(f"B{piu_alto(sys.argv[1] if len(sys.argv) > 1 else '.') + 1}")
