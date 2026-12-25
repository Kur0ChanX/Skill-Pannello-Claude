# C24-y · Due difetti veri trovati coi guasti messi apposta

1. **Un avvio rotto non lasciava traccia.** `avvio-check.py` e `soglia-riassunto.py` scrivevano il guasto con `__file__`, che da Python 3.13 in quel momento non c'è più: la riga si perdeva zitta. Ora il nome si prende all'inizio. Prova: `tools/test-controlli-rotti.py` li rompe davvero (prima guardava solo il testo).
2. **Una prova muta contava verde.** `tutte-le-prove.py` ora dà rossa, nella casa del kit, una prova che esce 0 senza stampare niente; in un progetto è un avviso, così non ferma nessuno. Prova: `tools/test-tutte-le-prove.py`.

Tutte e due rosse col guasto rimesso, verdi da sane (24/12, Python 3.13.18). Provato solo in questo contenitore.

File: `.claude/hooks/avvio-check.py`, `.claude/hooks/soglia-riassunto.py`, `tools/tutte-le-prove.py`, `tools/test-controlli-rotti.py`, `tools/test-tutte-le-prove.py`.
