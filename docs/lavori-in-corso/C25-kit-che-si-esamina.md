# C25 · Il kit si esamina da solo, senza pesare

## Parole di Mario (intere)
- 24/12 01:27: «È possibile fare che senza appesantire troppo il codice, che si esamina di più, si autoesamina di più e si autocorregge di più e si automigliora di più il tutto. È possibile farlo, magari aggiungendo una regola che si migliora di più nel tempo, si autoesamina, trova più conflitti, trova più soluzioni, trova più problemi. È possibile farla questa cosa senza creare altri problemi, appesantire o sprecare troppi token. E quando dico sprecare troppi token non intendo mentre fai il codice, ma intendo mentre lui lo fa autonomamente. Lui autonomamente mentre pensa si deve porre delle domande, se non te lo so spiegare, devi vedere tu. Il meglio»
- 24/12 01:32: «La mia più grande paura è che sto creando del rumore a furia di cercare ottimizzazioni, a furia di cercare soluzioni, a furia di cercare migliorie. È possibile. Si può fare un check di ottimizzazione. Ci studiamo un metodo. Se stiamo continuando a migliorare o se stiamo creando più caos che altro, continuando a migliorare il kit.»

## Specifica (24/12, scritta sui numeri di `archivio/C24/rapporti/26-inventario-autoesame-rapporto.md`)

### I fatti da cui parte
- **Il peso cresce e il rilavoro di più.** Stessa funzione ritoccata entro 48 ore: 5 % → 29 % → 51 % in tre settimane. Uscite del kit: circa 43 in tre giorni. Errori nuovi al giorno: da circa 6 a circa 13. Non c'è un numero che dica che gli esiti migliorano.
- **Altre regole non servono.** La classe di errore più grande (numero o fatto detto senza la fonte vera, 8 su 30) aveva già la sua regola 6 volte su 8. REGOLE è al tetto: 7320 token su 7320.
- **I numeri ci sono già, manca chi li legge.** Il registro ha la durata di ogni hook e ogni tempo scaduto; il ponte è arrivato al suo tetto di 30 s senza che nessuno lo vedesse salire (0,8 → 23,7 s in sei giorni).
- **I difetti veri nascono da condizioni mai provate**: ora tarda, macchina carica, chat pesante, disco pieno. 113 prove verdi non le coprivano.
- **Tre controlli fanno rumore**: «Secondo sguardo» 208 volte (risposta al massimo 41 %); «File nuovo in docs/» 20 fermate, 14 rifatte identiche; lo stato «da solo» ripetuto 522 volte (209 mila caratteri).

### Principi
1. **Misurare costa zero token**: lo fanno programmi che leggono ciò che è già scritto (git, registro, `docs/ERRORI.md`, pagella).
2. **Un cambio alla volta**, guardato una settimana dopo sugli stessi numeri (la regola c'è già: skill `nuova-regola`).
3. **Un controllo nuovo ne toglie uno vecchio.** Niente testo nuovo in REGOLE.
4. **Il kit propone, non si cambia da solo.** Misura, proposta e prova della proposta in una copia sono automatiche; l'applicazione a hook e regole resta col sì di Mario. È il solo punto in cui «si autocorregge» non si fa alla lettera: un kit che cambia i suoi controlli da solo può togliersi le difese.
5. **Il modello si interroga al momento giusto, non sempre**: tre domande mirate al posto di una generica ripetuta 208 volte.

### I pezzi, nell'ordine in cui si fanno
| | Pezzo | Cosa fa | Token | Cosa toglie |
|---|---|---|---|---|
| P1 | **Bilancio del kit** | Una volta a settimana, dentro la pagella che c'è già (`tools/registro.py pagella`, niente programma nuovo): 5 numeri con la freccia sulla settimana prima. Guasti arrivati a Mario · errori tornati · rumore dei controlli · peso del kit (righe di REGOLE, skill, hook, strumenti, prove) · rilavoro (stessa funzione ritoccata entro 48 ore, uscite del kit, kit annullati). Una parola di verdetto: **migliora**, **caos**, **fermo**, **prima misura**; la regola esatta (soglia del 10 % nei due versi, zero che resta zero, finestre sovrapposte) sta in `proposte/in-attesa/2026-12-24-C25-bilancio.md`. | 0 | niente: è la misura che decide il resto |
| P4 | **Prova del senza** | Un controllo rumoroso spento per una settimana, uno alla volta; resta spento se i 5 numeri non peggiorano. Ordine: stato «da solo» detto una volta a cambio di stato e non a ogni messaggio; «File nuovo in docs/»; «Secondo sguardo» (sostituito da P6). | 0 | fino a 3 controlli |
| P2 | **Spia dei limiti** | All'avvio, una volta al giorno, una riga solo se un numero passa il 70 % del suo limite: durata di ogni hook (già nel registro), token di REGOLE, peso di `ERRORI.md` e `DA-FARE.md`, disco, peso del registro. Vale per tutti gli hook, non solo per l'avvio (E224). | 0 | la riga di testo E224, che diventa un controllo |
| P6 | **Tre domande al momento giusto** | (a) Prima di cambiare un hook o uno strumento: «in quale condizione mai provata gira? ora tarda, macchina carica, chat pesante». (b) Prima di un controllo nuovo o di una riga in REGOLE: «una regola lo vietava già? quale controllo tolgo?». (c) Prima di un messaggio finale con numeri: «ogni numero ha la fonte aperta adesso?». Ognuna una volta per lavoro, non a ogni comando. | pochi caratteri | «Secondo sguardo» |
| P3 | **Una condizione cattiva per notte** | Il giro di notte (C21) ne finge una a rotazione: ora tarda, macchina carica, repo con molti oggetti sciolti, chat pesante, rete assente, disco quasi pieno. | 0 | – (dipende da C21) |
| P5 | **Esaminatore della settimana** | L'unico pezzo che spende token: un aiutante Opus con tetto fisso legge bilancio, errori nuovi e controlli più rumorosi, e torna con al massimo 3 proposte, ognuna col numero che deve muovere. Si fa per ultimo, e solo se dopo P1-P4 il bilancio non migliora da solo. | tetto deciso da Mario | – |

### Il freno
Due settimane di fila con verdetto **caos** → una settimana di sola pulizia: niente controlli, regole o funzioni nuove nel kit, solo togliere, unire e correggere guasti. Lo fa rispettare l'avvio con una riga. Cambia il modo di lavorare: serve il sì di Mario.

### Già in vigore da stanotte (scelta mia, detta a Mario)
Un cambio alla volta, e nessun controllo nuovo finché il rilavoro non scende. Fuori dal conto solo i guasti (ponte, cartelle delle prove).

### Cosa NON entra
- Nessuna regola nuova di testo, nessun hook che gira a ogni messaggio.
- Nessun numero «a sensazione»: se un dato manca il bilancio scrive «nessun dato», non zero.
- Gravità degli errori, esito visto da Mario e dati degli altri progetti: oggi non si misurano. Il bilancio li lascia fuori e lo dice; i kit annullati nei progetti entrano quando la chat del progetto li segnala.

### Come si vede che funziona
👁 Il lunedì, al primo avvio di «Casa del Kit», una riga: «Bilancio del kit, settimana N: migliora / fermo / caos», coi 5 numeri e le frecce. Dopo tre settimane la curva del rilavoro scende sotto il 29 % della W51, o il freno è scattato.

### Domande per Mario (alla fermata, tutte insieme)
1. 🛑 Il freno: sì o no.
2. Tetto di token a settimana per l'esaminatore (soldi): niente esaminatore · 150 mila · 300 mila. Consiglio: niente finché P1-P4 non hanno tre settimane di numeri.
3. Il sì alla «prova del senza», nell'ordine scritto (un sì solo per i tre, uno alla volta).

## Diario
- 24/12 · Specifica scritta dopo il riassunto n. 79, mentre un aiutante lavora al ponte (C24-f). Il codice di C25 parte DOPO il Kit 126.

## P2 · note prima del codice
- 24/12 (da C24-i, `archivio/C24/rapporti/44-tempi-hook-misura.md`): dentro P2 anche la soglia dell'«Avvio lento» di `avvio-check.py` da 45 a 15 s (oggi un avvio di 33 s non dice quale passo è lento) e il margine di `kit-check.py` (limite 30 s con 25 di attesa → 45 s).

## P1 · stato
- 24/12: PROPOSTA PRONTA, non nel ramo: `proposte/in-attesa/2026-12-24-C25-bilancio.md` e `.patch`; rapporto e verifica mia in `archivio/C24/rapporti/40-bilancio-pagella-rapporto.md`. Aperto: fonte per «uscite» e «kit annullati» (oggi «nessun dato»); la pagella va lanciata sempre di lunedì; tempo 8-9 s.

## Risposta di Mario (24/12 08:37, B453 = 1, parole intere: «453 1 ottimizziamo meglio 3 settimane è ecessivo correggiamo tutto»)
- Sì a: bilancio del lunedì, freno dopo due settimane «caos», prova del senza nell'ordine scritto. Esaminatore: non dopo tre settimane, la pagella dice quando è ora di decidere.
- Usciti col Kit 127 (24/12 12:03): bilancio (`tools/registro.py pagella`), freno (`avvio-check.py`), avviso «da solo» corto (primo passo della prova del senza).
- P2, P3 e P6 non erano nella domanda: prima di farli serve il suo sì.

PROSSIMO PASSO: lunedì 28/12 la pagella col bilancio (la settimana W52 è del 22/12: «confronto debole»). Dal 31/12, una settimana dopo l'avviso «da solo» corto: guardare i 5 numeri; se non peggiorano, spegnere «File nuovo in docs/» per una settimana, poi «Secondo sguardo». P2 aspetta.
