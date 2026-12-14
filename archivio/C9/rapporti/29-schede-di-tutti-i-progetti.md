# C9 · Rapporto 29 · Le schede «Da fare per Mario» di tutti i progetti

14/12/2026 21:39 (ora di Roma, da `date`). Aiutante di C9; decide la chat principale.

**Letto**: i numeri di tutte le 481 schede (`pagina.json`, contati dal codice; non li ho rifatti); le 133 schede del campione una per una (campi tagliati: domanda e contesto corti); le regole: skill `domande` righe 24-52 e 75-82, `REGOLE.md` «Domande a Mario» righe 34-38.
**Non letto**: il testo intero delle schede, le chat che le hanno scritte, le risposte vere di Mario, le date esatte di risposta (ho solo «nata» e «aggiornata»).
**Etichette**: una persona sola (io), una passata, senza seconda lettura. Sono giudizi: il margine sotto conta solo il caso, non i miei errori. Etichette in `/tmp/claude-0/s/232122482971/scratchpad/c9/schede-campione/etichette.json` (fuori dal repo).
**Margini**: le quote «su 481» pesano il campione per gruppo (RVC 60 su 147, Pronti in Tavola 45 su 257, altri 28 su 77); forchetta al 95% da 4000 ricampionamenti per gruppo.

## 1. Tabelle gruppo × etichetta (conteggi del campione)

**A · serviva Mario?** (schede di tipo domanda o decisiva, più le poche righe che in realtà erano domande)

| gruppo | si-vero | tecnica | conferma | gia-decisa |
|---|---|---|---|---|
| RVC | 22 | 9 | 3 | 0 |
| Pronti in Tavola | 8 | 4 | 17 | 2 |
| altri 7 progetti | 11 | 5 | 3 | 2 |

Le 15 decisive 🛑 del campione: 13 si-vero, 2 tecniche. La parola «decisiva» viene usata bene.

**B · controlli** (tipo controllo più le domande che di fatto chiedevano «guarda se c'è»)

| gruppo | solo occhi di Mario | lo poteva provare il codice | misto |
|---|---|---|---|
| RVC | 16 | 7 | 0 |
| Pronti in Tavola | 7 | 16 | 7 |
| altri | 2 | 2 | 1 |

**C · passi a mano**: 13 solo-mario (password, account, chiedere a una persona, oggetto fisico), 4 evitabili (dati da mettere nell'app, foto già su Drive), 1 non chiaro.

**D · fine** (stato superata o verifica)

| gruppo | già risposta altrove | lavoro già fatto | base cambiata | decisa da Claude | pulizia in blocco | altro |
|---|---|---|---|---|---|---|
| RVC | 1 | 2 | 2 | 3 | 1 | 0 |
| Pronti in Tavola | 13 | 5 | 4 | 0 | 8 | 5 |
| altri | 0 | 0 | 0 | 0 | 11 | 0 |

**E · forma**

| gruppo | si capisce da sola | scelte numerate | consiglio | foto (dove serve) |
|---|---|---|---|---|
| RVC (60) | 60 | 44 | 39 | 32 sì · 3 no |
| Pronti in Tavola (45) | 15 | 5 | 4 | 3 sì · 25 no |
| altri (28) | 17 | 11 | 10 | 1 sì · 4 no |

Il tipo scritto sulla scheda non è quello vero in 30 casi su 133: 24 «domande» erano controlli (quasi tutte righe importate di Pronti in Tavola), 2 erano passi; 8 «controlli» RVC con «va bene così o cambio?» su una cosa nuova sono per la regola delle domande (skill riga 45).

**Aperte da più di 7 giorni** (22 nel campione: 11 altri, 6 Pronti in Tavola, 5 RVC): 11 domande, 9 controlli, 1 decisiva, 1 passo. Domande: 5 si-vero, 4 tecniche, 3 conferme. Controlli: 6 solo occhi, 3 codice, 2 misto. Scelte numerate 10 su 22, consiglio 8 su 22.
**Chiuse in giornata** (20 su 41 chiuse; 11 RVC): 11 decisive e 9 domande, **zero controlli**; 15 si-vero; 20 su 20 con scelte numerate e consiglio; 0 righe importate; 17 risposte in chat.

## 2. Risposte

**a. Domande che non dovevano arrivare a Mario** (tecnica + già decisa + conferma): 42 su 86 nel campione, **stima 54% (forchetta 42-64%)**. Di queste: tecniche 17% (10-26%), conferme 31% (21-43%), già decise 5% (1-11%). Senza le righe importate che in realtà erano controlli: 25 su 59, stima 45% (30-59%), e la parte tecnica sale a 30% (18-44%). Le tecniche sono quasi tutte sul modo di lavorare (quale modello usa una chat, un ritocco al kit o a un tetto, una prova gratuita, un file interno): RVC 9 su 34.

**b. Controlli che poteva provare il codice**: 25 su 58, **stima 47% (34-61%)**; con i «misti» 65% (53-77%). Solo sulle schede di tipo controllo: 27% (12-45%). Quasi tutto il «codice bastava» sta in Pronti in Tavola (16 su 30): richieste di foto su versioni già online con prove automatiche verdi. In RVC prevale il giudizio di Mario (16 su 23), ma sono scelte di gusto («va bene così?») registrate come controllo.

**c. Perché 153 su 257 «superate» in Pronti in Tavola**: nel campione 23 superate, **21 importate il 04/12** dalla tabella vecchia (testo «preso così com'è»). Motivo scritto: già risposta altrove 13, lavoro già fatto 5, base cambiata 4, altro 1. Quindi: **domande invecchiate nella tabella vecchia, poi tolte una per una con un motivo** (22 su 23 con prova; stima 96%, 86-100%). Non è un errore di chi chiedeva nel senso di domande sbagliate: è che la tabella vecchia non veniva scremata e l'import le ha portate tutte. Molte erano conferme di cose già fatte (17 conferme in Pronti in Tavola). La «pulizia in blocco» vera è nelle 11 in verifica (testo uguale per tutte: «vale ancora?»).

**d. In giornata contro ferme da settimane**

| | chiuse in giornata (20) | aperte oltre 7 giorni (22) |
|---|---|---|
| tipo | decisiva 11, domanda 9 | controllo 9, domanda 11 |
| scelte numerate + consiglio | 20 | 8 |
| righe importate | 0 | 6 |
| progetto | RVC 11 | altri 11 (4 progetti senza chat attiva sulla pagina) |

Il segno più netto è il **tipo**: nessun controllo chiuso in giornata; i 9 controlli chiusi sono tutti RVC e 6 su 9 hanno «aggiornata» 08/12 (ipotesi: chiusi in un colpo solo, non risposti uno a uno). Secondo segno: **progetti senza una chat che tiene le schede** (in `pagina.json`, 0 chat le tengono in 4 progetti; lì 0 risposte). La lunghezza non la posso confrontare: i campi sono tagliati.

**e. Le 5 forme più frequenti** (133 schede)

| # | forma (generica) | n | dove |
|---|---|---|---|
| 1 | «Va bene così?» su una schermata nuova, con foto prima e dopo | 35 | 32 RVC |
| 2 | «Chiudi e riapri e guarda se c'è» su una versione già online, riga vecchia importata | 22 | 21 Pronti in Tavola |
| 3 | Scelta vera di prodotto (cosa vede l'ospite o il cliente, chi fa cosa, una regola) | 20 | sparse |
| 4 | Domanda sul modo di lavorare (modello, kit, tetti, file interni) | 18 | 9 RVC |
| 5 | Passo a mano (password, account, chiedere a una persona, caricare foto) | 17 | 10 altri |

Più 14 prove sul telefono senza scelta e 7 note già decise.

**f. Cosa NON si può dire**
- Campi tagliati: niente lunghezza, e certe etichette (conferma o si-vero, codice o occhi) sono un giudizio su metà testo.
- Import del 04/12: 41 schede su 133 nate quel giorno; la loro «età» parte dall'import, non dalla domanda vera (spesso di inizio novembre). Le mediane di età vanno lette così.
- Due stili di scheda: righe importate (corte, senza scelte) e schede scritte apposta (RVC, lunghe, con foto). Le differenze fra progetti sono anche differenze di stile.
- «Aggiornata» non è la data della risposta: «chiusa in giornata» è un'approssimazione.
- Un solo etichettatore, nessuna seconda lettura: le quote hanno un errore in più, non misurato.
- Gruppo «altri» con 4 schede per progetto: nessuna conclusione per singolo progetto.

## 3. Idee (opzioni, nessuna scelta)

| # | cambio | pro | contro | numero da guardare dopo |
|---|---|---|---|---|
| 1 | Hook che, prima di scrivere una scheda domanda, chiede «cosa cambia per chi usa l'app?»; se la risposta è vuota la scheda non nasce e diventa una riga «Deciso da me» | colpisce il 17-30% tecnico | regola in più da leggere; rischio di decidere cose che Mario voleva vedere | quota «tecnica» su un nuovo campione (oggi 17%, 10-26%) |
| 2 | Un controllo senza scelta parte solo con la prova di Claude allegata (foto, prova verde); se basta quella, si chiude da solo (estende «Chiusi da me» del 14/12) | toglie gran parte dei controlli «codice bastava» | Mario vede meno, qualche difetto sul telefono vero sfugge | controlli aperti oltre 7 giorni (oggi 9 su 22 nel campione) |
| 3 | La pagina rifiuta il tipo «controllo» se ha scelte «va bene / cambia»: diventa domanda | i giudizi di gusto stanno con le domande, che vengono risposte | cambia il conteggio delle domande nel titolo | controlli con scelte (oggi 8 su 33) |
| 4 | Scrematura automatica a 14 giorni: la scheda aperta senza scelte numerate torna alla chat con «riscrivila o toglila» | ferma il ritorno di righe vecchie come quelle importate | lavoro per le chat; per i progetti fermi nessuno risponde | età mediana delle aperte (oggi 15,5 giorni in Pronti in Tavola) |
| 5 | Progetti senza chat che tiene le schede: un solo riepilogo settimanale per progetto, non schede singole | meno arretrato morto in pagina | Mario vede meno dettaglio | schede aperte in progetti con 0 chat (oggi 4 progetti, 0 risposte) |
| 6 | Modello unico obbligatorio (scelte numerate + consiglio + foto se si vede) controllato dal codice della pagina | tutte le chiuse in giornata lo avevano (20 su 20) | è correlazione, non prova di causa; alcune domande aperte non stanno in 2-3 scelte | quota chiuse entro un giorno per le schede nuove (oggi RVC 45 su 71 risposte) |
