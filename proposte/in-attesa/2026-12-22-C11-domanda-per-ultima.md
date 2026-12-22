# La domanda per ultima, l'autoesame e «pubblica da solo»

Cosa è successo: con una domanda nel messaggio `da-solo.py` lasciava fermare la chat anche se nel piano c'era una voce da fare senza Mario (visto il 22/12 alle 19:51 nella Casa del Kit).

La correzione (`2026-12-22-C11-domanda-per-ultima.patch`):
- hook `da-solo.py`: con una voce libera la domanda, anche 🛑, non ferma; la chat mette la sveglia e la rifà quando il lavoro libero è finito.
- skill `domande`, riga «Da solo»: cosa è una domanda importante, autoesame sulle scelte piccole, «pubblica da solo» uguale.

La prova: `tools/test-da-solo.py`, rossa senza la correzione, tutta verde con la correzione. Due casi vecchi cambiano senso (domanda con una voce libera: prima «sta fermo», ora «prima il lavoro»).
