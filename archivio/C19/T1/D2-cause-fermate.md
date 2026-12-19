# D2 · Perché scattano le 3 fermate (19/12/2026)

## 1. Dove nasce il conto
- Scrive l'avviso: `.claude/hooks/spreco-token.py`, funzione `conti_avvio` (riga 918), testo alle righe 1015-1021. Codice «Mod Claude 12/12» (riga 64). Soglia `RIPETUTI_VOLTE = 4` (riga 63): si mostrano i primi 3 motivi con almeno 4 volte; un segno `ripetuti-<oggi>` in `.git/consumo/` lo limita a una volta al giorno (1014, 1023-1027).
- Fonte: i totali di sessione `archivio/consumo/AAAA-MM-GG-<sessione>.json` (riga 923), più `.git/consumo/*.json` (riga 932, `cartella_consumo` riga 339) e il ramo su GitHub (`consumo_del_ramo`, riga 856). Finestra: da ieri a 7 giorni prima (riga 940), cioè 12/12-18/12. Campo letto: `blocchi` (riga 962-965). I numeri dopo il nome sono sommati in «N» (`blocco_normale`, riga 887).
- Chi riempie `blocchi`: `conta_blocchi` (righe 418-461, chiamata a riga 563, a ogni fine turno). Legge il registro `.jsonl` della sessione: i messaggi di sistema «Stop hook feedback: [command hook N]: testo» (`blocchi_dello_stop`, riga 407). Il nome è «Stop N · prime 5 parole del testo» (riga 435). N = posizione (da 1) dell'hook nella lista `Stop` di `.claude/settings.json` (riga 123): 8 = `titolo-giallo.py` (riga 163), 10 = `promesse.py` (riga 173).
- Esempi (ultimi 3 per nome e per giorno) in `esempi_blocchi` dei totali, riga 439-441.
- Controllo dei conti: somme dei totali 12/12-18/12 = 31, 22, 17; sessioni 2421403c, 65300bd8, 02fc46b3 (3). Corrispondono all'avviso.
- Limite: sul disco c'è un solo registro, `/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl` (sessione 02fc). Le altre due sessioni (65300bd8 e 2421403c) non hanno registro qui: di quei casi ho solo l'avviso copiato nei totali, senza l'esito.

## 2. Hook, condizione, testo

### «Stop 10 · Promessa a Mario senza voce» = `.claude/hooks/promesse.py`, `stop` (righe 247-262)
- Condizione: il messaggio finale (`last_assistant_message`) contiene una frase che promette qualcosa al futuro o al presente d'azione (modelli `PROMESSE`, righe 35-49: «caricherò, metterò, farò, porterò…» più «ò/emo/à/anno»; «vedrai, troverai, potrai»; «sarà pronto/online/fatto»; «lo/la/ti + metto/mando/porto/sistemo/correggo…»; «poi/dopo/appena/subito/stasera/domani… + metto/mando…»; «arriva/diventa/compare + appena/dopo/domani/nella vN»), e quella frase non ha già almeno 2 parole in comune col titolo o il «Lo vedi» di una voce 👁 aperta di `docs/DA-FARE.md` (`gia_aperta`, riga 207).
- Esclusi (`frasi_promesse`, righe 160-200): blocchi di codice, testo fra «», righe ❓…─── e 👉…───, «Aspettano te», righe che finiscono con «?», scelte «1 ·», «se dici/rispondi…», frasi negate, frasi che iniziano con «Se», «stima/ipotesi», e «ti mando/mostro…» se non parla dell'app.
- Blocca una volta sola per frase (`gia_vista`, `.git/promesse-viste.json`, riga 228). Non blocca al secondo giro.
- Testo intero (riga 259-262): «Promessa a Mario senza voce 👁 in docs/DA-FARE.md (C331): «<frase>». Nella sua voce (o in una nuova) scrivi «👁 Lo vedi: <dove la vede Mario> · prova: <foto o lettura dei dati veri>», commit e push; poi chiudi il turno con UNA riga che non ripete il messaggio. Se non è una promessa, chiudi con una riga sola.»

### «Stop 8 · Il turno finisce con una» = `.claude/hooks/titolo-giallo.py`, `main` (righe 267-333, avviso a riga 328)
- Condizione: il messaggio finale ha un blocco a inizio riga «❓», «👉 DA FARE TU» o «🔎 DA PROVARE» (`TOCCA_A_MARIO`, riga 57), oppure il titolo dato in questo turno è giallo, E manca almeno una di queste: (a) in questo turno nessun `set_session_title`; (b) in `docs/DA-FARE.md` «## 0. Aspetta Mario» nessuna riga «- » con la data di oggi (`manca_riga`, riga 308); (c) c'è un 🛑 nel messaggio ma la riga di oggi non ha 🛑 (`manca_stop`). Sessione col titolo rosso: silenzio. Una sola volta per turno.
- Testo: «Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «<titolo>»): <passi mancanti: rinomina la sessione col giallo/verde della catena (set_session_title) · scrivi in docs/DA-FARE.md sezione «## 0. Aspetta Mario» in cima una riga «- gg/mm · <segno> <Nome> <numero> · <cosa deve fare Mario>», poi commit e push · metti «🛑» nella riga di oggi>. NON riscrivere il messaggio: Mario l'ha già letto (E255…); chiudi con una riga di 3-5 parole (se un altro avviso di questo Stop chiede di riscrivere una parte, riscrivi solo quella). La prossima volta: PRIMA del messaggio finale.» (righe 313-333; frasi dei passi righe 314-326).

### «Stop 8 · Segno delle domande nel titolo» = `titolo-giallo.py`, `segno_domande` (righe 184-207), chiamata a righe 293-297 e 306-312
- Condizione: il titolo ha forma «<segno verde/giallo> <icona> <Nome> <numero> [❓N] · …» (`CATENA`, riga 179) e il «❓N» che ha non è quello voluto. N voluto = somma, sulle righe «- » di «## 0. Aspetta Mario» che contengono «<Nome> <numero>» (stesso nome e stesso numero della sessione; per «Principale» anche «#N»/«⭐N»), di «N domande» se la riga lo dice, altrimenti 1; le righe con 🔎 subito dopo la data non contano (`CONTROLLO`, riga 60). Se questa sessione non ha mai scritto in chat un blocco ❓/👉 DA FARE TU/🔎 (`chiesto`, riga 106), N = 0. Se N è 0 il titolo non deve avere ❓.
- Testo (due varianti, righe 296-298 e 309-310): «Segno delle domande nel titolo «<titolo giusto>» (era «<titolo attuale>»; C454: « ❓N» dopo il numero, N = risposte che Mario deve dare alle domande fatte in chat da QUESTA sessione (righe col suo nome e numero in «## 0. Aspetta Mario»), niente se non ne ha fatte; C536): rinomina SOLO col titolo «<giusto>» (set_session_title). NON riscrivere il messaggio; chiudi con 3-5 parole (se un altro avviso di questo Stop chiede di riscrivere una parte, riscrivi solo quella).» La seconda variante è più corta (cita solo C454).

## 3. Casi veri (registro 02fc46b3; ore UTC nel registro, +1 ora in Italia)
Dalle fonti: registro `.jsonl` righe indicate; riga = numero di riga nel file.

### Promessa a Mario senza voce (in questo registro solo 5 casi in tutto)
1. 18/12 12:43 (riga 191). Frase: «Il piano con Fable parte appena arrivano.» Dopo: riscritta la voce C17 in `docs/DA-FARE.md` con il «Lo vedi» (2 comandi Python su DA-FARE) e una riga di chiusura. CAMBIO VERO.
2. 18/12 13:08 (487). «Poi mando le 7 domande all'Officina r1 e ti faccio la prima domanda.» Dopo: 2 modifiche a DA-FARE (voce C17) e riga «Ho scritto la promessa nella voce C17…». CAMBIO VERO.
3. 18/12 16:10 (3502). «La metto fra le prove da fare, senza fretta.» Dopo: aggiunta una riga «- 18/12 · C17 · Prova, senza fretta…» in `docs/DA-FARE.md`. CAMBIO VERO (la frase era già sul fatto che la prova è in lista).
4. 18/12 23:56 (6893). «La tabella te la porto in un messaggio solo, insieme alla domanda, quando ho finito il lavoro di stanotte.» Dopo: scritta la voce 👁 nella riga `| C19 |` di DA-FARE. CAMBIO VERO.
5. 19/12 01:53 (9126). «Prima finisco il trasloco del kit via da RVC, poi correggo il kit.» Dopo: nessuna modifica a DA-FARE nei 120 passi dopo; un messaggio «Correzione al messaggio di prima…» e uno script per le risposte dell'Officina. SOLO TESTO (esito su DA-FARE non trovato).
Altri casi dai totali (senza registro, solo l'avviso): 12/12 08:41 «Il «» lo vedrai in una chat corta…»; 12/12 14:21 «Quelle piccole e sicure le metto subito; quelle grandi te le chiedo.»; 13/12 13:31 «L'ultimo… sta finendo; lo salvo appena arriva.»; 13/12 16:13 «Proposta: fra una settimana… ti porto un confronto»; 13/12 21:41 «Alla prossima pausa lunga la mod farà…»; 14/12 17:08 «Lo sistemo se una chat diventa circa 3 volte più lunga»; 14/12 20:17 «…li completo col rapporto del secondo giudice»; 14/12 22:43 «Dalla tua foto il blocco arriva dopo la misura…»; 15/12 21:06, 21:16, 21:24 («le chat già aperte prendono subito i programmi nuovi…»; «la seconda guardia resta spenta…»; «Il kit… deve aggiornarsi da solo… lo metto nel disegno»); 16/12 20:58 «Lo metto nello studio con Fable.». Molte sono spiegazioni, non promesse (esempi: 14/12 22:43, 15/12 21:06, 21:16).

### Il turno finisce con una… (in questo registro solo 2 casi)
1. 18/12 16:16 (3570). Messaggio con 💡 PARERE e un blocco ❓ (C17 D6). Titolo allora «📗 🧩 Casa del Kit r3 ❓1 · piano del kit». Dopo (7 secondi): modificata la riga ❓ in DA-FARE (sed) e rifatto `set_session_title` con lo stesso titolo «… r3 ❓1 …». Poi la chat si è riassunta. Cambio di titolo: nessuno (stesso testo); modifica di DA-FARE: sì, ma della riga della domanda. Classe: CAMBIO PICCOLO (titolo uguale).
2. 18/12 22:58 (5546). Messaggio con ❓ (richiesta di ok per salvare K6/K4). Dopo: nuova riga «- 19/12 · 📗 Casa del Kit r4 · 📮 B347 · ❓ C17…» in DA-FARE e titolo cambiato in «… r4 ❓2 …». CAMBIO VERO.
Altri dai totali (senza registro): 12/12 08:50; 12/12 13:22 (titolo «🟢 Principale r4 · Sforzo in uso»); 12/12 13:52 (mancava 🛑); 12/12 14:05; 13/12 09:19, 09:35, 19:56; 14/12 14:21, 16:05, 23:11; 15/12 09:01, 23:35 (mancava 🛑); 16/12 08:06; 18/12 12:37, 17:16. Tipico: titolo ancora verde con un blocco ❓ nel messaggio.

### Segno delle domande nel titolo (6 casi nel registro)
1. 18/12 15:22 (2704). Titolo «📒 Casa del Kit r3 · aspetta Fable» → voluto «… r3 ❓1 …» (riga di Mario aperta). Dopo: un solo `set_session_title`, chiusura «Titolo sistemato, aspetto Fable.». Cambio vero: solo il «❓1».
2. 18/12 16:42 (3991). «📗 Casa del Kit r4 ❓1 · piano del kit» → voluto senza ❓. Dopo: titolo senza ❓, «Ho tolto «❓1» dal titolo della chat.». (La chat si era appena riassunta: r3 → r4; le righe erano a nome r3.)
3. 18/12 23:22 (5787). «… r4 ❓1 …» → «… r4 ❓2 …» (da poco aggiunta la riga B347). Dopo: titolo cambiato, «Ho aggiornato il titolo della chat.».
4. 18/12 23:44 (6390). «… r5 ❓2 …» → «… r5 …». Titolo cambiato, «Titolo della chat aggiornato.» (r4 → r5 dopo riassunto: righe a nome r4).
5. 19/12 00:42 (7834). «… r7 ❓1 …» → «… r7 …» (r6 → r7 per riassunto). Dopo 3 minuti di altro lavoro, `set_session_title` col titolo senza ❓.
6. 19/12 10:18 (9292). «… r8 ❓1 · aspetta Mario» → «… r8 ❓2 …». Titolo cambiato, poi di nuovo cambiato a «❓1 · corregge i difetti» due minuti dopo (10:21).
Altri dai totali: vedi 12/12 08:54 e 08:57, 14:05, 23:45, 23:48 (ora «r4 ❓1» ↔ «r4 ❓2»); 13/12 09:00, 09:03; 14/12 21:44; 15/12 11:39, 12:12, 23:18; 16/12 11:34; 18/12 14:04. Molti sono il solito «❓N» che sale o scende di 1 quando Mario risponde o la chat si riassume.

## 4. Conti sui casi con registro (solo sessione 02fc46b3)
- Promessa a Mario senza voce: 5 casi → 4 con scrittura vera in `docs/DA-FARE.md`, 1 solo riga di chiusura/testo.
- Il turno finisce con una: 2 casi → 1 cambio vero (riga B347 + titolo ❓2), 1 piccolo (titolo uguale, solo ritocco di una riga ❓).
- Segno delle domande nel titolo: 6 casi → 6 titoli cambiati, ma il cambio è sempre solo il «❓N» (0 voci scritte in DA-FARE); 5 chiusure sono una riga di 3-5 parole; il caso 5 ha fatto altro lavoro in mezzo.
- Per le altre due sessioni (65300bd8: 27 promesse, 19 «turno finisce», 13 «segno»; 2421403c: 1, 1, 2; dai totali del 12-18/12) non c'è registro qui: non conto l'esito.

## 5. Segno delle domande: chi cambia il titolo
- Nessun hook riscrive il titolo. `titolo-giallo.py` solo blocca e chiede a Claude di rinominare (righe 293-297, 306-312). Unica scrittura automatica: `sessionTitle` in `inizio` (UserPromptSubmit, riga 257), solo se `.claude/progetto.json` ha «titolo_auto»: {«verde»: true}; spento di serie (riga 211-216, `acceso`).
- Altri hook sul titolo: `titolo-forma.py` (controlla la forma di `set_session_title` e `create_session`, `settings.json` riga 236), `uscite-corte.py` (accorcia la risposta dello strumento, riga 437), `handoff-check.py` (riga 252 legge i titoli dati), `ponte-riassunto.py` (riga 197 registra la chiamata). Nessuno cambia il testo del titolo.
- A scrivere il titolo è Claude con `set_session_title`; il numero «rN» sale a ogni riassunto automatico (nei casi 2, 4, 5 sopra il numero era appena salito).
- Il conto delle righe: `righe_aspetta` (`titolo-giallo.py` righe 162-176) prende TUTTE le righe che iniziano con «- » dentro la sezione «## 0. Aspetta Mario» (dal titolo `## 0.` al prossimo `## `). Poi `segno_domande` (righe 195-203) tiene solo quelle con «<Nome> <numero>» della sessione ed esclude solo la riga con 🔎 subito dopo la data. Quindi contano anche le righe 👉 (e ogni altra riga, senza ❓): sì; le 🔎: no. «N domande» nella riga conta N.
- Condizione aggiuntiva: se la sessione non ha mai scritto ❓/👉 DA FARE TU/🔎 in chat (`chiesto`) il segno è 0 anche con righe a suo nome (riga 198).
- Una riga ereditata da una sessione con numero diverso (r3 prima di un riassunto, r4 dopo) non conta più: il numero deve essere uguale.
