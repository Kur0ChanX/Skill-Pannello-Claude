# Giro del passato (C16, Mario 22/12: «almeno una volta un bel giro in modo accurato di tutta l'app … le cose ancora da fare, le cose lasciate a metà, le cose che aspettano a me»)

Una volta per progetto, alla prima installazione del piano di lavoro (lo ricorda l'avvio finché non è fatto), o quando Mario lo chiede. Serve a riempire il piano: senza, il registro conosce solo i messaggi di oggi.

**Prima**: chiudo il lavoro iniziato. Guardo i limiti: stretti → faccio le carte, l'app un pezzo alla volta. A Mario una riga: cosa parte e il costo stimato (misura del 22/12 nella casa del kit, solo carte: 133 voci grezze, 155 mila token di un aiutante leggero, 3 minuti; l'app costa di più: lo misuro sulla prima schermata e lo dico). Progetto nuovo, senza passato: segno le due parti con «progetto nuovo» e basta.

## 1 · Le carte (aiutante `cercatore`, sola lettura, un file nella scratchpad)
Fonti, tutte: `docs/DA-FARE.md` · passi «- [ ]» di `docs/lavori-in-corso/` · domande e «Aspetta Mario» senza risposta · `proposte/` · novità e versioni pubblicate (cosa dicono «fatto») · `archivio/messaggi-mario/` dall'inizio (un aiutante per mese, se sono più di 300 messaggi) · nel codice: `TODO`, prove saltate, funzioni spente, testi «in arrivo» · rami con lavoro mai unito e PR aperte.
Per ogni voce: cosa (parole di Mario) · fonte `file:riga` · messaggio da cui nasce (`GG/MM HH:MM`; «non trovato» dopo 2 tentativi, mai inventato) · chi si muove · stato: mai iniziata, a metà (cosa c'è già), aspetta Mario (quale domanda), superata (da cosa).

## 2 · L'app (dati FINTI: mai il sito vero né dati di clienti)
1. Elenco di schermate, funzioni e ruoli preso dal codice (percorsi e menù), non a memoria: è la lista da spuntare.
2. Ogni schermata con ogni ruolo, a misura di telefono, coi percorsi di prova che il progetto ha già (o `run`): ogni tasto fa quello che dice? annulla, lista vuota, senza rete, errori nascosti.
3. Esito per funzione: va · a metà (cosa manca) · rotta · non c'è (Mario l'ha chiesta e nell'app non si vede). Foto solo di ciò che non va.
4. Confronto coi «fatto» delle carte: una cosa detta fatta che nell'app non c'è vale più di tutte (`p1`).
App grande: un gruppo di schermate per turno, segnando dove sono arrivato nel file del lavoro.

## 3 · Il piano
- Una riga per RICHIESTA di Mario, non per passo di un piano: i passi restano nella voce di `docs/DA-FARE.md`. Stessa richiesta in più messaggi → `unita`. Piani superati e doppioni via (qui 133 voci → 18 richieste aperte).
- Scrivo tutto con `python3 -I tools/richieste.py righe`; la voce di Da fare porta «📋 GG/MM HH:MM» e solo cosa manca. Proposta mia o di un'altra chat (nessun messaggio di Mario) → domanda in «Aspetta Mario».
- Niente si toglie da solo: ciò che mi pare superato senza una prova va nella tabella, e sceglie Mario coi numeri.
- Fatto: `python3 -I tools/richieste.py giro carte "<voci viste>"` e `… giro app "<schermate viste>"` (app che non c'è: «nessuna app»).

## 4 · A Mario
Una tabella: quante a metà, mai iniziate, rotte, in attesa di lui, e quelle che toglierei (numerate); poi il «📋 Piano di lavoro» intero. Comincio dalla prima riga senza aspettare, salvo le 🛑.
- **Finito il giro si parte**: le voci scritte da questa chat sono il suo lavoro, e la chat le fa da sola in ordine (skill `domande` «Piano di lavoro», «Va avanti da solo»). A Mario una riga: quante voci, quale comincia adesso, quali aspettano lui.
