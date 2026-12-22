# Pagella della settimana: nomi giusti e confronto al giorno (C19, G6)
**Cosa è successo.** (1) Il nome del controllo veniva dal numero nella lista di oggi: tolto un controllo il 21/12, 120 fermate su 155 avevano il nome di un altro. (2) La pagella confrontava i totali di due settimane anche se la prima copriva 1 giorno (chat nata il 18/12) e la seconda 4,4: «fermate 43 → 249, peggio» era falso. Al giorno: fermate 43 → 57,5, costo del rifare 10,40 → 10,90 $, aiutanti 203,50 → 60,10 $.
**La correzione.** `tools/registro.py`: il nome si cerca dal testo della fermata nel codice dei controlli, poi dal numero; ogni settimana scrive quanti giorni copre davvero e il confronto è al giorno; se non si sa, lo dice e non dà giudizi.
**La prova.** Rossa prima (G6 caso 1), dopo `test-registro.py` 112 e `test-pagella.py` 34 controlli verdi; sul registro vero i nomi coincidono con l'autopsia a mano (35, 33, 27, 20).
**Classe.** Rossa (R12, R9): aspetta il sì di Mario. Patch accanto.
