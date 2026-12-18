# R4 · Il piano C17 e il kit che impara · Fable in chat · BOZZA 1 (19/12/2026)

Stato: pensieri di Fable PRIMA dei rapporti R1, R2, R3. Tutto qui è «ipotesi» finché un rapporto o una prova non lo conferma. La sintesi finale va in `docs/lavori-in-corso/C19-revisione-kit-completo.md`.

## 1. Cosa c'era già (non si rifà)
| Dove | Cosa chiede | Quando lo mette il piano |
|---|---|---|
| C14 (Mario 16/12 10:04: il kit «deve migliorarsi nel tempo da solo… capire conflitti e problemi… senza rovinare il codice») | il giro in 7 passi; B33 = 1 (piccole da solo, grandi col sì) | passo L9: dopo K20 e L3, o dal 05/01/2027 |
| L11 di C17 (Mario 18/12: «senza conflitti, ottimizzati al massimo, che non pesino troppo, che non creino confusione») | revisione di TUTTE le regole, 3 analisti per strato | dopo K4, o dal 27/12 |
| L5 | i 4 errori che si ripetono: causa e difesa | entro il 21/12 |
| L8 (C8) | base più leggera dopo il riassunto | dopo K4 e L4 |
| C19 (Mario 19/12 00:28 e 00:29) | la stessa cosa, per la terza volta in 4 giorni, in maiuscolo | adesso |

Lettura mia: per Mario è LA priorità, e il piano la mette sempre «dopo» (dopo K4, dopo K20, dopo L3). C19 quindi non è un lavoro nuovo: è L11 fatto adesso, più la parte «misura e diagnosi» di L9, che L9 stesso dice di poter fare senza il robot.
Conseguenza per il piano: L11 punta a C19 (non nasce `C17-metodo.md`); L9 si divide in «L9a misura e diagnosi» (adesso, sola lettura) e «L9b applicazione e controllo dopo» (dopo K20). La parte «da solo» di B33 oggi è stretta da K6 (esce da sola solo una prova nuova): non è una promessa tradita, è il primo gradino; K29 la allarga coi numeri. Va detto a Mario in chiaro.

## 2. Il filo che lega i problemi visti: dal CONTROLLARE al COSTRUIRE
Oggi il kit lascia fare a mano e poi controlla: 41 controlli, e il difetto si vede DOPO (F1, F4, F5, F7). Gli atti che la chat ripete ogni giorno sono pochi: domanda a Mario, riga di diario, punto esatto, spunta, salvataggio, titolo, sveglia, lancio di un aiutante, quiz dopo il riassunto.
Idea: ognuno diventa UN comando che produce già la forma giusta. Esempi:
- `domanda`: dai campi (di cosa parliamo, scelte, consiglio) esce il blocco pronto, col numero preso da un posto solo (F7), la riga in «Aspetta Mario» e il «❓N» del titolo. I controlli `domande-chiare`, `numero-scheda`, titolo «❓N» restano come rete, ma non scattano quasi più.
- `diario` / `punto` / `spunta` / `salva`: l'ora la mette il programma (E20 sparisce), niente Python a mano (F16).
- titolo: lo scrive il programma (se `sessionTitle` funziona qui: da provare), la chat non lo tocca più (F1).
Guadagno atteso: meno correzioni in chat, meno regole sempre caricate, meno token. Costo: strumenti nuovi (rossi: sì di Mario), una prova per ognuno.

## 3. La scala delle difese (una regola sola per I4 e I7)
Ogni regola vive a un livello: 0 testo in una skill (si carica quando serve) · 1 testo sempre caricato (`REGOLE.md`) · 2 avviso di un controllo · 3 blocco di un controllo · 4 impossibile per costruzione (lo fa il programma).
- Verso il basso: ciò che un livello 3 o 4 garantisce esce dal testo sempre caricato (resta una riga d'indice).
- Verso l'alto: un errore che TORNA sale di un livello. Due ritorni = la difesa è bocciata, e il conto lo tiene un programma (oggi E4 ed E20 sono tornati e la difesa è rimasta un testo).
Serve una tabella «regola → livello → chi la garantisce → quante volte è stata violata». È anche il cruscotto del giro che impara.

## 4. Uno stato solo della sessione (al posto di un «arbitro»)
I conflitti a coppie (F1, F2, F3, F11, F17) hanno la stessa radice: ogni controllo ricalcola da solo un pezzo di realtà e non sa ciò che sa l'altro. Un arbitro intelligente sarebbe l'errore di K6 (F12). Più semplice: un file di stato della sessione, scritto dai comandi del punto 2 e letto da tutti i controlli: motore della chat, modo «da solo» e fino a quando, aiutanti aperti e i file che stanno cambiando, passi delicati in sospeso, domande aperte, i «via» di Mario ancora validi («usa Fable al massimo»).
Così: lo spreco tace se Mario ha dato il via; «modifiche non salvate» tace sui file di un aiutante al lavoro; «da solo» non chiede la sveglia se un aiutante sta per svegliare la chat; la scorta sa cosa è lavoro a metà.

## 5. Il giro che impara, versione minima (L9a)
1. Misura: i dati ci sono già nei registri delle chat (ogni scatto di controllo, ogni messaggio, i token). Manca il conto. Il lavoro di R3 è il prototipo.
2. Il numero giusto non è «quante volte scatta» ma «quante volte ha ragione»: dopo lo scatto la chat ha cambiato strada (utile), ha rifatto uguale o aggiunto una riga di rito (rumore), o si è fermata da Mario (blocco vero).
3. I segnali di qualità vera: correzioni di Mario, errori tornati, lavori rifatti, voto del quiz dopo il riassunto (L4).
4. Ogni settimana una classifica: 5 rumori, 5 errori tornati, 5 pesi fissi. Per ognuno UNA proposta piccola, dal cancello. Una settimana dopo gli stessi numeri: meglio resta, peggio torna indietro.
5. A Mario una riga a settimana, e le schede delle grandi una alla volta.

## 6. Da provare dal vivo prima di proporre (fonte: R5, solo documentazione)
`sessionTitle` (cambia davvero il titolo che Mario vede nell'elenco delle chat?) · `last_assistant_message` nei controlli di fine turno · campo `if` · regole a percorso `.claude/rules/` · evento `MessageDisplay` (si può correggere il testo prima che Mario lo veda? non risulta ancora) · evento dopo il riassunto (`PostCompact`).

## 7. Cosa NON fare (lezioni di questa settimana)
- Niente programma che «capisce» testi o codice (K6: 4 giri persi). Liste chiuse, comandi che costruiscono.
- Niente regola nuova per ogni errore: prima si guarda se l'errore nasce da un doppione o da un conflitto.
- Niente sei verifiche avversarie: disegno semplice «verso il rosso», poi una.
- La revisione gira sul kit di oggi, senza K4: i punti che toccano i file di K4 si ricontrollano dopo.

## 8. Ancora da fare in R4
Leggere per intero i passi aperti K5-K20 e dire: conflitti fra passi, passi che non servono più, ordine, tagli. Aspetta i numeri di R3.
