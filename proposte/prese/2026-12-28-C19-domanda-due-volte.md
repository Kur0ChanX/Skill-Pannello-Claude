# La stessa domanda arriva due volte quando restano file non salvati (C19-f)

## Cosa è successo
Riconto del 28/12 sul registro di Casa del Kit: 2 domande nuove, uscite due volte tutte e due.
- B517: intera alle 03:30, di nuovo con le scelte alle 03:32.
- B518: intera alle 03:56, di nuovo con le scelte alle 04:07.

## Causa (letta nel registro della chat)
A fine turno due controlli dicono il contrario:
- quello della PIATTAFORMA (`~/.claude/stop-hook-git-check.sh`, non è nostro): «There are uncommitted changes… If your last message asked the user a question, ask it again in full»;
- il nostro: «NON riscrivere il messaggio: Mario l'ha già letto».
Quello della piattaforma parla solo se ci sono file non salvati. Tutte e due le volte c'erano: il giro di prove era rosso, il cancello rifiutava il commit, e ho chiuso il turno lo stesso. `fine-turno.py` lo aveva scritto («lavoro non salvato: 32 file»), senza dire come uscirne.
Alla B518 c'è una seconda causa, mia: alle 03:56 l'ho scritta a mano, senza passare da `tools/domanda.py`, quindi senza numero. Il kit segna «già letta oggi» solo le domande col numero: preso il numero due minuti dopo, per lui era nuova, e alle 04:07 l'ha rimessa intera.

## Correzione proposta
Una regola c'era («mai chiudere con un commit non spedito»): manca la via d'uscita quando il cancello è chiuso.
1. `tools/fine-turno.py`: con una domanda e file non salvati, scrive anche i passi: copia delle modifiche in `archivio/<C>/` (`git diff --binary`), commit di quella e dei diari (non guardati dalle prove), poi `git stash` delle modifiche. L'albero è pulito, il lavoro è su GitHub, la piattaforma tace.
2. `tools/domanda.py`: se il testo della domanda è già nell'ultimo messaggio letto da Mario, dà il numero, la segna «già letta oggi» (`.git/domande-lette.json`) e lo dice: dopo esce solo la riga «🔁». La regola «prima `domanda.py`, poi il messaggio» resta.
Scartati: spegnere il controllo della piattaforma (non è nostro, e serve); commit con le prove rosse.

## Prova
- Rossa oggi: file guardato dalle prove modificato, giro rosso, `fine-turno.py --domanda B1` → dice solo «lavoro non salvato».
- Verde dopo: dà i passi; rifatti i passi, `stop-hook-git-check.sh` esce muto.

Strada provata il 28/12 in un repo finto col controllo vero della piattaforma: file non salvato → «ask it again in full»; copia salvata e `git stash` → muto; `git stash pop` → la modifica torna.

Rossa (codice del kit): aspetta il sì di Mario.

PRONTA dal 28/12 (C34), non applicata: `archivio/C34/3-domanda-due-volte.patch`, punti 1 e 2. Provata in una copia: le due prove nuove sono rosse sul codice di oggi e verdi con la correzione (68 controlli di `test-fine-turno.py`, 66 di `test-domanda.py`); i passi del punto 1, rifatti uno per uno in un repo finto, lasciano muta la piattaforma. Giro intero nella copia con le patch 1 e 3: 119 verdi su 119 (28/12 06:10).

Giro intero in una copia con le patch 1, 3 e 4 insieme, sopra bfb0f635: 119 verdi su 119 (28/12 06:48). Domanda a Mario: B520.
