# ynoy
Il pannello «Sessioni» non c'è più (Mario 25/12: «togliamo tutto il pannello plugin sessioni»).
Al suo posto c'è la pagina «Stato Avanzamento Progetti»: le domande, le risposte e la consegna alle chat.
- `ambiente/avvio.sh`: righe che lo script d'avvio degli ambienti lancia prima della chat (es. controllo del kit).
Lo script d'avvio degli ambienti cerca ancora `sessioni/` qui: non trovandola non copia niente, e non si ferma.
