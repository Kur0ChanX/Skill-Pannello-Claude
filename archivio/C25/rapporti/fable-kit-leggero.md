# Il kit più leggero: verdetto e strada (aiutante Fable, passo S3, C25) · 28/12/2026

Stato: CHIUSO IN ANTICIPO alle 18:45 per il tetto di 20 minuti di Mario. Fatte: parte (a) con due prove mie, i riti misurati, i 3 cambi.
NON fatto: il verdetto riga per riga dei 44 hook e delle 14 skill (vedi parte 3 e parte 8). Copia provata: commit 3a49fa0f.
«Provato» = programma lanciato da me nella copia. «Letto» = visto nel codice o in un rapporto, non rifatto. «Ipotesi» = non provato.
Programmi delle prove: `/tmp/claude-0/s/765275681647/scratchpad/aiutante-4/script/` (`e1_domanda.py`, `e2_mario_macchina.py`, `riti2.py`, `nastro.py`).

## 1 · Conclusione in 6 righe
1. L'ipotesi è VERA A METÀ: le decisioni doppie ci sono e divergono (provato due volte), ma sono il sintomo, non la causa.
2. La causa di forma: lo stato del turno non è scritto in nessun posto. Ogni pezzo lo INDOVINA dal testo (messaggio finale, messaggio di Mario, titolo) con le sue regex (schemi di ricerca nel testo), in momenti diversi.
3. Per questo unire i doppioni non basta: una regex sola indovina lo stesso, e ogni sbaglio chiede un'eccezione, che è la «pezza».
4. Kit di arrivo: pochi pezzi che LEGGONO fatti già scritti (registro, `docs/DA-FARE.md`, git) e non la prosa; a fine turno un solo strato che prevede; guardie mute che parlano solo quando fermano un danno.
5. I 3 cambi: (1) «chi scrive» letto dal registro e non dal testo; (2) un solo lettore del messaggio finale per tutti; (3) a fine turno via lo strato che simula gli altri (`tools/prevolo.py`), dopo l'1 e il 2.
6. Sorpresa: i riti di chiusura sono pochi (83 chiamate su 331 di soli riti); il grosso sono salvataggi e registri a metà turno.

## 2 · Le decisioni scritte in più posti

| Decisione | I posti (`file:riga`) | Divergenza | Posto che resta | Cosa si cancella |
|---|---|---|---|---|
| Scrive Mario o la macchina? | `.claude/hooks/aperte.py:25` · `da-solo.py:104` · `fermo-fable.py:104` · `nota-turno.py:89` · `scorta.py:261` · `workflow-mario.py:22` · `tools/cerca-chat.py:42` (7, non 3) | PROVATA (E2) | il campo `origin.kind` del registro, che la piattaforma scrive già; lo leggono `cerca-chat.py:533`, `registro.py:790`, `da-solo.py:248` | 5 liste; ne resta una sola di riserva, la più stretta |
| Il messaggio chiede qualcosa a Mario? | `da-solo.py:109`, `:111`, `:113` · `spreco-token.py:58` · `nota-turno.py:94`, `:156` · `domande-chiare.py:53` · `scorta.py:281` · `titolo-giallo.py:77` (9 regex) | PROVATA (E1) | un solo lettore del messaggio, che dà i blocchi a tutti | 8 regex |
| Dov'è il blocco «Aspettano te»? | `domande-chiare.py:66`, `:117` · `nota-turno.py:91` · `promesse.py:76` · `scorta.py:282` · `titolo-giallo.py:93` (6 regex) | solo LETTA | lo stesso lettore | 5 regex |
| La chat si ferma o riparte? | una funzione sola, `da-solo.py:784` (`decidi`) e `:761` (`stato`); ma `tools/fine-turno.py:221` e `:223` la chiamano con un messaggio FINTO («✅ FATTO: fatto e provato.») | provata dall'aiutante 2 (conflitti 3 e 6), non rifatta da me | `decidi` | il messaggio finto (cambio 3) |
| Il titolo va bene? | `titolo-forma.py` (`controlla`), chiamata da `tools/fine-turno.py:279-280` solo con `--cosa` | provata dall'aiutante 2 (conflitto 4), non rifatta | `controlla` | la condizione (già nel Kit 145) |
| Servono le prove? | `cancello-fatto.py:114` · `tools/lavoro.py:227-233` · `kit-push.py` · `guardia.py` | solo LETTA nei rapporti | non guardato | non guardato |

**Prova E2 (chi scrive).** I 106 testi «utente» veri del registro di oggi, dati ai 7 pezzi. La verità la dice il registro: 20 di Mario, 51 di macchina, 35 senza etichetta.
- I 7 pezzi sono d'accordo su 63 testi e in disaccordo su 43.
- Testi di macchina presi per Mario: `aperte` 8, `scorta` 3, gli altri 1, `da-solo` 0. Messaggi veri di Mario presi per macchina: 0 su 20, per tutti.
- Dove divergono: «Stop hook feedback» (15), `<artifact-content…>` (9), «This session is being continued» (3), «Another Claude» (3), `<local-command…>` e `<command-name>` (6), «Permission granted» (1: lo riconoscono solo `da-solo` e `scorta`), più 6 testi in cui sbaglia solo `aperte`.
- Limite: è il registro, non l'ingresso dal vivo. I testi `isMeta` non fanno scattare gli hook del messaggio: dal vivo i disaccordi sono meno. Danno visto finora: uno (conflitto 7, titolo verde per un permesso).

**Prova E1 (c'è una domanda).** 15 messaggi finti, 9 regex: risposte diverse in 10 casi.
- «❓ DOMANDA B9» al singolare: `da-solo` non la vede, `domande-chiare`, `scorta` e `titolo-giallo` sì (già noto per `da-solo.py:109`).
- «👉 **DA FARE TU**» in grassetto: la vede solo `nota-turno.py:156`; `titolo-giallo.py:77` no, quindi il titolo non diventerebbe giallo. NUOVO, piccolo.
- «❓ **DOMANDE**»: `da-solo.py:109` sì, `da-solo.py:111` e `spreco-token.py:58` no.
- Domanda scritta a parole, in un elenco o a metà riga: non la vede nessuno dei 9. La rete funziona solo sulla forma esatta.
- Onestà: alcune regex hanno scopi un po' diversi (colonne 3 e 6): non tutte le 10 differenze sono difetti.

**Perché dico «sintomo».** Tre fatti contro l'ipotesi semplice:
- Chi ha scritto il kit applica già «un posto solo» (`titoli.py`, `decidi`, `fondo_registro.py`), e i conflitti continuano.
- Conflitto 4: una funzione sola, due chiamanti con ingressi diversi. Conflitto 7: l'aiutante 2 ha provato che una lista unica fa danno.
- Errori con un posto solo: «se c'è una domanda, non continuare» (`da-solo.py:94`), «ora nel futuro» (15 avvisi falsi su 168).

**Misure della forma (provate, dalla storia di git della copia).**
- 216 commit sul kit in 14 giorni, prove escluse. `da-solo.py` è cambiato in 13 giorni su 14; `avvio-check.py`, `REGOLE.md` e la skill `domande` in 11.
- Il gruppo «fine turno» (16 file) è in 93 commit su 216; in 55 cambiano insieme 2 o più file del gruppo, in 33 tre o più.
- Un concetto vive in tanti file: «Aspettano te» in 15, il segno «❓» in 22, `set_session_title` in 8 (prove escluse; conto a parole, largo).
- File di memoria nascosti in `.git`: circa 40 nomi (STIMA, conto fatto con uno schema largo). Ogni simulazione deve copiare quelli giusti (conflitto 3).

## 3 · Verdetto: 44 hook e 14 skill
NON FATTO riga per riga: non c'è stato il tempo. Qui solo dove ho un numero o una prova. Tutti gli altri: **non guardato**.

| Pezzo | Numero o prova | Verdetto |
|---|---|---|
| `da-solo.py` | 13 giorni su 14 ritoccato; 30 commit; oggi 1 fermo; E1 ed E2 | resta; il suo ingresso va cambiato (cambi 1 e 2) |
| `domande-chiare.py` | 27 commit in 14 giorni; oggi 4 fermi | resta; non guardato dentro |
| `titolo-giallo.py` | 20 commit; oggi 2 fermi; E1 caso 9 | resta; usa il lettore unico (cambio 2) |
| `nota-turno.py` | E1 (solo plurale), E2 | resta; cede regex e lista |
| `scorta.py` | E2: 3 testi di macchina presi per Mario (da rifare dal vivo) | resta (protezione); cede la lista con cautela |
| `aperte.py`, `fermo-fable.py`, `workflow-mario.py` | E2: liste proprie | restano; cedono la lista. Danno di oggi: nessuno visto |
| `spreco-token.py` | E1: regex copiata da `da-solo.py:111` | cede la regex; il resto non guardato |
| `guardia.py` | oggi 6 negati in 4 turni | resta (🔒) |
| `titolo-forma.py` | oggi 3 titoli negati | resta; non guardato dentro |
| `ponte-riassunto.py` | due terzi dei caratteri degli hook (dal compito) | resta, già deciso; non guardato |
| 12 hook con zero scatti in 7 giorni (inventario S2) | zero avvisi e zero fermate | non guardati. Zero scatti NON vuol dire inutili: una guardia muta è fatta bene |
| Controllo git della piattaforma (fuori dal kit) | oggi 8 fermi su 9 fine turno respinti | non è nostro; la causa è il conflitto 2, già nel Kit 145 |
| Skill `domande` | 46 commit in 14 giorni, 43 mila caratteri | non letta: solo il numero |
| Le altre 13 skill | solo i numeri dell'inventario S2 | non guardate |

## 4 · I riti (registro di oggi, conto mio)
1188 chiamate della chat. Con almeno un rito: 458 (38,6 %). Di soli riti: 331 (27,9 %). `registro.py misura` dà 24,5 % con un'altra definizione.

| Rito | Chiamate oggi | A cosa serve | Verdetto |
|---|---|---|---|
| `tools/lavoro.py` | 145 | riga del diario, firma del commit | non guardato |
| `git commit` | 82 | salvare dopo ogni pezzo (🔒) | resta |
| `tools/richieste.py` | 79 | un esito per ogni messaggio di Mario | non guardato; è il secondo per uscite |
| `git push` | 73 | lavoro su GitHub (🔒) | resta |
| `set_session_title` | 47 | colore e stato nel titolo | IPOTESI: il giallo da un programma; da verificare in `docs/novita-claude.md` |
| `tools/domanda.py` | 47 | forma e numero delle domande | non guardato |
| `WrapUp` | 27 | strumento della piattaforma, non del kit | non guardato |
| `ReadNotifications` | 22 | notifiche lette prima di chiudere | non guardato |
| `tools/fine-turno.py` | 20 | controlli prima del messaggio | resta: è il posto giusto |
| `get_session`, `list_sessions` | 17 | stato delle altre chat | non guardato |
| `tools/prevolo.py` | 9 | simula gli hook di fine turno | si toglie dopo i cambi 1 e 2 (cambio 3) |
| `send_later` | 6 | sveglia del modo «da solo» | resta |

- Chiusura del turno: 36 messaggi finali, in media 2,3 chiamate di soli riti subito prima (massimo 7), 83 in tutto. Gli altri 248 riti stanno a metà turno.
- Limiti del conto: conta anche chi nomina soltanto il file (questa chat lavora sul kit), quindi sono tetti; i caratteri d'uscita non li riporto perché mischiati con altri comandi.

## 5 · Le proposte (3, dalla migliore)
**1 · «Chi scrive» si legge dal registro, non dal testo** · 💎
- Cosa cambia: una funzione sola dà «Mario / macchina» leggendo `origin.kind`; dove manca, una lista sola, la più stretta (quella di `scorta.py:261`). Via 5 liste.
- Prova: E2 (43 disaccordi su 106). Cosa vede Mario: niente; sparisce il titolo verde per un permesso.
- Danno cercato: l'obiezione dell'aiutante 2 (lista unica dannosa per `scorta`) vale contro l'unione delle liste, non contro la lettura del campo. Danno possibile: al momento del messaggio l'hook può non avere ancora il campo. DA VERIFICARE dal vivo, prima di tutto: un hook che per un giorno scrive le chiavi del suo ingresso.
- Prova del senza: rilanciare `e2_mario_macchina.py` sul registro del giorno: da 63 a 106 d'accordo, e sempre 0 messaggi di Mario scartati. Si rimette annullando un commit.

**2 · Un solo lettore del messaggio finale** · 🧠
- Cosa cambia: un modulo legge il messaggio una volta e dà i blocchi (domande, passi a mano, «Aspettano te», «Ora metti Opus»); i 6 hook e `fine-turno.py` chiedono a lui. Via 13 regex su 15.
- Prova: E1. I 15 casi di `e1_domanda.py` sono già la tabella «dato → atteso»: per ognuno va scritto l'atteso UNA volta, con Mario per i casi 2, 4 e 9.
- Danno cercato: gli scopi non sono identici (`promesse.py:66` vuole ogni riga ❓ o 👉, `da-solo` solo le domande nuove). Per questo il modulo dà i blocchi, non un sì o no. Danno possibile: un errore del lettore sbaglia in 6 posti insieme. Un hook alla volta, il primo `titolo-giallo`.
- Prova del senza: i fermi degli hook del kit a fine turno (oggi 7 fermi in 36 fine turno, `registro.py blocchi`) non devono salire. Si rimette un hook alla volta.

**3 · A fine turno un solo strato che prevede** · 🧠 · DISEGNO, NON PROVATO
- Cosa cambia: `fine-turno.py` scrive in un file ciò che ha deciso (titolo, fondo, riparte o si ferma); gli hook di fine turno leggono quel file e non rifanno il conto. Poi `tools/prevolo.py` (367 righe, 9 chiamate oggi) si toglie.
- Prova: conflitti 3 e 6 dell'aiutante 2; `fine-turno.py:221`. Primo passo piccolo: solo il titolo.
- Danno possibile: se la chat non lancia `fine-turno.py` il file è vecchio. Serve «file fresco o si fa come oggi»: è una memoria nascosta in più, e ne toglie solo se poi prevolo sparisce davvero. Se dopo due settimane prevolo è ancora lì, si torna indietro.

## 6 · L'elenco per Mario (un gruppo solo: non ho abbastanza per gli altri)
- RESTA: guardia, scorta, ponte del riassunto, salvataggio dopo ogni pezzo. Per te non cambia niente.
- SI ACCORCIA: sette elenchi diversi per capire se scrivi tu o la macchina diventano uno. Per te: niente più titolo verde sbagliato.
- SI ACCORCIA: nove modi diversi di riconoscere una domanda diventano uno. Per te: meno messaggi riscritti due volte.
- SI TOGLIE (dopo): il programma che fa finta di essere il controllo di fine turno. Per te: niente.
- DA DECIDERE TU: le tre forme di domanda che oggi i pezzi leggono in modo diverso (parte 5, proposta 2).

## 7 · Strade scartate e perché
- Unire le liste in una sola e basta: provato dannoso dall'aiutante 2; cura il sintomo.
- Tagliare i 12 hook con zero scatti: zero scatti non prova che siano inutili, e non li ho letti.
- Un comando solo per tutta la chiusura: la chiusura pesa 83 chiamate su 331, il guadagno è più piccolo di quanto si pensava.
- Rifare il fine turno da capo in un colpo: 93 commit in 14 giorni dicono che lì ogni cambio grande ne porta altri.

## 8 · Cosa non ho guardato e quanto sono sicuro
- Parte (a), causa di forma: sicurezza MEDIO-ALTA. Due prove mie più tre conflitti provati da altri. Che i cambi 1 e 2 riducano davvero i ritocchi è un'IPOTESI.
- Parte (b), verdetto: NON FATTA. 35 hook su 44 e 14 skill su 14 non li ho aperti. Nessuna skill letta.
- Parte (c), riti: i conti sono provati; i verdetti sui singoli riti quasi tutti «non guardato».
- Non letti: `docs/ERRORI.md`, `docs/novita-claude.md`, `REGOLE.md`, `aiutante-kit-144.md`, gli hook per intero (solo teste e pezzi).
- Non provato: gli altri progetti (senza `casa/`, senza `.claude/progetto.json`), dopo un riassunto, due chat insieme, una chat vera.
- Un solo registro, un solo giorno. Il conto dei file di memoria è una stima.
