# C24 · Un numero doppio, o GitHub che non risponde, non ferma più le domande a Mario (Kit 130)

**Cosa è successo** (chat «Prova r2» di RVC, 25/12 00:37): `domanda.py` non scriveva più nessuna domanda, e a ogni tentativo prendeva un numero per niente.
**Causa** (letta nel codice e rifatta nella prova): `numero-scheda.py` dà il numero e, a parte, scrive un avviso («B346 è anche nel conto di un'altra chat», «senza rete»). `domanda.py` prendeva ogni avviso per un guasto.
**Correzione**: si ferma solo se il programma esce male o non dà un numero; l'avviso si legge e la domanda si scrive.
**Prove**: due scene nuove in `tools/test-domanda.py` (numero doppio, GitHub che non risponde): rossa prima, verde dopo (58 controlli).
**Non provato**: dal vivo in RVC.

Ordine: nona, dopo `aspettano-te-link`.
