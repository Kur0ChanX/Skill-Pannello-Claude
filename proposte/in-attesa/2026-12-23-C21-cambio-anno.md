# C21 · Il cambio d'anno e la lista «⚠️ Aspettano te»

- **Successo:** i giorni sono scritti «gg/mm», senza anno. Dal 1° gennaio `avvio-check.py --aspettano` metteva le domande di dicembre DOPO quelle di gennaio, e «📣 Da ripetere oggi» sceglieva quella sbagliata. Trovato il 23/12 cercando i programmi che leggono le date, prima che capitasse.
- **Correzione:** una funzione sola, `giorno_scritto`, dà alla riga l'anno giusto (se cadrebbe nel futuro è dell'anno prima). La usano la lista, il promemoria del giorno e `--tutte`, che prima aveva la sua copia dello stesso conto.
- **Prova:** `tools/test-cambio-anno.py` (nuova): 3 rosse col codice di prima (ordine, promemoria, giorno impossibile), tutte verdi dopo; `tools/test-avvio-check.py` verde.
- **Scadenza:** deve arrivare nei progetti prima del 31/12.
- **File:** `.claude/hooks/avvio-check.py`, `tools/test-cambio-anno.py`, `casa/elenco.txt`. Correzione intera nel file `.patch` accanto.
