#!/usr/bin/env python3
"""O13 · estrae dal registro della chat i pezzi dei RINVII 5 e 6 dell'Officina.

Uso: python3 -I estrai-rinvio56.py <registro.jsonl> <cartella di uscita>
Legge SOLO le uscite degli strumenti (tool_result) che portano un messaggio
di un'altra chat; controlla byte e sha256 di ogni pezzo; non stampa mai i dati.
"""
import base64
import gzip
import hashlib
import json
import os
import re
import sys

reg, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)

SEGNO = "<cross-session-message"
RE_INIZIO = re.compile(r"^\s*----- INIZIO (.+) -----\s*$")
RE_FINE = re.compile(r"^\s*----- FINE (.+) -----\s*$")


def testo_di(blocco):
    c = blocco.get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(x.get("text", "") for x in c if isinstance(x, dict))
    return ""


ultimo = None
with open(reg, encoding="utf-8") as f:
    for riga in f:
        if "RINVIO 5 di 6" not in riga:
            continue
        try:
            ev = json.loads(riga)
        except ValueError:
            continue
        msg = ev.get("message") or {}
        cont = msg.get("content")
        if not isinstance(cont, list):
            continue
        for b in cont:
            if isinstance(b, dict) and b.get("type") == "tool_result":
                t = testo_di(b)
                if SEGNO in t and "RINVIO 5 di 6" in t:
                    ultimo = t

if ultimo is None:
    sys.exit("NON TROVATO: nessuna uscita di strumento con i rinvii 5 e 6")

# i messaggi interi, uno per file (copia di lavoro, fuori dal repo)
messaggi = re.findall(r"<cross-session-message.*?</cross-session-message>", ultimo, re.S)
for i, m in enumerate(messaggi, 1):
    with open(os.path.join(out, f"messaggio-{i}.txt"), "w", encoding="utf-8") as g:
        g.write(m + "\n")
print(f"messaggi trovati: {len(messaggi)}")

blocchi = []  # (nome, attributi, righe)
corrente = None
for riga in ultimo.splitlines():
    mi, mf = RE_INIZIO.match(riga), RE_FINE.match(riga)
    if mi:
        campi = [c.strip() for c in mi.group(1).split(" · ")]
        corrente = (campi[0], campi[1:], [])
    elif mf and corrente is not None:
        blocchi.append(corrente)
        corrente = None
    elif corrente is not None and riga.strip():
        corrente[2].append(riga.strip())
if corrente is not None:
    print("ATTENZIONE: un blocco senza riga di FINE:", corrente[0])

sha = lambda b: hashlib.sha256(b).hexdigest()
per_file = {}
for nome, attr, righe in blocchi:
    atteso = None
    for a in attr:
        m = re.search(r"sha256-b64 ([0-9a-f]{64})", a)
        if m:
            atteso = m.group(1)
    esito = ""
    if atteso:
        prove = {
            "righe con a capo": "\n".join(righe).encode(),
            "righe con a capo finale": ("\n".join(righe) + "\n").encode(),
            "righe unite": "".join(righe).encode(),
        }
        buone = [k for k, v in prove.items() if sha(v) == atteso]
        esito = "parte GIUSTA (" + buone[0] + ")" if buone else "parte DIVERSA"
    lunghe = sorted({len(r) for r in righe[:-1]})
    print(f"blocco {nome} · {' · '.join(attr)[:40]} · {len(righe)} righe · lunghezze {lunghe} · {esito}")
    per_file.setdefault(nome, {"attr": [], "righe": []})
    per_file[nome]["attr"] += attr
    per_file[nome]["righe"] += righe

ATTESI = {
    ".claude/hooks/avvio-check.py": (28273, "d002635164367f2178056a44f90116bf4b0f431d9817370d48b3df820027ce9a"),
    "tools/test-scorta.py": (6690, "0675b8c94b6879068f4627b0a390e31e08720f01885dee3f4c6b55450a83c8a7"),
}
tutti_giusti = True
for nome, d in per_file.items():
    try:
        dati = gzip.decompress(base64.b64decode("".join(d["righe"]), validate=True))
    except Exception as e:  # il pezzo non si apre: lo dico e passo oltre
        print(f"PEZZO {nome}: NON SI APRE ({type(e).__name__}: {e})")
        tutti_giusti = False
        continue
    byte_attesi, sha_attesa = ATTESI.get(nome, (None, None))
    giusto = len(dati) == byte_attesi and sha(dati) == sha_attesa
    tutti_giusti = tutti_giusti and giusto
    destinazione = os.path.join(out, nome.replace("/", "__") + ".patch")
    with open(destinazione, "wb") as g:
        g.write(dati)
    print(f"PEZZO {nome}: {len(dati)} byte (attesi {byte_attesi}) · sha256 {'GIUSTA' if sha(dati) == sha_attesa else 'DIVERSA'} · {'OK' if giusto else 'KO'} → {os.path.basename(destinazione)}")
print("ESITO:", "tutti giusti" if tutti_giusti and len(per_file) == 2 else "DA GUARDARE")
