# C24 · 02 · L'arrivo del Kit 125 nei progetti fermi al 123 e al 124
In una riga: da riempire
## (a) L'aggiornamento finisce verde o si annulla
## (b) I file del progetto toccati o «da unire»
## (c) La prima chat dopo l'arrivo
## Dubbi e ipotesi
(appunti grezzi, 23/12 16:35) Candidato rifatto in locale: Kit 125, impronta 4ef7e0b3 (copia-pubblico + prepara + puntatore, verde). E99 riprodotto: progetto col 123 vero e file suoi ← 124 vero = annullato, `test-avvio-check.py` fra le rosse.
124 → 125 primo giro: NON installato, `DA-UNIRE.txt` = `.claude/hooks/guardia.py · sì di Mario`.
PRIMA PROVA 123 (coi 5 file suoi) ← 125 dopo il sì: ANNULLATO, rosse: test-avvio-check.py (da capire)
123 → 125 dopo il sì, col computer occupato da altri lavori (carico 7 su 4 core): prove oltre 300 s → «lento 1 di 3», rimesso il 123. Da rifare col tetto più largo per avere il giudizio sulle prove.
Falso guasto MIO: la prima `bacheca.mjs` finta non rispondeva a `--titoli` → `test-avvio-check.py` rossa anche col 123.
17:05 · d123 (123 con i 5 file suoi, 125 installato a mano con installa-kit.py): 82 prove del kit su 82 verdi, in fila 579 s (due alla volta ≈ 290 s, tetto dell'hook 300 s). La più lenta: test-avvio-check.py 93 s, di cui 7 di processore.
I quattro aggiornamenti dal vivo col carico a 6-7: tutti «lento 1 di 3», rimessi com'erano.
17:15 · prima chat (strumenti/chat.py: avvio, 1° messaggio, Stop, 2° messaggio) prima e dopo il 125, coi file di scelta e senza: nessun blocco, nessun guasto. Righe nuove all'avvio: «.gitattributes: mancano 1 righe … docs/richieste/*.md merge=union»; senza ramo-di-lavoro.txt anche «ATTENZIONE ramo: manca .claude/ramo-di-lavoro.txt».
17:21 · col sì e tetto delle prove 500 s, 4 alla volta (--tetti): a123 e b124 INSTALLATI dal loro kit-aggiorna.py vero, prove verdi, un commit locale (53 e 47 file), 224 e 223 s.
GUASTO resto di E99: `.claude/progetto.json` con una difesa senza "blocca" → test-guardia.py rossa (123, 124 e 125) → il kit si annulla per un file solo del progetto. Riga: «difesa 1 (rilascio): senza esempi «blocca»».
