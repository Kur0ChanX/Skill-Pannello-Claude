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
- **E11** (tornato = E60 E61) Controlli di fine turno ripetuti. Ordine fisso: riga di oggi (`domanda.py`) → titolo (`titolo.py`) → `prevolo.py` sulla bozza → messaggio.
- **E20** (14/12; tornato 2 volte) Ore dei diari scritte a stima. Difesa: l'ora la mette un programma o il commit, mai battuta a mano; `ora-futura.py` legge anche «16:2x».
- **E21** Prezzi a memoria nel brief di un aiutante (526 $ invece di ~301 $): prezzi solo da fonte con data, anche nei brief.
- **E23** Testo con apici rovesci in un «heredoc»: la shell ne toglie pezzi. Sempre con gli apici (`<<'PY'`), i percorsi come variabili.
- **E24** Leggere tutta una raccolta della pagina stampa un elenco enorme: `where` stretto e `limit` fino a 40.
- **E25** Una chat che stampa il proprio registro può bloccarsi a ogni turno (ipotesi): i conti li fa il codice, in chat solo numeri.
- **E27** Un hook lanciato a mano resta appeso (aspetta i dati): sempre `</dev/null` e `timeout 20`; i suoi comandi si leggono nel file.
- **E33** (tornato) Passi a mano coi nomi del sito, ma nell'app del telefono sono altri: passo non provato lì = «SOLO DAL COMPUTER» in testa e cosa NON toccare.
- **E36 E47** Scorta unita con un mio file a metà: prima `git diff --stat HEAD <scorta>`; solo messaggi e archivio → unisco, file di lavoro → vale il ramo.
- **E41** (19/12) Base64 ricopiato «a occhio» nel pensiero: 101k token in un turno. Difesa: dati lunghi (base64, impronte) solo con un programma.
- **E42 E52** (tornato) Commit col titolo non vero, il programma prima era fallito: commit in un comando suo, visto l'esito; dopo la firma sempre `&&`.
- **E62** Decisione vecchia rifatta contro una più nuova: prima di rifare, cercare il tema in tutti i lavori, non solo in quello.
- **E65** Colpa data al servizio (503) senza prova, API scritta a memoria: skill `ricerca-aggiornata` «API di IA».
- **E76** Parole con due sensi («pagina completa»): nella domanda tutte e due le letture, e un esempio vero da toccare prima del codice.
- **E80** Strumento negato = nemmeno con una mod o uno script. La lancia Mario.
- **E81** 4 correzioni, una per sintomo: i 2 tentativi si contano per COSA CHIESTA; prima di una funzione nuova guardo cosa fa già l'app.
- **E82** Prova lasciata nella cartella = un altro messaggio preteso dal cloud: cartella pulita prima del messaggio finale.
- **E84** Aiutanti oltre 270k di contesto per un numero a mente: prima leggo l'uso dell'ultima risposta nel registro.
- **E87** «Meglio» o «peggio» fra due periodi: prima guardo che coprano gli stessi giorni.
- **E90** Messaggio lungo a una chat chiusa da settimane: prima `get_session`; ferma da giorni → due righe «sei viva? sennò quale?».
- **E92** Lo stesso rifiuto di un programma 2 volte in un giorno: guardo il programma, non il mio testo.
- **E100** Prove della parte cambiata = TUTTE quelle che nominano il file (`grep -l <nome> tools/test-*.py`), mai a memoria.
- **E101** Disco pieno: mai due giri completi insieme; copie × peso contro lo spazio libero; via la cartella dopo ogni prova.
- **E103** `rev` su righe con emoji non finisce mai: `python3 -c` o `awk`. Un comando mio oltre il suo tempo lo fermo subito.
- **E104** 65 prove verdi e righe vuote sul PC: le prove leggono i pezzi, non lo schermo. Disegno nuovo online solo dopo una foto dall'app vera.
- **E105** Limite della settimana a 86 in tre foto, non detto: in ogni foto o video di Mario leggo il cerchietto in alto; da 80 una riga in «⚠️ ATTENZIONE».
- **E108** Cosa «tolta» ancora aperta (era in 4 posti): elenco dei posti dove può stare, ognuno con la sua prova; si chiude guardando dove l'ha vista Mario.
- **E109** Lavoro fermo con la risposta già data: dorme solo con chi lo sveglia (`richieste.py`). L'esito di un'altra chat si legge con `get_session`.
- **E110** File del sì con una frase che parlava d'altro: rileggo il messaggio intero; non nomina quel lavoro = è una domanda.
- **E113** «Da fare tu» già superati: prima di un passo a mano guardo lo stato vero, non file di giorni prima.
- **E114** Tempo finito preso per risposta: è «non so». Un controllo lento ricorda l'esito.
- **E115** Commit che non potevo spedire perché facevano uscire il kit: `uscita-kit.py esci` solo a giro verde.
- **E43 E116 E120** Prova verde nella copia e rossa al primo uso vero: leggeva file veri. Progetti finti, parole inventate; il giro si rifà dopo l'ultimo cambio.
- **E119** Permesso senza ritorno chiesto a Mario dicendo solo metà: questa chat ha perso sveglie e messaggi delle altre. «Per sempre» si dice per primo.
- **E121** Causa detta senza prova: prima è un'ipotesi. Il confronto prima e dopo dura 20 secondi: subito.
- **E123** Barre finte nella pagina «Il kit»: due letture con giorni in comune e 2 casi contro 2 non si confrontano.
- **E124** «Ultracode» preso per il motore, un ordine frenato: parola che non conosco → `grep` nel kit, la supposizione nella prima riga.
- **E125** Push nello stesso comando della verifica: bloccato, e poi anche da solo. Il push sempre da solo.
- **E126** Pezze che chiamavano pezze (nove lettori della stessa cosa): due pezzi leggono la stessa cosa → prima si uniscono, poi si corregge.
- **E127** Chat nuova al posto di una morta: 4 domande rimaste intestate alla vecchia. Un passo lo elenca un programma (`erede`), non la memoria.
- **E128** Il Kit 146 ha rotto la copia notturna nei progetti: un elenco che dipende dai file si ricalcola; un kit si prova anche SOPRA quello di prima.
- **E129** Un controllo legato al NOME di uno strumento tace quando la piattaforma lo cambia: gli agganci si confrontano con gli strumenti usati davvero.
- **E130** Conto dei consumi senza un terzo dei token: un totale si prova contro la somma vera del registro, non su esempi piccoli.
- **E131** Cure accese solo nella casa: una cosa scritta in due posti ha una prova che li confronta; una cura si prova anche nel progetto finto.
- **E132** (torna E128) Una cura per chi passa OGGI al kit unico non curava chi era già passato: ogni cura del passaggio si prova anche in un progetto già passato, coi suoi file veri.
- **E133** Due controlli giusti uno per uno si davano torto insieme (fermate a vuoto sulle cose riproposte): le regole si provano anche insieme, su messaggi montati a pezzi.
- **E134** Un avviso mandava a una riparazione vietata dal kit stesso, e tornava ogni giorno: un avviso dice chi può fare la cosa, e quel qualcuno deve poterla fare.
- **E135** `get_session` apre anche la scheda vecchia di una chat passata a un altro account: prima di dire «sta qui» guarda `host_identity_changed` e l'ora di `updated_at`.
