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
Alla B518 si è aggiunto il promemoria nostro (C16), che rimette i blocchi delle domande.

## Correzione proposta
Una regola c'era («mai chiudere con un commit non spedito»): manca la via d'uscita quando il cancello è chiuso.
1. `tools/fine-turno.py`: con una domanda e file non salvati, scrive anche i passi: copia delle modifiche in `archivio/<C>/` (`git diff --binary`), commit di quella e dei diari (non guardati dalle prove), poi `git stash` delle modifiche. L'albero è pulito, il lavoro è su GitHub, la piattaforma tace.
2. Il promemoria C16 non rimette per intero una domanda già uscita nella stessa ora: solo la riga «🔁».
Scartati: spegnere il controllo della piattaforma (non è nostro, e serve); commit con le prove rosse.

## Prova
- Rossa oggi: file guardato dalle prove modificato, giro rosso, `fine-turno.py --domanda B1` → dice solo «lavoro non salvato».
- Verde dopo: dà i passi; rifatti i passi, `stop-hook-git-check.sh` esce muto.

Strada provata il 28/12 in un repo finto col controllo vero della piattaforma: file non salvato → «ask it again in full»; copia salvata e `git stash` → muto; `git stash pop` → la modifica torna.

Rossa (codice del kit): aspetta il sì di Mario.

PRONTA dal 28/12 (C34), non applicata: `archivio/C34/3-domanda-due-volte.patch` (punto 1). Provata in una copia: la prova nuova è rossa sul codice di oggi e verde con la correzione, 68 controlli; i passi che scrive, rifatti uno per uno in un repo finto, lasciano muta la piattaforma. Il punto 2 non è scritto.
