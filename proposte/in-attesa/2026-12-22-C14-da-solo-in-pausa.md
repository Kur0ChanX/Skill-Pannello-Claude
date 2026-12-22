# Proposta C14 · la scritta «Modo da solo CHIUSO (FERMA)» quando il modo è solo in pausa
Stato: ROSSA (hook del kit), aspetta il sì di Mario. Patch pronta accanto (`.patch`, si applica con `git apply`).
- Difetto: in pausa per una domanda aperta la riga diceva «CHIUSO (FERMA)», motivo preso da un «ferma» vecchio.
- Dopo: «IN PAUSA: aspetta la risposta di Mario»; a modo scaduto il motivo è «tetto o scadenza», non più il «ferma» vecchio. Il comportamento non cambia.
- Prova (22/12): `tools/test-da-solo.py` rossa prima (2 casi nuovi su 3), tutta verde dopo.
