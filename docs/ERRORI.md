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
- **E20** (14/12; tornato 2 volte) Ore dei diari scritte a stima. Difesa: l'ora la mette un programma o il commit, mai battuta a mano; `ora-futura.py` legge anche «16:2x».
- **E21** (14/12) C9: prezzi dati a memoria nel brief di un aiutante (spesa detta 526 $ invece di ~301 $). Difesa: prezzi solo da fonte con data (skill `ricerca-aggiornata`, `archivio/C9/rapporti/05-mondo.md`), anche nei brief.
- **E23** (14/12) C9: testo con gli apici rovesci scritto da un «heredoc» senza apici: la shell ha tolto quei pezzi da 2 righe del file del lavoro. Difesa: heredoc sempre con gli apici (`<<'PY'`), i percorsi come variabili.
- **E24** (14/12) C9: `ArtifactData query` di tutta una raccolta, anche con `out_dir`, stampa un elenco enorme. Difesa: `where` stretto e `limit` fino a 40, o un aiutante; mai tutta la raccolta.
- **E25** (14/12) C9: una chat che stampa il proprio registro può bloccarsi a ogni turno («reasoning_extraction»; causa: ipotesi). Difesa: i conti li fa il codice, solo numeri in chat. Se capita: altro modello, poi chat nuova della stessa catena.
- **E27** (15/12) C10: un hook lanciato a mano senza argomenti resta appeso: aspetta i dati dell'evento (provata). Difesa: sempre `</dev/null` e `timeout 20`; i comandi di un hook si leggono nel file, non lanciandolo a vuoto.
- **E33** (15/12, tornato 16/12) Passi a mano coi nomi del sito dati a Mario al telefono: nell'app le voci mancano o portano altrove. Difesa: passo non provato sul telefono = «SOLO DAL COMPUTER» in testa e cosa NON toccare.
- **E36** (16/12, tornato 20/12 = E47) Scorta unita con dentro un mio file a metà. Difesa: prima `git diff --stat HEAD <scorta>`: solo messaggi e archivio → unisco; file di lavoro → vale il ramo; mai `| tail` in una catena `&&`.
- **E41** (19/12) Base64 ricopiato «a occhio» nel pensiero: 101k token in un turno. Difesa: dati lunghi (base64, impronte) solo con un programma.
- **E42 E52** (19/12, tornato 20 e 21/12) Commit `625249d` col titolo non vero: programma fallito, comando andato avanti («;»). Difesa: commit in un comando suo, visto l'esito. Dopo la firma sempre `&&`.
- **E62** (21/12) B365 (30/11: italiano nel ragionamento) rifatta contro B361 (20/12: inglese). Causa: il «vale ancora?» guarda solo i commit dello stesso lavoro. Difesa: prima di rifare, cercare il tema in tutti i lavori (da mettere in `riproponi.py`).
- **E65** (21/12, leggi-video) Colpa data a Google (503) senza prova; campo nuovo obbligatorio non visto perché l'API era scritta a memoria. Difesa: skill `ricerca-aggiornata` «API di IA».
- **E76** (22/12) «Pagina della domanda completa» = la chat dove si vede la domanda; io avevo fatto una pagina su GitHub. Parole con due sensi: nella domanda si scrivono tutte e due le letture. Difesa che ha retto: un esempio vero da toccare prima del codice nel kit.
- **E80** (22/12) Mod di prova che all'avvio leggeva da sola le chat con `list_events`, vietato a me. Difesa: strumento negato = nemmeno con una mod o uno script. La lancia Mario.
- **E81** (22/12) `/elenco` dal telefono: 4 correzioni, una per sintomo; l'app aveva già il filtro «Needs input». Difesa: i 2 tentativi si contano per COSA CHIESTA; prima di una funzione nuova guardo cosa fa già l'app.
- **E82** (22/12) Stessa domanda due volte: prova lasciata nella cartella, il controllo git del cloud ha preteso un altro messaggio. `fine-turno.py` l'aveva detto. Difesa: cartella pulita prima del messaggio finale; le prove stanno in `~/.claude/dev-mods/`.
- **E84** (22/12) Aiutanti lanciati a 293k di contesto (mai oltre 270k): numero a mente. Difesa: prima del lancio leggo l'uso dell'ultima risposta nel registro (`get_session` dopo un riassunto dà quello di prima).
- **E87** (22/12) «Fermate da 43 a 249, peggio»: le due settimane coprivano 1 e 4,4 giorni. Difesa: prima di dire meglio o peggio guardo i giorni; proposta `C19-secondo-gruppo`.
- **E90** (23/12) Messaggio lungo mandato a una chat di Pronti in Tavola chiusa dal 07/12. Causa: scelta dal titolo, senza guardare la data. Difesa: prima `get_session`; ferma da giorni → due righe «sei viva? sennò quale?», il testo lungo dopo.
- **E92** (22/12) Rifiuto di `domanda.py` riletto 8 volte e giudicato «giusto»: sbagliava il programma (una domanda vecchia aperta faceva rifiutare la nuova). Difesa: lo stesso rifiuto 2 volte in un giorno → guardo il programma, non il mio testo.
- **E100** (23/12) Cambiato `scorta.py`, la prova della casa `test-giro-arrivi.py` è rimasta rossa 4 ore: avevo rilanciato le prove «che ricordavo». Difesa: prove della parte cambiata = TUTTE le `tools/test-*.py` che nominano quel file (`grep -l <nome> tools/test-*.py`), mai a memoria.
- **E101** (24/12) Disco della sessione pieno: due giri insieme in copie pesanti; poi 9,7 GB lasciati da un aiutante. Difesa: copie × peso contro lo spazio libero; mai due giri completi insieme; nel brief di chi fa girare prove un tetto di spazio e via la cartella dopo ogni prova.
- **E103** (24/12) `rev` su righe con emoji non finisce mai senza lingua UTF-8 (provato, uscita 124): ha tenuto un processore 3 minuti durante il giro del kit. Difesa: mai `rev` su testo con emoji o accenti (`python3 -c`, `awk`); un comando mio oltre il suo tempo lo fermo subito.
- **E104** (24/12) Pannello pubblicato con 65 prove verdi, righe vuote sul PC di Mario: le prove leggono i pezzi, non ciò che l'app dipinge. Difesa: disegno nuovo pubblicato solo dopo una foto dall'app vera.
- **E105** (25/12) Il limite della settimana era a 86 in tre foto di Mario delle 22:05 e non l'ho detto: guardavo solo ciò che la foto doveva provare. Difesa: in ogni foto o video di Mario leggo anche il cerchietto in alto (limite settimanale); da 80 in su una riga in «⚠️ ATTENZIONE».
- **E108** (26/12) Pannello Sessioni «tolto» il 25/12, ancora aperto: era in 4 posti e ne pulivo uno. Difesa: cosa tolta = elenco dei posti dove può stare (cloud, computer, account, chat ancora accese), ognuno con la sua prova; «perché c'è ancora» si chiude guardando dove l'ha visto lui.
- **E109** (26/12) Kit unico fermo 3 ore e mezza: Mario aveva risposto, il registro diceva ancora «aspetta». Difesa: in `richieste.py` un lavoro dorme solo con chi lo sveglia (domanda aperta, chat, data), sennò torna in testa. L'esito di un'altra chat si legge con `get_session`, mai `send_message` verso qui.
- **E110** (26/12) File del sì scritto con una frase di Mario che parlava d'altro (C29, `tutte-le-prove.py`): il cancello guarda che la frase esista, non di cosa parla. Difesa: prima del file del sì rileggo il messaggio intero; se non nomina quel lavoro, è una domanda.
- **E112** (26/12) RVC ferma 6 versioni in silenzio: il kit chiedeva il sì una volta e poi taceva. Difesa: `kit_fermo` in `kit-aggiorna.py`, una riga al giorno finché c'è `DA-UNIRE.txt`.
- **E113** (26/12) Tre «da fare tu» già superati dati a Mario (script di RVC già pulito, EdilCannas in pausa, Jona già aggiornata): li leggevo in file di giorni prima. Difesa: prima di un passo a mano guardo lo stato vero (`get_session`, una chat di prova per l'ambiente).
- **E114** (26/12) Riavvio 58-80 s: confronto rifatto su rami fermi; tempo finito preso per risposta. Difesa: un controllo lento ricorda l'esito; tempo finito = «non so» (B510).
- **E115** (25/12) 22 blocchi «commit non spediti»: spedire faceva uscire il kit. Difesa: `uscita-kit.py esci` solo a giro verde.
- **E43 E116 E120** (19, 27 e 28/12) Prova verde nella copia e rossa al primo uso vero, o rossa senza cambi: leggeva file veri (messaggi, Da fare). Difesa: progetti finti (E399), copie senza dati veri e parole inventate (`tools/giro-notte.py`); il giro si rifà dopo l'ultimo cambio.
- **E117** (27/12) Ferma con 9 lavori in coda e «scrivi vai avanti»: dove la sveglia è rifiutata il programma diceva «ferma» e taceva. Difesa: si continua nello stesso turno (C30).
- **E118** (28/12) Lavoro già fatto rimesso in programma: diario nuovo, «punto esatto» di 4 giorni prima (4 file su 18). Difesa: `tools/lavoro.py` lo dice (C32, 7).
- **E119** (25/12, capito il 28/12) Permesso senza ritorno chiesto a Mario dicendogli solo metà: questa chat ha perso sveglie e messaggi delle altre. «Per sempre» era già nei miei appunti. Difesa: `chiave-ambiente.py` lo ferma finché non risponde sapendolo (C32, 4).
- **E121** (28/12) Causa detta a Mario senza prova («rossa a certe ore»): era la patch del Kit 142. Era già regola: prima è un'ipotesi. Il confronto prima e dopo dura 20 secondi: subito.
- **E122** (27 e 28/12) Sveglia di RVC respinta quando suona, due giorni in silenzio: si guardava solo la risposta di quando la si mette. Difesa, dal Kit 143: `notifiche-lette.py` controlla quelle passate e mai arrivate.
- **E123** (28/12) Barre rosse e verdi finte nella pagina «Il kit»: due letture con 5 giorni su 7 in comune, e 2 casi contro 2. Il limite del 10 % c'era già in `registro.py`, la pagina non lo usava. Difesa: `misure` di `tools/pagina-kit.py` lo usa, con 9 prove.
- **E124** (28/12) Un ordine di Mario frenato: «ultracode» preso per il motore, 5 agenti rimandati per il limite vicino. Dal Kit 145 il limite non ferma più. Parola che non conosco: prima `grep` nel kit; la supposizione nella prima riga.
- **E125** (28/12) Push nello stesso comando della verifica: bloccato, e poi bloccati anche i tentativi da solo; ha dovuto sbloccare Mario. Era già regola: il push sempre da solo nel suo comando.
- **E126** (29/12) Pezze che chiamavano pezze: nove controlli cercavano la domanda a modo loro, sette indovinavano chi scrive. Dal Kit 146 un lettore solo per cosa (`messaggio.py`, `mittente.py`). Due pezzi leggono la stessa cosa: prima si uniscono, poi si corregge.
- **E127** (29/12) Chat nuova al posto di una morta: 4 domande della pagina erano rimaste intestate alla vecchia, una risposta di Mario non mi arrivava. La regola c'era già (skill `compattazione` «Avvio»): il passo lo deve elencare `erede`, non la memoria.
- **E128** (29/12) Il Kit 146 ha rotto la copia notturna dei messaggi nei progetti: l'elenco dei file da salvare era fermo al giorno del passaggio. Un elenco che dipende dai file si ricalcola quando cambiano, e un kit si prova anche SOPRA quello di prima, non solo da nuovo.
- **E129** (29/12) Un controllo legato al NOME di uno strumento tace quando la piattaforma lo cambia: le pagine nel cloud non passavano più dal controllo «chi la usa». Zero scatti non prova che va tutto bene: si confrontano gli agganci con gli strumenti usati davvero.
- **E130** (29/12) Il conto dei consumi perdeva un terzo dei token: «dall'ultimo messaggio» non è «dal turno prima», perché un messaggio può arrivare a lavoro in corso. Un totale si prova contro la somma vera del registro, non solo su esempi piccoli.
- **E131** (29/12) Quattro cure del Kit 148 erano accese solo nella casa: l'elenco dei controlli accesi sta in due copie, casa e modello dei progetti. Una cosa scritta in due posti ha una prova che li confronta; una cura si prova anche nel progetto finto, non solo qui.
