#!/usr/bin/env python3
"""C9 P6 · prova «niente perso» della skill `domande` nuova. Uso: python3 -I prova-niente-perso.py [cartella dei file nuovi]

Di base guarda `dopo/` (il prototipo); in P6 si rilancia sulla skill vera: `python3 -I prova-niente-perso.py
../../../../.claude/skills/domande`. Verde quando: 1 · ogni riga non vuota della skill di prima (`prima/SKILL.md`) sta,
parola per parola, in UN SOLO file nuovo; 2 · le righe in più sono solo quelle nuove dichiarate in `costruisci.py`,
le testate dei fogli e i loro titoli; 3 · il cuore sta sotto il tetto; 4 · ogni titolo di sezione citato fuori
(REGOLE.md, hook, altre skill) c'è ancora nel cuore; 5 · ogni `fogli/<nome>.md` citato nel cuore esiste e ogni foglio
ha la riga «quando:»; 6 · nessun insieme di fogli stampato da un comando supera 8.000 caratteri.
"""
import glob, os, re, sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import costruisci as C  # controlla da solo l'impronta della skill di prima

TETTO_CUORE = 21800
TETTO_USCITA = 8000
CITATI = ["Come la scrivo", "Passi a mano", "Conferme e risposte", "Domande decisive", "Controlli 🔎", "Quando mi fermo",
          "«## 0. Aspetta Mario»", "Scheda della pagina", "Domande scadute", "Struttura di `docs/DA-FARE.md`",
          "Lavori aperti e chat", "File su Drive", "Lezioni dal diario"]
MOMENTI = {"domanda", "decisiva", "passo", "controllo", "risposta", "superata", "bacheca", "drive", "a-mano"}
dove = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(QUI, "dopo")
errori = 0


def controlla(ok, nome):
    global errori
    print(("ok   " if ok else "ERR  ") + nome)
    errori += 0 if ok else 1


file = {"SKILL.md": open(os.path.join(dove, "SKILL.md"), encoding="utf-8").read()}
for f in sorted(glob.glob(os.path.join(dove, "fogli", "*.md"))):
    file["fogli/" + os.path.basename(f)] = open(f, encoding="utf-8").read()
righe_nuove = {n: [r for r in t.split("\n") if r.strip()] for n, t in file.items()}

perse, doppie = [], []
for n, riga in enumerate(C.R[1:], 1):
    if not riga.strip() or riga == "---":
        continue
    volte = sum(rr.count(riga) for rr in righe_nuove.values())
    (perse if volte == 0 else doppie if volte > 1 else []).append(n)
controlla(not perse, f"1 · nessuna riga di prima è persa (perse: {perse})")
controlla(not doppie, f"1 · nessuna riga di prima è in due posti (doppie: {doppie})")

vecchie = {r for r in C.R[1:] if r.strip()}
in_piu = [r for rr in righe_nuove.values() for r in rr if r not in vecchie]
non_dichiarate = [r for r in in_piu if r not in C.NUOVE and not r.startswith(("quando: ", "# ", "## "))]
controlla(not non_dichiarate, f"2 · righe in più solo dichiarate ({len(in_piu)} in più, non dichiarate: "
          f"{[r[:50] for r in non_dichiarate]})")
controlla(all(r in in_piu for r in C.NUOVE), "2 · tutte le righe nuove dichiarate ci sono")

cuore = file["SKILL.md"]
controlla(len(cuore) <= TETTO_CUORE, f"3 · cuore {len(cuore)} caratteri (tetto {TETTO_CUORE}; prima {len(C.testo)})")
titoli = [r for r in cuore.split("\n") if r.startswith("## ")]
mancano = [c for c in CITATI if not any(t.startswith("## " + c) for t in titoli)]
controlla(not mancano, f"4 · i {len(CITATI)} titoli citati fuori ci sono (mancano: {mancano})")

citati = set(re.findall(r"fogli/([a-z-]+)\.md", cuore)) | set(re.findall(r"kit\.py foglio ([a-z-]+)", cuore))
citati.discard("nome")
controlla(all("fogli/" + c + ".md" in file for c in citati), f"5 · i fogli citati nel cuore esistono ({sorted(citati)})")
quando = {n: t.split("\n")[0] for n, t in file.items() if n != "SKILL.md"}
controlla(all(q.startswith("quando: ") and set(q[8:].split()) <= MOMENTI for q in quando.values()),
          "5 · ogni foglio inizia con «quando:» e un momento che esiste")
controlla(set(citati) == {n[6:-3] for n in quando}, "5 · nessun foglio orfano (ognuno è citato nel cuore)")
for m in sorted(MOMENTI):
    peso = sum(len(file[n]) for n, q in quando.items() if m in q[8:].split())
    controlla(0 < peso <= TETTO_USCITA, f"6 · momento «{m}»: {peso} caratteri di fogli")

print("TUTTO VERDE" if not errori else f"ROSSO: {errori}")
sys.exit(1 if errori else 0)
