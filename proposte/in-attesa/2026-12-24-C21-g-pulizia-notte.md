# C21-g · La pulizia notturna non perde messaggi né domande (rossa: strumenti e workflow)

Patch: `2026-12-24-C21-g-pulizia-notte.patch`, sopra il pacchetto del Kit 127 (`archivio/C24/rapporti/63-pacchetto-127.patch`). File: `tools/pulisci-scorte.py`, `tools/archivio-messaggi.py`, `.github/workflows/pulisci-scorte.yml` e il suo modello, `tools/test-giro-rami.py`. Aspetta il sì di Mario (B460).

## Difetti (momento 19 del giro di notte, 24/12: 3 scene rosse su 15)
- **1** · un messaggio arrivato fra lo sguardo e la cancellazione spariva da GitHub col ramo: la cancellazione andava per nome.
- **2** · un programma che cade (`programma | tee`) lasciava la notte verde: GitHub guardava solo `tee`.
- **3** · della risposta «1» il robot copiava «1» senza la domanda, che sta solo nell'archivio della scorta, poi toglieva la scorta.

## Correzione
- **1** · un gancio `pre-push` di git confronta il commit di adesso con quello guardato: diverso = il ramo resta e l'uscita lo dice. Da lì in poi è GitHub a rifiutare. Nessuna forzatura.
- **2** · `shell: bash` per tutti i passi.
- **3** · la voce entra nell'archivio con la sua domanda; una voce già lì senza domanda la riceve.

## Prova
Le 15 scene di `tools/test-giro-rami.py` verdi senza eccezioni (prima 3 rosse), più 19 guasti finti tutti visti; `test-pulisci-scorte`, `test-archivio-messaggi`, `test-kit-uguale`, `test-kit-pulito` verdi. Non provato: GitHub vero. Dopo l'uscita: copia del workflow su `main`.
