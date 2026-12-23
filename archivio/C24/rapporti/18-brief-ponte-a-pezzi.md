# C24 F4 · Brief per l'esecutore: il ponte riparte dal suo stato di prima (strada A)

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f4-pezzi/`

## Da dove parti (leggi prima questi due)
- Il rapporto dell'esecutore di prima: `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/17-registro-che-cresce-rapporto.md`. Dice cosa ricava il ponte dal registro, da quanto indietro, e le due parti che oggi vogliono TUTTA la chat: le «voci B nuove» dell'indice (`tools/cerca-chat.py:698-733`) e `scritti` (`.claude/hooks/ponte-riassunto.py:316`, `file_della_chat(tutti)`).
- La patch da cui parti: `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/f4-cresce/ponte-tutto.patch` (da `0a4f308`: ordine dei messaggi, meno memoria, la misura che non parte oltre 100 MB). Nella copia: `git apply` e un commit «ponte-tutto». Il tuo lavoro sono commit DOPO quello.
- Il suo banco (sola lettura, copialo): `/tmp/claude-0/s/221577547265/scratchpad/f4-cresce/banco/` (script, numeri, il modo di costruire i registri ×2 e ×3) e la copia del registro vero in `/tmp/claude-0/s/221577547265/scratchpad/f4-ponte/`.

## La decisione (mia, non si ridiscute; se un fatto le dà torto fermati e dimmelo)
Il registro della chat si allunga soltanto. Le due parti che vogliono tutta la chat sono somme che vanno solo in avanti. Quindi `prima` non rilegge tutto: riparte dallo stato salvato al giro prima (`ponte-pronto.json`, che ha già `scritti` e `letti` di tutta la chat) e legge solo il pezzo nuovo del registro.

## Cosa ti chiedo
### Pezzo 1 · `prima` a pezzi
1. Nel pronto aggiungi quello che serve per ripartire: l'elenco delle voci B viste fin lì, il punto del registro fin dove si è letto (in byte), un'impronta dei byte appena prima di quel punto (per esempio gli ultimi 64 KB), il nome della sessione e un numero di versione del formato. Se alla storia salvata serve la stessa cosa, dimmelo coi fatti prima di farlo.
2. `prima` usa lo stato SOLO se tutto torna: stessa sessione, stessa versione, registro lungo almeno quanto quel punto, impronta uguale. Se una cosa sola non torna (pronto mancante, rotto, di un'altra chat, registro ripartito o più corto) → lettura intera, esattamente come oggi, e lo stato si riscrive da capo. Mai un'uscita «a metà» perché lo stato era strano.
3. Il pronto si scrive in modo che un lancio interrotto a metà non lasci uno stato falso (file temporaneo e poi `os.replace`, come fa già il resto del kit).
4. Tutte le altre parti (ultimi 3 messaggi di Mario, messaggi del tratto, catena, diario) devono leggere all'indietro solo quanto serve, come nella tabella del rapporto 17; quelle per cui «serve» non è dimostrabile restano come oggi e me le elenchi.

### Pezzo 2 · `dopo` e `dopo2` dalla fine
Col pronto presente non hanno bisogno di tutto (rapporto 17): falle leggere solo l'ultimo confine e il diario. Senza pronto: come oggi.

### Pezzo 3 · La prova che conta
1. **Uguaglianza rigiocata**: sul registro vero copiato, rigioca in fila TUTTI i tratti (a ogni confine di riassunto: taglia il registro a quel punto, lancia `prima` a pezzi partendo dallo stato del giro prima, e confronta con `prima` a lettura intera sullo stesso taglio). Le uscite devono essere identiche byte per byte a ogni confine, e così `dopo`, `dopo2`, `dopo --a-mano`, `erede`. Dimmi quanti confini, quanti uguali, e ogni differenza per intero. Una differenza non si «aggiusta»: si capisce e me la scrivi.
2. **I casi brutti**, uno per prova nel file di prova che c'è già (`tools/test-ponte-riassunto.py`), rossi sul commit «ponte-tutto» dove ha senso e verdi dopo: pronto mancante; pronto di un'altra sessione; registro più corto del punto salvato; impronta diversa; pronto scritto a metà (JSON rotto); versione vecchia del formato; due lanci di `prima` di fila senza riassunto in mezzo (il secondo non deve contare due volte niente).
3. **Misura**, come il rapporto 17: `prima` e `dopo` a ×1, ×2, ×3, quieta e carica, secondi e memoria. I numeri devono restare quasi fermi al crescere del registro; se non lo sono, dimmi dove va il tempo.
4. `cerca-chat.py` usato a mano cerca ancora in tutta la chat: una prova che lo mostra.

## Cosa mi riporti (al massimo 45 righe)
Per pezzo: cosa hai cambiato (file:riga), la prova, la tabella dei numeri accanto a quelli del rapporto 17. Patch nella CARTELLA: `pezzi.patch` (sopra «ponte-tutto») e `ponte-tutto.patch` (da `0a4f308` alla fine). Cosa NON hai provato. Ogni fatto che dà torto a questo brief.

## Vincoli duri
Gli stessi di tutti gli esecutori di C24: leggili PER INTERO nella sezione «Vincoli duri» di `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/08-brief-ponte-memoria.md` e rispettali alla lettera (repo vero in sola lettura, copia nella CARTELLA a `0a4f308`, registro vero mai stampato, niente push, niente rete, niente altri aiutanti, comandi vietati, file che non si toccano, Python con `-I`, niente chiavi nei file né nel rapporto). In più:
- Niente file di stato nuovi: solo `ponte-pronto.json`, che c'è già. Se ti serve altro, fermati e dimmelo.
- Un altro esecutore lavora sulla stessa macchina (4 processori): scrivi il carico (`uptime`) accanto a ogni misura di tempo; le prove al massimo 2 alla volta.
- Disco: non superare 3 GB e togli i registri grossi a fine lavoro.
- I testi di comandi che contengono parole vietate non si scrivono nemmeno dentro un comando Bash (la guardia ferma il comando per il suo testo): per i file usa Write o Edit.
