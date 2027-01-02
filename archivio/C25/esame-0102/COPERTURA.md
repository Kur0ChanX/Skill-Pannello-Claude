# Righe dei controlli che nessuna prova esegue (02/01/2027, copia del 150)
- Come: a ogni controllo una riga in testa che segna le righe eseguite (`segna.py`), poi il giro intero (118 prove, 991 s), poi `leggi.py`.
- Esito: 11.961 righe, 731 mai viste = almeno il 94 % eseguito. È un MINIMO: il contatore vede il controllo lanciato da solo, non quello chiamato da un altro (`aperte.py` da `da-solo.py`: provato, ma risulta scoperto).
- Lette quelle di guardia, scorta, da-solo, titolo-giallo, promesse, aperte, piano, cancello-fatto: quasi tutte uscite di sicurezza («se non si legge, passa»). Le altre: casi nuovi (punto 16 del 150). Le tre domande a GitHub della guardia, finte nelle prove, lanciate dal vero in sola lettura: rispondono giusto, e vuoto se la PR non c'è.
- Lette anche avvio-check, ponte-riassunto, kit-aggiorna, spreco-token: due pezzi delicati mai provati (unione dei salvataggi all'avvio; ritorno al kit di prima se l'hook si rompe a metà). Funzionano; ora hanno la prova, rossa se si guastano.
- NON lette una per una: i controlli con meno di 20 righe scoperte.
- Lezione: il caso «senza l'indice di git» era verde anche col codice guasto; l'ha detto solo il guasto finto. Una prova nuova si vede rossa prima di tenerla.
