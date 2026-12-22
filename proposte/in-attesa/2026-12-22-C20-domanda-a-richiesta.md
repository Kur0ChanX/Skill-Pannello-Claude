# C20 · Domanda a richiesta («B400» e la domanda torna in chat) · in attesa della prova dal telefono e del sì di Mario
Mario 22/12 20:49: «Teniamo solo se scrivo il numero della domanda, ad esempio B400 e passa, lei mi rifà la domanda».
Correzione: `da-solo.py prompt` chiama `domanda-codice.py`. Messaggio col solo codice → la domanda torna intera dalla scheda (`docs/domande/`) o dal registro della chat, senza motore. Con le foto, o se il testo non si trova → parte il motore con la nota giusta.
Prova: `tools/test-domanda-codice.py` verde; motore vero in un progetto finto: 0 chiamate, 0 $. Da vedere: se il telefono mostra il testo.
Manca, da fare solo se la prova riesce: nota-turno.py e titolo-giallo.py non devono consumare la nota né mettere il verde su questi messaggi; richieste.py non deve contarli come richieste; prova con la chat che sta lavorando.
