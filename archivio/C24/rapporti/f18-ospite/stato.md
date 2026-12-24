# F18 · stato (24/12)
Fatto
- Patch `ospite.patch` (dal commit «base» della copia; fatta in `dopo/`, `copia/` è rimasta alla base): 13 file.
- Banco: `banco/banco.py` (ARRIVA, TRANSITO, CASA, CERCA). Rosso in `rosso.txt`, verde in `verde.txt`, ricerca in `banco/cerca.txt`.
- 8 punti + 1 trovato (test-tetti: CLAUDE.md oltre il tetto).
Non fatto
- La riga nel LEGGIMI-AGGIORNA.md; le voci di docs/ERRORI.md.
- Le cartelle del banco (`banco/banco-*`, `banco/finto-*`) restano: toglierle in blocco da uno script è stato negato dal controllo automatico, e la regola del progetto lo vieta.
Non provato
- test-prove-nel-finto.py intero (lancia 3 prove alla volta): provata solo la parte nuova con `banco/finto.py`.
- Difetti in .claude/settings.json; un progetto vero; una chat vera; il giro completo.
