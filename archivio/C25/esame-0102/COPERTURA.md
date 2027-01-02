# Righe dei controlli che nessuna prova esegue (02/01/2027, copia del 150)
- Come: a ogni controllo una riga in testa che segna le righe eseguite (`segna.py`), poi il giro intero (118 prove, 991 s), poi `leggi.py`.
- Esito: 11.961 righe, 731 mai viste = almeno il 94 % eseguito. È un MINIMO: il contatore vede il controllo lanciato da solo, non quello chiamato da un altro (`aperte.py` da `da-solo.py`: provato, ma risulta scoperto).
- Lette quelle di guardia, scorta, da-solo, titolo-giallo, promesse, aperte, piano, cancello-fatto: quasi tutte uscite di sicurezza («se non si legge, passa»). Le altre: 4 casi nuovi (punto 16 del 150). Le tre domande a GitHub della guardia, finte nelle prove, lanciate dal vero in sola lettura: rispondono giusto, e vuoto se la PR non c'è.
- NON lette una per una: avvio-check (108), ponte-riassunto (85), kit-aggiorna (40), spreco-token (34) e i controlli sotto le 20 righe.
- Lezione: il caso «senza l'indice di git» era verde anche col codice guasto; l'ha detto solo il guasto finto. Una prova nuova si vede rossa prima di tenerla.
