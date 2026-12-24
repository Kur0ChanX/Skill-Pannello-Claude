# 82 · Brief per l'aiutante: i guasti sfuggiti sono buchi veri? (C24-y) · 24/12

Sei un aiutante della chat «Casa del Kit» (analista). Serve un giudizio, con le prove.

## A cosa serve
Mario ha chiesto perché i controlli del kit non si accorgono dei guasti. Un aiutante ha messo 239 guasti in 38 programmi mai misurati: 196 visti dalle prove, 43 sfuggiti (`archivio/C24/rapporti/81-guasti-2-misura.md`, sezione «Guasti sfuggiti»; righe intere in `81-guasti-2-esiti.jsonl`). In più 3 sfuggiti vecchi di `.claude/hooks/avvio-check.py` (righe 166, 702, 724 di allora: `/tmp/claude-0/s/221577547265/scratchpad/esiti/b5-1.jsonl` … `b5-4.jsonl`, righe con `"visto": null`). Devo sapere quali sono buchi veri.

## Passo 1 · meccanico: un'altra prova li vede?
Per ogni guasto sfuggito rimettilo e lancia TUTTE le prove del kit che nominano quel programma (`grep -l <nome del programma> tools/test-*.py`; l'elenco è già nella sezione «In più» del rapporto 81). Strumenti pronti in `/tmp/claude-0/s/221577547265/scratchpad/guasti-2/` (`guasti.py`, `mirati.py`, `chiuso.py`: l'uso è in testa a ogni file) e copie del repo già fatte lì (`copia1`, `copia2`, `copia3`): usale, NON fare altri cloni (il disco è all'86 %). Prima controlla che ogni copia sia pulita (`git status --short` vuoto) e alla fine lasciala pulita. Al massimo 3 misure insieme. Per `cerca-regola.py` è già fatto (li vede `test-nuova-regola`).

## Passo 2 · giudizio su quelli che restano sfuggiti
Leggi il codice attorno alla riga (nel repo vero, sola lettura) e metti UNA etichetta:
- «senza danno»: il guasto non cambia niente che una persona o un altro programma possa vedere (testo di una stampa di servizio, ramo che non si può raggiungere, doppia difesa). Il perché in al massimo 15 parole.
- «buco vero»: il guasto cambia qualcosa che conta (un blocco che non blocca, un avviso che non esce o esce a torto, un file scritto sbagliato, un'uscita sbagliata) e nessuna prova se ne accorge. Scrivi: cosa succederebbe alla chat o a Mario (una frase) e il caso di prova che manca (quale file di prova, quale scena, cosa deve uscire: al massimo 2 righe).
- «dubbio»: non si capisce senza un esperimento: di' quale.
Sii severo nei due sensi: non chiamare «senza danno» ciò che non hai capito, e non chiamare «buco vero» una stampa che nessuno legge. Per ogni «buco vero» di' anche quanto è grave: 🔴 (una difesa del kit non funziona più: guardia, cancello al push, chiavi, scorta, avvio) o 🟡 (un avviso o un conto sbagliato).

## Regole
- Nel repo vero (`/home/user/Skill-Pannello-Claude`) si legge soltanto: niente commit, push, modifiche, hook lanciati a mano, giro completo (`tools/tutte-le-prove.py`). Niente comandi vietati (`docs/kit-progetto/REGOLE.md`, «Divieti»). Niente rete. NON scrivere prove nuove: prima il giudizio.
- Non cercare file in tutta la scratchpad con `**` o con `find` senza limite di profondità. Comandi lunghi con `timeout` e in sottofondo; un comando tuo che supera il suo tempo lo fermi subito. Mai `rev` su testo con emoji o accenti.
- Tetto: 45 minuti di orologio. Se non basta, fermati e di' cosa manca.

## Cosa mi torni
- File `/tmp/claude-0/s/221577547265/scratchpad/guasti-2/giudizio.md`: una tabella con TUTTI i 46 guasti (programma, riga, tipo, «visto da <prova>» / «senza danno» / «buco vero 🔴 o 🟡» / «dubbio», il perché) e sotto, per ogni buco vero, il caso di prova che manca.
- File `guasti-2/giudizio.jsonl` con le stesse righe.
- Messaggio finale, al massimo 25 righe: i conti (visti da un'altra prova, senza danno, buchi veri 🔴 e 🟡, dubbi), i buchi 🔴 uno per riga, cosa non hai fatto. Dove non sei sicuro: «non provato».
