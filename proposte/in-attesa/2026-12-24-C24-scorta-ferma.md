# C24-g · Falso «SCORTA FERMA» da due scorte insieme (rossa: hook)

Patch: `2026-12-24-C24-scorta-ferma.patch` (entra sulla punta; tocca solo `.claude/hooks/scorta.py` e `tools/test-scorta.py`). Storia: dati di RVC `archivio/C24/rapporti/25-da-rvc-scorta-ferma-aperte.md`, brief `45-…`, rapporto e verifica `46-scorta-ferma-rapporto.md`.

## Cosa corregge
Due salvataggi della stessa sessione partiti a pochi secondi leggevano lo stesso genitore; la seconda spinta, rifiutata, veniva presa per un altro contenitore: avviso «SCORTA FERMA» a ogni messaggio, mai più spento (in RVC 5 volte dal 21/12).
- **a · turno**: chi crea la scorta prende un lucchetto (`.git/scorta-turno.lucchetto`) dal genitore letto fino al lancio dell'invio; chi arriva aspetta al massimo un terzo del limite del suo evento (3 · 20 · 20 s), poi esce muto. Se il file del lucchetto non si apre, si salva lo stesso.
- **b · gemella**: spinta rifiutata e l'altro commit ha lo STESSO albero → un commit sopra tutti e due e una nuova spinta. Alberi diversi → resta «ferma», come oggi.
- **c · segno acceso**: si spegne solo se è provato che non c'è niente da perdere (quella punta è ancora l'ultima nota di GitHub e sta in una nostra scorta, o ha lo stesso albero).

## Prove
- `test-scorta.py`: da 132 a 149 controlli; 12 rossi col codice di prima. Spento un pezzo per volta: senza a 4 rosse, senza b 2, senza c 4 (dell'esecutore).
- Rifatte da me in una copia: le 13 `tools/test-*.py` che nominano `scorta.py`, 13 verdi su 13 sulla versione finale (col mio ritocco).
- Giro completo in una copia con tutte e otto le proposte insieme (24/12 07:04-07:14): «113 prove · 113 verdi · 0 rosse · 592 s (4 alla volta)», uscita 0.

## Non provato
GitHub vero e i dati veri di RVC (là il segno si spegne solo se il contenitore ha ancora in locale la sua scorta gemella); l'hook fermato dal suo limite mentre tiene il lucchetto; due contenitori veri; sistemi senza `fcntl`.

## Limiti che restano
- La corsa vera non riproduce il difetto (0 su 60): la prova lo fa uscire rallentando il commit di 2 s.
- Chi non ottiene il turno entro l'attesa esce muto: l'ultimo messaggio parte con la scorta dopo.
