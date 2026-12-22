# C20 · Domanda a richiesta («B400» e la chat rifà la domanda) · in attesa del sì di Mario (B425)
Mario 22/12 20:49: «Teniamo solo se scrivo il numero della domanda, ad esempio B400 e passa, lei mi rifà la domanda».
Come: `da-solo.py prompt` chiama `domanda-codice.py`; messaggio col solo codice → il testo intero (scheda in `docs/domande/` o registro della chat) e le foto arrivano alla chat, che li copia. Se non si trova, la chat lo cerca.
Scartato: rimetterla senza motore (`decision: block`). Dal telefono (foto di Mario 22/12 21:08) il testo è tagliato prima delle scelte, con gli asterischi, il riquadro «Un plugin o un hook ha bloccato questo messaggio» e il tasto «Riprova».
Prova: `tools/test-domanda-codice.py`, `test-da-solo.py`, `test-richieste.py` verdi. Resta il giro intero, dopo il sì.
File: .claude/hooks/da-solo.py · .claude/hooks/domanda-codice.py · tools/test-domanda-codice.py · tools/richieste.py · casa/elenco.txt
