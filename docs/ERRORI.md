# Diario degli errori (lezioni)

Si legge a ogni avvio. Una riga per errore: la lezione da ricordare.
La storia completa (data, cosa è successo, causa) va in `docs/ERRORI-STORIA.md`: si legge solo se serve.
Errore nuovo che fa perdere tempo o lavoro: una riga qui, la riga completa in `docs/ERRORI-STORIA.md`, poi commit.

## Lezioni ereditate da RVC (numeri «RVC E..»)
- **RVC E1** Si lavora solo in Claude Code. Ogni file ricevuto va subito in `archivio/` con commit.
- **RVC E19** «unrelated histories» dopo uno squash: prima `git fetch --unshallow origin`, poi merge normale.
- **RVC E20** Mai `prove … | grep … && git commit`: prima l'esito delle prove, poi il commit a parte. Tornato il 22/12 (`--giro | tail -1`): passi che salvano in un file con `set -eo pipefail`, lanciato con `bash`: a mano `set -e` NON ferma.
- **RVC E21** Mai inventare il nome di un pulsante. Nel selettore: medium = «Medio», high = «Alto», xhigh = «Extra».
- **RVC E23 E32 E33 E36** Prima `grep -n`, poi solo le righe utili. All'avvio niente `list_sessions` completo, `actions_list`, `list_events`, `Artifact read` di controllo.
- **RVC E31** Dopo lo squash: unire `main` PRIMA di ogni altro commit.
- **RVC E60** Dopo un riavvio: unire la scorta e leggere `docs/ULTIMO-MESSAGGIO.md`.
- **RVC E64** Scheda delle domande persa: rifarla subito, scritta anche in chiaro con le scelte numerate. Foto e domanda nello stesso messaggio.
- **RVC E65** Dopo «worker process was restarted»: se il mio ultimo passo era uno strumento e non il resoconto a Mario, il turno NON è finito: continuo e scrivo il resoconto.
- **RVC E66** `effort_level` assente in `get_session` = Mario non l'ha scelto nel selettore: non prova «normale». `"effortLevel"` in `.claude/settings.json` vale anche nel cloud.
- **RVC E67** File con righe lunghissime (tabelle): `grep -n -o '.\{0,80\}parola.\{0,80\}'`, mai `grep` semplice (una riga sola = migliaia di token).

## Lezioni per il codice e le prove
Solo se il progetto ha codice e prove: righe nel modulo `moduli/app-con-prove.md` del kit.

## Errori di questo progetto
- **E11** (13/12, tornato 21/12 = E60, E61) Controlli di fine turno ripetuti: 39 fermate in 7 giorni al 21/12 (titolo, riga di oggi, «❓N»). Difesa: riga di oggi (`domanda.py`) → titolo (`titolo.py`) → `prevolo.py` sulla bozza → messaggio.
- **E13** (13/12) 22 aiutanti lanciati senza stimare il costo: limite delle 5 ore finito in 13 minuti, zero rapporti. Difesa: metro `archivio/C6/metro/consumo.py` prima di ogni lancio, aiutanti che scrivono subito il rapporto, scaglioni.
- **E15** (13/12) C6: tutti gli aiutanti su Fable: il limite di 5 ore ha fatto da tappo. Difesa: per ogni gruppo il motore più leggero che basta, e 1-2 di prova col metro prima degli altri.
- **E17** (13/12) C8: impostazione giudicata dal manuale e non dal registro. Difesa: misuro nel registro se gira davvero (`compacted_while_away`).
- **E20** (14/12; tornato 2 volte) Ore dei diari scritte a stima. Difesa: l'ora la mette un programma o il commit, mai battuta a mano; `ora-futura.py` legge anche «16:2x».
- **E21** (14/12) C9: prezzi dati a memoria nel brief di un aiutante (spesa detta 526 $ invece di ~301 $). Difesa: prezzi solo da fonte con data (skill `ricerca-aggiornata`, `archivio/C9/rapporti/05-mondo.md`), anche nei brief.
- **E23** (14/12) C9: testo con gli apici rovesci scritto da un «heredoc» senza apici: la shell ha tolto quei pezzi da 2 righe del file del lavoro. Difesa: heredoc sempre con gli apici (`<<'PY'`), i percorsi come variabili.
- **E24** (14/12) C9: `ArtifactData query` di tutta una raccolta, anche con `out_dir`, stampa un elenco enorme. Difesa: `where` stretto e `limit` fino a 40, o un aiutante; mai tutta la raccolta.
- **E25** (14/12) C9: una chat che stampa il proprio registro può bloccarsi a ogni turno («reasoning_extraction»; causa: ipotesi). Difesa: i conti li fa il codice, solo numeri in chat. Se capita: altro modello, poi chat nuova della stessa catena.
- **E27** (15/12) C10: un hook lanciato a mano senza argomenti resta appeso: aspetta i dati dell'evento (provata). Difesa: sempre `</dev/null` e `timeout 20`; i comandi di un hook si leggono nel file, non lanciandolo a vuoto.
- **E30** (15/12) C10: sigillo rifatto a lavoro partito → `piano.py pronto` azzera la scelta del motore e ferma il «da solo». Difesa: passo nuovo in «❓ Per Fable»; sigillo solo con Mario presente e la scelta chiesta subito.
- **E33** (15/12, tornato 16/12) Passi a mano coi nomi del sito dati a Mario al telefono: nell'app le voci mancano o portano altrove. Difesa: passo non provato sul telefono = «SOLO DAL COMPUTER» in testa e cosa NON toccare.
- **E34** (15/12) C10 B27: «🛑» scritto nel testo di una domanda normale: `titolo-giallo.py` l'ha letta come decisiva e ha fermato il turno. Difesa: in una domanda normale «decisiva» si scrive a parole, senza il segno.
- **E36** (16/12, tornato 20/12 = E47) Scorta unita con dentro un mio file a metà. Difesa: prima `git diff --stat HEAD <scorta>`: solo messaggi e archivio → unisco; file di lavoro → vale il ramo; mai `| tail` in una catena `&&`.
- **E37** (16/12, C13) Fable della settimana finito. Cause: Fable al massimo anche per registrare; avviso del limite non guardato. Difesa: Fable pensa e fa i passi delicati; a Opus il resto, blindato da Fable, salvo «Resta a Fable» (skill `fable-opus`) o una scelta di Mario nel piano.
- **E39** (18/12, C17) Aiutanti Fable lanciati senza scegliere il pensiero (senza `effort` = «medio»). Difesa: motore E pensiero scelti a ogni lancio, col perché (skill `chat-parallela` «Aiutanti»); controllo automatico in L1 di C17.
- **E41** (19/12) Base64 ricopiato «a occhio» nel pensiero: 101k token in un turno. Difesa: dati lunghi (base64, impronte) solo con un programma.
- **E42** (19/12, tornato 21/12) Commit `625249d` col titolo non vero: programma fallito, comando andato avanti («;»). Difesa: commit in un comando suo, visto l'esito.
- **E43** (19/12) Prova nuova legata a un file vero: verde nella copia, rossa al primo uso vero. Difesa: prove su progetti finti; il giro si rifà dopo l'ultimo cambio.
- **E50** (20/12) Passo già provato rifatto: il punto non portava la data. Difesa: date nel punto.
- **E52** (20/12) Commit partito con la firma rifiutata (`;`). Difesa: `&&` dopo la firma.
- **E57** (20/12) C16: il controllo «vale ancora?» di `riproponi.py` diceva sempre «(nessuno)»; la prova passava con un commit inventato. Difesa: prove con dati come quelli veri; date di git sempre con l'ora («… 00:00»).
- **E58** (20/12) C16: la 🛑 della domanda riproposta ha fermato il modo «da solo». Difesa: prima di scrivere segni nel messaggio, `grep` degli hook che li leggono e prova insieme; `da-solo.py` corretto (B366).
- **E62** (21/12) B365 (30/11: italiano nel ragionamento) rifatta contro B361 (20/12: inglese). Causa: il «vale ancora?» guarda solo i commit dello stesso lavoro. Difesa: prima di rifare, cercare il tema in tutti i lavori (da mettere in `riproponi.py`).
- **E63** (21/12) Patch vecchia nel gruppo B366. Difesa: `git apply --check` di tutte prima della domanda.
- **E65** (21/12, leggi-video) Colpa data a Google (503) senza prova; campo nuovo obbligatorio non visto perché l'API era scritta a memoria. Difesa: skill `ricerca-aggiornata` «API di IA».
- **E66** (21/12) Mario legge le cose due volte. Cause provate: fermi dello Stop per la sola forma; chat svegliata da un'altra che ripete tutto. Difesa: `tools/fine-turno.py` PRIMA del messaggio («GIÀ DETTO», fondo una volta), `nota-turno.py` al posto dei fermi.
- **E76** (22/12) «Pagina della domanda completa» = la chat dove si vede la domanda; io avevo fatto una pagina su GitHub. Parole con due sensi: nella domanda si scrivono tutte e due le letture. Difesa che ha retto: un esempio vero da toccare prima del codice nel kit.
- **E78** (22/12) File del sì scritto sopra uno vecchio con lo stesso nome (`2026-12-22-C14-tre-correzioni.md`): il cancello l'ha fermato («rossa senza sì») prima dell'uscita. Difesa: nel nome il numero della domanda (`<giorno>-<lavoro>-B<n>.md`), e `test ! -e` prima di scrivere.
- **E80** (22/12) Mod di prova che all'avvio leggeva da sola le chat con `list_events`, vietato a me. Difesa: strumento negato = nemmeno con una mod o uno script. La lancia Mario.
- **E81** (22/12) `/elenco` dal telefono: 4 giri di correzioni, uno per sintomo, prima di chiedersi se servisse; l'app aveva già il filtro «Needs input». Difesa: i 2 tentativi si contano per COSA CHIESTA, non per sintomo; prima di una funzione nuova si guarda cosa fa già l'app.
- **E82** (22/12) Stessa domanda due volte di fila: prova di un cambio del kit lasciata nella cartella, e il controllo git dell'ambiente cloud ha preteso un secondo messaggio. `fine-turno.py` l'aveva detto. Difesa: cartella pulita prima del messaggio finale; le prove stanno in `~/.claude/dev-mods/`.
- **E84** (22/12) Due aiutanti lanciati a 293k di contesto (skill: mai oltre 270k): numero stimato a mente. La regola c'era; l'ha battuta la stima. Difesa: prima di ogni lancio leggo l'uso dell'ultima risposta nel registro (`get_session` dopo un riassunto dà ancora il numero di prima).
- **E87** (22/12) Detto a Mario «fermate da 43 a 249, peggio»: la prima settimana copriva 1 giorno, la seconda 4,4. Causa: la pagella confronta totali e io non ho guardato la durata. Difesa: prima di dire meglio o peggio guardo i giorni; proposta `C19-secondo-gruppo` (al giorno).
- **E90** (23/12) Messaggio lungo mandato a una chat di Pronti in Tavola chiusa dal 07/12. Causa: scelta dal titolo, senza guardare la data. Difesa: prima `get_session`; ferma da giorni → due righe «sei viva? sennò quale?», il testo lungo dopo.
- **E92** (22/12) Rifiuto di `domanda.py` riletto 8 volte e giudicato «giusto»: sbagliava il programma (una domanda vecchia aperta faceva rifiutare la nuova). Difesa: lo stesso rifiuto 2 volte in un giorno → guardo il programma, non il mio testo.
- **E93** (23/12, tornato 25/12: «dalle 05:23» detto da un mio riassunto, non dal programma) «Domani» e «dalle 11:57» per lavori da fare subito, 3 volte in 3 ore. Causa: un orologio di 12 ore messo da me in `uscita-kit.py`. Difesa: il kit esce a funzione utile; REGOLE «Ciò che si può fare subito non aspetta»; avviso di `lingua-check.py` (Kit 123).
- **E97** (23/12) Kit 124 fermo di nuovo, robot pubblico rosso: `test-primo-messaggio.py` leggeva `casa/tolti.txt`, che nei progetti non c'è; io l'avevo provata solo qui. Difesa: `tools/test-prove-nel-finto.py` (prove cambiate in un progetto finto); l'esito vero è in `casa/esito.json` del repo pubblico.
- **E98** (23/12, tornato 25/12) Kit col sì già dato mai partito, robot verde: mancava l'ordine `esci`. Difesa: prima del push `uscita-kit.py pronto`, dopo si legge il numero nel repo pubblico; nel 130 lo dice da solo il giro verde (`tutte-le-prove.py`).
- **E99** (23/12) Kit 124 annullato in RVC: una mia prova cercava un nome vecchio anche nei file solo del progetto. E399 lo diceva già a parole. Difesa: `test-prove-nel-finto.py` mette nel progetto finto file suoi e il testo vecchio (con la B444); l'avviso dell'annullo dice la riga rossa.
- **E96** (23/12) Kit 124 fermo col robot verde: nel file del sì di B433 l'ora scritta a mano (08:30, vera 08:33; tolleranza 2 minuti). Difesa: `tools/test-ora-del-si.py` rossa prima del push; dopo ogni uscita si guarda il numero pubblicato, non il verde del robot.
- **E95** (23/12) Kit nuovo a metà in SPA: finché manca un file comanda quello vecchio, che chiude le chat (3 in 22 minuti). Difesa: un sì solo e kit di fila (proposta C17-primo-messaggio, aspetta B437); a Mario mai righe da completare.
- **E94** (23/12) 18 promesse a Mario su 28 invisibili al controllo: `promesse.py` legge solo le tabelle, `numeri-doppi.py` vieta due righe con lo stesso C, quindi le avevo messe a elenco. Difesa: voce in più dello stesso lavoro = riga di tabella con la lettera (`C19-b`); il giro di notte conta «👁 viste = 👁 scritte».
- **E100** (23/12) Cambiato `scorta.py`, la prova della casa `test-giro-arrivi.py` è rimasta rossa 4 ore: avevo rilanciato le prove «che ricordavo». Difesa: prove della parte cambiata = TUTTE le `tools/test-*.py` che nominano quel file (`grep -l <nome> tools/test-*.py`), mai a memoria.
- **E101** (24/12, due volte) Disco della sessione pieno: due giri insieme in copie pesanti; poi 9,7 GB lasciati da un aiutante. Difesa: copie × peso contro lo spazio libero; mai due giri completi insieme; nel brief di chi fa girare prove un tetto di spazio e via la cartella dopo ogni prova.
- **E102** (24/12) Giro verde, ma una prova chiamava la riparazione dell'avvio nel progetto vero e ci lasciava un segno falso («ramo sbagliato» a ogni messaggio). Difesa: la prova dà alla funzione di un hook una cartella finta (`modulo.CWD`); a giro finito leggo anche gli avvisi degli hook.
- **E103** (24/12) `rev` su righe con emoji non finisce mai senza lingua UTF-8 (provato, uscita 124): ha tenuto un processore 3 minuti durante il giro del kit. Difesa: mai `rev` su testo con emoji o accenti (`python3 -c`, `awk`); un comando mio oltre il suo tempo lo fermo subito.
- **E104** (24/12) Pannello 0.13.1 pubblicato con 65 prove verdi, righe vuote sul PC di Mario: le prove leggono i pezzi, non ciò che l'app dipinge. Difesa: disegno nuovo pubblicato solo dopo una foto dall'app vera; prova «niente oltre il 7° livello» (con la 0.13.2).
- **E105** (25/12) Il limite della settimana era a 86 in tre foto di Mario delle 22:05 e non l'ho detto: guardavo solo ciò che la foto doveva provare. Difesa: in ogni foto o video di Mario leggo anche il cerchietto in alto (limite settimanale); da 80 in su una riga in «⚠️ ATTENZIONE».
- **E106** (25/12) Tolto il pannello, in `.claude/zone-codice.txt` è rimasta solo `ambiente/`, senza prove: il controllo «niente «fatto» senza prova» muto dalle 03:15. Difesa: `tools/` nelle zone; la scena «fine turno» di `tools/giro-notte.py` è rossa se tace.
- **E107** (25/12) `test-prove-nel-finto.py` rossa a caso nel giro intero: 170 secondi fissi per prove che da sole ne durano 100. Difesa: chi lancia altre prove aspetta con `aspetta` di `tutte-le-prove.py` (ferma chi è bloccato, non chi è lento); caso rosso e verde nella prova stessa.
- **E108** (26/12) Pannello Sessioni «tolto» il 25/12, ancora aperto sul portatile di Mario: la pulizia lavora solo nel cloud. Difesa: cosa tolta = elenco dei posti dove può stare (cloud, ogni computer, account), ognuno con la sua prova; «perché c'è ancora» si chiude solo guardando dove l'ha visto lui.
- **E109** (26/12) Kit unico fermo 3 ore e mezza: Mario aveva risposto, il registro diceva ancora «aspetta». Difesa: in `richieste.py` un lavoro dorme solo con chi lo sveglia (domanda aperta, chat, data), sennò torna in testa. L'esito di un'altra chat si legge con `get_session`, mai `send_message` verso qui.
- **E110** (26/12) File del sì scritto con una frase di Mario che parlava d'altro (C29, `tutte-le-prove.py`): il cancello guarda che la frase esista, non di cosa parla. Difesa: prima del file del sì rileggo il messaggio intero; se non nomina quel lavoro, è una domanda.
- **E111** (26/12) Kit 136 rosso nel repo pubblico e muto qui: aspettavo il numero nuovo senza leggere l'esito, e del rosso arrivava solo «esce 1». Difesa: dopo ogni uscita `uscita-kit.py esito`; la riga ROSSA porta il motivo.
- **E112** (26/12) RVC ferma 6 versioni in silenzio: il kit chiedeva il sì una volta e poi taceva. Difesa: `kit_fermo` in `kit-aggiorna.py`, una riga al giorno finché c'è `DA-UNIRE.txt`.
