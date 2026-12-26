#!/usr/bin/env python3
# Cosa fa: la pagina PRIMO-MESSAGGIO.md non lascia più un progetto a metà fra kit vecchio e nuovo (video di Mario 23/12).
# Come si prova: python3 -I tools/test-primo-messaggio.py
import os, re, sys

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASA = os.environ.get("CASA_PROVA") or QUI
leggi = lambda rel: open(os.path.join(CASA, rel), encoding="utf-8").read()
rosse = []


def controlla(vero, cosa):
    if not vero:
        rosse.append(cosa)


pagina = leggi("docs/kit-progetto/PRIMO-MESSAGGIO.md")
passi = dict(re.findall(r"^\*\*(\d) · (.*?)(?=^\*\*\d · |\Z)", pagina, re.M | re.S))
controlla(sorted(passi) == list("012345678"), f"i passi 0-8 ci sono tutti: {sorted(passi)}")
testa = pagina.split("**0 · ")[0]
controlla("`< >`" in testa, "testa: cosa fare se forma e sigla sono ancora fra < >")
controlla("tutto o niente" in testa and "handoff-check.py" in testa, "testa: finché è a metà comanda il controllo vecchio")
controlla("· sì di Mario" in passi.get("4", ""), "passo 4: la domanda nomina i file «· sì di Mario»")
controlla("chat nuova" in passi.get("4", ""), "passo 4: la domanda dice che la chat resta questa")
controlla("passo 4" in passi.get("6", "") and "non nominato" in passi.get("6", ""), "passo 6: niente secondo sì per i file già nominati")
controlla("git branch --show-current > .claude/ramo-di-lavoro.txt" in passi.get("5", ""), "passo 5: si scrive il ramo comune (C21)")
controlla("origin/main:docs/kit-progetto/VERSIONE" in passi.get("7", ""), "passo 7: dice se main non ha il kit (C21)")
# un progetto 24/12: kit uscito a metà installazione = domanda doppia; due fermate senza dirlo a Mario; chiave vecchia rimasta (C17-f)
controlla(all("guardia e permessi" in passi.get(n, "") for n in "246") and "solo per questo numero" not in pagina, "passi 2, 4 e 6: il sì vale finché guardia e permessi sono uguali")
controlla("send_later" in passi.get("5", "") and "sveglia" in passi.get("4", "") and "sveglia" in passi.get("6", ""), "passi 4, 5 e 6: la chat riparte da sola")
controlla("RVC_KIT_TOKEN" in passi.get("7", ""), "passo 7: i passi per togliere la chiave vecchia")
# la pagina dice il vero: l'installatore scrive davvero quella coda, e il kit toglie davvero quel controllo
controlla('" · sì di Mario"' in leggi("tools/installa-kit.py"), "installa-kit.py scrive ancora «· sì di Mario»")
tolti = os.path.isfile(os.path.join(CASA, "casa", "tolti.txt"))  # c'è solo nella casa del kit, non nei progetti
controlla(not tolti or ".claude/hooks/handoff-check.py" in leggi("casa/tolti.txt").split(), "casa/tolti.txt toglie handoff-check.py")
if rosse:
    print("\n".join("ROSSA: " + r for r in rosse)); sys.exit(1)
print("OK: 13 controlli verdi (primo-messaggio)")
