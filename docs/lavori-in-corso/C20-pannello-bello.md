# C20 · Pannello Sessioni 0.12: ordinato per urgenza

**Parole di Mario (22/12 11:19, intere):** «Adesso io il pannello sessioni, quello che sta solo nel computer, io non lo vedo perché sono dal telefonino, però mi raccomando, fallo bello ordinato, chiaro, proprio deve essere una piccola opera d'arte, curata bene, non amatoriale, fallo proprio fatto bene, senza cose doppie, in base tutto alle priorità, che devo vedere a colpo d'occhio le cose in base alla priorità di urgenza, tutto chiaro, schematico, ripeto, super ordinato, fatto con cura e intelligenza.»

## Cosa non va oggi (letto dal codice, 0.11.2)
- Una chat può stare in 4 posti: «Errori», «Lavorano», «Da fare per te», «In cima» e poi «Tutte».
- L'urgenza è spezzata: gli errori sopra, chi lavora in mezzo, le domande sotto.
- 3 tasti su ogni riga, 5 filtri per tipo, un menu d'ordine e «Una alla volta»: molto rumore per scegliere un ordine che può essere uno solo.
- I numeri in alto contano TUTTE le chat del progetto (es. 214), non quelle che aspettano Mario.

## Specifica
1. **Testata**: «N cose ti aspettano», sotto «N è urgente · N chat lavorano». Zero: «Niente ti aspetta».
2. **Progetti**: pallino di colore, nome corto, numero = cose che aspettano Mario (non le chat).
3. **Adesso** (rosso): permessi, decisive 🛑, chat in errore o bloccate.
4. **Ti chiedono** (giallo): domande e passi a mano. Prima le chat ferme per Mario, poi le più vecchie. Da più di un giorno: tempo in giallo.
5. **Lavorano** (verde): una riga per chat, cosa fa, da quanto.
6. **Cassetti chiusi** in fondo, solo se non vuoti: Da provare, Più tardi, Fatte, Forse perse, Tutte le chat (dentro: ricerca, 📌 fissate, chiuse, catene).
7. **Una chat sta in un posto solo**, il più urgente che merita; più cose della stessa chat stanno nella stessa scheda.
8. **Clic sulla scheda** = si apre: testo intero, scelte, e solo lì i tasti «Apri la chat», «Fatto», «Più tardi».
9. La domanda di QUESTA chat resta in cima, com'è oggi, nella stessa forma.
10. Colori del tema dell'app, chiaro e scuro; niente emoji di stato: il colore e la posizione bastano, la scritta dice sempre lo stesso (mai solo il colore).
- **Spariscono** (coperti dall'ordine unico): filtri per tipo, menu «Ordine», «Una alla volta», «In cima».
- **Resta uguale sotto**: letture, memoria comune, postino, aggiornamento da solo. Cambia solo il disegno, più una funzione pura che divide in gruppi, con le sue prove.

## Prove da fare
- Prova rossa prima: la stessa chat con errore, domanda e lavoro in corso compare UNA volta. Ordine dei gruppi. Zero cose. 60 cose. Titolo lunghissimo. Senza rete.
- Foto dal codice vero (non dal disegno) prima di pubblicare; `tools/allineamenti.mjs`.

## Diario
- 22/12 11:22 · Disegno fatto con dati di esempio (`archivio/C20/`), allineamenti a posto a 430 px. Codice non ancora toccato.
