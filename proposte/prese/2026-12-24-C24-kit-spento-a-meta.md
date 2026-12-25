# C24-zw · Se il computer nel cloud si spegne a metà installazione, il kit si riprova invece di fermarsi

**Cosa è successo** (RVC, 24/12): il Kit 128 ha cominciato a installarsi a fine turno (18:36); la chat è rimasta ferma e il contenitore è stato riavviato (18:55) con 45 file cambiati e non salvati. Al turno dopo l'hook ha rimesso bene il Kit 127, ma ha scritto in `docs/kit-progetto/ESITO-KIT.txt` «annullato: prove rosse (lavoro interrotto a metà)»: quella riga, salvata su GitHub, ferma il 128 in tutto il progetto fino al kit dopo. Nessuna prova era rossa.

**Causa**: `interrotto()` di `kit-aggiorna.py` trattava lo spegnimento come un kit guasto; il tempo finito (computer lento) era già trattato bene, con tre volte.

**Correzione**:
1. Lavoro morto a metà: rimette i file di prima, nessuna riga che ferma il kit, nessun tentativo contato, e riprova subito (non dopo 2 ore). Alla terza volta si ferma e lo dice.
2. La riga in `ESITO-KIT.txt` dice «prove rosse» solo se una prova è rossa; sennò «lavoro interrotto 3 volte», «tempo: …», «errore dell'hook …».

**Prove**: con le sole prove nuove sul codice di prima `test-kit-aggiorna.py` 5 rosse; con la patch 73 su 73, `test-installa-kit.py` 84 su 84, e verdi le altre 10 prove che nominano i file toccati.

**Resta**: fra lo spegnimento e la fine del turno dopo la chat lavora con metà dei file del kit nuovo (se li salva, l'hook li toglie anche dal commit: caso 11c). Non provato con uno spegnimento vero.

File: `.claude/hooks/kit-aggiorna.py`, `tools/installa-kit.py`, `docs/kit-progetto/LEGGIMI-AGGIORNA.md`, `tools/test-kit-aggiorna.py`.

**Aggiunta delle 19:56** (`…-kit-spento-scene.patch`): il giro completo ha trovato 2 scene di `test-giro-arrivo.py` ancora scritte sul comportamento di prima («morto a metà → kit tolto»). Ora: morto a metà → al turno dopo il kit entra intero; morto tre volte di fila → torna quello di prima e ci si ferma. In più un guasto finto nuovo. Non l'avevo provata insieme alla patch: le «altre 10 prove che nominano i file toccati» non comprendevano le scene del giro.
