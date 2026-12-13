#!/usr/bin/env python3
"""Prova delle intestazioni delle skill (C6 07-1). Uso: python3 -I tools/test-skill-intestazioni.py

Perché: dal kit 76 `.claude/settings.json` (skillOverrides) metteva «name-only» 11 skill nostre su 12: al modello
arrivava solo il nome, senza il «quando usarla» (C6 07-1: `pr` letta 0 volte su 131 push). Tolto il 13/12: l'elenco
si è aggiornato subito con le 12 descrizioni. Per non spendere di più, «name-only» va alle skill di sistema mai usate qui.
In più 5 intestazioni avevano lo YAML rotto. Qui: YAML valido, descrizione corta che inizia con «Usala», skillOverrides
con soli valori della guida e mai una skill nostra spenta o senza testo.
"""
import glob, json, os, re, sys
import yaml

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TETTO = 200
VALORI = {"on", "name-only", "user-invocable-only", "off"}
errori = 0


def controlla(ok, nome):
    global errori
    print(("ok   " if ok else "ERR  ") + nome)
    errori += 0 if ok else 1


nostre = []
for s in sorted(glob.glob(os.path.join(QUI, ".claude", "skills", "*", "SKILL.md"))):
    n = os.path.basename(os.path.dirname(s))
    nostre.append(n)
    m = re.match(r"---\n(.*?)\n---\n", open(s, encoding="utf-8").read(), re.S)
    try:
        y = yaml.safe_load(m.group(1)) if m else None
    except yaml.YAMLError:
        y = None
    controlla(isinstance(y, dict), f"{n}: intestazione YAML valida")
    d = (y or {}).get("description") or ""
    controlla(0 < len(d) <= TETTO, f"{n}: descrizione di {len(d)} caratteri (tetto {TETTO})")
    controlla(d.startswith("Usala"), f"{n}: la descrizione inizia con «Usala» (quando usarla, per primo)")

impost = json.load(open(os.path.join(QUI, ".claude", "settings.json"), encoding="utf-8")).get("skillOverrides") or {}
controlla(all(v in VALORI for v in impost.values()), "skillOverrides: solo valori della guida")
controlla(not any(k in nostre and v != "on" for k, v in impost.items()), "skillOverrides: nessuna skill nostra spenta o senza testo")
print(f"ERRORI: {errori}")
sys.exit(1 if errori else 0)
