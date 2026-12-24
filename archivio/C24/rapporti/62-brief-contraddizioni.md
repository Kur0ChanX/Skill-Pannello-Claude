# C24-y · Incarico: le contraddizioni dentro il kit

A cosa serve: il kit sta per uscire e va da solo in ogni progetto. Mario (24/12 11:10): «chissà quante cose non ti sei accorto che rovinano il kit o creano problemi e conflitti». Un altro analista ha già cercato le frasi VECCHIE (`60-frasi-vecchie-rapporto.md`, 25, già corrette in questa copia): qui si cercano i CONFLITTI fra cose che si credono tutte valide.

Dove: la copia `w-contro` nella scratchpad (clone del pacchetto che esce). Solo lettura: niente correzioni, niente commit, niente giro completo delle prove. Un singolo programma si può lanciare solo dentro la copia, mai sul repo vero.
Cosa viaggia: `casa/elenco.txt`. Il resto non conta.

Cercare, in quest'ordine:
1. **Un controllo ferma ciò che un altro testo ordina.** Per ogni hook di `.claude/hooks/` che blocca o rimanda indietro (uscita 2, `decision: block`, `permissionDecision: deny`): la frase che stampa e la condizione vera nel codice. C'è una regola, una skill o un altro hook che chiede proprio la cosa bloccata? Prova coi testi veri: prendere il comando o la frase che la skill dice di scrivere e passarla all'hook dentro la copia.
2. **Due hook dello stesso momento (Stop, PreToolUse, SessionStart) che chiedono cose opposte** sullo stesso caso, o che si rimandano a vicenda senza fine.
3. **Due testi che dicono cose diverse** sullo stesso punto (REGOLE, skill, `moduli/`, `casa/modelli/`, testi stampati da hook e strumenti): numeri, posti, chi fa cosa, ordine dei passi, chi decide.
4. **Regole impossibili in un progetto normale**: chiedono un file, uno strumento, un aiutante o un permesso che il kit non porta, senza dire cosa fare se manca.
5. **Regole in conflitto con le Preferenze** (`docs/kit-progetto/PREFERENZE-CHAT.txt`).

Un esito vale solo con la prova: `file:riga` delle due parti, le due frasi, il caso concreto in cui si scontrano, e per i punti 1 e 2 l'uscita vera dell'hook. Senza prova va in «Dubbi», una riga l'uno. Se una cosa sembra un conflitto ma una riga dice già chi vince, non si segnala.
Gravità: ALTO = ferma il lavoro, fa perdere qualcosa o fa fare la cosa sbagliata · MEDIO = confonde · BASSO = stona.

Consegna: `w-contro-esito/RAPPORTO.md` nella scratchpad, scritto a pezzi mentre si lavora; tabella con gravità, due parti, caso, prova, correzione proposta (la più piccola, meglio togliere che aggiungere). In chat tornano solo il conto per gravità e i casi ALTI, una riga l'uno. Dire anche cosa NON è stato guardato.
Il repo è pubblico: niente nomi di persone, indirizzi, chiavi.
