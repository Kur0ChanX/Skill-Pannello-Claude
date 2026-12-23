# C24 F4 · Messaggi di Mario arrivati a turno aperto (23/12/2026, 20:17-20:27)

## In una riga
Il messaggio non si perde e il lavoro non si interrompe (131 casi su 132, qui). I buchi veri sono tre: dopo un riassunto il ponte
può dichiarare «vale questa» una richiesta vecchia di giorni; il ponte può mancare del tutto (oggi 17:44); Mario non riceve
nessuna ricevuta che possa vedere.
Copia di lavoro al commit 042cef0; il repo è andato avanti mentre lavoravo (visti `scorta.py` e `test-scorta-chiavi.py`). Prove in
`/tmp/claude-0/s/221577547265/scratchpad/f4/` (`F4` qui sotto). HOME finta e `origin` finto: dal repo vero ho solo letto.

## M1 · Dopo un riassunto la chat può riprendere una richiesta vecchia (il più grave)
- **Effetto**: il ponte scrive «ULTIMA RICHIESTA VERA (21/12 10:40) … vale questa, non quella del riassunto», con quella nuova già arrivata.
- **La causa indicata da RVC è smentita**: `cerca-chat.py:394-405` legge le righe `queued_command`. Con la storia intera esce il messaggio giusto su tutte e due le strade.
- **Causa**: `cerca-chat.py:81` legge storia-vecchia, storia, registro vivo e prende quell'ordine per ordine di tempo. Oltre 100 MiB
  (`:101`) `os.replace` (`:133`) butta la storia-vecchia di prima: i messaggi più antichi restano solo nel registro vivo, quindi
  escono PER ULTIMI. `ponte-riassunto.py:323` prende gli ultimi 3 di quell'elenco; `:805` li dichiara veri.
- **Comando**: `python3 -I F4/esp_b.py`. Storia intera → 23/12 16:14 (giusto), con e senza `prima`. Storia ruotata due volte → «21/12 10:40», 4 casi su 4 (`dopo` e `--a-mano`, con e senza `prima`).
- **Sul registro vero di questa chat**: `python3 -I F4/schizzo.py`, storia come sarà dopo la prossima rotazione → fra gli ultimi 3 torna
  «22/12 12:14» al posto di «23/12 19:13». Storia oggi 82,6 MB, si ruota a 104,9: **qui deve ancora succedere**.
- **PROVATO** il meccanismo. **IPOTESI** (forte) che in RVC sia questo. Per confermarlo là: la prima riga di `storia-vecchia.jsonl` è di poco dopo il 21/12 10:40 (qui torna: 22/12 12:22, subito dopo il «12:14»).
- **Strada 1 (consiglio)**: se il registro vivo contiene già tutta la storia, si legge solo quello. Qui è così: 0 righe della storia su 29.536 mancano dal vivo.
  Pro: ordine giusto, meno letture. Contro: per il registro ripartito da capo serve lo stesso un ordine per ora.
- **Strada 2**: ordinare per `timestamp` dentro `righe()`. Pro: vale sempre. Contro: circa 400 MB da ordinare, più lento (peggiora M2).
- **Prova rossa-poi-verde**: in `test-ponte-riassunto.py` il caso «ruotata». Oggi `test-cerca-chat.py:289` (ok6) fa ruotare la storia ma confronta insiemi: non guarda l'ordine, ed è verde.

## M2 · Il ponte può mancare del tutto: gli hook superano i 30 secondi
- **Effetto**: dopo il riassunto la chat riparte senza le parole esatte di Mario. È successo oggi alle 17:44, il primo riassunto dopo i suoi 4 messaggi delle 16:11-16:19.
- **Fatto vero**: `python3 -I F4/hookann.py`. Alle 17:44 le due parti del ponte sono `hook_cancelled`, `timedOut`, 30.012 e 30.014 ms. Alle 16:05 annullata la parte B; la A è passata in 28.058 ms.
- **Causa**: il ponte rilegge tutto da capo, `dal_registro` (`ponte-riassunto.py:303`) più i conti attorno = 8 letture intere di storia e registro, più 2 del solo registro.
  `python3 -I F4/esp_tempo.py da-sola` → 22,4 s. Due insieme con 4 programmi che occupano il processore (carico finto) → 75 e 79 s. Il tetto è 30 (`settings.json`).
- **`prima` è al limite**: ultime 14 volte fra 19,2 e 26,3 s. Manca dal diario in 3 riassunti di oggi (16:05, 17:44, 19:11).
- **PROVATO**: gli annullamenti, i tempi, le 8 letture. **IPOTESI**: che anche `prima` sia stata fermata dal tetto (per PreCompact il registro non scrive la riga di annullamento).
- **Cosa ha salvato la giornata**: il riassunto delle 17:44 citava da sé la richiesta delle 16:20, e la chat ha rilanciato il ponte a mano.
- **Strada 1 (consiglio)**: una lettura sola, tenuta in memoria, passata a tutti i conti. Schizzo misurato sul registro vero: 12,6 s → 3,1 s, e con M1 già giusto. Contro: più memoria (non misurata).
- **Strada 2**: appunti aggiornati a ogni messaggio (ultime richieste in un file piccolo). Pro: tempo fisso anche con registri enormi. Contro: un file di stato in più, che può restare indietro.
- **Prova**: contare le letture intere con un registro finto (oggi 8, atteso 1). Alzare il tetto è una pezza: il registro cresce ancora.

## M3 · Nessuna ricevuta che Mario possa vedere (difetto 1 di RVC)
- **Effetto**: Mario crede che il messaggio sia saltato.
- **Rifatto**: `bash F4/esp_a.sh`, col piano vero più un messaggio nuovo a turno aperto. Registrato in coda, è l'**8° di 29**; il FONDO mostra le prime 5 e «… e altre 24».
  In tutto `fine-turno.py` il messaggio compare **0 volte**.
- **Causa 1**: `richieste.py:337` ordina per urgenza, poi a metà, poi le più vecchie; `:353` taglia a 5; `fine-turno.py:134` e `:273` usano quel blocco.
  L'ordine è giusto per lavorare. Manca un blocco che risponda a «cosa hai fatto di ciò che ti ho appena scritto».
- **Causa 2**: la ricevuta promessa («📌 Ricevuto: …», skill `domande`, riga 104) è scritta fra due strumenti, e lì l'app nasconde il testo (`REGOLE.md:20`). La regola promette una cosa che per costruzione non si vede.
  Misura (`F4/ricevute.py`, ricerca di parole, quindi approssimata): 108 messaggi in coda dal 21/12, 38 con un «ricevuto» nei 3 testi dopo, 33 di questi seguiti da uno strumento. Nessun programma controlla che la riga ci sia.
- **PROVATO** ordine, taglio e assenza. Che l'app nasconda quel testo lo dicono le regole del kit: non l'ho visto io nell'app.
- **Strada 1 (consiglio)**: `fine-turno.py` stampa in testa al FONDO «📬 Arrivati mentre lavoravo»: ora, prime parole, esito, letti da `richieste.py` per i messaggi dopo l'inizio del turno. La riga 104 si cambia di conseguenza.
  Pro: nasce dai dati, non dalla memoria della chat. Contro: qualche riga in più nel messaggio.
- **Strada 2**: le voci nuove in testa al «Piano di lavoro». Pro: nessun blocco nuovo. Contro: mescola «appena arrivato» con «prossimo da fare», e i messaggi già chiusi non si vedrebbero.
- **Prova**: in `test-fine-turno.py`, piano di 7 voci e un messaggio a turno aperto → le sue parole nel FONDO (oggi 0).

## M4 · Il secondo messaggio copre il resoconto e non parla dei messaggi nuovi
- **Rifatto**: `bash F4/esp_stop4.sh` → `domande-chiare.py` esce 2 con «Cose rimaste indietro» (`:533`). Chiede «solo una riga ─── e i blocchi»: domande vecchie, 0 volte il messaggio nuovo, 0 volte il piano.
- **Quando scatta**: se il messaggio finale non ha i blocchi 🔁 di `fine-turno.py`. Col modo «da solo» acceso e nessuna domanda nuova tace (`:521`). In questa chat è scattato davvero 1 volta (22/12 02:10).
- **Causa**: lo stesso compito sta in due posti, prima del messaggio (`fine-turno.py`) e dopo (Stop). **PROVATO**.
- **Strada 1 (consiglio)**: lo Stop diventa una nota per il messaggio dopo, come già fanno i difetti di forma. Pro: un messaggio solo. Contro: una riproposta può slittare di un messaggio.
- **Strada 2**: lo Stop fa riscrivere il FONDO intero di `fine-turno.py`. Pro: niente slitta. Contro: Mario legge due volte.
- **Prova**: in `test-domande-chiare.py`, stesso ingresso → uscita 0 e nota salvata (oggi uscita 2).

## M5 · «ultracode» su una riga a parte, a turno aperto, non viene riconosciuto
- **Rifatto**: `python3 -I F4/esp_wf.py`. «fai il giro completo⏎ultracode» come turno nuovo passa; a turno aperto è FERMO: «Mario non ha scritto ultracode». Su una riga sola passa.
- **Causa**: `workflow-mario.py:61` fa `str()` di una lista e l'a capo diventa la lettera «n» attaccata alla parola. Le prove usano un testo semplice, ma qui 131 messaggi in coda su 132 sono liste. **PROVATO**.
- **Strada 1 (consiglio)**: usare `testo_di`, già nel file. **Strada 2**: un lettore unico dei messaggi di Mario per tutti (oggi ognuno ha il suo). Pro: chiude la famiglia. Contro: tocca molti hook. **Prova**: `test-workflow-mario.py` con la forma a lista.

## M6 · Lo stesso messaggio ha due ore diverse (minore)
- Il registro segna l'ora di spedizione, l'archivio quella di consegna (`scorta.py:803`): minuto diverso in 37 casi su 132 (`F4/consegna.py`).
- Il ponte dice 16:19, ma `richieste.py riga "23/12 16:19"` risponde «nessun messaggio di Mario»: per il programma è 16:20. **PROVATO**.
- Strada 1: accettare un minuto di scarto se il messaggio è uno solo. Strada 2: archiviare l'ora di spedizione (l'hook dovrebbe leggerla dal registro). Prova: `test-richieste.py`.

## C · La domanda di Mario: «si interrompe e mi risponde, o va in coda?»
Va in coda e la chat lo legge al primo passo utile: ritardo mediano circa 10 s, massimo 140 s. Dopo, il lavoro continua: strumenti usati prima del turno seguente in 131 casi su 132 (mediana 18; l'altro era appena arrivato). Fermate secche trovate: 2.

| Meccanismo | Promette | Esito |
|---|---|---|
| `scorta.py msg` | archivia ogni messaggio | PROVATO: 130 su 131 ritrovati; quello mancante inizia con un allegato, non approfondito |
| `richieste.py` | ogni messaggio ha un esito | la riga la scrive **la chat a mano**: dopo l'hook, 0 righe scritte da sole |
| `mancano` in `fine-turno.py` | segnala chi è senza esito | PROVATO, uscita 1; ma solo se la chat lancia il comando |
| `promesse.py` allo Stop (`:337`) | rete per chi salta fine-turno | PROVATO: scrive una nota per il turno dopo, **non ferma** (uscita 0) |
| `da-solo.py` + sveglia | riparte dal piano | PROVATO che ferma se manca la sveglia; riparte dalla **prima voce del piano**, non dal pezzo interrotto |
| Skill «Mai lavori a metà» | finisco il pezzo, poi il nuovo | solo regola scritta: nessun programma segna `metà` il pezzo in corso |
| Ponte del riassunto | rimette le parole esatte | buchi M1 e M2 |
| `da-solo.py`, `nota-turno.py`, `registro.py`, `cerca-chat.py` | leggono i messaggi in coda | leggono anche le liste (visto nel codice; prove del kit verdi per tre, `test-registro.py` non lanciata) |

- **Ripresa del lavoro interrotto**: la garantiscono il piano e il file del lavoro, solo se la chat li ha aggiornati. **Messaggio nuovo dopo un riassunto**: l'archivio e `mancano` ci sono sempre; la parte automatica è il ponte.
- **Ordine consigliato**: M1 e M2 insieme (stessa lettura), poi M3 e M4 insieme (stesso messaggio finale), poi M5, M6.

## Cosa NON ho provato
- Il registro di RVC: non l'ho visto. La causa là resta ipotesi finché non si guardano i due file detti in M1.
- L'app di Mario: cosa si vede davvero fra gli strumenti. Vale quanto scritto nelle regole.
- Un messaggio spedito mentre `prima` sta lavorando e scritto nel registro dopo: per come è fatto `arrivati` potrebbe sfuggire. Nei 2 casi simili trovati qui l'ora è successiva o quasi uguale: ipotesi aperta.
- Le correzioni: ho misurato solo lo schizzo di M1 e M2. Sette prove del kit lanciate nella copia, tutte verdi: nessuna vede questi difetti.
