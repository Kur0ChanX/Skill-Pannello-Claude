# C24 · Nella lista «⚠️ Aspettano te» si legge di nuovo la domanda (Kit 130)

**Cosa è successo**: foto di Mario, 24/12 19:03, chat di prova in RVC (`archivio/C24/prova-127/da-mario/28-dopo-il-riassunto-b.jpg`). Tre righe con solo il nome della chat, e la stessa chat scritta due volte. Erano domande diverse, ma non si leggeva quale.
**Causa**: ipotesi forte. Il kit scrive tutta la voce (chat, numero, domanda) DENTRO il link; nella foto al posto di quel testo c'è il titolo vivo della chat (pallino, «❓8»), che il programma non conosce: lo mette l'app.
**Correzione**: la domanda sta fuori dal link, il link resta sul nome della chat: «B38 · cosa succede quando disattivi una persona · Main r46». Le righe senza link (questa chat, altro account) restano com'erano. Skill `domande`: stesso modo per i link scritti a mano.
**Prove**: scritte prima del codice; **da lanciare** (`tools/test-avvio-check.py`: rossa col codice di prima, verde dopo).
**Non provato**: come si vede sul telefono di Mario.

Ordine: ottava, sopra `lettura-testo`.
