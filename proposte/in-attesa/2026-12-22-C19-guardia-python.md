# La guardia scambia Python per un comando (C19, G8)
**Cosa è successo.** Il 22/12 alle 23:09 la guardia ha fermato un mio programma di sola misura: `defaultdict(set)`, Python scritto dentro il comando, le sembrava il comando `set` fra parentesi, che stampa tutte le variabili. 1 fermata falsa su 4 di quel tipo in 5 giorni (le altre 3 erano giuste). Poi altre 2 sul testo di una prova e di questo rapporto.
**La correzione.** `.claude/hooks/guardia.py` (e la copia `kit/hooks/guardia.py`): la parentesi attaccata a un nome non conta come inizio di un comando. `$(set)`, `(set)` e `(env)` restano vietati.
**La prova.** Rossa prima (1 su 270), dopo 270 su 270 e `test-kit-guardia.py` 28 controlli verdi.
**Cosa non copre.** Il testo di un documento scritto da Bash con un comando vietato fra virgolette resta fermato: si scrive con Write o Edit.
**Classe.** Rossa (codice della guardia): aspetta il sì di Mario, insieme a `2026-12-22-C19-pagella-giusta`.
