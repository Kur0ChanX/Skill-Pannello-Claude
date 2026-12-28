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

## Piano «Kit leggero» (Fable, Casa del Kit r110, 25/12 04:08) · Stato: pensiero in corso (S1, S2, S4 ✅) · Primo passo aperto: S3
Sigillo: (non ancora: il piano non è finito)
### Parole di Mario (intere)
- 25/12 03:55: «B484 1 Perché ti parlo di una cosa a parte? Perché ho paura che a volte Claude ragiona molto bene, già di serie, di base, e ho paura che con delle mie regole vado solo a infastidirlo o mettergli problemi. Ad esempio, io penso che la questione delle code, se scrivo quando lui sta pensando, Claude di base, senza regole, ragiona già perfettamente, e ho paura che mettendogli tantissime regole, anzi di migliorarlo, posso solo peggiorarlo, ecco. Però devi darmi tu dei consigli.»
- 25/12 04:00: «si studiano attentamente per ottimizzare il kit. Deve alleggerirsi, il kit deve fare solo le cose che Claude non sa fare di suo, perché se le sa fare le deve saper fare bene. Se non le sa fare bene aggiungiamo la regola. Se le sa già fare non c'è bisogno di aggiungere la regola, perché troppe regole si potrebbe creare dei conflitti, no? Comunque non lo so io bene, ci devi ragionare tu molto bene, approfonditamente.»
- 25/12 04:14: «Ricorda che il kit deve soprattutto risparmiare token e mantenere la massima lucidità possibile.»
- 25/12 04:29: «Facciamo che i motori li scelgo io e i pensieri li scelgo sempre io, solo con la regola, quella lasciamo ottimizzata al meglio, che se metto Fable fa tutto il lavoro che può fare solo Fable, il pensiero, l'impostazione, come se fosse un architetto … e poi le cose più facili le lascia a Opus … solo se sono veramente sicure. Tutto il resto lo fa Fable, però attenzione, solo se metto Fable. Invece se metto Opus ragiona al massimo delle potenzialità di Opus.» (intero nell'archivio dei messaggi)
- 25/12 04:30: «Togliamo nel kit la scritta dalla fine del motore … tanto mi segna anche sbagliato, quindi lo togliamo, non serve a niente.»
### Il criterio: 4 domande per ogni regola, skill e controllo
1. Claude può saperlo senza che glielo dica Mario? No (gusti, scelte, fatti dei progetti, memoria fra le chat) → RESTA, corta.
2. Deve valere sempre, e un solo sbaglio fa danno? → PROGRAMMA (hook o divieto); il testo scende a una riga, perché il programma si spiega da solo quando ferma. Dove gli hook non girano (2 repo, kit spento) quella riga è l'unica difesa: non si toglie.
3. Claude lo fa già senza regola (istruzioni di serie della piattaforma, manuale, comportamento visto)? → DI SERIE: candidata a sparire, ma solo dopo la prova del senza.
4. È nata da un errore vero (`docs/ERRORI.md`)? → resta finché la prova del senza è verde sul motore di oggi; una regola scritta per un motore vecchio può essere superata.
Metro di ogni taglio (Mario 25/12 04:14): meno token e più lucidità, tutti e due. Un taglio che risparmia token ma toglie lucidità non si fa; una regola o un avviso che costa token senza dare lucidità si toglie.
In più: una cosa in un posto solo (DOPPIONE), e ciò che vale per un solo tipo di lavoro sta nella sua skill, non nelle regole sempre caricate (ZONA).
### Già deciso (chi esegue non le riapre)
- B484 = 1: aiutanti solo se li chiede Mario (C24-yg). Le code come di serie (C24-yf). B485 a parole: si studia e si alleggerisce; letta come «un taglio alla volta, l'elenco lo decide Mario».
- Motori e pensiero li sceglie sempre Mario; via la riga «⚙️ Motore» (C25-c). Con Fable: Fable pensa e imposta, a Opus solo i passi semplici e sicuri; con Opus: Opus al massimo. Aiutanti: uno, col sì di Mario, e Opus (25/12 04:20 «continua un agente», 04:22 «fai ripartire con Opus l'agente. Mi fido di più»).
- Kit 130 uscito il 25/12 04:30: i tagli vanno nel Kit 131.
- B487 = 2 (25/12 04:42 «487 2»): Kit 131 piccolo ADESSO: via `effortLevel`, via la riga «⚙️ Motore» e i consigli sui motori, via i resti del pannello, regola nuova Fable/Opus.
- Niente kit nuovo prima dell'uscita del 130. Le regole 🔒 e le protezioni (guardia, divieti) non si toccano senza un sì dedicato.
- Nessun controllo nuovo per far rispettare una regola che si può togliere.
- Ordine dei tagli, dal meno rischioso: doppioni → testo già coperto da un programma → di serie (con la prova) → avvisi degli hook.
### Pensieri difficili
- [x] «Sa farlo di suo» non si decide a tavolino · due prove: il testo delle istruzioni di serie, e la prova del senza (P4), un taglio alla volta.
- [x] Dove sta il peso · nelle regole sempre caricate le «di serie» pure sono poche (4 su 58); il grasso sono i doppioni (14) e il testo che ripete un programma (10). Misura del 25/12 su questa chat, 7 giorni: circa 2.000 avvisi degli hook, 1,6 milioni di caratteri (avvio 1.043 mila, a ogni messaggio 414 mila, dopo i comandi 185 mila) contro 15,7 KB di REGOLE: il peso vero è lì e nelle skill (166 KB).
- [ ] Doppioni con le Preferenze dell'account: valgono solo dove l'account ha le Preferenze di oggi. Quale dei due resta? Ipotesi: REGOLE (viaggia col progetto), Preferenze a poche righe. Tocca ciò che Mario incolla a mano: domanda a lui, dopo S3.
- [ ] Come si misura che un taglio non ha peggiorato: i 5 numeri della pagella non vedono una regola di comportamento. Servono scene (come le prove 2-9 nella chat Prova); automatiche costano token: tetto e sì di Mario.
- [ ] Il kit contro la piattaforma: dove il kit dice il contrario delle istruzioni di serie (ramo, salvataggio, PR, titoli) ogni chat paga il conflitto; tenere solo quelli che sono scelte di Mario.
### Passi
- [x] 💎 S1 · criterio e prima classificazione delle 58 regole sempre caricate · `archivio/C25/rapporti/01-kit-leggero-primo-passo.md` · perché: (b) nessuna prova scritta dice se è giusto
- [x] 🔧 S2 (aiutante Opus, 84 mila token, `archivio/C25/rapporti/03-inventario-skill-hook-riti.md`: riti = 34 % delle chiamate, 24 a turno; `ponte-riassunto` = 51 % dei caratteri degli hook) · inventario di skill (14) e hook (44): peso, quante volte usati o scattati in 7 giorni, ultimo caso in cui hanno cambiato l'esito (`tools/registro.py pagella`, registro) · una tabella, niente giudizi · dipende da: uscita del 130
- [ ] 💎 S3 · classificazione di skill e hook con le 4 domande; per ogni hook anche «parla solo quando deve?» · perché: (b) · dipende da: S2
- [x] 💎 S4 (`archivio/C25/rapporti/02-kit-e-piattaforma.md`) · confronto con le istruzioni di serie della piattaforma: dove il kit ripete, dove contraddice · perché: (b) · dipende da: —
- [ ] 🧠 S5 · elenco per Mario in tre colonne (resta · si accorcia o passa a un programma · si toglie), a gruppi di 5, con cosa cambia per lui · dipende da: S3, S4
- [ ] 🔧 S6 · ogni taglio col suo sì: prova del senza, uno alla volta, rimesso se peggiora · dipende da: S5
### Domande per Mario
- Aiutante per S2 (un `cercatore`, lavoro meccanico): proposto in chat il 25/12; senza la sua parola lo faccio io a pezzi.
### Diario dell'esecuzione
- Passi 💎 a Opus, scelto da Mario 25/12 04:44: «tutto con Opus»
- 25/12 05:23 · MISURE DI FABLE prima della fermata (registro di questa chat, dal 18/12, 9210 chiamate, 1162 $ a listino): contesto medio 217k; dopo ogni riassunto si riparte da 103k (mediana, 111 riassunti) e alla 25a chiamata si è già a 183k; dentro quei 103k: skill già invocate, istruzioni, uscite degli hook d'avvio e riassunto. Turni aperti da sveglie 41 % del costo, da Mario 36 %, da notifiche di comandi 22 %. Riti puri (solo registri, git, titoli) 18 % delle chiamate e del costo; 424 chiamate con un solo rito di piattaforma = 35 $. Pensiero NON finito e fermato da Mario: S3 resta aperto, si riprende solo col suo «riprendi».
- 25/12 11:08 · STUDIO DEI CONSUMI fatto (Mario 25/12 11:03 e 11:04): archivio/C25/rapporti/03-consumi-25-12.md, voce C25-f. Decisioni: niente programma nuovo, i valori vanno nella pagella che c'è già; strumenti e skill si tolgono con permissions.deny (nativo), non con un hook. ORDINE: prima esce il 131, poi la domanda a Mario sul Kit 132 (tools/domanda.py), poi il codice.
- 25/12 11:52 · KIT 131 USCITO, letto da fuori 25/12 11:51 (impronta 3d248da4). Domanda del Kit 132 mandata a Mario: B490 (1 tutto · 2 solo pagella · 3 no). Se 1: (a) pagella coi valori di riferimento e confronto con la settimana prima, in tools/registro.py; (b) permissions.deny per MarkChapter, ReportFindings, confirm_repository_trust, offer_new_repository, resolve_project_session (nessun file del kit li chiede; Glob lo nominano hook e skill: guardare prima; restano create_session, update_trigger, Workflow, add_repo); (c) Skill(<nome>) negata per le skill del kit, dopo aver provato che /nome scritto da Mario va ancora; la regola deve dire di leggerle dal file. Messaggio a Stato Avanzamento Progetti: NON mandato, era solo informativo e il progetto si aggiorna da solo.
- 25/12 12:07 · CHAT NZXT: col permesso dato da Mario sulla scheda (12:06) questa chat può scrivere alle chat sul suo PC; messaggio per i numeri dei consumi consegnato alle 12:07 a session_01WTjqUvBenZA5b6Dmq5dgMV, risposta attesa in testo. VINCOLO: questa chat ora si apre solo dai dispositivi fidati di Mario, per sempre. MAI chiedere una cartella del suo computer da qui: dopo, questa chat non raggiungerebbe più le altre.
- 25/12 12:10 · VINCOLO NUOVO, provato alle 12:09: dopo il permesso delle 12:06 le sveglie (send_later) e i lavori programmati NON riaccendono più questa chat («reminders and schedules can't wake a session that only the user's trusted devices can use»), per sempre. Quindi il modo «da solo» qui va avanti solo a turno aperto o coi lavori in sottofondo; niente promesse «lunedì lo chiedo io». Se le risposte delle altre chat arrivano ancora: da vedere con la risposta di NZXT. Detto a Mario.
- 26/12 11:24 · PROPOSTA DAL PC (chat NZXT LOCALE CASA, 26/12): resti delle regole tolte, `proposte/in-attesa/2026-12-26-C25-regole-tolte*`. Estratta dal registro con un programma, 16 impronte uguali su 16. Il sì di Mario di là vale solo per mandarla: qui serve il suo (domanda dopo le prove). IDEA: entra nel 135 o nel 136? Nel 135 cambia la copia già provata: meglio 136, salvo che lo dica Mario. Visto da loro: su Windows non girano `lavoro.py`, `richieste.py`, `riproponi.py`, `fine-turno.py`, `kit-check.py` (conta per C26).
- 26/12 11:41 · PROPOSTA DEL PC provata nella copia `scratchpad/nzxt/copia` (commit locale 57318eab): 116 prove su 116 verdi in 1037 s; le 3 rosse viste sul PC qui sono verdi (dipendono da Windows, IPOTESI). «NON ESCE: rossa senza sì» è giusto: manca il sì. Domanda B502 scritta; consiglio la 2, senza patch 2 della guardia (solo una frase cambia, chiederebbe un sì in ogni progetto). Se sì: Kit 136, non 135. Con la 2 va separata dalla patch 2 anche la riga della skill `compattazione` (niente `/compact` a mano), che non è 🔒 guardia: quella entra.
- 26/12 11:41 · CORREZIONE alla riga di prima: anche la skill `compattazione` è 🔒 (REGOLE «Sessioni e Compattazione Ynoy»): la B502 adesso lo dice e chiede il sì anche per quella riga.
- 27/12 20:00 · PER LUNEDÌ 28/12, insieme alla pagella (C25-f): python3 -I tools/novita-claude.py senza parole (finché il Kit 141 non esce sta in archivio/C31/2-guide-e-fermate.patch). La guida ufficiale letta il 27/12 dà ragione al kit leggero (C25-b): «se hai hook per cose che sono solo preferenze, toglili e lascia decidere Claude»; oggi 59 hook accesi, 15 a ogni fine turno. In più: la skill domande (42.752 caratteri) va divisa, perché dopo un riassunto tornano solo i primi 5.000 token. Detto a Mario il 27/12: si riprende solo se scrive «riprendi».
### Strade scartate
- Taglio netto subito: se qualcosa peggiora non si sa quale taglio è stato.
- Due controlli nuovi sui messaggi a lavoro aperto (proposti e ritirati il 25/12): regole in più su una cosa che la piattaforma fa già.

PROSSIMO PASSO: lunedì 28/12 la pagella col bilancio (la settimana W52 è del 22/12: «confronto debole»). Dal 31/12, una settimana dopo l'avviso «da solo» corto: guardare i 5 numeri; se non peggiorano, spegnere «File nuovo in docs/» per una settimana, poi «Secondo sguardo». P2 aspetta. · KIT LEGGERO (piano qui sopra): S2, l'inventario di skill e hook, dopo l'uscita del 130.

## Diario dal 28/12
- 28/12 00:25 · PAGELLA DEL 28/12 LETTA (settimana W53, `docs/misure/pagella-storia.jsonl`). Bilancio «fermo», confronto debole (5 giorni in comune con la W52, rifatta il 26/12). I 5 numeri: avvisi a Mario 19,1 al giorno (erano 29,1) · errori tornati 2 (5) · rumore 1,3 % (1,1) · peso del kit +2,5 % · rilavoro 51,7 % (47,0). Fermate 47,3 al giorno (50,9). Ripartenza dopo un riassunto 107 mila token (105), obiettivo 95: MANCATO. DA DOVE NASCE, misurato nel registro (scratchpad/skill28.py): (1) tre manuali, pr, nuova-regola e plugin-authoring, 33.317 caratteri ≈ 9 mila token (stima), tornano dopo OGNI riassunto (109, 119 e 49 volte in 7 giorni): li ho caricati io con lo strumento Skill entro il 24/12 18:21, prima della regola «si leggono dal file» (Kit 132); dopo, nessun altro. Da una chat aperta non si tolgono: spariscono solo in una chat nuova = B514. (2) Gli strumenti caricati sempre sono cresciuti da 131 a 160 mila caratteri: li aggiunge la piattaforma. Gli 8 mai usati pesano 46 mila; NON li spengo: Workflow serve a fable-opus e a due controlli, request_credential alle chiavi, add_repo e update_trigger sono nelle skill; publish_version, edit_version, ReportFindings e Glob insieme sono circa 3 mila token e in altri progetti possono servire: guadagno troppo piccolo per il rischio. RICHIESTA 25/12 11:09 (dati dal PC): il messaggio del 25/12 12:07 è arrivato alla chat NZXT, ma i numeri non sono MAI tornati (cercato nel registro: da lì solo la proposta del 26/12 11:21).
- 28/12 01:15 · 28/12 · Primo candidato per la «prova del senza» dal 31/12: `.claude/hooks/kit-sentinella.py` (parte a ogni messaggio, ma `.claude/kit-plugin.json` ha `dal_plugin` vuoto: oggi non fa niente). Trovato dallo studio di tutte le funzioni (C33).
- 28/12 05:44 · RIPARTENZE MISURATE nella chat nuova (registro del 28/12): primo giro della chat 83.285 token; dopo i tre riassunti 114.387 (03:59), 83.899 (05:17), 101.604 (05:33). I tre manuali non tornano più. Le due alte sono i riassunti «preparati prima», che rimettono anche gli ultimi messaggi interi. Peso rimesso ogni volta, in caratteri: istruzioni di Claude 27-31 mila · istruzioni dei connettori dell'account 23 mila · elenco degli strumenti 17 mila · REGOLE e CLAUDE.md 18 mila · riassunto 11-13 mila · elenco delle skill 11 mila · ponte 8-10 mila. Quindi il kit è circa un terzo e i connettori un altro terzo: sotto i 95 mila si va solo togliendo connettori che questa chat non usa (Sentry, Claude Docs), scelta di Mario, da chiedere DOPO le domande già aperte.
- 28/12 14:08 · MARIO 28/12 14:08 circa, con la foto della pagina «Il kit» → «Migliorie» (`archivio/C25/da-mario/2026-12-28-1407-tre-barre-rosse.jpg`: falsi allarmi 1,1 → 1,3 · ritoccate entro due giorni 47 → 51,7 · testo da rileggere 104,5 → 106,7 mila), parole intere: «miglioriamo il kit deve sempre automigliorarsi senza conflitti o problemi stando attento a token e luccidità di penseriero e ragionamento». Capito: riprendere il lavoro sul kit partendo dalle tre barre rosse; vale come «riprendi» per il kit leggero (C25-b), da dire a Mario come supposizione. Prima si misura da dove nascono i tre numeri, poi si sceglie.
- 28/12 14:10 · MARIO 28/12, arrivato a turno aperto verso le 14:11, parole intere: «aggiungerei 3 domande se per te va bene come prima ma sempre con le tisposte 2 2 3 4 i numeri delle domande partono con b non sò perché e poi non sò se è stato risolto il problema di domande con lo stesso numero di riconoscimento». Capito: (1) fino a 3 domande per messaggio, ognuna INTERA con le scelte 1-4 (cambia la scelta del Kit 134: una sola con le scelte, altre due solo nominate); chiede il mio parere; (2) vuole sapere perché i numeri cominciano con «B»; (3) vuole sapere se due domande possono ancora avere lo stesso numero.

PUNTO ESATTO (28/12 00:43): Numeri del PC arrivati e letti il 28/12 (`archivio/C25/rapporti/04-consumi-pc-28-12.md`), pagella W53 letta («fermo»). PROSSIMO PASSO: dal 31/12 la «prova del senza» (prima voce: «File nuovo in docs/»), una settimana, poi la pagella del 04/01; i tre manuali rimessi dopo ogni riassunto spariscono con la chat nuova (B514); il kit leggero C25-b solo se Mario scrive «riprendi».
