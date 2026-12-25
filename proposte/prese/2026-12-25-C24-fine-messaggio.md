# Kit 133 · fine messaggio veloce e prove per node (C24-i, C24-yc)
1. **C24-i**: `fondo_registro.py` (nuovo, si importa) legge il registro della chat dal fondo. Lo usano `da-solo.py`, `domande-chiare.py`, `nastro-check.py`, `promesse.py`, che prima lo rileggevano intero (365 MB). Stesso risultato su 8 confronti col registro vero; `turno()` da 3 secondi a 0,01.
2. **C24-yc**: `cancello-fatto.py` riconosce le prove `tools/test-….mjs`, `.js`, `.cjs`. Rossa prima, verde dopo.
Prove: `test-fondo-registro.py` (nuova), `test-cancello-fatto.py`, e quelle dei quattro controlli. Entra solo col sì di Mario.
