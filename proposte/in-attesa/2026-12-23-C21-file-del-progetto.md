# C21 · Il kit non si annulla per un file del progetto (E99)

**Cosa è successo** (RVC, 23/12/2026 11:38): il Kit 124 si è annullato da solo. Una prova nuova (B440, il nome della pagina) cercava il nome vecchio in TUTTI i file di `tools/`, skill e hook, anche in quelli solo di RVC. Rifatto qui con un file finto; RVC conferma 5 file suoi col nome vecchio. Il computer carico non c'entra: sotto carico la prova qui è verde.
**Quanto è largo**: altre 3 prove hanno lo stesso difetto (hook non collegato, funzione doppia, skill che non inizia con «Usala»): un file così in un progetto qualsiasi avrebbe annullato il kit.
**Correzione**: 1 · le 4 prove nei progetti guardano solo i file del kit (`INSTALLATO.txt`); nella casa ancora tutto. 2 · quando il kit si annulla, l'avviso dice la riga rossa e tiene il resto in `.git/kit-aggiorna/rosse.txt` (idea di RVC). 3 · difesa: `test-prove-nel-finto.py` lancia il kit in un progetto che ha anche file suoi e il testo vecchio appena tolto dal kit.
**Prove**: col progetto finto «abitato» 4 rosse prima, 0 dopo; `test-kit-aggiorna.py` 44 e più; nella casa `test-hook-vivi.py` 251 come prima. Si applica da sola e sopra le altre cinque.

File: `tools/test-avvio-check.py`, `test-hook-vivi.py`, `test-kit-check.py`, `test-skill-intestazioni.py`, `test-prove-nel-finto.py`, `test-kit-aggiorna.py`, `.claude/hooks/kit-aggiorna.py`.
