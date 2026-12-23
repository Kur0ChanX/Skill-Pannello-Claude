# C24 · 01 · Gli hook nuovi rifatti passare sui fatti veri

In una riga: 12 tipi di differenza, 4 sbagliati e 1 dubbio; il più grave è la guardia che nega il commit del kit in un progetto appena nato.

## Come è stato provato
- Vecchio = codice di b664e09, nuovo = codice di 6bba1fc, sugli STESSI documenti. A ogni evento il clone sta al commit di quel momento, orologio finto, rete staccata (`unshare -n`), origin = cartella locale. **Scarto dal brief**: non il semplice checkout di b664e09, sennò cambiavano anche i documenti.
- La correzione di `scorta.py` arrivata dopo (eb830d8) NON è provata qui.
- Attrezzi e dati grezzi in `/tmp/claude-0/s/221577547265/scratchpad/c24-vero/` (sotto: «c24-vero»).
- Rifatti passare: 859 messaggi arrivati (umani, notifiche, altre chat), 516 fine turno, 327 titoli (12.532 lanci di hook per versione: `rigioca.py`, poi `vedi.py A|C|D`); 5.686 comandi Bash distinti in `guardia.py` e in `piano.py prima` (`bash_veri.py`, `bash_diff.py`); 72 chiamate Read/SendUserFile in `foto-check.py` e l'avvio (`altri.py`); 19 riassunti nel ponte.
- Tre giri separati (18-20/12, 20-21/12, 21-23/12): ognuno parte con la memoria vuota.

## Differenze, hook per hook
1. **guardia** (`controlla_chiavi`) · PreToolUse · `git add -A && git commit -q -m "Kit 125"` in un progetto nato adesso coi 181 file del kit · vecchio: passa · nuovo: NEGA, «tools/test-scorta.py contiene una chiave» (chiave finta, riga 205) · **SBAGLIATA** (blocco ingiusto). Nega anche `git add -A` da solo e il `git push` dopo un commit fatto da un programma. Prova: `unshare -n python3 -I nascita.py` (cambia prima il nome della cartella `progetto-nato2`). Un progetto che ha già quella riga su GitHub non è toccato: la chiave finta c'è dal Kit 76. È un caso costruito, non un fatto del registro.
2. **titolo-giallo** · Stop · messaggio vero 51759 (22/12 11:37Z): chiede la B413 e nel testo cita «DOMANDA B7» · vecchio: passa · nuovo: FERMA, «scrivi la riga in Aspetta Mario», ma la riga B413 c'è già (commit d7157804) · **SBAGLIATA** (blocco ingiusto). Causa provata: `righe_sue` prende per domanda anche il numero citato (legge 7 e 413); tolta la citazione trova la riga. 1 caso su 516.
3. **domande-chiare** · Stop · «DOMANDA B377 · 🔁 te la ripropongo…» rifatta intera senza una parola dell'utente in mezzo (39201, 21/12 20:26Z) · vecchio: «Domanda ripetuta» · nuovo: muto · **SBAGLIATA** (silenzio). Causa: `parte_nuova` taglia alla prima riga con 🔁, che qui è il titolo della domanda, e il confronto resta vuoto. `ripetute.py`, 111 messaggi con domande: il vecchio scatta 12 volte, il nuovo 6; delle 6 perse, 4 sono ripetizioni vere (B373, B374, B375, B377) e 2 erano falsi allarmi (punto 4). Nel giro intero la B374 la prende «doppione», la B377 nessuno.
4. **domande-chiare** · Stop · B445 nuova dopo la B444 (71770); «🔁 ANCORA APERTA · B446» in breve (72829) · vecchio: «ripetuta» · nuovo: muto · GIUSTA.
5. **scorta → richieste** · UserPromptSubmit · 4 foto vere senza parole (22/12) · vecchio: nessuna traccia · nuovo: «(foto o file senza parole)» in archivio · GIUSTA. Ma ognuna diventa un «messaggio senza esito» da chiudere a mano, ripetuto nelle note di fine turno · **DUBBIA**: va deciso se una foto sola vuole un esito.
6. **scorta** · UserPromptSubmit · «Permission granted for this exact command…» (66736) · vecchio: archiviato come parole dell'utente · nuovo: no · GIUSTA.
7. **richieste** · due messaggi nello stesso minuto, uno solo con l'esito (22/12 16:48) · vecchio: chiuso · nuovo: «1 esiti su 2» · GIUSTA. Con l'archivio vero è l'unica differenza (`manca.py`: 5 → 6). Nel giro il conto cambia in 147 note: numeri gonfiati dal mio attrezzo, non contano.
8. **da-solo** · UserPromptSubmit · memoria persa (contenitore nuovo) · vecchio: muto o «CHIUSO» · nuovo: «acceso fino alle 01:47», come la chat sentì davvero · GIUSTA. `freddo.py`, 246 avvisi veri: 205 uguali; 40 diversi di un minuto, 1 diverso perché quel giorno il vecchio sbagliava (49725).
9. **da-solo** · Stop · 58 fermate con in più «e il FONDO di tools/fine-turno.py» · solo testo · GIUSTA.
10. **piano** · UserPromptSubmit · «FABLE ACCESA», 6 volte, una per passaggio a Fable o per giro · vecchio: muto · GIUSTA.
11. **aperte** (`buchi`) · una volta al giorno · vecchio: niente · nuovo: «senza riga e senza una risposta scritta: B435, B446» · **SBAGLIATA** per la B446 (falso allarme): la risposta c'è, `docs/DA-FARE.md` righe 31 e 33 («Sì di Mario (B446)», «b 446 1»). `sparite` non riconosce queste due forme. La B435 è una domanda pronta e mai mandata: per lei «cerca la risposta» è fuori bersaglio. Prova: `python3 -I .claude/hooks/aperte.py buchi` nel repo di adesso.
12. **avvio-check** · SessionStart · nuovo: chiede la riga `docs/richieste/*.md merge=union` in `.gitattributes` · GIUSTA (nel progetto a quel commit mancava).

Nessuna differenza: `guardia.py` e `piano.py prima` sui 5.686 comandi (18 e 4 fermati, gli stessi), `cancello-fatto`, `promesse`, `soglia-riassunto`, `titolo-forma`, `fermo-fable` (`motore.py`, 839 messaggi: 4 sbagliati, gli stessi), `foto-check`, `numero-scheda`. Ponte: cambiano solo i pezzi saltati per tempo e l'ordine dei file.

## `controlla_chiavi` e le variabili d'ambiente
- Il sospetto NON si avvera: le variabili contate come chiave sono 7 (fra cui `GIT_CONFIG_KEY_0/1/2` e `CLAUDE_SESSION_INGRESS_TOKEN_FILE`), ma nessuno dei 1.147 file del repo ne contiene il valore (`env_nomi.py`). Vale per questo contenitore; negli altri progetti non è provato.
- 2.715 commit veri dal 17/12, 6.300 versioni di file (`commit_veri.py`): 3 commit sarebbero stati fermati, tutti per chiavi FINTE: `tools/test-scorta.py` (d7305d51d) e `casa/pulito-eccezioni.txt` (1859d8a2c e la sua scorta 10d760ee2).
- Silenzi (`altrove.py`, chiave finta): passa `cd sotto && git add chiave.txt && git commit`, passa `git add $F && git commit`, passa il commit in un ALTRO clone, passa `git push -u` di un ramo senza upstream. Falso opposto: con una chiave non salvata nel progetto, nega `git -C altro-clone add -A` e un commit che ha «git add -A» solo nel messaggio. Nei fatti veri: 911 `git add`, 173 in un'altra cartella, 5 con una variabile.

## Tempi
- **cancello-fatto**: 0,04 s → 1,5-1,9 s a macchina quieta, massimo 2,9 s nel giro (timeout 15). Ora trova le prove accanto al codice e legge tutto il registro (194 MB): cresce con la chat.
- **guardia** su add/commit/push: mediana 0,07 → 0,18 s, massimo 1,15 s (timeout 20). **scorta** msg 0,99 → 1,22 s, stop 0,98 → 1,24 s nel giro; uguali a macchina quieta.
- **ponte-riassunto prima**: 24-29 s su 30 di timeout, UGUALE nel vecchio e nel nuovo (`quieto.py`): non è colpa del Kit 125, ma con questo registro sta per saltare. Dal vero, il 23/12 15:05Z, `dopo` ha impiegato 28 s e `dopo2` è stato tagliato a 30. IPOTESI: macchina carica in quel momento (a macchina quieta 9 s e 4 s).

## Cadute
- Nessuna: 0 testi su stderr senza blocco, 0 codici d'uscita strani, `hook-guasti.log` mai nato nei tre giri buoni, sia nel vecchio sia nel nuovo.

## Dubbi e cose non provate
- Non rifatti dal vivo: `kit-aggiorna.py --lavora` (installa davvero), `ponte-riassunto.py erede`, `giri-fermi`, `riquadro-sessioni`, PostToolUse, gli hook non cambiati di PreToolUse Bash.
- `foto-check`: 6 foto mandate allora non ci sono più sul disco, per quelle il confronto non dice niente. JPG e WebP: nessun caso vero.
- Il testo delle foto senza parole è ricostruito dal registro (prompt vuoto).
- Un primo giro è stato buttato: l'orologio finto faceva uscire subito `scorta.py`. I suoi dati (`giroX-*`, `*-B-guasto`) non contano.
