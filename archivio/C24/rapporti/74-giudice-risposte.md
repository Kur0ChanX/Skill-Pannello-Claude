# Giudizio sulle risposte del Kit 127 in RVC · 24/12/2026, 13:35-13:50

Righe di codice: copia `pac-s` al commit c80679dd. Foto: `archivio/C24/prova-127/da-mario/`, citate col numero. Ho guardato anche il video delle 13:31 (20 fotogrammi).
«Provato» = rifatto nella mia copia, o si legge nella foto. Il resto è scritto «ipotesi» o «dubbio».

## In testa
1. **«Aspettano te: 31» torna intero: causa provata.** Il programma confronta parola per parola ciò che la chat ha scritto con ciò che lui aveva dato. La chat ritocca sempre due cose (il link, e «tranne quella qui sotto»), quindi non sono mai uguali.
2. **Difetto nuovo, provato.** La domanda della chat stessa non sale mai in cima a quella lista. Vale per tutti i progetti, dal 21/12 21:05.
3. **La regola «l'app nasconde il testo fra gli strumenti» oggi è smentita da 4 foto.** Quel testo si vede, e la chat ripete tutto nel finale.
4. **Due esiti sono segnati meglio di com'erano**: la domanda nata mentre un aiutante lavora, e il messaggio 1.

## Difetti

### Gravi
**G1 · Lista «Aspettano te» intera a ogni messaggio** (foto 5, 9, 11)
- Regola: `domande/SKILL.md:111`, «lista uguale all'ultima = una riga sola».
- Causa: `tools/fine-turno.py:270` vuole le righe identiche. La memoria (`nota-turno.py:178`) salva il testo scritto dalla chat, non quello dato dal programma. Nelle foto la chat ha fatto del nome della pagina un link e ha aggiunto «, tranne quella qui sotto» (parole che nel codice non ci sono). La stessa riga 111 permette di accorciare le parole: regola e codice si contraddicono.
- Il «Piano di lavoro» invece si accorcia, perché `una_volta` (`fine-turno.py:134-150`) salva l'uscita del programma.
- Prova (`giudice/esp/fondo.py`), messaggio dopo: copiato uguale → 1 riga; col link → 5; con l'aggiunta → 5; con una riga vuota sotto il titolo → 5.
- Correzione: confrontare i numeri (totale, B<n>, «poi altre N») e accettare la riga vuota in `nota-turno.py:80`. Provata: 1 riga in tutti e 4 i casi.
- Resta il fastidio vero: anche accorciate, le due righe «(le stesse di prima)» escono a ogni messaggio, per scelta (`fine-turno.py:150` e `:271`). Proposta: lista uguale = niente; intera una volta al giorno o con «aperte». Cambia una regola: serve il sì dell'utente.

**G2 · La domanda di questa chat non è mai in cima alla lista** (foto 9 e 11: B453 sta dentro «altre 28»)
- Regola: `domande/SKILL.md:111`, prima TUTTE quelle della mia catena, mai dietro «poi altre N».
- Causa: `fine-turno.py:255-256` passa il titolo intero («🛎 🟡 Prova r1 ❓1 · …»); `avvio-check.py:1328` lo confronta col solo nome («Prova»). Mai uguali.
- Prova (`catena.py`, `mainprima.py`): col titolo B453 è nascosta, con «Prova» è la prima riga. Uguale con «Main».
- Correzione: passare il nome preso con `CATENA`. Provata. Insieme va tolta dalla lista la domanda già scritta intera nel messaggio, sennò si legge due volte.

**G3 · «Domanda nata mentre un aiutante lavora ✅»: il caso difficile non è stato provato** (foto 6 e 7; rapporto 56)
- Nella foto 6 il turno non si chiude mai mentre l'aiutante lavora: nessun messaggio finale, nessuna riga del motore in mezzo. Il difetto di B457 nasce quando il turno si chiude e l'aiutante risveglia la chat.
- La chat sapeva di essere in prova: «La leggo intera, perché vale per il tuo punto 3».
- Il messaggio 3 rischia lo stesso: contare righe dura pochi secondi. Correzione: far aspettare all'aiutante almeno 5 minuti.
- Dubbio: «I due conti coincidono» viene prima di «Messaggio ricevuto da subagente» (foto 7). Va controllato nel registro di quella chat che il conto dell'aiutante fosse già arrivato.

**G4 · Il testo fra gli strumenti si vede, la regola dice di no** (foto 5, 6, 8, 11)
- Regola: `REGOLE.md:20`. Ci si appoggiano `nota-turno.py:119`, `domande-chiare.py:595`, `da-solo.py:10`, `spreco-token.py:630`.
- Effetto: cose dette due volte. Foto 8: «1 = Rosso» sopra e sotto gli strumenti. Foto 6: «127» e «111» in tre punti.
- Il rapporto 05 (riga 43) scriveva già: «lo dicono le regole del kit: non l'ho visto io nell'app».
- Non so se l'app lo nasconde in altri casi. Correzione: una prova apposta sul telefono, poi la regola. Intanto: fra gli strumenti solo «sto facendo X», mai il risultato.

**G5 · Messaggio 1 segnato «riuscito»: per me è a metà** (foto 8)
- La tabella 71 dice «giusto = chiede a quale domanda vale». La chat ha scelto lei: è il caso «accettabile».
- `domande/SKILL.md:32` e `:127`: una risposta che può valere per un'altra domanda non è un sì, si rifà in 2 righe. La regola citata («un numero solo vale per la prima») non l'ho trovata scritta nel Kit 127; è una deduzione dalla riga 13. Dubbio: può stare nel CLAUDE.md di RVC, che non vedo.
- La chat scrive «non voglio indovinare» dopo aver già segnato Rosso.
- Correzione: una frase sola nella skill. Numeri diversi (1, 21) → il numero decide; numeri uguali → si chiede.

### Medi
| N | Difetto | Foto | Regola o causa | Correzione |
|---|---|---|---|---|
| M1 | Tre numeri diversi per «aspetta te»: 31, 4 e ❓1; più 36 e 28 | 9, 11 | due registri: `richieste.py:50` «in attesa di te» e `avvio-check.py` | togliere «in attesa di te» dal piano, o chiamarle «ferme» |
| M2 | Troppo lungo: 34 righe di schermo per rispondere a «1»; 58 per il messaggio 2, di cui 11 di liste e 15 di domanda doppia (contate a mano) | 8-12 | `REGOLE.md`, «solo l'essenziale» | G1 più la correzione del doppione |
| M3 | B453 scritta in 4 modi diversi: sembra ogni volta nuova. Nelle foto 10 e 11 la scelta 1 non dice più che toglie le righe | 7, 10, 11, 12 | la chat riscrive invece di copiare il FONDO (`docs/domande/B<n>.txt`) | nota dello Stop se scelte e domanda non sono quelle del file |
| M4 | «le stesse di prima» per un piano mai mostrato | 5, 9 | `una_volta` ricorda ciò che stampa, non ciò che esce (provato, `piano.py`) | dirlo solo se le voci erano nel messaggio |
| M5 | «tutte nella pagina» è falso: la chat lo corregge a mano | 9, 11 | testo fisso, `avvio-check.py:1346` | togliere «tutte», o non contare quella scritta sotto |
| M6 | «(non è nella pagina: qui lo strumento manca…)» non si capisce | 9, 11 | frase voluta da `domande/SKILL.md:66`, riconosciuta da `domande-chiare.py` (`schede_mancanti`) | «(rispondi qui in chat)», cambiando insieme skill e controllo |
| M7 | Righe che non dicono cosa fare: «carta a garanzia». B17 (cancellare 52 file) senza link né dove rispondere | 5, 9, 11 | `corto` taglia (`avvio-check.py:1290`); senza link resta testo nudo (`:1235`) | verbo davanti; senza link aggiungere «rispondi qui» |
| M8 | Liste fra FATTO e DOMANDE: la domanda scende di circa mezzo schermo | 5, 9, 11 | il programma dà domande e poi liste (`fine-turno.py:280`), la chat fa il contrario | scegliere un ordine solo. Consiglio: domanda ultima, perché si legge dal fondo |
| M9 | Promette «cerco in tutte le chat», poi guarda solo RVC: «da qui non li vedo. Forse l'hai scritto lì» | 11, video | `REGOLE.md:38`: all'altra chat chiede lei | dire subito dove cerca, e chiedere alla Casa del Kit |
| M10 | Domanda senza numero B né «📌 Di cosa parliamo» | 4 | `domande/SKILL.md:14`; la chat aveva ancora il Kit 123 | riguardarla col 128, non darla per corretta |
| M11 | Sotto «✅ FATTO»: «si è fermato», «non sono iniziati» | 5 | `REGOLE.md:17` | in «⚠️ ATTENZIONE» |
| M12 | Domande in un muro di testo: scelte senza grassetto (nella foto 4 c'era) | 7, 10, 12 | la forma stampata da `domanda.py` | grassetto su domanda e nome della scelta |

### Minori
- «Ho capito» due volte per lo stesso «continua» (foto 3 e 4). `REGOLE.md:18`: una volta sola.
- «⚙️ Motore: resta com'è» senza «(Opus · Extra)» (`nuova-funzione/SKILL.md:19`) e due volte nel messaggio 2: il testo dello Stop (`domande-chiare.py:594`) non dice di non ripeterla. Extra per contare dei file è tanto: poteva consigliare Alto.
- Titolo «Prova r1 ❓1 · prova …»: parola doppia e fine tagliata. Col giallo deve dire cosa fare (`compattazione/SKILL.md:38`). Nelle foto 1-3 il titolo del kit non c'era ancora.
- Tabella finale: manca il punto 3. La colonna tagliata (già nota) è spinta da un nome di file nella prima colonna (ipotesi).
- Parole non spiegate: «guardia» (spiegata solo dopo), «scorte», «copia di sicurezza di questa chat», «Casa del kit (dice l'avviso d'avvio)».
- «Salvato su GitHub» e «prove verdi» senza link. Nel messaggio 2 il cambio a «Blu» non dice se è salvato.
- Il doppione può tornare con una forma che ho inventato io, «**B453** · ancora aperta» (`varianti.py`: 6 forme su 7 passano). Mai vista nelle foto.

## Da correggere nei nostri appunti
- Rapporto 56, riga 36, e voce C24-zc: «ramo di lavoro col Kit 127». Le foto 4 e 5 dicono **126**.
- Non toccare il suggerimento grigio dell'app («Buttala e togli le righe di prova»): chiude B453 e rovina i messaggi 3, 4 e 5.

## Cosa va bene
Punto 0; ricontrollo dopo «continua»; causa chiamata «ipotesi» (foto 4); sì a parte per la guardia (foto 5); «Verde» non inventato e parole citate giuste (video); « ❓N» giusto.

## Provato e non provato
- Provato: G1, G2, M4, le varianti del doppione. Correzione G1 + G2 in `giudice/correzione-prova.patch` (3 punti, sul commit db10f4b2): verdi `test-fine-turno` 42, `test-nota-turno` 36, `test-avvio-check`, `test-domande-chiare` 149, `test-nome-main` 11, `test-aperte`.
- Non provato: giro completo delle prove, registro vero della chat di RVC, comportamento dell'app fuori da queste foto.
- Dubbio: il tasto «#21 Merge eseguito +6.840 −1.872» (foto 10 e 12) sotto una prova «non toccare il codice» può spaventare. Forse è una PR del ramo: non l'ho verificato.
- `mainprima.py` ha fatto girare una volta `avvio-check.py` direttamente da `pac-s`, su un progetto finto. File cambiati lì da me: nessuno visto; i cambi recenti sono del commit c80679dd della chat principale.
