# C17 · La pagina che accende il kit in un progetto non lo lascia più a metà

**Cosa è successo** (video di Mario, 23/12/2026 09:28, chat SPA). Detto sì al kit, il progetto è rimasto a metà: 53 file aspettavano un secondo sì. L'installazione è tutto o niente, quindi il controllo vecchio `handoff-check.py` ha continuato a comandare: avviso «Soglia 250k», chat chiusa, chat nuova. Tre chat in 22 minuti, e il lavoro chiesto da Mario non è partito.

**La correzione** (`docs/kit-progetto/PRIMO-MESSAGGIO.md`):
1. una domanda sola all'inizio, che nomina anche i file di guardia e permessi: niente secondo sì per quelli;
2. la domanda dice che la chat resta questa anche se scatta l'avviso vecchio;
3. il kit si fa di fila, senza letture grandi in mezzo; se Mario chiede altro si scrive subito e parte appena il kit è dentro;
4. forma e sigla ancora fra `< >`: si chiedono nella stessa domanda.

**La prova**: `tools/test-primo-messaggio.py`, rossa prima (5 controlli), verde dopo (8 su 8).
**Non provato**: una prima installazione vera con la pagina nuova; la prima sarà EdilCannas o Pronti in Tavola.

File: `docs/kit-progetto/PRIMO-MESSAGGIO.md`, `casa/elenco.txt`, `tools/test-primo-messaggio.py`.
