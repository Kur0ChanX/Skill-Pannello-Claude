# G2-10 · Che cosa scatta in ogni momento (fatti, scritti da un programma il 22/12 dalle impostazioni e dalla testa di ogni controllo)

## UserPromptSubmit
- `soglia-riassunto.py` 2 · su: tutto · scrive alla chat · Soglia del riassunto: il «come» della Compattazione Ynoy (regola 🔒 di REGOLE.md, skill `compattazione`). Nato il 21/12/2026 (C17 Q5) dalle sole parti del riassunto del vecchio hook della soglia. Argomento: nessuno = UserPromptSubmit · «tool» = PostToolUse · «c
- `scorta.py` msg 2 · su: tutto · muto · Scorta automatica (D27, autorizzata da Mario il 10/10/2026): se i token finiscono di colpo, su GitHub c'è già tutto. scorta.py msg (UserPromptSubmit): salva l'ultimo messaggio di Mario in .git/scorta-msg.md (fuori dal progetto). Poi fa subito anche la scorta: 
- `piano.py` inizio 2 · su: tutto · nega · ferma · scrive alla chat · C487 R2 · Sigillo e fermo del piano «Fable pensa, Opus esegue» (skill `fable-opus`; piano di Fable, Giri 45).
- `titolo-giallo.py` inizio 2 · su: tutto · ferma · scrive alla chat · Titolo giallo e riga in «## 0. Aspetta Mario» quando tocca a Mario (hook Stop, C368, C369, C371 kit 30.6; Mario 31/10 21:4x: «Il 🟡 deve valere sempre: valuta un hook che lo ricorda quando il turno finisce con ❓ DOMANDE o 👉 DA FARE TU»; 31/10 ~23:10: «Ogni cosa
- `nota-turno.py` inizio 2 · su: tutto · muto · Note di fine turno al posto dei fermi di sola forma (C17, idea A di B377; Mario 21/12: «Un messaggio solo … ottimizzato al massimo, che sia performante e curato nei dettagli»).
- `spreco-token.py` inizio 2 · su: tutto · scrive alla chat · Guardiano dello spreco di token (C433, Mario 03/11: «una regola che verifichi lo spreco di token in generale per account, sessione, per qualsiasi situazione, e me lo segnali se vedi anomalie; la regola stessa non deve sprecare token»).
- `da-solo.py` prompt 2 · su: tutto · ferma · scrive alla chat · Modo «da solo» (C9, B14 = 2, Mario 14/12 16:10): con «continua da solo» lavoro senza aspettare un suo «vai avanti».
- `kit-sentinella.py` 2 · su: tutto · scrive alla chat · Sentinella «kit non caricato» (C10 C5, «Già deciso» 14). Hook UserPromptSubmit; resta nel progetto anche a regime: è l'unico che non può stare nel kit, perché deve accorgersi che il kit manca. Al primo messaggio di una sessione legge `.claude/kit-plugin.json` 
- `kit-aggiorna.py` 2 · su: tutto · scrive alla chat · L'hook che aggiorna il kit nel progetto, da solo (C17 K13, GD 29). Come si ferma: docs/kit-progetto/LEGGIMI-AGGIORNA.md.

## SessionStart
- `avvio-check.py` 2 · su: startup|resume · scrive alla chat · Controllo e riparazione all'avvio della sessione (vedi docs/ERRORI.md, E2 ed E8). Riaggancia da solo il ramo di lavoro all'ultima versione su GitHub, solo con operazioni sicure: - HEAD staccato → passa al ramo; - ramo locale indietro → git merge --ff-only;
- `kit-check.py` 2 · su: startup|resume · nega · scrive alla chat · Versione del kit di regole (C250, Mario 23/10: «hook SessionStart che controlla la versione del kit»).
- `fermo-fable.py` avvio 2 · su: startup|resume · muto · Motore di adesso della chat, letto da piano.py (il sigillo di un piano lo mette solo Fable). Vale per tutti gli account. - avvio (SessionStart): salva il motore con cui nasce la sessione (campo `model`, non sempre presente); - cambio (PostModelSwitch): salva i
- `spreco-token.py` avvio 2 · su: startup|resume · scrive alla chat · Guardiano dello spreco di token (C433, Mario 03/11: «una regola che verifichi lo spreco di token in generale per account, sessione, per qualsiasi situazione, e me lo segnali se vedi anomalie; la regola stessa non deve sprecare token»).
- `riquadro-sessioni.py`  · su: startup|resume · muto · Riquadro «Sessioni» dove manca, e sempre aggiornato (C560 tappa 2, passi H2 e H7; Mario 01/12: «Voglio che si veda dappertutto … non voglio che consumi token»).
- `soglia-riassunto.py` compact 2 · su: compact · scrive alla chat · Soglia del riassunto: il «come» della Compattazione Ynoy (regola 🔒 di REGOLE.md, skill `compattazione`). Nato il 21/12/2026 (C17 Q5) dalle sole parti del riassunto del vecchio hook della soglia. Argomento: nessuno = UserPromptSubmit · «tool» = PostToolUse · «c
- `ponte-riassunto.py` dopo 2 · su: compact · scrive alla chat · Ponte del riassunto (C575 fase 2, kit): la chat che si riassume da sola deve ricordare il lavoro come prima del riassunto (Mario 09/12: «base minima migliore in tutto»). La chat resta sempre la stessa (Mario 21/12: niente più passaggi a una chat nuova); una ch
- `ponte-riassunto.py` dopo2 2 · su: compact · scrive alla chat · Ponte del riassunto (C575 fase 2, kit): la chat che si riassume da sola deve ricordare il lavoro come prima del riassunto (Mario 09/12: «base minima migliore in tutto»). La chat resta sempre la stessa (Mario 21/12: niente più passaggi a una chat nuova); una ch

## PreCompact
- `ponte-riassunto.py` prima 2 · su: tutto · scrive alla chat · Ponte del riassunto (C575 fase 2, kit): la chat che si riassume da sola deve ricordare il lavoro come prima del riassunto (Mario 09/12: «base minima migliore in tutto»). La chat resta sempre la stessa (Mario 21/12: niente più passaggi a una chat nuova); una ch

## PostModelSwitch
- `fermo-fable.py` cambio 2 · su: tutto · muto · Motore di adesso della chat, letto da piano.py (il sigillo di un piano lo mette solo Fable). Vale per tutti gli account. - avvio (SessionStart): salva il motore con cui nasce la sessione (campo `model`, non sempre presente); - cambio (PostModelSwitch): salva i

## Stop
- `scorta.py` stop 2 · su: tutto · muto · Scorta automatica (D27, autorizzata da Mario il 10/10/2026): se i token finiscono di colpo, su GitHub c'è già tutto. scorta.py msg (UserPromptSubmit): salva l'ultimo messaggio di Mario in .git/scorta-msg.md (fuori dal progetto). Poi fa subito anche la scorta: 
- `cancello-fatto.py`  · su: tutto · ferma · scrive alla chat · Cancello del «fatto» (hook Stop, C214 c, Mario 21/10): niente «fatto» sul codice senza una prova riuscita dopo.
- `lingua-check.py`  · su: tutto · ferma · Messaggi a Mario solo in italiano (hook Stop, E139; Mario, parallela C227 P9: «perché in inglese ?!?!» → «hook lingua sì»).
- `notifiche-lette.py`  · su: tutto · ferma · Notifiche lette prima di chiudere il turno (hook Stop, E357: Principale 572 il 10/11 ha rifatto a Mario una domanda a cui aveva già risposto, perché un messaggio di un'altra chat aspettava in coda e non aveva chiamato ReadNotifications). C9-13 P4 (14/12): una 
- `giri-fermi.py`  · su: tutto · ferma · Giri fermi su GitHub (hook Stop; C476 P13c, E396): prima di chiudere il turno, il giro chiesto con un push è partito?
- `domande-chiare.py`  · su: tutto · ferma · Domande a Mario chiare e col contesto (hook Stop, C233, E145; Mario 22/10: «metti la regola di farmi le domande piú chiare possibili e farmi capire il contesto che magari non lo ricordo»).
- `titolo-giallo.py`  · su: tutto · ferma · scrive alla chat · Titolo giallo e riga in «## 0. Aspetta Mario» quando tocca a Mario (hook Stop, C368, C369, C371 kit 30.6; Mario 31/10 21:4x: «Il 🟡 deve valere sempre: valuta un hook che lo ricorda quando il turno finisce con ❓ DOMANDE o 👉 DA FARE TU»; 31/10 ~23:10: «Ogni cosa
- `nastro-check.py`  · su: tutto · ferma · Nastro delle versioni aggiornato a ogni pubblicazione (hook Stop, C371 kit 30.6; Mario 31/10 23:50 punto 6: «A ogni pubblicazione, notifica sul telefono … nastro aggiornato a ogni pubblicazione»).
- `promesse.py`  · su: tutto · ferma · Promesse a Mario dentro `docs/DA-FARE.md` (hook Stop, C331, E206, E207; Mario 29/10: «perché fai le cose a metà … risolvi il problema dalla base per tutto claude senza futuri conflitti», poi «è diverso o mezzo doppione?»).
- `foto-chieste.py`  · su: tutto · ferma · Foto e video pronti per Mario e mai chiesti (hook Stop, C516, E498; Mario 18/11: «le foto da approvare non sono nella lista «Aspetta Mario», quindi nessuno te le ha chieste; molto grave da non ricapitare mai più da nessuna parte»).
- `nota-turno.py` stop 2 · su: tutto · muto · Note di fine turno al posto dei fermi di sola forma (C17, idea A di B377; Mario 21/12: «Un messaggio solo … ottimizzato al massimo, che sia performante e curato nei dettagli»).
- `turno-breve.py` stop 2 · su: tutto · scrive alla chat · Turni brevi (C218, E129; Mario 21/10: «quello che consuma meno token… trova un sistema»).
- `spreco-token.py` fine 2 · su: tutto · scrive alla chat · Guardiano dello spreco di token (C433, Mario 03/11: «una regola che verifichi lo spreco di token in generale per account, sessione, per qualsiasi situazione, e me lo segnali se vedi anomalie; la regola stessa non deve sprecare token»).
- `riquadro-sessioni.py`  · su: tutto · muto · Riquadro «Sessioni» dove manca, e sempre aggiornato (C560 tappa 2, passi H2 e H7; Mario 01/12: «Voglio che si veda dappertutto … non voglio che consumi token»).
- `da-solo.py`  · su: tutto · ferma · scrive alla chat · Modo «da solo» (C9, B14 = 2, Mario 14/12 16:10): con «continua da solo» lavoro senza aspettare un suo «vai avanti».
- `kit-aggiorna.py` --lavora 2 · su: tutto · scrive alla chat · L'hook che aggiorna il kit nel progetto, da solo (C17 K13, GD 29). Come si ferma: docs/kit-progetto/LEGGIMI-AGGIORNA.md.

## PreToolUse
- `workflow-mario.py`  · su: Workflow · nega · Regola di Mario (11/11/2026, C480): «metti regola che parte solo se scrivo io». Vale per tutti i progetti (kit).
- `workflow-motore.py` 2 · su: Workflow · nega · Aiutanti dei Workflow mai su Fable o «max» ereditati (C9-4-2, 14/12; gemello S4 ~31 $/giorno). Per tutto il kit.
- `aiutanti.py` 2 · su: Agent · nega · Aiutanti col motore scelto (14/12, C8; Mario: «valutare bene anche sonnet e pensiero basso … solo pro»).
- `titolo-forma.py`  · su: mcp__claude-code-remote__set_session_title|mcp__claude-code-remote__create_session · nega · Forma dei titoli delle sessioni (hook PreToolUse, kit 30.7; Mario 1/11 00:15 «titoli definitivi»).
- `controlla-nuova-sessione.py`  · su: mcp__claude-code-remote__create_session · nega · Controllo della sessione nuova (hook PreToolUse su `create_session`; Mario 04/11 E69, lezioni E295 ed E296).
- `chiave-ambiente.py` 2 · su: mcp__claude-code-remote__request_credential · nega · Prima di salvare una chiave, l'ambiente (Kit 58, Mario 29/11: «prima di salvare una chiave la sessione guarda l'ambiente; se è condiviso con l'organizzazione o non riesce a saperlo, lo dice a Mario in «⚠️ ATTENZIONE»»).
- `artifact-salva.py` 2 · su: Artifact · nega · Pagine Artifact che salvano dati: prima di pubblicarle, chi la usa e se ha l'account Claude (E654, C576).
- `guardia.py` 2 · su: Bash|WebFetch|mcp__claude-code-remote__add_repo|mcp__claude-code-remote__list_sessions|mcp__github__merge_pull_request|mcp__github__push_files|mcp__github__create_or_update_file|mcp__github__create_pull_request|mcp__github__update_pull_request · nega · Guardia (hook PreToolUse): blocca da sola gli errori già noti del diario, così non serve ricordarli. - Bash: comandi vietati anche dentro comandi composti (dopo ; && || | $( ), prove + commit nello stesso comando (E20), prove + push nello stesso comando (E310)
- `regole-prove.py` 2 · su: Bash · nega · Lezioni delle prove prima del primo giro (#261; Mario «si»: diario snello, lezioni di prove e codice nelle regole a richiesta).
- `numeri-doppi.py` 2 · su: Bash · nega · Numeri doppi fra chat parallele (kit 37.2; da un altro progetto, C89, Mario «come consiglio», per tutti i progetti).
- `kit-push.py` 2 · su: Bash · nega · Il cancello al push della casa del kit (C17 K16, GD 13; prima era il controllo del pacchetto allineato, E358).
- `piano.py` prima 2 · su: Bash · nega · ferma · scrive alla chat · C487 R2 · Sigillo e fermo del piano «Fable pensa, Opus esegue» (skill `fable-opus`; piano di Fable, Giri 45).
- `file-nuovi.py` 2 · su: Write|Bash · nega · File nuovi in `docs/` (hook PreToolUse, C333, E207; Mario 29/10: «è diverso o mezzo doppione?», poi «perché non te ne sei accorto tu da solo? migliorati per il futuro»).
- `file-vecchi.py` 2 · su: Edit|Write|Bash · nega · File vecchi (hook PreToolUse Edit|Write|Bash, E319; Mario 09/11 23:38: «aggiungi una regola che stai attento a non prendere file vecchi non aggiornati»; prima, 23:17: «stai lavorando su un file vecchio … l'hai fatto molte volte»).
- `regole-prove.py` 2 · su: Edit|Write|MultiEdit · nega · Lezioni delle prove prima del primo giro (#261; Mario «si»: diario snello, lezioni di prove e codice nelle regole a richiesta).
- `foto-check.py`  · su: SendUserFile|Read · ferma · Guardia delle foto a Mario (E294, Mario 04/11 18:2x: «mi stai rimandando le foto con lo scroll … a bassa risoluzione»). PreToolUse su SendUserFile: ogni PNG mandato a Mario dev'essere in alta risoluzione (larghezza almeno 700 px, cioè telefono a 2x) e NON una 

## PostToolUse
- `scorta.py` tool 2 · su: Edit|Write|Bash|NotebookEdit · muto · Scorta automatica (D27, autorizzata da Mario il 10/10/2026): se i token finiscono di colpo, su GitHub c'è già tutto. scorta.py msg (UserPromptSubmit): salva l'ultimo messaggio di Mario in .git/scorta-msg.md (fuori dal progetto). Poi fa subito anche la scorta: 
- `soglia-riassunto.py` tool 2 · su: tutto · scrive alla chat · Soglia del riassunto: il «come» della Compattazione Ynoy (regola 🔒 di REGOLE.md, skill `compattazione`). Nato il 21/12/2026 (C17 Q5) dalle sole parti del riassunto del vecchio hook della soglia. Argomento: nessuno = UserPromptSubmit · «tool» = PostToolUse · «c
- `turno-breve.py` tool 2 · su: tutto · scrive alla chat · Turni brevi (C218, E129; Mario 21/10: «quello che consuma meno token… trova un sistema»).
- `spreco-token.py` tool 2 · su: tutto · scrive alla chat · Guardiano dello spreco di token (C433, Mario 03/11: «una regola che verifichi lo spreco di token in generale per account, sessione, per qualsiasi situazione, e me lo segnali se vedi anomalie; la regola stessa non deve sprecare token»).
- `controlla-js.py`  · su: Edit|Write · ferma · Dopo Edit/Write di un file .js (anche .mjs, .cjs) del codice: `node --check` (solo sintassi, ~50 ms), poi ESLint se il progetto lo ha (`node_modules/.bin/eslint` + `eslint.config.js`, #296): nomi non definiti, chiavi doppie… (~0,3 s).
- `piano.py` scritto 2 · su: Edit|Write · nega · ferma · scrive alla chat · C487 R2 · Sigillo e fermo del piano «Fable pensa, Opus esegue» (skill `fable-opus`; piano di Fable, Giri 45).
- `file-snelli.py` 2 · su: Edit|Write|Bash · scrive alla chat · File di lavoro snelli (C220, Mario 21/10: «tieni tutti i file che crei ottimizzati se no va a finire che tra mesi sono pieni di spazzatura… se è necessario si lascia»).
- `cancello-fatto.py` commit 2 · su: Bash · ferma · scrive alla chat · Cancello del «fatto» (hook Stop, C214 c, Mario 21/10): niente «fatto» sul codice senza una prova riuscita dopo.
- `ora-futura.py` 2 · su: Bash · scrive alla chat · Ora nel futuro (kit 38.30, E399).
- `uscite-corte.py` 2 · su: mcp__claude-code-remote__set_session_title · muto · Uscite corte (C575 fase 2, punto 6): accorcia la risposta di strumenti che rispondono lungo senza dire niente di utile.
