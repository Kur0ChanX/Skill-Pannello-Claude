# 24 · Fine turno senza blocchi e riti in un comando solo (giudice Fable, 14/12/2026 19:51)

## In una riga

Nessuna va fatta com'è scritta: cinque si fanno cambiate e della sesta solo metà (`flock` sì, «Direttore» no). In breve: i documenti salvati da soli tolgono circa 11 dei 16 blocchi della piattaforma (stima) e sono la base di tutto il resto; le promesse si registrano senza blocco ma NON dentro la tabella di Da fare; il «Direttore» non serve, serve una riga (`GIT_OPTIONAL_LOCKS=0`) che ho provato: da 33 salvataggi falliti su 60 a 0.

## Cosa ho provato io e cosa no

Provato (comandi e file in `/tmp/claude-0/s/232122482971/scratchpad/c9/giudice24/`):

- **Chi è il «hook 16»**: è `/root/.claude/stop-hook-git-check.sh`, della piattaforma. Controlla in fila: modifiche non salvate, file nuovi, commit senza firma o con un altro autore («Unverified»), commit non mandati. Tace se `stop_hook_active` è vero.
- **Cosa c'era di sporco nei 16 blocchi** (`a1.py`, sui commit fatti in risposta): 8 solo `docs/` e `archivio/`, 3 anche codice, 5 senza commit nella loro finestra perché stavano nello stesso istante di un altro blocco. Contando il blocco gemello: **11 solo documenti, 4 anche codice, 1 non so**. In uno dei 4 il solo «codice» è `.claude/riassunti/Principale.json`, un file di stato. È una stima: guardo i commit dopo il blocco, non l'albero di quel momento.
- **Promesse**: dopo i 18 blocchi, in 12 la chat ha scritto in `docs/DA-FARE.md`, in 6 no (falsi allarmi o «non era una promessa»).
- **Prototipo del salvataggio** (`e1/salva-doc.py`, 45 righe) contro il controllo VERO della piattaforma, in una copia finta con un remoto finto (`e1/prova.sh`): 11 casi, tutti come atteso (tabella sotto, disegno 2).
- **Firma**: un commit fatto da uno script ha la riga `gpgsig` e autore `noreply@anthropic.com` (la firma è nella configurazione generale, `/root/.gitconfig`). Il controllo «Unverified» passa.
- **Gara sull'indice di git** (`e1/gara.sh`, `e1/gara2.sh`, 60 salvataggi con 6 lettori che girano senza sosta): falliti 41 e 33 su 60 senza ritenti, 9 su 60 con 3 ritenti; **0 su 60 se i lettori hanno `GIT_OPTIONAL_LOCKS=0`**. Con uno scrittore finto che fa commit senza sosta: salvati 2 e 9 su 60, e falliscono anche i commit dello scrittore (66 su 198, 336 su 659). Sono prove di sforzo, non la frequenza vera.
- **Titolo verde**: l'interruttore è già acceso qui (`.claude/progetto.json:6-9`) e il file di stato esiste (`/tmp/titolo-verde-65300bd8….json`, 14/12 17:16): l'hook ha percorso quella strada almeno una volta.
- **Conti di contorno**: commit dal 12/12: 222 a mano, 382 della scorta, 3 unioni. Chiamate che scrivono in `docs/` o `archivio/`: 50, 142, 99 al giorno (stima dal testo dei comandi). Titoli dati a mano il 14/12: 13 verdi e 4 gialli. Skill `domande`: 28.774 caratteri, non 22k.

Non provato (restano ipotesi):

- Che `sessionTitle` cambi il titolo che Mario vede su claude.ai.
- Che `systemMessage` a fine turno si veda sul telefono.
- Il tempo di un push vero verso GitHub (ho solo una lettura: `git ls-remote` 0,34 s).
- Se l'hook dopo-strumento parte anche per i file scritti dagli aiutanti.
- Perché il blocco 16 torna più volte nello stesso turno (ipotesi: le notifiche degli aiutanti aprono un giro nuovo, e `stop_hook_active` riparte da falso).
- Che `list_sessions` mostri il titolo, e che `CLAUDE_CODE_SESSION_ID` ci sia nei comandi Bash.

## Le 6 proposte

| # | Proposta | Verdetto | Effetto atteso | Rischio più grosso | Prova |
|---|---|---|---|---|---|
| 1 | Promesse registrate dal codice, senza blocco | **Fare cambiata** | Blocchi del hook 10: da 18 in 3 giorni a quasi 0 (tetto 14,40 $) | Registro pieno di frasi che non sono promesse (6 su 18 oggi); promessa dell'ultimo messaggio persa se il contenitore muore | Da fare: prova rossa e verde in `tools/test-promesse.py` |
| 2 | Documenti salvati da soli | **Fare cambiata** | Blocchi della piattaforma: da 16 a circa 4-5 (stima); spezza le serie | Push automatico che scavalca le guardie del push (piano, numeri doppi, pacchetto); foto mandate prima di coprire i nomi; indice di git conteso | Prototipo provato: 11 casi su 11 |
| 3 | Titolo: giallo pronto dal comando, verde dal codice | **Fare cambiata** (il verde c'è già) | Blocchi del hook 8: 17 prima dell'interruttore, 4 dopo, in ~1,1 giorni | Nessuno ha visto se il verde dell'hook arriva su claude.ai | Codice e prove già nel repo; manca la prova dal vivo |
| 4 | `tools/kit.py` | **Fare cambiata** | Domanda da 5,3 a ~2 passi di rito, risposta da 6,1 a ~2 (obiettivo, da misurare) | Secondo posto dove vive la forma delle righe: se diverge dagli hook nascono blocchi nuovi | Da fare: prova «andata e ritorno» contro gli hook veri |
| 5 | «Aspettano te» e parole di Mario scritti dal codice | **Fare cambiata**; `systemMessage` solo come prova | ~25 chiamate di solo rito in 3 giorni (classi «aspettano» 10 e «parole» 15: 3,09 $) | Scrivere le parole dentro un piano sigillato rompe il sigillo; avviso che sul telefono non si vede | Da fare |
| 6 | `flock` o «Direttore» | **`flock` sì, Direttore NON fare**; in più `GIT_OPTIONAL_LOCKS=0` | Stato degli hook: 60 su 60 (rapporto 17, E4); indice: 0 falliti su 60 | Un processo solo = un errore solo spegne 16 controlli | Provato (17 E4 e `gara2.sh`) |

## Disegno 2 · Documenti salvati da soli (per primo: gli altri ci poggiano)

### Come ho provato a romperla

1. **Scavalca le guardie del push.** Un push fatto da un hook non passa da `PreToolUse`. Oggi tre hook negano il push a mano: `piano.py:443-482` (piano sigillato cambiato, e i piani stanno in `docs/lavori-in-corso/`), `numeri-doppi.py:4-6` (due voci con lo stesso numero in Da fare), `kit-push.py:20` (`docs/kit-progetto/` cambiata senza rifare il pacchetto). Senza rimedio il salvataggio manda su GitHub proprio quello che quelle guardie fermano.
2. **Foto e nomi.** `REGOLE.md:8` dice: file ricevuti in `archivio/` «nomi di ospiti e colleghi coperti prima». Un salvataggio dopo ogni `cp` manderebbe la foto prima che io copra i nomi, e dalla storia del ramo non si toglie più (il push forzato è vietato, `REGOLE.md:57`). Nota: la scorta manda già tutto entro 2 minuti (`scorta.py:784`, `git add -A`), ma su un ramo a parte che la notte si pulisce.
3. **Indice di git conteso.** Provato: con 6 lettori insieme falliscono 33-41 salvataggi su 60. E se la chat fa un suo commit nello stesso istante, falliscono tutti e due.
4. **Due chat sullo stesso ramo.** Provato (caso G): il push è rifiutato. Un'unione automatica a metà turno può lasciare i segni «<<<<<<<» nei file (è l'errore E286 della guardia).
5. **Senza rete.** Provato (caso F): il commit c'è, il push no; la piattaforma blocca con «unpushed». È un allarme vero, va bene così.
6. **Rumore.** Fino a 100-140 commit automatici al giorno (stima), contro i 74 a mano di oggi. La scorta ne fa già 127 al giorno nello stesso ramo, e l'unione su `main` è uno squash (un commit solo), quindi `main` resta pulito.
7. **Promemoria doppio.** `consegne-push.py:80-104` dopo una modifica alle consegne dice «commit e push». Gli hook dello stesso evento corrono insieme (22 §8): direbbe di salvare proprio mentre il codice salva. Poi la chat fa `git commit` e trova «nothing to commit».
8. **Controllo perso.** `cancello-fatto.py:248-249` controlla Da fare dopo un `git commit` scritto dalla chat. Col commit fatto dall'hook quel controllo non parte più.
9. **Verde sull'ultimo commit** (`REGOLE.md:72`, bloccata): nessun conflitto. `unione-pr/SKILL.md:18` ha già l'eccezione per i commit di soli `docs/` e `archivio/` dopo il giro verde.
10. **Giri su GitHub.** In questo repo c'è solo `pulisci-scorte.yml`. Negli altri progetti vale quello che dice `guardia.py:12-13` (i workflow hanno `paths`): è da controllare progetto per progetto, sennò 100 push al giorno mangiano minuti.
11. **Ramo sbagliato.** Dopo un cambio di ramo l'hook manderebbe documenti su `main` o su un ramo di versione.
12. **A fine turno non si può fare.** Un hook di fine turno che salva corre insieme al controllo della piattaforma: non c'è un ordine. Vale anche al contrario: ogni hook di fine turno che scrive un file nel progetto crea lui il blocco (ipotesi logica, non provata).
13. **`scorta.py`**: nessun conflitto trovato. Usa un indice suo (`scorta.py:773`) e non tocca il ramo. Con l'albero più spesso pulito ha meno da fare.
14. **`foto-chieste.py`**: conta le foto dei commit di questa sessione (`foto-chieste.py:17-18`). Siccome le foto non le salvo da solo, non cambia niente.

### Disegno minimo e sicuro

Un hook nuovo, `salva-doc.py`, su `PostToolUse` di `Edit|Write|Bash` (e dello strumento degli aiutanti, da provare). Spento di serie: interruttore `"salva_documenti": true` in `.claude/progetto.json`, come `titolo_auto`.

- **Cosa salva**: solo file di testo (`.md .txt .json .csv .jsonl`) sotto `docs/` e `archivio/`, più `.claude/riassunti/`. **Mai**: codice, foto e video, `docs/kit-progetto/`.
- **Quando salta** (silenzio): unione o rebase a metà, ramo diverso da `.claude/ramo-di-lavoro.txt`, `.git/index.lock` presente, il comando Bash appena finito era già un `git add|commit|merge|pull`.
- **Come**: `git add -- <file>` e `git commit --only -- <file>` (provato: il codice già in stage resta in stage). Lucchetto `flock` suo, 3 ritenti da 0,15 s. Messaggio: «Documenti salvati da soli: <nomi>». Mai amend, mai rebase.
- **Prima del push chiama le stesse tre guardie del push a mano**, come programmi, con un ingresso finto `{"tool_input":{"command":"git push"}}`: `piano.py prima`, `numeri-doppi.py`, `kit-push.py`. Una nega → niente push e una riga col suo motivo.
- **Push**: `git push origin HEAD:<ramo>`, tempo massimo 10 s. Rifiutato → NIENTE unione automatica: stato in `.git/salva-doc.json` e una riga sola alla chat («l'altra chat ha scritto: unisci tu»). Due push falliti di fila → 5 minuti senza tentativi.
- **Se ha toccato Da fare**: lancia `promesse.py --controlla` e passa i difetti in una riga (sostituisce il punto 8).
- **Con l'interruttore acceso** `consegne-push.py tool` tace; il suo controllo di fine turno resta come rete.
- **In tutti gli hook**: i comandi git che solo leggono partono con `GIT_OPTIONAL_LOCKS=0` (una riga nelle funzioni `git()`).
- Qualunque errore: silenzio e si torna a oggi (blocca la piattaforma). Non si perde niente.

### Casi di prova (provati sul prototipo, tranne gli ultimi 4)

| Dato | Atteso | Esito |
|---|---|---|
| A · controprova rossa: documento cambiato, nessun salvataggio | piattaforma: «uncommitted», uscita 2 | visto |
| B · stesso caso col salvataggio | uscita 0; commit firmato | visto |
| C · file nuovo `archivio/r.md` | prima «untracked» uscita 2, dopo uscita 0 | visto |
| D · documento e codice cambiati | nel commit solo il documento; la piattaforma blocca ancora per il codice | visto |
| E · codice già in stage + documento | commit del solo documento; il codice resta in stage | visto |
| F · remoto che non risponde | «push fallito»; piattaforma «1 unpushed» | visto |
| G · l'altra chat ha mandato prima | «push rifiutato», nessuna unione a metà; dopo l'unione a mano uscita 0 | visto |
| H · `archivio/foto.jpg` nuova | «niente»; la piattaforma blocca (la salvo io dopo aver coperto i nomi) | visto |
| I · unione a metà | salta | visto |
| K · `docs/kit-progetto/REGOLE.md` | «niente» | visto |
| Gara: 6 lettori con `GIT_OPTIONAL_LOCKS=0` | 60 su 60 | visto (senza: 27 su 60) |
| Piano sigillato cambiato da Opus | niente push, riga col motivo di `piano.py` | da scrivere |
| Due «C12» in Da fare | niente push, riga di `numeri-doppi.py` | da scrivere |
| Ramo `main` | salta | da scrivere |
| Interruttore spento | nessun commit: tutto come oggi | da scrivere |

### Misura del guadagno

Rifare `riti/p1.py` e `p3.py` su 3 giorni dopo. Blocchi «[16]» al giorno: prima 5,3; atteso sotto 2, e quelli che restano devono avere codice nel commit di risposta (`giudice24/a1.py`). In più, dal file di stato: salvataggi riusciti, falliti, push rifiutati. Se i falliti passano il 5 % si spegne.

## Disegno 1 · Promesse senza blocco

### Come ho provato a romperla

1. **Scritta dal codice in Da fare = rumore.** Il cercatore sbaglia: 6 blocchi su 18 non hanno portato a nessuna voce. E delle 18 frasi circa 13 sono intenzioni della stessa chat («lo salvo appena arriva», «aspetto le ultime 3 chiusure»), circa 5 durano giorni («fra una settimana ti porto un confronto»): è una mia lettura delle frasi tagliate, una stima. Messe tutte in tabella, a 6 al giorno, riempiono «PROMESSE APERTE» all'avvio e la pagina di Mario.
2. **Scritta a fine turno in un file del progetto = crea il blocco 16** (punto 12 sopra).
3. **Il giorno dopo.** Un registro solo in `.git/` muore col contenitore. La promessa a rischio è quella dell'ultimo messaggio: dopo non c'è nessun altro evento.
4. **Oggi è peggio di quanto sembra.** L'hook blocca una volta sola per frase e poi la dimentica (`promesse.py:227-243`, `:256`): se chiudo con «non era una promessa», non resta scritta da nessuna parte.
5. **Senza blocco nessuno la chiude.** Vero: serve un altro momento che obbliga.
6. **Regola.** `REGOLE.md:44` dice «cosa detta al futuro = voce con 👁». Non è 🔒, ma è una regola di Mario (C331): cambia quando nasce la voce. Serve il suo sì.
7. **Sei hook insieme** sul file `promesse-viste.json` scritto con `open('w')` (`promesse.py:241`): stessa gara del rapporto 17.

### Disegno minimo e sicuro

- **Fine turno**: il cercatore resta uguale. Frase nuova → una riga in `.git/promesse-sentite.jsonl` (frase esatta, ora, sessione), con `flock`. Uscita 0, niente testo. Nessun file del progetto toccato.
- **Inizio del turno dopo** (`promesse.py inizio`, `UserPromptSubmit`): se ci sono frasi senza esito, UNA riga nel contesto, al massimo 3 frasi da 60 caratteri, col comando per chiuderle. In quel momento copia il registro in `docs/PROMESSE-SENTITE.md` (lo salva il disegno 2).
- **Tre esiti**, in un comando solo anche per più frasi (`kit.py promessa`): `mantenuta "<prova>"` · `apri --lo-vedi "A → B → C" --prova "…"` (diventa la voce 👁 di Da fare, completa, come vuole `promesse.py --controlla`) · `non-era`.
- **I momenti che obbligano**: `promesse.py --controlla` (lo chiamano già le consegne) fallisce con frasi senza esito; lo stesso prima di «fatto» e nel ponte del riassunto. Una frase senza esito da più di 24 ore blocca la fine del turno, una volta. Così la regola del 👁 non si ammorbidisce: scatta quando la promessa sta per uscire dalla memoria della chat, non a ogni fine turno.
- **Fase 2 (buco del punto 3)**: la scorta porta il registro su GitHub a ogni fine turno. Il modo c'è già: `scorta.py:786-799` aggiunge i suoi file alla fotografia senza toccare l'albero. Sono poche righe, ma `scorta.py` è delicato: lavoro a parte con la sua prova.

### Casi di prova

| Dato | Atteso |
|---|---|
| Controprova rossa: «Domani ti porto il confronto.» con l'hook di oggi | uscita 2 (oggi è così: la prova «blocca una volta» deve diventare rossa col codice nuovo) |
| Stessa frase, codice nuovo | uscita 0, una riga nel registro con frase, ora, sessione |
| Stessa frase al turno dopo | nessuna riga in più |
| Registro con 1 frase aperta, turno nuovo | una riga nel contesto con la frase; con 0 frasi niente |
| 6 fine turno insieme, 6 frasi diverse | 6 righe (oggi se ne perdono) |
| `promessa apri` senza percorso con 2 «→» | rifiutata, come fa `--controlla` |
| Frase aperta da 25 ore | fine turno bloccata una volta |
| Consegne con una frase senza esito | `--controlla` uscita 1 |

### Misura

Blocchi «[10]» al giorno: prima 6, atteso sotto 0,5. Frasi registrate, con esito entro 24 ore, e quante «non-era» (dice quanto sbaglia il cercatore). Turni con la risposta lunga nascosta dopo un blocco (misura di `01-conflitti.md:35-42`): devono scendere.

## Disegno 3 · Titolo

- **Verde a inizio turno: non c'è niente da costruire.** C'è già (`titolo-giallo.py:237-262`, prove in `tools/test-titolo-giallo.py:257-331`) ed è acceso qui. Tre cose da sistemare: (a) `docs/per-il-kit/LEGGIMI.md:56` dice ancora «mai provato, resta spento»; (b) lo stato sta nella cartella temporanea (`titolo-giallo.py:218-221`) e si perde al riavvio: meglio in `.git/`; (c) manca la prova dal vivo.
- **Prova dal vivo senza gli occhi di Mario** (idea mia, da provare): dopo un turno partito dal giallo, senza chiamare `set_session_title`, leggere il titolo con `list_sessions`. Se quello strumento non dà il titolo: un controllo 🔎 a Mario con una foto.
- **Si rompe?** Il 14/12 la chat ha dato ancora 13 verdi a mano: l'hook toglie il promemoria, non l'abitudine. Serve una frase nella skill: «il verde a inizio turno lo mette il codice: non rinominare».
- **Giallo a fine turno**: un hook non può (22 §1). Lo stampa `kit.py domanda` già pronto col « ❓N» calcolato dalla funzione `segno_domande` di `titolo-giallo.py:183`, e la chat lo dà nello stesso passo della scheda. L'hook di oggi resta come rete.
- **Dopo C1** (in `sforzo/`, solo proposta): la mod può chiamare gli strumenti da sola. Giallo e « ❓N» li mette lei a fine turno: zero passi della chat.
- **Casi**: dato ultimo titolo «🟡 … ❓1 · x» e messaggio nuovo → `sessionTitle` «🟢 … ❓1 · x» (c'è); dato `kit.py domanda` con 1 riga già aperta → stampa «🟡 … ❓2 · …» e il fine turno dopo passa. Controprova rossa: stessa domanda senza rinominare → hook 8 blocca (oggi).
- **Misura**: blocchi «[8]» al giorno (prima dell'interruttore 17 in ~1,3 giorni, dopo 4 in ~1,1 giorni) e titoli verdi dati a mano (13 il 14/12 → 0).

## Disegno 4 · `tools/kit.py`

### Come ho provato a romperla

1. **Due verità.** La forma delle righe di «## 0. Aspetta Mario» la leggono almeno 5 hook (`titolo-giallo.py:178`, `foto-chieste.py:26-27`, `avvio-check.py:1038`, `domande-chiare.py`, `promesse.py`). Se `kit.py` la riscrive a modo suo, al primo ritocco divergono.
2. **La scheda non è meccanica.** `contesto`, `scelte`, `consiglio`, foto sono giudizio (skill `domande`, sezione «Scheda»). E uno script non può chiamare `ArtifactData`: la chat deve comunque scrivere la scheda lei.
3. **Numero già preso** da un'altra chat: la pagina rifiuta, serve il numero dopo.
4. **Riga scritta e scheda fallita**: resta una riga con «📮 B14» senza scheda.
5. **La skill non si accorcia da sola.** Le parti meccaniche che `kit.py` toglie sono ~5k caratteri su 28,7k. Il taglio vero è spostare le sezioni rare (Controlli, Domande scadute, Lavori aperti, File su Drive, Lezioni, Bacheca vecchia: ~12,6k) in un file a parte della stessa skill, letto solo quando serve.
6. **Strumenti differiti**: dopo un riassunto `ArtifactData` e `PushNotification` vanno ricaricati con `ToolSearch`. Quel passo `kit.py` non lo toglie; si mette nello stesso passo del comando.

### Disegno minimo

- `kit.py` **non riscrive regole**: importa le funzioni degli hook (come `piano.py` fa con `fermo-fable.py`) e `numero-scheda.py`.
- `domanda --tipo domanda|decisiva|passo|controllo --riga "<cosa deve fare Mario>"`: numero, riga con data dell'orologio, segno e nome presi dall'ultimo titolo, «📮 B<n>», commit e push del solo Da fare. Stampa: numero, `doc_id`, i campi meccanici della scheda già in JSON (progetto, catena, chat, tipo, date), il titolo giallo, il blocco «⚠️ Aspettano te». Passo dopo, tutto insieme: scheda, titolo, notifica. Totale 2 passi.
- `risposta B<n> [--scelta N] [--lavoro <file>]`: toglie la riga, copia le parole di Mario da `.git/scorta-msg.md` (già salvate da `scorta.py msg`) nel file del lavoro, stampa i campi per chiudere la scheda e il titolo nuovo. Passo 1: comando insieme alla lettura della scheda; passo 2: chiusura e titolo.
- `promessa` (disegno 1), `salva` (rete a mano del disegno 2), `stato`.
- **Semaforo di fine turno** (idea mia): ogni comando finisce con una riga che dice cosa manca per chiudere. La calcola lanciando il controllo vero della piattaforma (`~/.claude/stop-hook-git-check.sh`, fatto nella mia prova) e le funzioni degli hook: «albero pulito e mandato · riga di oggi con 📮 · titolo da dare: «…»». Così il blocco si vede prima, dentro un passo che c'è già.
- Niente testo lungo passato al comando: solo la riga corta. Sennò la domanda si scrive tre volte.

### Casi di prova

| Dato | Atteso |
|---|---|
| Andata e ritorno: `kit.py domanda`, poi un finto fine turno dato a `titolo-giallo.py`, `foto-chieste.py`, `promesse.py` veri | tutti uscita 0 |
| Controprova rossa: stessa riga scritta a mano senza «📮» | `foto-chieste.py` blocca |
| Due `domanda` di fila | B<n> e B<n+1>; titolo « ❓2» |
| `risposta B14` | riga sparita, parole identiche al messaggio, titolo « ❓1» |
| `risposta` su un piano sigillato | le parole vanno nel «Diario»; `piano.py controlla` resta 0 |
| Numero rifiutato dalla pagina | `domanda --rinumera B14` cambia riga e commit |

### Misura

Tabella «Domande a Mario» del rapporto 20 rifatta: passi di rito alla domanda (prima 5,3) e alla risposta (prima 6,1). Obiettivo 2 e 2: è un obiettivo, non un fatto. Caratteri della skill rimessi dopo un riassunto: prima 28.774.

## Disegno 5 · «Aspettano te» e parole di Mario

- **Il blocco lo calcola già il codice**: `avvio-check.py --aspettano` (`avvio-check.py:1113`). Il rito è il passo per stamparlo. Rimedio subito: lo stampa ogni comando di `kit.py`, e `UserPromptSubmit` lo mette nel contesto solo quando «## 0» è cambiata. Per Mario non cambia niente.
- **`systemMessage` a fine turno**: solo come prova di un giorno. Nessun hook pretende il blocco dentro il messaggio (li ho cercati: lo saltano soltanto), quindi tecnicamente si può. Ma non so come si vede sul telefono. Nota: `handoff-check.py:196` usa già `systemMessage`: basta chiedere a Mario se quell'avviso l'ha mai visto.
- **Dopo C1**: la mod aggiunge già la riga «🧠 Sforzo» in fondo (22 §6). Lo stesso posto è giusto per «Aspettano te»: zero token, sempre esatto.
- **Parole di Mario**: le salva già `scorta.py` in tre posti. La copia nel file del lavoro la fa `kit.py risposta`, senza ribatterle. **Mai dentro un piano sigillato**: «parole di mario» fa parte dell'impronta (`piano.py:32-34`) e il push verrebbe negato. E mai da un hook che indovina il file del lavoro.
- **Casi**: dato «## 0» con 2 righe mie e 1 di un'altra catena → blocco «⚠️ Aspettano te: 3» uguale a `--aspettano`; controprova rossa: riga tolta → il blocco vecchio non ricompare. Dato un messaggio di Mario di 800 caratteri → nel file del lavoro 800 caratteri identici.
- **Misura**: chiamate pure delle classi «aspettano» (10) e «parole» (15) del rapporto 20 → vicino a 0.

## Disegno 6 · Gara fra hook

- **Stato**: una funzione comune (leggi, cambia, scrivi con `flock` e `os.replace`), prima in `spreco-token.py:330-337`, `handoff-check.py`, `promesse.py:241`. Già provata nel rapporto 17: 60 su 60.
- **Indice di git**: `GIT_OPTIONAL_LOCKS=0` nei comandi che leggono. Provato da me: 0 falliti su 60.
- **Un solo hook scrive nel ramo** (`salva-doc.py`); la scorta resta sul suo indice.
- **Direttore: non farlo.** L'ordine che serve (salvare prima dei controlli) si ottiene facendo tacere `consegne-push.py tool` quando l'interruttore è acceso. E a fine turno l'ordine col controllo della piattaforma non lo dà nemmeno un Direttore, perché quel controllo sta fuori dal progetto.
- **Controprova rossa**: `gara.py 60 6` col codice di oggi → 16 su 60; `gara2.sh` con `GIT_OPTIONAL_LOCKS=1` → 27 su 60.

## Le mie 3 idee (già dentro i disegni)

1. **Le guardie del push usate come programmi** dal salvataggio automatico: quello che il push a mano nega, il push da solo non lo fa. Senza questo la proposta 2 apre tre buchi.
2. **Semaforo di fine turno** in coda a ogni comando di `kit.py`, calcolato col controllo vero della piattaforma.
3. **Registro delle promesse sulla scorta** (fase 2): arriva su GitHub a ogni fine turno senza sporcare l'albero.

## Cosa NON farei

- Il Direttore (un processo per evento).
- Unione o rebase automatici dopo un push rifiutato; qualunque cosa forzata.
- Salvare da soli codice, foto, `docs/kit-progetto/`, piani col sigillo rotto.
- Trucchi per zittire il controllo della piattaforma (file ignorati, commit fatti senza passare dall'indice).
- Salvare a fine turno, o far scrivere a un hook di fine turno un file del progetto.
- Promesse scritte dal codice dentro la tabella di Da fare.
- `systemMessage` come unico posto di «Aspettano te» prima di una foto dal telefono.
- Toccare `scorta.py` nella prima fase.
- Un `kit.py` con le sue espressioni per leggere le righe.
- Toccare `sforzo/` adesso: titolo giallo e «Aspettano te» messi dalla mod solo dopo C1.

## Ordine consigliato

1. `GIT_OPTIONAL_LOCKS=0` e funzione comune dello stato (piccolo, già provato).
2. `salva-doc.py` dietro interruttore, solo in questo progetto, 3 giorni di misura.
3. Promesse senza blocco (poggia sul 2).
4. `kit.py domanda` e `risposta` col semaforo; skill `domande` divisa in due.
5. Prova dal vivo del verde; «Aspettano te» dal comando.

## Cosa chiedere a Mario

**1 · Promesse** (cambia cosa vede in Da fare)
📌 Oggi ogni frase al futuro («lo salvo appena arriva») mi ferma a fine turno finché non scrivo una voce 👁. In 3 giorni: 18 fermate, 6 a vuoto.
1. Il codice registra ogni promessa. Diventa voce 👁 in Da fare solo se è ancora aperta a lavoro finito, alle consegne o dopo 24 ore. **Consiglio**: nessuna promessa persa (oggi quelle scartate spariscono) e meno voci piccole nella tua pagina.
2. Come oggi.
3. Registro, ma voce 👁 subito per le promesse con una data o con «vedrai nell'app».

**2 · Documenti salvati da soli** (tocca la regola bloccata «Rami e PR»: «prima di ogni push la skill `pr`»)
📌 Il codice manderebbe su GitHub da solo i documenti di testo (mai il codice, mai le foto), passando dalle stesse guardie del push a mano. Tu non vedi differenze, ma è un'eccezione a una regola bloccata.
1. Sì, solo in questo progetto per 3 giorni, poi i numeri. **Consiglio.**
2. Sì, in tutti i progetti subito.
3. No.

**3 · «⚠️ Aspettano te»** (solo se si vuole provare l'avviso separato)
📌 Oggi è in fondo a ogni mio messaggio. Può prepararlo il codice senza cambiare niente per te (lo faccio senza chiedere). In più si può provare a mostrarlo come avviso a parte sotto il messaggio.
1. Resta dov'è. **Consiglio**, finché la mod non lo aggiunge da sola (dopo C1).
2. Prova di un giorno con l'avviso a parte, e mi mandi una foto dal telefono.
