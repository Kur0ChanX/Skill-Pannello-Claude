# C21 · Il salvataggio automatico: chiavi mai su GitHub, e se non arriva la chat lo sa

**Cosa è successo** (trovato dal giro del kit, momento «salvataggio», 23/12/2026, 11 casi; nella storia di questo progetto non è uscita nessuna chiave):
1. La scorta fotografa anche i file mai salvati: un `.env` o una chiave lasciati nella cartella finivano su GitHub, anche in un progetto pubblico. Nessuno fermava nemmeno `git add -A` con dentro un file di chiavi.
2. Se GitHub rifiuta la scorta (file oltre 100 MB, chiave riconosciuta, accesso negato) la rifiuta sempre, e nessuno lo diceva.
3. Dopo il riassunto il ponte non mostrava la coda del file del lavoro se era scritto con `tools/lavoro.py`, lo strumento che il kit stesso chiede di usare.
4. Due scorte della stessa chat si scontravano sul file degli esiti (`docs/richieste/`): unione da finire a mano.

**Correzione**: 1 · i file di chiavi (dal nome o dal contenuto) e quelli oltre 95 MB restano fuori dalla scorta, la chat lo legge una volta; `guardia.py` ferma il commit e il push che li contengono. Un file voluto: `.claude/progetto.json` › `chiavi_ok`. 2 · avviso «SCORTA NON ARRIVA» col motivo, a ogni messaggio finché dura; la rete giù solo dopo 15 minuti. 3 · il ponte riconosce `lavoro.py riga` e `punto`. 4 · una riga in `.gitattributes` (unione riga per riga); `avvio-check.py` la chiede ai progetti che non ce l'hanno.
**Falsi allarmi**: 0 sui 1.095 file veri di questo progetto (i 2 con chiavi finte sono già nel ramo e non contano). Tempo in più: meno di un decimo di secondo.
**Prove**: `test-scorta-chiavi.py` nuova, 26; `test-ponte-riassunto.py` 4 casi nuovi; `test-giro-salvataggio.py` 19 nella copia, 4 guasti finti scoperti. Si applica sopra le altre sette.
**Non copre**: una chiave scritta in un file normale senza una forma conosciuta; una chiave già su GitHub (quella si cambia, non si toglie).

File: `.claude/hooks/scorta.py`, `guardia.py`, `ponte-riassunto.py`, `avvio-check.py`, `.gitattributes`, `casa/elenco.txt`, `tools/test-scorta-chiavi.py`, `tools/test-ponte-riassunto.py`, `tools/test-avvio-check.py`.
