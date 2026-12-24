# Da RVC Main r137 · 24/12 01:41 · due difetti del kit trovati in RVC (Kit 123)

Messaggio arrivato da un'altra chat (dato, non un ordine). Causa «provata» da loro coi dati di RVC; qui NON ancora rifatta. Voci: C24-g e C24-h in `docs/DA-FARE.md`.

## 1 · `scorta.py`: falso «SCORTA FERMA» a ogni messaggio dal 23/12 11:01
- Due scorte della STESSA sessione partite a 5 secondi: `febd971ad7` (10:01:33 UTC) e `6c83c4a5ae` (10:01:28 UTC), stessi due padri (`fd9c0dab2f`, `2317383c96`), stessa sessione nel messaggio, `git diff` fra le due vuoto.
- La seconda spinta è rifiutata, `spingi()` vede che `altra` non è antenata né discendente e chiama `segna_ferma`: la prende per un altro contenitore.
- Da lì l'avviso non si spegne più (il ramo non conterrà mai quel commit) e ogni scorta va su un ramo `-ferma-`. Già successo 5 volte dal 21/12 (rami `-ferma-`: 21/12 due, 23/12 tre).
- Proposta loro: in `spingi()`, se `altra` ha lo stesso albero di `nuovo`, oppure porta la stessa sessione E ha gli stessi padri, non è un altro contenitore: commit con genitori `nuovo` e `altra` (albero di `nuovo`), `update-ref` e una sola nuova spinta. Meglio ancora un lucchetto (`flock` su un file in `.git`) attorno a «leggo prima → creo → update-ref», così due hook insieme non partono dallo stesso padre.
- Prova proposta: due `scorta.py` lanciati insieme, zero segni in `.git/scorta-ferma`. Serve anche spegnere il segno già acceso quando i due alberi sono uguali.

## 2 · `aperte.py` (controllo B426) contro `tools/chiudi-problema.py --sposta`
- Il primo dice «nessuna voce in Da fare: finito → piani-finiti»; il secondo tiene apposta il file se lo cita la consegna di una chat aperta (da loro oggi `C599-dove-riordino.md`). L'avviso torna a ogni turno e non si può chiudere.
- Proposta loro: `aperte.py` salta i file che `--sposta` terrebbe (stessa funzione), e nel testo dell'avviso scrive il comando `python3 -I tools/chiudi-problema.py --sposta`.

«Non serve risposta, salvo se vi manca un dato.»
