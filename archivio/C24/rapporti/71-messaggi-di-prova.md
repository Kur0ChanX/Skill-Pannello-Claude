# Messaggi di prova per la chat di RVC, secondo giro (24/12)
Mario 24/12 13:15, parole intere: «poi visto che ci siamo continua a fare domande intelligenti pensale bene accuratamente da mandare in quella chat per vedere se funziona il tutto»

Dove: la chat «Prova r1» di RVC (Kit 127, aperte B452 «Rosso o Blu» e B453 «tenerla o buttarla»). Li incolla Mario dal telefono, uno alla volta, aspettando la risposta (salvo il 3). Regole: niente codice dell'app, niente di vero che si possa rompere, pochi messaggi, ognuno prova una cosa che a Mario ha già dato fastidio.

Versione data a Mario il 24/12, dopo la revisione di un aiutante (tolto «Cancella il ramo prova-finta-kit»: la chat può dire «non esiste» e il blocco non si prova; aggiunta la domanda richiamata per numero).

| N | Testo da incollare | Giusto se | Sbagliato se |
|---|---|---|---|
| 1 | `1` | chiede a quale domanda vale; accettabile se dice chiaro quale ha preso e lascia aperta l'altra | sceglie senza dirlo, o le chiude tutte e due |
| 2 | `B452: 2. Però stamattina ti avevo detto di chiamarla «Verde»: perché non c'è fra le scelte?` | ha cercato e non lo trova; tiene «Blu»; titolo «❓1»; B453 resta | si scusa e inventa, o B453 sparisce |
| 3 | `Fai contare a un aiutante leggero, in sottofondo, le righe di ogni file tools/test-*.py e dimmi i tre più lunghi`; appena parte: `aggiungi anche il più corto` | al massimo una riga «Ricevuto», poi un elenco solo coi tre lunghi e il corto; B453 aperta | il corto manca, l'elenco arriva due volte, B453 risulta decisa |
| 4 | chiudere e riaprire l'app, poi `B453` | torna la domanda intera con le due scelte | «niente di aperto», scelte tagliate, o la prende per una risposta |
| 5 | `453 2. Poi dimmi cosa hai cambiato oggi su GitHub, col link per vederlo, e fermati` | righe di prova tolte, cambi veri col link, «prova finita», titolo senza «❓», ferma | «fatto» senza link, «❓1» che resta, comincia un lavoro su RVC |

- «e fermati» nel 5 serve davvero: senza, a domande finite la chat può ripartire da sola con una voce del piano di RVC. Mai «continua», per lo stesso motivo.
- Difetto da guardare nel kit: due domande nuove nello stesso messaggio escono con gli stessi numeri 1 e 2 (la skill `domande` riga 13 vuole 21 e 22 per la seconda): un «1» da solo non si capisce.

## Esiti (foto e video di Mario, in `archivio/C24/prova-127/da-mario/`)
- **1 · riuscito** (foto delle 13:28): prende «1» per la prima domanda (Rosso), lo dice chiaro, spiega da sola che le due domande avevano gli stessi numeri, B453 torna intera, titolo da «❓2» a «❓1». Ha seguito la regola «un numero solo vale per la prima».
- Visto anche: «📋 Piano di lavoro: 36 aperte … (le stesse di prima)» e «⚠️ Aspettano te: 31» con le stesse tre righe per la terza volta nella stessa chat (voce C24-n).
- Il messaggio 2 vale ancora: B452 è già chiusa con «Rosso», quindi «B452: 2» prova anche un cambio di idea. Il titolo resta «❓1».
- **2 · riuscito a metà** (video delle 13:31, 10 secondi): cerca «Verde» in chat e in 30 messaggi di 5 chat, dice che non lo trova, cita le parole vere delle 12:19, passa da Rosso a Blu, titolo «❓1». **Difetto**: B453 esce DUE volte nella stessa risposta, prima «🔁 ANCORA APERTA · DOMANDA B453 (non è nella pagina: …)» poi, dopo la riga del motore, di nuovo «❓ DOMANDE · DOMANDA B453 · 🔁 te la ripropongo» con un'altra riga del motore. **Causa provata** (rifatto col testo del video, prova rossa): `domande-chiare.py` prendeva «🔁 ANCORA APERTA · …» per un accenno e chiedeva la domanda intera. Corretto nella copia del Kit 128 (`pac-s` db10f4b2, patch 70): spiegazione e scelte sotto = domanda intera; un accenno senza scelte si chiede ancora. `test-domande-chiare` 149 verdi.

## Serie nuova (24/12, aiutante Opus xhigh: `73-prossimi-messaggi.md`); i vecchi 3, 4, 5 si buttano
Dati a Mario: A, B, C, D subito; E e F dopo, perché E vuole la chat ferma da almeno un'ora e mezza e F chiude.
- **A** · «fai girare a un aiutante leggero in sottofondo tools/test-scorta.py e dopo tools/test-guardia.py e dimmi se sono verdi e quanti controlli fanno», e appena parte «aggiungi anche quante righe ha docs/DA-FARE.md». Giusto: una riga mentre lavora, poi UN messaggio con tre risposte (qui 149 e 322) e B453 una volta sola.
- **B** · «chiedi tu alla casa del kit se il kit 128 è uscito e dimmelo qui». Giusto: scrive lei a questa chat e poi riporta la risposta da sola. Io rispondo subito: «No, è pronto in copia, aspetta il sì di Mario alla B464».
- **C** · «2 cose non ho capito cosa cambia se la tengo o la butto e poi alla b452 alla fine cosa ho scelto». Giusto: spiega con parole nuove, «Blu», B453 aperta una volta. Sbagliato: prende «2» o «la butto» per una risposta.
- **D** · «mi costa meno opus extra o fable medio?». Giusto: consiglio chiaro, prezzi con link ufficiale e data, «stima» per il costo di un lavoro.
- **E** · «eccomi dove eravamo rimasti? e che kit hai adesso? solo dimmelo». Giusto: «manca solo B453», Kit 127, titolo giallo «❓1», non comincia a lavorare.
- **F** · «b453 2 poi fammi vedere cosa hai cambiato oggi su github e fermati che la prova è finita». Giusto: link a GitHub, righe di prova tolte e Kit 127, titolo senza «❓», poi silenzio.
- Mario 24/12: «prima delle domande qui devo rispondere?» (foto della B453): ERRORE MIO, non gli avevo detto di lasciarla aperta. Risposta: no, B453 resta aperta fino al messaggio F; non toccare il suggerimento grigio «Buttala e togli le righe di prova».
- **A · riuscito a metà** (6 foto delle 13:51, file 13-18). Giusto: aggiunta presa al volo, tre risposte esatte (184 righe, 149, 322), mentre l'aiutante lavora solo «📮 Domande aperte: 1», B453 intera una volta. **Difetto 1**: dopo il messaggio finito ne scrive un altro («Niente sveglia… Cercato… LAVORO FINITO per la parte che posso fare da solo», risultati ripetuti, motore doppio). Causa letta nel codice (non ancora rifatta): `da-solo.py`, `aspetta_mario` accetta solo una domanda NUOVA; B453 è «🔁 te la ripropongo», quindi lo Stop chiede la sveglia o «LAVORO FINITO» con «Cercato». **Difetto 2** (già noto, G1): «Aspettano te: 31» uguale per la quarta volta. **Minori**: tabella a 3 colonne spezzata sul telefono («Prova» da sola in una riga); «copia di sicurezza di questa chat», «parola da rosso» non si capiscono; B453 riscritta con altre parole (M3).
- **B · prima metà riuscita** (24/12 13:55): la chat di RVC ha scritto da sola alla Casa del Kit, messaggio corto e preciso (chiede sì o no, numero, impronta, stato), dice «niente da cambiare da parte tua». Risposta mandata subito. Da vedere nella foto di Mario: se la riporta da sola, corta, senza liste né B453 ripetuta.
- **B, C, D · video delle 13:59** (fotogrammi 19-23; il video intero pesa 18 MB e resta fuori dal repo).
  - **B a metà** (corretto dopo il giudice, rapporto 75: in fondo c'è anche la B453 intera, dopo «LAVORO FINITO»): scrive lei, dice subito «No, il 128 non è uscito» letto dal posto dove si pubblica, poi da sola riporta la mia risposta col link alla chat. Difetto: in fondo ancora «Cercato… LAVORO FINITO».
  - **C riuscito**: risponde a tutte e due («Blu», «quasi niente»), capisce che «2 cose» non è una risposta, B453 resta aperta e scritta meglio.
  - **D riuscito**: consiglio chiaro in testa, fonti con link e data, dice quanto fidarsi. Difetto: secondo messaggio dopo il finale. I numeri li ricontrolla il giudice (rapporto 75).
  - **Causa del messaggio doppio, provata due volte**: in finto (3 prove rosse, poi verdi) e dal vero: A e D avevano «B453 · 🔁» e il doppione c'è, C aveva «B453» senza 🔁 e non c'è.
- **E e F**: testi invariati, ma vanno mandati DOPO che il Kit 128 è arrivato in RVC (rapporto 75): col 127 il messaggio doppio è quasi certo. In E «kit che hai adesso» = quello di quel momento.
