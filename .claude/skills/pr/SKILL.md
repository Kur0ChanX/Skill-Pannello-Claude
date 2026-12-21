---
name: pr
description: "Usala prima di aprire o segnare pronta una PR, prima di un push che può far partire le prove e quando arriva l'esito di un giro: bozza, un solo giro, unione col verde, urgenze."
---

# PR, prove su GitHub e minuti

Le regole corte sono in `docs/kit-progetto/REGOLE.md` («Rami e PR»); qui la procedura. Passi tecnici del progetto, se ci sono: skill `unione-pr` (unione e intoppi) e `minuti-github` (conteggio).

## Minuti: contano QUANTE volte girano le prove, non quanto durano
1. Un solo giro completo per versione, fuori, dove dice `REGOLE.md` «Rami e PR» (e lo smistatore del progetto, se c'è).
2. Le prove partono solo a PR aperta, riaperta o segnata pronta: niente `synchronize`, quindi un push su una PR pronta non fa partire niente.
3. Unione solo col verde sull'ultimo commit; dopo un push, bozza → pronta per un giro nuovo.
4. Mario vede subito ogni modifica: ogni push del ramo che tocca l'app la pubblica sull'anteprima (solo costruzione, niente prove); il sito vero cambia a versione finita, le urgenze subito. A Mario dico l'indirizzo e cosa provare.
5. Pochi lavori (job) per workflow: ognuno si arrotonda al minuto e rifà l'installazione; niente calendari giornalieri se non servono; minuti contati per lavoro.
- Conteggio e scelta del posto (skill `minuti-github`, se c'è: smistatore fra contenitore, Blacksmith e GitHub): all'avvio solo se dopo l'ultimo conteggio scritto è partita una PR, e prima di ogni push che fa partire le prove. Oltre 2000 minuti nel mese: niente giri sui computer di GitHub fino al 1°.

- **Ordine dei posti per il giro completo (C482, Mario 11/11 06:13 «prima mio pc poi black poi github server»)**: PC di casa → Blacksmith → GitHub. Giro dato al PC di casa: dopo 3 minuti `python3 -I tools/giro-partito.py <PR>`; CEDI (E473: PC acceso ma tenuto dal Guardiano, che parte a ogni push di `versioni.js`) = si annulla quel lavoro e la versione gira sul PC, il Guardiano si rilancia dopo l'unione (righe del programma); OCCUPATO (I22: PC acceso che sta finendo un altro giro; il programma dice verso che ora si libera) = si aspetta, il giro in coda parte da solo, a Mario la riga del programma; RIPIEGA (PC spento, in pausa, occupato a lungo: il motivo VERO lo scrive il programma, che legge anche il server dei giri) = una riga a Mario col motivo vero, mai «spento, staccato o occupato» insieme, via l'etichetta `giro-casa`, PR in bozza, poi `python3 -I tools/scegli-giro.py versione --senza-casa` e si segue quello che dice (Blacksmith, poi GitHub). Mai aspettare un PC spento, mai chiedere a Mario di accenderlo per un giro.

## Dalla bozza all'unione
1. PR verso `main` in **bozza** (draft) mentre lavoro: in bozza le prove su GitHub non partono.
2. Prima di ogni push, in locale: unità, regole, build e prove nel browser della parte cambiata. Mai «[skip ci]» nei commit, nemmeno di soli documenti (F04): i workflow su push hanno già `paths`, un commit di soli documenti non fa partire niente; nello squash GitHub lo incolla e `main` non pubblica. La guardia lo ferma. Numeri doppi (voce C di Da fare, versione dell'app: due chat sullo stesso ramo, kit 37.2): li ferma l'hook `numeri-doppi.py` prima del push; a una il primo numero libero (dopo `git fetch` e `git grep`) e «era Cxx doppio»; cosa guarda: `.claude/numeri-doppi.json` del progetto (senza: solo `docs/DA-FARE.md`).
3. Versione finita: foto dell'aspetto già approvate da Mario, prove verdi come al punto 2, `docs/DA-FARE.md` e novità aggiornati (numero e storico: skill `versioni`) (ogni voce con «👁 Lo vedi» della versione è dentro, o a Mario dico perché no). Cose di Mario aperte (B358): `python3 -I .claude/hooks/avvio-check.py --tutte <C del lavoro>`; uscita 1 → nelle novità e nella PR «a metà: aspetta Mario su …», con l'elenco. Testi delle novità: chiari e professionali, da aggiornamento d'app; mai far capire che ci parliamo (niente «come chiesto», nomi, sessioni); permessi e controlli sulle persone solo nei dettagli dello sviluppatore.
4. **Ramo-copia**: `versione-vNN` = copia del commit provato, push; la PR parte da lì. Il ramo comune resta libero, codice compreso, anche col giro in corso (entra nella versione dopo). Con la PR pronta niente push su `versione-vNN`: per una correzione la PR torna prima in bozza.
5. Prima di segnare pronta: `git log -1 --format=%s origin/versione-vNN` senza «[skip ci]» (la guardia ferma `create_pull_request` non in bozza e `update_pull_request` `draft: false` se l'ultimo commit del ramo su GitHub lo porta, C413). Poi push e PR aperta già pronta (`create_pull_request` `draft: false`, o `update_pull_request` `draft: false`): parte UN giro. Dopo 1 minuto controllo che il giro sia partito.
6. Esito: si legge UNA volta, all'evento `check_suite` o dopo ≥15 minuti dal push (`get_check_runs` sul commit del giro, anche se dopo ci sono commit di soli documenti), oppure con un ciclo in sottofondo che costa zero token. Mai letture ripetute in chat, mai sveglie sotto i 50 minuti per guardare GitHub (la ripresa dei turni brevi è un'altra cosa).
7. A Mario, con la versione in attesa: «fine giro alle HH:MM → se verde pubblico subito; se rosso ~2 ore», con l'ora massima e il perché di un ritardo, mai solo «ancora in corso». Una versione alla volta.
8. Giro completo finito e TUTTO verde sull'ultimo commit (fuori, dove dice lo smistatore; senza minuti fuori in locale: `REGOLE.md` «Rami e PR») → unisco io, da sola, sempre (squash) con un `commit_message` scritto da me (un «[skip ci]» incollato salta la pubblicazione); poi una riga a Mario. Nello stesso turno il **nastro delle versioni** in cima a `docs/DA-FARE.md` (sempre 3 righe: `🚀 Online: v<N> · <segno> <Nome> <numero> · <gg/mm hh:mm> · <3 parole>`, `🧪 In prova: v<N> · <segno> <Nome> <numero> · <3 parole>`, `⏳ Dopo: …`, es. «⏳ Dopo: v119 · 🟢 Principale 466 · …»; una versione appartiene a una sola catena alla volta) e la notifica sul telefono «🚀 v<N> online · <segno> <Nome> <numero> · <3 parole>»: li ricorda l'hook `nastro-check.py`. Anche PR aperta o versione passata a un'altra catena → nastro nello stesso commit, e la catena con una versione in prova lo scrive nel titolo («· v<N> in prova»). Rosso, annullato o non finito → non unisco: correggo in bozza e rifaccio un giro. Niente giro doppio dopo l'unione.
9. Subito dopo l'unione, prima di ogni altra modifica: `git fetch origin main && git merge origin/main` nel ramo comune e push; controllo che la pubblicazione parta e guardo il sito vero. Le promesse della versione (`python3 -I .claude/hooks/promesse.py --aperte`) le provo io sul sito vero e le chiudo («👁 Visto da Claude: <data> · <foto in archivio/, giro o commit>»): mai chiedere a Mario di guardare (skill `domande` «Controlli 🔎»); a Mario dico cosa resta aperto. All'altra chat un `send_message` (cortesia: mai aspettarla).

## Quando si pubblica
- Giro su Blacksmith (minuti liberi) o in locale: si pubblica appena il giro completo è verde, a ogni ora, senza fasce.
- Solo se il giro deve usare i minuti di GitHub vicini a 2000: al massimo una versione per fascia, ora italiana: mattina (fino alle 13), pomeriggio (13–18), sera (dalle 18); fascia già usata → ramo-copia e PR aspettano la fascia dopo (prima della PR `git log origin/main --since=<inizio fascia>` senza versioni). Le urgenze della corsia sotto sono sempre fuori dal conto.
- La versione porta tutto il lavoro pronto delle chat sul ramo.
- **Via di mezzo** (C493): una versione quando c'è un gruppo di pezzi finiti e approvati, non a ogni pezzo e non dieci lavori insieme; i lavori a metà entrano spenti dagli interruttori, niente tagli della versione. In stagione (quando l'app si usa ogni giorno sul lavoro vero) decide Mario quando pubblicare: la versione pronta e verde aspetta il suo sì, le urgenze no.
- **Destinazione giusta** (prima pubblicazione di un progetto; cambio di workflow, `.firebaserc`, `wrangler.toml` o segreti; ogni pubblicazione a mano): account e progetto li leggo nei file (`.firebaserc`, `wrangler.toml`, nomi dei segreti nel workflow), mai a memoria né da un'altra chat; devono essere quelli del cliente (`REGOLE.md` «Ogni progetto i suoi limiti»). Diversi o in dubbio → mi fermo e lo dico.

## Corsia urgenze
Urgenza di sicurezza = dati visti da chi non deve, permessi sbagliati, dati persi, app ferma. Non aspetta il lavoro dell'altra chat. La correzione va sul ramo comune: push, `send_message` all'altra chat, riga nella voce della versione, riga «URGENZA» in `docs/CHI-FA-COSA.md`. Poi:
1. PR della versione col giro in corso, giro verde → unione e subito una versione con la sola urgenza.
2. PR della versione col giro in corso, giro rosso → la correzione entra in `versione-vNN` e la PR rifà il giro.
3. Nessuna PR → versione con la sola urgenza, subito: ramo-copia da `origin/main` + `git cherry-pick` della correzione.

## Push
- Prima di ogni push: `git fetch` e merge normale (il lavoro di un'altra chat si unisce così); prima guardo l'esito delle prove, poi commit e push in un comando a parte.
- **Fa quello che ha chiesto Mario?** (Mod Claude 13/12, da Northstar crosscheck, MIT, senza aiutanti): prima del push di codice rileggo le sue parole in `docs/lavori-in-corso/<C>.md` e segno cosa manca, cosa non era chiesto, cosa è fatto male, con la sua frase accanto.
- Push di soli documenti sempre ok: non fanno partire le prove.
- Rami a parte, mai cancellati a mano (solo «Pulisci le scorte», ogni notte con `--unite` (all'avvio no: `avvio-check.py`, C469 L5), toglie le `scorta-*` già nel ramo o di sessioni chiuse col solo commit automatico, C352, C469): scorte per sessione `scorta-<ruolo>-<AAAAMMGG>-<id>/<ramo>` (C352; le vecchie `scorta-<ruolo>/<ramo>` e `scorta/<ramo>` non si scrivono più, si leggono ancora), rami-copia `versione-vNN`, copie `vecchio-…` dell'hook di avvio.
- Un push con l'albero dei file identico al precedente (es. unire una scorta vuota) non conta come «solo documenti»: con zero file cambiati il giro può essere completo.

## Lezioni dal diario
- **E328** «Pubblica ora» col giro in corso: PR 146 unita e a Mario «pubblico adesso», ma il controllo F02 ferma la pubblicazione su `main` fino al giro verde (10/11 11:49). Prima di promettere «ora» guardo F02; più veloce solo il lancio a mano (urgenze), col sì di Mario.
- **E256** Dopo `git merge origin/main` (squash di un ramo-copia vecchio) un file tolto nel ramo DOPO la copia torna senza conflitto: controllo sempre `git diff <punta prima del merge> HEAD` = vuoto (#503: `C57-pezzo1.patch` tornato, tolto di nuovo).
- **E210** Correzione urgente di ciò che Mario vede: la pubblica SUBITO la chat che l'ha fatta (PR sua), senza ok; prima di ogni versione niente di già visibile sparisce (prova nel browser coi casi brutti) e ogni cosa tolta è nelle Novità.
- **E252** Dopo l'unione l'ESITO di ogni giro su `main` (sito, regole, Worker), non solo la partenza: v119 regole rosse (indice mancante) viste da Sentry 1 ora dopo.
- **E83** Un push con l'albero identico al precedente (es. scorta vuota) fa girare il giro completo con zero file cambiati (~15 min). Con una PR pronta non pushare una scorta vuota (o riuso dell'esito verde, C109).
- **E164** Dopo ogni modifica a `VERSIONI` o a qualsiasi file, prove dell'app prima del push, anche per «solo testo» (Novità oltre 130 caratteri = giro rosso). Ogni voce 🔴 o 🐞 di `docs/DA-FARE.md`: frase semplice in `atlante/atlante.json` `lavoriFacili`, stesso commit.
- **E136** Permessi, profili, Visione, limiti: mai nelle righe `facile` delle Novità, solo in «Tutti i dettagli» (li vede solo lo sviluppatore).
- **E312** Push sul ramo-copia di una PR = nessun giro: `prove.yml` parte solo ad apertura o «pronta» (#146: un'ora persa ad aspettare). Dopo il push di una correzione: `actions_run_trigger run_workflow prove.yml` sul ramo-copia, poi `get_check_runs`.
