# Kit 144: numeri mai doppi con la D, tre domande chiare, meno lavoro di servizio (C25-c)

Chiesto da Mario il 28/12 alle 14:08 («deve sempre automigliorarsi senza conflitti o problemi stando attento a token») alle 14:10 («aggiungerei 3 domande … sempre con le risposte 1 2 3 4») e alle 15:51 («metterei la D e poi metterei sempre i numeri diversi … mi devo ricordare solo del numero, non anche del progetto … Correggiamo i numeri doppi»). Provato in una copia, non nel ramo. Pezzi: `archivio/C25/kit-144.patch`.

## Cosa cambia
1. **Fino a tre domande per messaggio, ognuna con 1, 2, 3 e 4.** Intere le nuove, le altre in una riga con le scelte; sotto c'è scritto come si risponde («521 1»). Toglie il conflitto fra REGOLE («una sola») e Preferenze v51 («al massimo 3»).
2. **Giro corto delle prove**, solo nella Casa del Kit, quando dall'ultimo giro intero verde sono cambiate solo le carte del lavoro: 6 prove (quelle che le aprono, misurate) invece di 119. Un programma cambiato, un giro rosso, un altro progetto o il robot di GitHub vogliono sempre il giro intero.
3. **Conto del lavoro di servizio** nella pagella: quante chiamate su 100 servono solo a tenere in ordine. È una stima per eccesso: il 28/12 erano 43.
4. **`aggiorna` rinfresca anche il guscio** (segnalato da RVC, `2026-12-28-C26-guscio-e-riserva-vecchi.md`).

5. **La D e un numero solo in tutti i progetti**: D + la cifra del progetto (il posto della forma del suo colore: cerchi 1, quadrati 2, cuori 3, stelle 4, libri 5, frutta 6, animali 7) + il suo conto. La Casa del Kit è 5 (D5521), RVC è 1 (D1520).
   - Le domande **aperte** coi numeri di prima cambiano da sole alla prima domanda nuova (B506 → D5506), dappertutto; il programma dice quali.
   - Una domanda **chiusa** resta scritta com'era, ma si trova con tutti e due i nomi: «D5400» trova la vecchia B400.
   - Mario scrive «5506 1», «D5506 1» o, nella chat del progetto, «506 1»: è la stessa.
   - Un progetto senza la forma scritta in `.claude/progetto.json` tiene i numeri di prima e la chat riceve l'avviso di scriverla.

## Scartato, col perché
- Un contatore in comune fra i progetti: gli account sono diversi e non si vedono; ogni progetto usa solo le sue cose.
- Il nome del progetto davanti («CASA 521»): Mario vuole ricordare solo il numero.
- La cifra del progetto in fondo: numeri lunghi già dopo poche settimane.
- Un comando solo che salva tutto: un commit dentro uno script salta i controlli che guardano i comandi. Raggrupparli in una chiamata fa già lo stesso.
- Avviso «riserva vecchia»: sarebbe un controllo in più.

## Da sapere
- Pagina «Stato Avanzamento Progetti»: legge una lettera e fino a 4 cifre (copia del 26/12, `archivio/C27/pagina/oggi.html` righe 699 e 702): D5521 va bene. Dopo 999 domande in un progetto il numero ha 5 cifre (D51000) e la pagina non lo mostra: da allargare prima, nel progetto Strumenti.
- L'ordine delle forme ora vale come numero: non si cambia più, le nuove vanno in fondo (lo tiene `test-titoli`).

## Prove
Le prove toccate (13 file, fra cui numero-scheda, domanda, aperte, domande-chiare, titolo-giallo, ponte-riassunto) sono verdi, e la rinumerazione è provata sulle cinque domande vere di oggi in una copia usa e getta. Giro intero con la D: NON finito, fermato due volte (42 prove finite su 119, nessuna rossa stampata) perché il codice cambiava. Le scene con la D non sono ancora provate.

## Aspetta Mario: B522
Il 28/12 la chat Stato Avanzamento Progetti ha riportato parole di Mario più nuove: una lettera per progetto (R RVC, RC Concierge, S SPA, P Pronti in Tavola). Tre strade nella domanda: lettera e numero unico (R1520), solo lettera (R520), solo D (D1520). Il pacchetto di adesso è la terza.

Dopo il sì: patch sul ramo, pagina «Il kit» rifatta e pubblicata, giro intero sul ramo, uscita.

Regole e programmi del kit: vuole il sì di Mario.
