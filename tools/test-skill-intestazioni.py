#!/usr/bin/env python3
"""Prova delle intestazioni delle skill (C6 07-1). Uso: python3 -I tools/test-skill-intestazioni.py

Perché: dal kit 76 `.claude/settings.json` (skillOverrides) metteva «name-only» 11 skill nostre su 12: al modello
arrivava solo il nome, senza il «quando usarla» (C6 07-1: `pr` letta 0 volte su 131 push). Tolto il 13/12: l'elenco
si è aggiornato subito con le 12 descrizioni. Per non spendere di più, «name-only» va alle skill di sistema mai usate qui.
In più 5 intestazioni avevano lo YAML rotto. Qui: YAML valido, descrizione corta che inizia con «Usala», skillOverrides
con soli valori della guida e mai una skill nostra spenta o senza testo.
"""
import glob, json, os, re, sys

try:
    import yaml
except ImportError:  # 15/12/2026 (giro del PC di casa, difetto 84c204079ffd3396): PyYAML non c'è dappertutto
    yaml = None


def lettore_semplice(testo):
    """Senza PyYAML: le chiavi in cima a SKILL.md → dict, o None se una riga rompe lo YAML semplice."""
    d = {}
    for riga in testo.split("\n"):
        if not riga.strip() or riga.startswith((" ", "\t", "#")):
            continue  # righe annidate (es. metadata › origin) e commenti
        k, sep, v = riga.partition(":")
        if not sep or not re.fullmatch(r"[A-Za-z0-9_-]+", k):
            return None
        v = v.strip()
        if not v:
            d[k] = {}
        elif v.startswith('"'):
            try:
                d[k] = json.loads(v)
            except ValueError:
                return None
        elif v.startswith("'"):
            if len(v) < 2 or not v.endswith("'"):
                return None
            d[k] = v[1:-1].replace("''", "'")
        elif re.search(r": |\s#", v) or v[0] in "[]{}&*!|>%@`\"'":
            return None  # «: » nel testo senza virgolette: le 5 intestazioni rotte del 13/12
        else:
            d[k] = v
    return d


def intestazione(testo):
    if yaml is None:
        return lettore_semplice(testo)
    try:
        return yaml.safe_load(testo)
    except yaml.YAMLError:
        return None

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TETTO = 200
VALORI = {"on", "name-only", "user-invocable-only", "off"}
errori = 0


def controlla(ok, nome):
    global errori
    print(("ok   " if ok else "ERR  ") + nome)
    errori += 0 if ok else 1


# E99: nei progetti si guardano solo i file del kit (INSTALLATO.txt): per un file solo loro il kit si annullava. None = casa: tutti
_lista = os.path.join(QUI, "docs", "kit-progetto", "INSTALLATO.txt")
DEL_KIT = {r.split(None, 2)[2].strip() for r in open(_lista, encoding="utf-8") if len(r.split(None, 2)) == 3
           and not r.startswith("e3b0c442")} if os.path.isfile(_lista) and not os.path.isfile(os.path.join(QUI, "casa", "elenco.txt")) else None  # e3b0c442 = tolto dal kit, tenuto dal progetto
nostre = []
for s in sorted(glob.glob(os.path.join(QUI, ".claude", "skills", "*", "SKILL.md"))):
    n = os.path.basename(os.path.dirname(s))
    if DEL_KIT is not None and f".claude/skills/{n}/SKILL.md" not in DEL_KIT:
        continue
    nostre.append(n)
    m = re.match(r"---\n(.*?)\n---\n", open(s, encoding="utf-8").read(), re.S)
    y = intestazione(m.group(1)) if m else None
    if yaml is not None and m:  # il lettore di riserva deve leggere come PyYAML (si prova qui, dove PyYAML c'è)
        s_ = lettore_semplice(m.group(1)) or {}
        controlla(isinstance(y, dict) == bool(s_) and (y or {}).get("description") == s_.get("description"),
                  f"{n}: il lettore senza PyYAML legge la stessa descrizione")
    controlla(isinstance(y, dict), f"{n}: intestazione YAML valida")
    d = (y or {}).get("description") or ""
    controlla(0 < len(d) <= TETTO, f"{n}: descrizione di {len(d)} caratteri (tetto {TETTO})")
    controlla(d.startswith("Usala"), f"{n}: la descrizione inizia con «Usala» (quando usarla, per primo)")

controlla(lettore_semplice("name: x\ndescription: Usala: rotta") is None and
          lettore_semplice('name: x\ndescription: "Usala: giusta"') == {"name": "x", "description": "Usala: giusta"},
          "lettore senza PyYAML: «: » senza virgolette = rotta, tra virgolette = giusta")

impost = json.load(open(os.path.join(QUI, ".claude", "settings.json"), encoding="utf-8")).get("skillOverrides") or {}
controlla(all(v in VALORI for v in impost.values()), "skillOverrides: solo valori della guida")
controlla(not any(k in nostre and v != "on" for k, v in impost.items()), "skillOverrides: nessuna skill nostra spenta o senza testo")
print(f"ERRORI: {errori}")
sys.exit(1 if errori else 0)
