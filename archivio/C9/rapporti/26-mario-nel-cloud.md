# 26 · Mario nel cloud: giudizio sulle 7 proposte (14/12/2026 19:50, ora italiana)

Giudice del tema «modo di lavorare di Mario». Nessun file del progetto toccato (`git status` vuoto alla fine). Script miei: `/tmp/claude-0/s/232122482971/scratchpad/c9/giudice26/` (`m1.py`, `m2.py`, `m3.py`, `tratto.py`); riusano `attriti/misura.py`.

## In una riga
Il timer non è la leva: i turni veri sono già corti. Mario non aspetta al buio, **non sa in che stato sono** (finito, fermo, al lavoro) e **quanto ha speso**. Le tre cose che contano: un «semaforo» in fondo a ogni messaggio con la notifica solo quando serve lui o è finito; il «da solo» che non si spegne per una sua domanda; i limiti letti dal codice (ci sono già nell'archivio della mod Sforzo) al posto delle foto.

## Cosa ho trovato di nuovo (provato oggi, con comando)
1. **I 17 «turni oltre 10 minuti» non sono turni ciechi.** Nel registro ci sono 196 fini turno vere in 3 giorni (righe `stop_hook_summary`): mediana 0,6 minuti, 90° 4,8; oltre 10 minuti solo 11 (2 sono sbagli della mia misura). Dentro l'attesa di 60 minuti del 14/12 15:05 ci sono 12 fini turno; in quella di 35 minuti 6; in quella di 26 minuti 8. Almeno 11 dei 17 iniziano con «vai avanti», «da solo», «ricerca lunga», «che dura ore»: è lavoro lungo chiesto da lui (`m1.py`, `m2.py`).
2. **Il timer c'è già**: `turno-breve.py` (soglia 20 minuti, `.claude/hooks/turno-breve.py:19-22`). In 3 giorni ha parlato in un turno solo (13/12 08:24). In più la piattaforma manda da sola il promemoria «The user hasn't heard from you in a while» (157 volte nel registro).
3. **«Hai finito?» non nasce dall'attesa.** 3 delle 5 domande di stato arrivano 47, 64 e 154 minuti dopo l'ultimo mio segno di vita (13/12 17:33, 14/12 18:16, 13/12 16:05): ero fermo, e l'ultimo messaggio non diceva se restava altro. «LAVORO FINITO» è stato scritto 2 volte in 3 giorni.
4. **In 21 turni su 81 l'ultimo testo è una chiusura corta** (meno di 200 caratteri: «Titolo verde, sveglia vecchia letta», «Non è una promessa…») e il resoconto vero (oltre 600) sta sopra. Viene dai blocchi di fine turno (`m3.py`).
5. **Domande e passi**: 10 turni finiscono con ❓ o 👉; solo 2 hanno la notifica nello stesso turno. Prima della domanda Mario legge 641 caratteri (mediana; massimo 1.385).
6. **«⚠️ Aspettano te»**: sta in 55 finali su 80 ed è il 15 % di tutto il testo finale (11.804 caratteri su 79.449). La stessa riga dell'altro account è lì da 56 ore senza effetto.
7. **I limiti dell'account sono già letti dal codice.** La mod Sforzo li salva a ogni fine turno (`sforzo/hooks/register.tsx:607`, sola lettura). File letto alle 19:41 del 14/12: `/root/.claude/plugins/store/sforzo_inline-30376a4400aa.json` → 5 ore 7 %, settimana 17 %, con l'ora in cui ripartono. La metà tecnica del controllo «conto vero dei token» (aperto dal 13/12 19:56) si chiude senza Mario.
8. **Due difetti veri di `da-solo.py`** (provati chiamando le sue funzioni):
   - Messaggio VERO e intero di Mario del 14/12 18:35 (153 caratteri): «si può migliorare ancora il tutto fai uno studio accusato e super profondo … vai avanti da solo» → letto come DOMANDA: il modo resta spento anche se finisce con «vai avanti da solo» (`da-solo.py:55-56`, la frase inizia con «si può»). Per questo alle 18:58 ha dovuto riscrivere «Vai avanti da solo». «continua da solo, riesci a finire entro le 14?» → DOMANDA, e l'ora si perde («entro le» non è in `ORA_FINE`, `:47-48`).
   - «LAVORO FINITO» seguito dal blocco «⚠️ Aspettano te» (che la regola vuole in fondo: skill `domande`:91) → NON riconosciuto (`da-solo.py:309` guarda l'ultima riga grezza). Provato solo sulla funzione `aspetta_mario`, non sull'hook intero.
9. **Dopo la nascita dell'hook (14/12 16:10) Mario ha riscritto «da solo» 2 volte** (17:06, 18:58). La prima dopo una SUA domanda che lo aveva spento (16:55 «è molto 1$ al giorno?»; lo dice anche il file del lavoro C9, riga 60). La seconda per il difetto qui sopra (ordine letto come domanda). I tetti non c'entrano: nel registro il massimo è «ripartenza 1 di 10».
10. **Le «5 riscritture» del 12/12 sono 3 passi diversi**, non uno (dettagli sotto, proposta 6). Il passo delle 13:49 Mario l'ha fatto in 15 minuti.

## Le 7 proposte in ordine di valore per Mario diviso fatica

| # | Proposta | Verdetto | Cosa cambia per Mario | Rischio | Prova |
|---|---|---|---|---|---|
| 1 | 5 · Notifiche (+ idea mia: semaforo) | **fare cambiata** | Sa sempre se ho finito, se aspetto lui o se continuo. Il telefono suona solo se serve lui o è finito | Troppe notifiche → le spegne. Di notte lo svegliano | 2 notifiche su 10 domande; 3 «hai finito?» dopo 47-154 min di mio silenzio |
| 2 | 3 · «Da solo» per lavoro | **fare cambiata** | Non riscrive più «continua da solo» dopo una sua domanda; può dire «fino al 60 %» o «entro le 14» | Lavoro senza fine («si può migliorare ancora?»); tetto di serie contro il suo volere del 13/12 | 2 riaccensioni su 2: una per una sua domanda, una per un ordine letto come domanda; 2 difetti provati |
| 3 | 6 · Passi a mano | **fare cambiata** | Un passo solo, chiesto quando è stabile; il passo dell'altro account forse sparisce | Scheda «mai riscritta» che congela il passo sbagliato | 5 testi = 3 passi; aperto da 56 ore |
| 4 | 2 · Bolletta | **fare cambiata** | Niente più foto dei limiti: «5 ore 7 % · settimana 17 %» lo dice il codice | Numero diverso da «Utilizzo» → sfiducia; dipende da una mod in prova | File dell'archivio letto alle 19:41 |
| 5 | 4 · Risposte da telefono | **fare cambiata** | La cosa da fare in cima; meno righe ripetute; l'ultimo messaggio è il resoconto | Tagliare i resoconti che ha chiesto («senza perdere lucidità») | 21 chiusure corte su 81; 641 caratteri prima della domanda |
| 6 | 1 · Fette col timer | **fare cambiata (piccola)** | Poco: 11 turni su 196 passano i 10 minuti | Più fini turno = più blocchi di rito, finché non sono tolti | 196 fini turno, mediana 0,6 min |
| 7 | 7 · Funzioni del cloud | **non fare** (una prova sola) | Niente | Chat nuove, push fuori dalle regole 🔒 | `SendUserFile` c'è già in 3 hook |

## Disegni

### 1 · Notifiche e semaforo (proposta 5 + idea mia A)
**Come si rompe.**
- A metà dei lavori lunghi: il 14/12 ci sono decine di fette. Una notifica a fetta = Mario le spegne, e poi perde le domande (l'unica cosa che conta).
- Di notte: 11 messaggi fra le 23 e le 02, poi dorme e io lavoro. Un «finito» alle 03:00 lo sveglia.
- Non so se le 8 notifiche mandate gli sono arrivate (limite già scritto nel 23).
- Un blocco a fine turno per «manca la notifica» crea un'altra chiusura corta (fatto 4).
- Regole che ci sono: `titolo-giallo.py:316` cita la notifica solo dentro il testo del blocco («se lo strumento c'è»); `nastro-check.py:9` la chiede per le versioni 🚀; la skill `domande`:12 («Prima di scrivere») non la elenca.

**Disegno minimo.**
- Notifica in 3 casi soli: (1) ❓, 👉 o 🛑 per lui, sempre; (2) lavoro finito, se è durato più di 10 minuti o era «da solo»; (3) mi fermo per un limite o un errore. Mai a metà.
- Testo fino a 100 caratteri: «❓ <titolo della scheda>», «🏁 Finito: <cosa>», «⏹ Fermo: <perché>». Nello stesso passo del cambio titolo (7 delle 8 di oggi erano già così: zero passi in più).
- Dove: una parola in skill `domande`:12; 10 parole nella riga che `da-solo.py` scrive a ogni ripartenza; poi il comando unico dei riti (`tools/kit.py`, già previsto) stampa il testo pronto.
- Controllo senza blocco: a fine turno si conta «❓/👉/🏁 senza notifica»; lo dice una riga al turno dopo (come fa `spreco-token.py`).
- **Semaforo (idea A)**: ultima riga di ogni messaggio finale, uno di 4 stati: «▶️ Continuo da solo · prossimo punto ~HH:MM» · «⏸ Aspetto te: <cosa>» · «🏁 Finito tutto: non resta niente» · «⏹ Mi fermo qui. Resta: <cosa>. Per continuare: vai avanti da solo». `da-solo.py` conosce già i 4 fatti a fine turno (`:395-414`: sveglia messa, domanda, finito, niente).
- Passo dopo, da provare: farlo scrivere al codice con `systemMessage` a fine turno (22 §6: mostra testo a Mario senza bloccare; sul telefono non è provato). Serve una foto di Mario.

**Casi di prova (dato → atteso).**
- Finale con «❓ DOMANDE», titolo giallo, nessuna notifica → nessun blocco; al turno dopo una riga «manca la notifica» (una volta).
- «🏁» dopo un lavoro «da solo» di 40 minuti → 1 notifica con «🏁».
- Fetta di mezzo con sveglia → 0 notifiche, riga «▶️».
- Ore 02:30, ultimo messaggio di Mario alle 01:10, lavoro finito → 0 notifiche (se sceglie le ore di silenzio); con un suo messaggio alle 02:20 → 1.
- Strumento delle notifiche assente → silenzio.
- Finale senza nessuna delle 4 righe → al turno dopo una riga di richiamo, mai un blocco.

**Misura.** Notifiche su turni con ❓/👉/🏁: da 2 su 10 a 9 su 10. Domande che aspettano oltre 120 minuti: da 2 a 0-1. «Hai finito?»: da 5 in 3 giorni a 1 o meno.

### 2 · «Da solo» per lavoro (proposta 3)
**Come si rompe.**
- I tetti di oggi (4 ore, 10 ripartenze: `da-solo.py:30-32`) non sono mai stati toccati. Il modo muore per altro: una sua domanda, o un suo ordine letto come domanda (fatti 8 e 9).
- «Per lavoro»: chi dice che è finito? Su «migliora tutto» non finisce mai. Serve una lista scritta dei pezzi all'inizio (già regola: `REGOLE.md:46`, un file del lavoro); le idee nuove vanno in una lista «proposte», non allungano il lavoro.
- Tetto di serie sulla settimana: il 13/12 Mario voleva il contrario («alle 14 voglio che hai finito i token di questa settimana»). Quindi solo se lo dice lui.
- La lezione del 13/12 («chiudere la sessione al buio»): serve sempre una riserva sulle 5 ore per salvare e rispondergli.
- La riga di contesto del modo arriva a ogni suo messaggio (11 volte fra le 19:03 e le 19:33 del 14/12, ~300 caratteri l'una): poco, ma si può dire una volta per ordine.

**Disegno minimo.**
1. Correzioni tecniche, senza chiedere: una frase con un ordine di lavoro vince sulla domanda nello stesso messaggio; «si può…» senza «?» e con un verbo di lavoro dopo non è una domanda; «entro le HH» vale come «fino alle HH»; «LAVORO FINITO» (o «🏁») cercato dopo aver tolto il blocco «Aspettano te».
2. Con la risposta di Mario (domanda 2 sotto): a una sua domanda rispondo e riparto.
3. Tetto detto da lui: «fino al N %», «al massimo N punti», «entro le HH». Il numero vero si legge dall'archivio della mod (fatto 7), in sola lettura. File assente o vecchio di oltre 30 minuti → nessun tetto in percento, vale l'ora, e una riga lo dice.
4. Riserva (domanda 3 sotto): a 90 % delle 5 ore salvo, scrivo lo stato «⏹» e mi fermo.
5. A fine lavoro una riga: «Questo lavoro: 3 punti della settimana (da 14 a 17 %), 6 fette, 1 ora e 20».
6. Le ore restano come rete di sicurezza (8 al massimo, com'è).

**Casi di prova.**
- Il messaggio vero del 14/12 18:35 («si può migliorare ancora il tutto fai uno studio … vai avanti da solo») → ORDINE, modo acceso (oggi: DOMANDA, provato).
- «si può migliorare ancora il tutto fai uno studio accurato», modo acceso → resta acceso (oggi: spento, provato).
- «continua da solo, riesci a finire entro le 14?» → acceso, fine alle 14:00 (oggi: spento e ora persa, provato).
- «è molto 1 $ al giorno?», modo acceso → risposta e sveglia (se sceglie 1); spento come oggi (se sceglie 2).
- «vai avanti da solo fino al 60%», archivio «settimana 61» → nessuna sveglia, «⏹ Tetto 60 % raggiunto», notifica.
- Archivio assente → nessun errore, vale l'ora.
- «5 ore 91 %» → mi fermo con lo stato salvato.
- Finale con «LAVORO FINITO» e sotto «⚠️ Aspettano te» → in attesa, nessun blocco (oggi: non riconosciuto, provato).
- «ferma» → spento (com'è).

**Misura.** «Da solo / vai avanti» riscritti: da 10 (13/12) e 8 (14/12) al giorno a 2 o meno. Riaccensioni dopo una sua domanda o un ordine capito male: da 2 a 0.

### 3 · Passi a mano (proposta 6)
**La causa vera delle 5 riscritture del 12/12** (registro, `tratto.py` e `cerca-chat.py`):

| Ora | Cosa chiedevo | Perché è cambiato |
|---|---|---|
| 10:49 | Incolla una riga nella chat del kit (altro account): porta 2 correzioni | Primo passo, dato prima di cercare un modo per evitarlo |
| 13:22 | Lo stesso, ma ora «punti 3, 4 e 5» e un altro file | Il testo da incollare conteneva l'elenco delle cose: cambiate le cose, cambiato il testo |
| 13:49 | «Una volta sola»: la chat del kit legge da sola ogni notte la cartella delle correzioni | Mario alle 13:47 protesta («devo passare all'altro account e comunicarlo»): solo allora nasce l'idea giusta. **Fatto da Mario alle 14:04**, con 4 foto |
| 23:45 | Passo NUOVO: la sveglia deve leggere il progetto come collegato, perché diventerà privato | Scopo diverso (progetto privato, sua scelta delle 15:09). Nato dal suo «hanno tutte e 2 gli account lo stesso git hub» (23:44) |
| 23:48 | Prima collega GitHub all'altro account, poi «il testo del passo 1 di prima» | Nato dal suo «non ha token l'altro account» (23:47), 2 minuti dopo |

- Quindi: 2 versioni per un'idea non ancora matura, 1 passo giusto e fatto, 2 versioni costruite un fatto alla volta. La regola che lo evitava c'era già: «prima il costo per Mario e se c'è un modo che lo evita» (skill `domande`:112). Alle 10:49 non è stata usata.
- Una «scheda mai riscritta» avrebbe congelato il passo sbagliato delle 10:49. Non è il rimedio.
- Alle 14:03 Mario ha incollato per sbaglio in QUESTA chat il testo per la chat del kit (messaggio in coda di 563 caratteri, poi interrotto): cambiare account e incollare dal telefono è scomodo.
- L'ultima versione dice «il testo del passo 1 di prima»: sul telefono deve risalire la chat.

**Il passo «collegare GitHub con l'altro account» serve ancora?**
- Per portare le correzioni al kit: **no**. Passano già dalla cartella `docs/per-il-kit/`, che la sveglia legge dal link pubblico (istruzione in `archivio/messaggi-mario/2026-12.md:114`; mio testo delle 14:05 del 12/12 «la chat del kit ha messo i punti 3-5 e la sveglia notturna»).
- Serve solo per rendere privato questo progetto senza fermare quella sveglia.
- Con la «vetrina» del rapporto 18 (un piccolo progetto pubblico con 9 file e la cartella delle correzioni) **non serve più**: resta 1 passo a mano, ma da questo account (creare il progetto pubblico). Tempo 2-3 giorni: stima del rapporto 18.
- **Ipotesi (non provata):** «non ha token l'altro account» voleva dire «ha finito i token della settimana», non «gli manca una chiave». Mario usa «token» per i limiti in 27 messaggi, e alle 13:47 dice «Se l'altro account non ha token non posso aggiornare il kit». Se è così, da 56 ore gli chiedo un passo su un account che non può usare.
- **Dubbio:** non ho una prova che la sveglia notturna abbia mai girato. Il kit alla fonte è ancora «76 · 11/12» (file del lavoro C9, riga 88). Prova senza Mario: confrontare alla fonte un file cambiato dalle note 3-5.

**Disegno minimo.**
1. Adesso: non riscrivere il passo una sesta volta. Una domanda sola a Mario (la 1 sotto). Poi: vetrina e riga tolta con la prova (skill `domande`:76-77), oppure il passo resta com'è.
2. Tre righe nella skill `domande`, sezione «Passi a mano» (vicino a `:25-28`): prima del passo (a) c'è un modo che lo evita o lo fa una volta sola? (b) cosa sa solo Mario e mi serve? Lo chiedo PRIMA, in una domanda sola; (c) il testo da incollare è un rimando fisso («leggi <file> e fai quello che dice»), mai l'elenco delle cose. Passo cambiato: aggiorno la SUA scheda e in chat una riga «il passo è cambiato: <cosa>», col testo intero, mai «quello di prima».
3. Controllo dal codice, senza blocco, nel comando unico dei riti: se c'è già una riga 👉 della mia catena → «sostituisce quella o è un altro passo?».
4. Passo aperto da più di 24 ore: una volta al giorno controllo se vale ancora, invece di ripeterlo in ogni messaggio.

**Casi di prova.**
- Riga 👉 aperta e un 👉 nuovo della stessa catena → il comando chiede «sostituisce?»; resta una riga sola.
- Testo da incollare con «punti 3, 4 e 5» → avviso «metti un rimando fisso».
- Riga 👉 di 2 giorni fa → al primo messaggio del giorno «vale ancora?», una volta.
- Passo che cita «di prima» → avviso.

**Misura.** Versioni per passo: da 5 a 1-2. Età dei passi aperti: da 56 ore a meno di 24. Passi fatti entro 30 minuti (oggi 2 su 3: 15 e 12 minuti).

### 4 · Bolletta che si vede (proposta 2)
**Come si rompe.**
- Un metro nuovo non serve: i numeri ci sono (fatto 7). Manca solo il posto dove Mario li vede senza scrivere `/sforzo conto`.
- «Una riga per turno in % della settimana»: il numero è intero, quasi sempre «+0». Rumore. La grana giusta: i valori di adesso, e i punti per lavoro e per giorno.
- La pagina del giorno: un posto in più da aprire dal telefono. `/sforzo conto` dà già il giorno, ma in dollari («85,70 $ in 43 turni» alle 19:41), che lo confondono (14/12 16:55 «è molto 1$ al giorno?»).
- Un hook non può aggiungere testo al messaggio (22 §6). Se la riga la copio io, sono token e un rito in più.
- Il file dell'archivio ha un nome con una sigla, vive nel contenitore, è di una mod in prova: la lettura deve tacere se manca.
- Mario manda le foto perché non si fida (13/12 09:31). Il numero deve tornare con la pagina «Utilizzo»: serve un confronto, una volta.

**Disegno minimo.**
1. Subito, senza codice: la metà tecnica del controllo sul conto si chiude con la prova del file. A Mario resta una foto sola, l'ultima: «il 17 % è quello di Utilizzo?».
2. Uno strumento piccolo di sola lettura (`tools/limiti.py`, nuovo): cerca il file più nuovo `~/.claude/plugins/store/sforzo_*.json` e stampa «5 ore 7 % (riparte 00:30) · settimana 17 % (riparte dom 14:00) · letto 19:41», oppure niente. Lo usano: `da-solo.py` (tetto), il comando che stampa «Aspettano te» (una riga in più nella stessa copia), `spreco-token.py` (avviso a 70, 85 e 95 %, una volta l'uno).
3. Dopo C1, dentro la mod (non ora, `sforzo/` non si tocca): la riga «🧠 Sforzo» porta anche «5 ore 7 % · sett. 17 %». È una nota per C1.
4. Niente dollari a Mario: punti della settimana.

**Casi di prova.**
- Archivio con 7 e 17 → riga esatta, con le ore in orario italiano.
- Archivio assente → nessuna riga, uscita 0.
- Archivio vecchio di 45 minuti → «(vecchio di 45 min)».
- Settimana da 69 a 71 → una riga «⚠️ settimana al 71 %», una volta.
- Ora di ripartenza già passata → non mostra la percentuale vecchia.

**Misura.** Foto dei limiti: da 18 in 3 giorni a 1 a settimana. Messaggi con «token»: da 27 a meno di 10. Nessun «mandami la foto di Utilizzo».

### 5 · Risposte a misura di telefono (proposta 4)
**Come si rompe.**
- La meta di 1.200 caratteri: 27 finali su 80 la passano anche senza «Aspettano te»; 12 dei 24 lunghi hanno una tabella, cioè sono gli studi che ha chiesto. Tagliare lì va contro «senza perdere lucidità».
- Un richiamo «morbido» a fine turno non esiste: o blocca (e allora riscrivo, vietato da E255, o aggiungo una chiusura corta), o arriva al turno dopo.
- «Blocchi vuoti saltati» è già regola (`REGOLE.md:18`, «saltando i vuoti»).
- «Aspettano te scritto dal codice»: lo stampa già il codice (`avvio-check.py --aspettano`, skill `domande`:91) e io lo copio; in 3 giorni 22 passi lo hanno lanciato (4 da soli). Scritto davvero dal codice vuol dire `systemMessage` (da provare) o la mod.
- Conflitti: `REGOLE.md:51` lo vuole «in ogni messaggio» (parole di Mario del 12/11); `domande-chiare.py`, `scorta.py` e `da-solo.py` riconoscono il blocco dalla sua forma: cambiarla tocca 3 hook.
- Tabelle: 12 finali con 3 colonne, riga più larga 154 caratteri di mediana (massimo 333). Sul telefono non so come le vede: dubbio.

**Disegno minimo.**
1. Messaggio con ❓ o 👉: il resto (FATTO, PARERE) in 400 caratteri al massimo; i dettagli dopo la risposta. Testo nella skill, nessun hook.
2. Le prime 2 righe dicono il risultato per lui. La lunghezza resta una misura, non una regola.
3. Richiamo solo al turno dopo, una volta al giorno: «finale di N caratteri senza tabella oltre 1.800» o «domanda dopo N caratteri».
4. «Aspettano te»: secondo la sua risposta (domanda 5 sotto).
5. Le 21 chiusure corte spariscono con la leva (a) del file del lavoro (riti prima del messaggio finale). Qui c'è solo la misura.

**Casi di prova.**
- ❓ dopo 900 caratteri di FATTO → al turno dopo «domanda dopo 900 caratteri»; nessun blocco.
- Studio di 2.300 caratteri con tabella → nessun richiamo.
- «Aspettano te» uguale a 2 minuti prima (se sceglie la 2) → una riga sola col numero e il link.
- Le prove che ci sono di `domande-chiare`, `scorta` e `da-solo` restano verdi col blocco corto.

**Misura.** Chiusure corte dopo il resoconto: da 21 su 81 a meno di 5. Caratteri prima della domanda: da 641 a 400. Quota di «Aspettano te»: dal 15 % a meno del 5 %.

### 6 · Lavoro a fette col timer (proposta 1)
**Come si rompe.**
- Fatti 1 e 2: il timer c'è e i turni lunghi veri sono 11 su 196. Un avviso a 10-15 minuti scatterebbe circa 9 volte in 3 giorni.
- «Chiudere non costa» è vero per la memoria veloce. Ma ogni fine turno passa da 16 hook di fine turno (`.claude/settings.json`) e oggi ne escono blocchi (64 in 33 turni, file del lavoro). Più fette prima di togliere i riti = più blocchi.
- La notifica a 10 minuti: no (vedi 1).
- Due modi di risveglio scritti in due hook: `turno-breve.py:63-66` dice «Bash in sottofondo `sleep 60`», `da-solo.py:412` dice `send_later`. Va detto uno solo.
- Lo stato in 400 caratteri è buono. Ma con «Aspettano te» (+248 di mediana) diventa 650: la fetta va dichiarata «riga di stato» (`REGOLE.md:20`, skill `domande`:22), senza blocchi fissi.
- Ipotesi non provata: un aiutante in primo piano per più di 15 minuti fa ripartire il timer da zero (`PAUSA = 15`, `turno-breve.py:22`).

**Disegno minimo.** Nessun hook nuovo. In `turno-breve.py`: soglia da 20 a 12; il testo chiede lo stato «fatto · adesso · manca (stima)» in 400 caratteri e la riga «▶️» con l'ora; risveglio come `da-solo`. `REGOLE.md:22`: «~20» diventa «~12» (riga non 🔒; lo dico a Mario in una riga). Da fare dopo la leva (a).

**Casi di prova** (in `tools/test-turno-breve.py`). 11 minuti → silenzio; 12 → avviso intero; 17 → avviso corto; aiutante → silenzio; fine turno → memoria azzerata; stato «manca: prove (stima 20 min)» → `promesse.py` non lo prende per una promessa (da provare: le sue regole sono a `promesse.py:36-47`, la parola «stima» a `:52`).

**Misura.** Fini turno oltre 12 minuti: da 11 (oltre 10) a 3 o meno. Buchi senza testo oltre 10 minuti: da 7 a 2.

### 7 · Funzioni del cloud (proposta 7)
- **`SendUserFile`**: il kit lo usa già (`domande-chiare.py:15`, `foto-chieste.py:9`, `foto-check.py:3`). Il «NON trovato» del 22 §10 è sbagliato. In 3 giorni 0 chiamate, perché nessuna domanda aveva foto. Niente da fare.
- **Compiti programmati**: ogni giro è una chat nuova («chat nuove senza motivo?!?!?!», 12/12 09:47; «più chat» è già scartato). Il posto giusto li usa già: la sveglia notturna della chat del kit. Qui no.
- **Correzione automatica delle PR**: spinge commit da sola su una PR. Va contro le regole 🔒 `REGOLE.md:71-73` (bozza, UN giro, niente push su un ramo con la PR pronta) e gira fuori dagli hook (guardia, scorta). Chiede anche un passo a mano (la app GitHub). No.
- **Una prova sola vale la pena**: `systemMessage` a fine turno (22 §6). Se sul telefono si vede, semaforo, limiti e «Aspettano te» li scrive il codice, con zero token miei. Costa un hook di prova e una foto di Mario.

## Idee mie (3)
- **A · Semaforo** (dentro il disegno 1): batte le notifiche a metà e il timer, perché risponde a «hai finito?» e a «vai avanti» prima che li scriva.
- **B · «Prima il fatto che sa solo Mario»** (dentro il disegno 3): una domanda prima del passo a mano, invece di una scheda che non cambia.
- **C · Punti della settimana per lavoro** (dentro i disegni 2 e 4): a fine lavoro «3 punti, da 14 a 17 %». È l'unità di Mario e gli insegna quanto costa un «vai avanti».

## Cosa NON farei
- Notifiche a metà lavoro o ogni 10 minuti.
- Un hook timer nuovo: c'è `turno-breve.py`.
- Un tetto di caratteri o un blocco a fine turno per la lunghezza o per la notifica mancante.
- La pagina del giorno e i dollari mostrati a Mario.
- Un tetto di serie sulla settimana per «da solo».
- Correzione automatica delle PR e compiti programmati in questo progetto.
- Una dipendenza rigida dall'archivio di Sforzo: sola lettura, e silenzio se manca.
- Riscrivere il passo dell'altro account prima della domanda 1.
- Fare le fette più corte prima di aver tolto i blocchi di fine turno.

## Come si misura, ogni settimana
Stesso script (`attriti/misura.py`) più `giudice26/m1.py`, `m2.py`, `m3.py`. Correzione al 23: l'«attesa» va divisa in **turno cieco** (una fine turno sola, oltre 10 minuti) e **lavoro lungo chiesto** (catena di turni). Oggi i 379 minuti li mescolano.

| Misura | Oggi (12-14/12) | Meta |
|---|---|---|
| «da solo / vai avanti» riscritti al giorno | 10 e 8 | 2 o meno |
| «hai finito?» | 5 | 1 o meno |
| foto dei limiti · messaggi con «token» | 18 · 27 | 1 a settimana · meno di 10 |
| notifiche su turni con ❓/👉/🏁 | 2 su 10 | 9 su 10 |
| chiusure corte dopo il resoconto | 21 su 81 | meno di 5 |
| caratteri prima della domanda (mediana) | 641 | 400 |
| versioni per passo a mano · età del più vecchio | 5 · 56 ore | 1-2 · meno di 24 ore |
| fini turno oltre 10 minuti | 11 su 196 | 3 o meno |

## Cosa chiedere a Mario
Una alla volta, in quest'ordine. Le altre scelte (soglia a 12 minuti, correzioni di `da-solo`, lettura dei limiti) sono tecniche: si fanno e si dicono.

**Domanda 1 · L'altro account**
📌 Di cosa parliamo: da sabato ti chiedo di collegare GitHub all'altro account. Serve a una cosa sola: rendere privato questo progetto senza fermare la chat del kit, che ogni notte legge qui le correzioni. Sabato alle 23:47 hai scritto «non ha token l'altro account» e forse ho capito male.
1 · Aveva finito i token della settimana: per questo non l'ho aperto.
2 · Non è collegato a GitHub: lo collego io, lasciami il passo.
3 · Non voglio passare dall'altro account: trova un'altra strada.
👉 Consiglio: se è la 1 o la 3, ti tolgo il passo. Faccio una «vetrina»: un progetto pubblico piccolo con solo i file che servono al kit, e questo diventa privato. A te resta un passo solo, da questo account. Tempo 2-3 giorni (stima).

**Domanda 2 · Una tua domanda mentre lavoro da solo**
📌 Di cosa parliamo: oggi, se sto lavorando «da solo» e mi fai una domanda, rispondo e mi fermo. Il 14/12 alle 16:55 mi hai chiesto «è molto 1$ al giorno?», mi sono fermato e alle 17:06 hai dovuto riscrivere «continua da solo».
1 · Rispondo e riparto da solo. Mi fermo solo con «ferma», «pausa», «aspetta».
2 · Rispondo e mi fermo, com'è oggi.
👉 Consiglio: 1. Una domanda non è un «fermati».

**Domanda 3 · Quanto posso spendere quando lavoro da solo**
📌 Di cosa parliamo: i limiti ora li leggo da solo (adesso: 5 ore 7 %, settimana 17 %). Posso fermarmi a un tetto.
1 · Nessun tetto: mi fermo quando il lavoro è finito o me lo dici.
2 · Tengo sempre 10 punti delle 5 ore per salvare e risponderti. Sulla settimana nessun tetto, salvo che me lo dici («usa fino al 60 %», «finisci entro le 14»).
3 · Tetto fisso: ogni «da solo» usa al massimo 5 punti della settimana, poi ti chiedo.
👉 Consiglio: 2. Non resti mai senza risposta a metà lavoro, e decidi tu quando spendere di più.

**Domanda 4 · Le notifiche sul telefono**
📌 Di cosa parliamo: in 3 giorni te ne ho mandate 8 (l'ultima il 14/12 alle 16:08). Voglio mandarle sempre in 3 casi: ti faccio una domanda, ho finito un lavoro lungo, mi fermo per un limite. Mai a metà lavoro.
1 · Mi arrivano e vanno bene. Di notte (da mezzanotte alle 7) silenzio, salvo che ti ho scritto negli ultimi 15 minuti.
2 · Mi arrivano: mandale sempre, anche di notte.
3 · Non le ho mai viste.
👉 Consiglio: 1. Con la 3 ti mando una notifica di prova e una foto di dove si accendono.

**Domanda 5 · La riga «⚠️ Aspettano te»**
📌 Di cosa parliamo: l'elenco delle cose che aspettano te sta in fondo a quasi tutti i miei messaggi (55 su 80). È il 15 % di quello che leggi, e spesso è uguale a 2 minuti prima.
1 · Resta in ogni messaggio, com'è.
2 · In ogni messaggio una riga sola: «⚠️ Aspettano te: 2» col link della pagina. L'elenco intero al primo messaggio dopo una tua pausa di un'ora e quando cambia.
3 · Solo nella pagina «Da fare per Mario».
👉 Consiglio: 2. Non perdi niente e leggi meno.

**Domanda 6 · Dove vuoi vedere i limiti**
📌 Di cosa parliamo: non ti chiedo più le foto di «Utilizzo». I numeri li leggo io.
1 · Sempre, nella riga «🧠 Sforzo» sotto ogni risposta: «5 ore 7 % · settimana 17 %».
2 · Solo quando passano il 70 %, e a fine di ogni lavoro lungo («questo lavoro: 3 punti»).
3 · Solo se scrivo `/sforzo conto`.
👉 Consiglio: 1, insieme alla riga di fine lavoro della 2. Prima una foto sola, l'ultima, per controllare che il mio numero sia uguale al tuo.

## Provato, ipotesi, dubbi
- **Provato (comando di oggi):** fatti 1-10; i due difetti di `da-solo.py` sulle funzioni `classifica` e `aspetta_mario`; i limiti nel file dell'archivio.
- **Ipotesi:** il senso di «non ha token l'altro account»; il timer azzerato da un aiutante lungo in primo piano; lo stato di una fetta che passa `promesse.py`.
- **Dubbi:** se le notifiche arrivano sul telefono; se `systemMessage` si vede nell'app; se la sveglia notturna del kit ha mai girato; come Mario vede le tabelle a 3 colonne; se il file dell'archivio di Sforzo cambia nome con le versioni.
- **Non fatto:** nessuna prova dal vivo di hook nuovi; nessuna ricerca sul web (i fatti della piattaforma vengono dal rapporto 22).
- Le classi dei messaggi nel file `attriti/messaggi.tsv` sono su testi tagliati a 230 caratteri: per `da-solo.py` valgono solo le prove fatte sul testo intero (il messaggio del 14/12 18:35 l'ho ripreso intero dal registro).

## Come rifare
`cd /tmp; python3 -I /tmp/claude-0/s/232122482971/scratchpad/c9/giudice26/m1.py` (turni lunghi, notifiche, blocchi nei finali); `m2.py` (fini turno vere); `m3.py` (chiusure corte, tabelle, caratteri prima della domanda); `tratto.py <inizio> <fine>` (testi in un tratto, ora italiana).
