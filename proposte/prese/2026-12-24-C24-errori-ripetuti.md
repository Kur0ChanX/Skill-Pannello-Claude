# C24-zx · L'avviso «errori che si ripetono» dice il motivo e tace sulle cause già tolte (Kit 130)

**Patch**: `2026-12-24-C24-errori-ripetuti.patch` (`spreco-token.py` e la sua prova; non tocca la guardia; si mette sopra il 129).

**Cosa non andava** (contato sul registro della chat e sui totali dei consumi, 17-24/12):
- dal 21/12 la piattaforma scrive «command hook 15» al posto del nome del file: 23 fermate del modo «da solo» erano finite sotto il nome nudo «Stop», senza motivo;
- lo stesso motivo era diviso in più voci, perché il numero dell'hook cambia da un kit all'altro (7 e 8; 16, 17 e 18);
- segnalava per una settimana anche cause già tolte: «Segno delle domande nel titolo» non ferma più dal 21/12, «Cose rimaste indietro» dal 23/12.

**Cosa fa adesso**: numero e prime parole del motivo; una voce per motivo; la data dell'ultima fermata; muto se l'ultima è di 3 giorni prima di ieri o più vecchia.

**Prove**: rossa con l'hook di prima, verde dopo; 5 guasti finti, 5 visti; verdi anche registro, kit-pulito, copia-pubblico, avvio-check. Provato sui numeri veri copiati a parte: domattina spariscono i motivi già tolti.
**Non coperto**: le 23 fermate già scritte come «Stop» restano senza motivo finché escono dai 7 giorni.

**Le altre fermate, senza cambi**: «domanda per ultima» (8 volte) ferma dalle 11:02 del 24/12; ponte del riassunto oltre i 30 secondi, mai più dalle 09:37 del 24/12 (adesso 1-2 secondi); «file non salvati» è il controllo della piattaforma e ferma a ragione (codice ancora in prova), 2 volte dal 22/12.
