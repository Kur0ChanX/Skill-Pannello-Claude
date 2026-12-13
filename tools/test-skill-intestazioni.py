#!/usr/bin/env python3
"""Prova delle intestazioni delle skill (C6 07-1). Uso: python3 -I tools/test-skill-intestazioni.py

Perché: l'elenco delle skill che arriva al modello ha un tetto (1% della memoria, guida «Skill descriptions are cut
short», letta il 13/12): oltre il tetto il motore toglie le descrizioni. Il 13/12 delle nostre 12 ne arrivava 1 sola
(la più corta, 194 caratteri), e 5 avevano l'intestazione YAML rotta. Qui: YAML valido, descrizione corta che inizia
con «Usala», e in .claude/settings.json › skillOverrides solo valori validi e mai una skill nostra spenta o senza testo.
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
