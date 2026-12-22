# Proposta C14 · `tools/domanda.py` segna come consigliata la scelta sbagliata
Stato: ROSSA (strumento del kit), aspetta il sì di Mario. Patch pronta accanto (`.patch`, si applica con `git apply`).
- Difetto (segnalato da Jona Main il 22/12, B38 e B40; riprodotto qui): con «← consiglio» accanto a una scelta che non è l'ultima, il programma legge il numero della scelta DOPO e scrive «(consiglio)» su quella, nella riga di «Aspetta Mario».
- Dopo: vale la scelta che ha la freccia; senza un consiglio chiaro si ferma e lo chiede.
- Prova (22/12): `tools/test-domanda.py` rossa prima, 42 controlli verdi dopo.
