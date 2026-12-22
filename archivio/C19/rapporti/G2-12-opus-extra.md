# G2-12 · Difetti veri rimasti nel Kit 122 (aiutante Opus extra, 23/12/2026 00:30)

## In una riga
Sei difetti veri. Tre li ferma o li sbaglia un programma, e la cura è provata nella copia (matrice da 78 a 88 verdi su 88). Tre nascono da regole messe nel posto sbagliato o che mancano: lì la cura è una proposta, non provata.

**Cose che correggono conclusioni già scritte**
- Il rifiuto di `domanda.py` (22/12 21:29) era stato letto come «giusto». È un difetto (n. 2).
- L'avviso «Preferenze v51, VERSIONE dice v50» NON esce a ogni avvio: nel registro c'è una volta sola (22/12 23:35).
- I file riletti uguali pesano poco: 17 mila caratteri nel giorno peggiore. Non è lì il problema.
- La cura delle skill (G4, Kit 122) non alleggerisce QUESTA chat: `pr` e `nuova-regola` sono tornate intere anche il 23/12 alle 00:09.

## Difetti, in ordine di peso
| # | Cosa vede Mario | Causa (file:riga) | Prova | Cura alla radice | Cosa si toglie | Rischio della cura |
|---|---|---|---|---|---|---|
| 1 | Titolo **verde** («lavoro») mentre la chat aspetta la sua risposta | `titolo-giallo.py:338` `inizio()`: mette il verde a ogni messaggio in arrivo, anche una notifica. `fine-turno.py:187` legge solo i titoli dati dalla chat, quindi non lo vede e dice «a posto» | Dal vivo 11 volte in 5 giorni, 610 minuti fermi. 22/12: giallo alle 12:36 (B413), notifica alle 12:38, verde fino alle 16:20. Banco: caso «giro 2» | `inizio()` esce subito se il messaggio comincia con `<` (notifica). `fine-turno.py` legge anche il verde dell'hook, con `verde_dell_hook()` che c'è già | Il verde automatico sulle notifiche | Se la notifica apre un lavoro lungo, resta giallo finché la chat non mette il verde da sé |
| 2 | Due domande fuse in un messaggio, con numeri «1 e 21»; risponde confuso | `domanda.py:185` prova la domanda nuova coi controlli dello Stop. `domande-chiare.py` (`riproposta_mancante`, :232) la rifiuta perché ce n'è una vecchia aperta | Banco `domanda`: rifiuto, anche al secondo tentativo. Dal vivo 4 volte il 22/12 (11:39, 19:14, 20:54, 21:29). Poi B427+B428 insieme → Mario 21:38, 21:45, 22:00 «non lo so che cosa intendi per i rami» | Una parola nel testo di prova di `domanda.py:185`: il segno 🔁, che dice «le vecchie le dà `fine-turno.py`» (vero: le dà già) | Un controllo fatto due volte | Nessuno trovato: le vecchie escono lo stesso (provato, B5 nel messaggio) |
| 3 | Un secondo messaggio inutile il giorno dopo, o dopo mezzanotte, se una cosa di ieri è ancora aperta | `titolo-giallo.py:425`: vuole una riga con la data di OGGI. Regola: skill `domande` riga 62 «ogni titolo giallo vuole la sua riga di oggi». `fine-turno.py` non lo dice | Matrice: 10 rossi su 88, tutti questo. Più «passo a mano di ieri» e «decisiva di ieri». Dal vivo 21/12 08:23 e 22/12 01:38 | La riga si riconosce dal **numero B** nel messaggio. La data di oggi serve solo a una domanda nuova senza numero | La ridatazione a mano: 6 domande su 77 hanno perso la data vera (B364, B380, B381…) | Cambia un caso di `test-titolo-giallo.py` (riga 128, kit 30.6). Se non c'è NESSUNA riga, ferma ancora |
| 4 | Tempi da persona: «un mese di lavoro», «domattina». Aspetta o si spaventa per niente (sotto-domanda c) | La regola c'è, ma solo in `domande/SKILL.md:129` («mai «domattina» a occhio»). Quella skill era in memoria l'ultima volta il 21/12 alle 11:19. `REGOLE.md:41` dice solo «le stime le chiamo stime» | 21/12 21:15 «circa un mese di lavoro» → 21:20 «In che senso un mese di lavoro?». 22/12 21:55 «Stima: domattina» → 22:00 «Perché domani mattina?»; il verdetto è arrivato entro le 22:24 | **Unire**: in `REGOLE.md:41` «le stime le chiamo stime, in minuti miei e dal conto; «domani» solo con un perché» | La riga 129 della skill | Pochi caratteri in più in REGOLE (il tetto è pieno: una esce) |
| 5 | Messaggi su cose non sue, fra una risposta e l'altra | Nessuna regola dice cosa scrivere quando il turno parte da una notifica o da un'altra chat. `REGOLE.md:38` dice solo «a Mario solo il risultato» | 22/12: 137 messaggi finali, 59 dopo Mario, 52 dopo notifica o sveglia (metà oltre gli 800 caratteri), 26 dopo un hook. 23:49 «La chat «Dov'è» mi ha chiesto… per te non cambia niente… resta domani» → 23:53 «ma perché domani non ti capisco cavolo» | `fine-turno.py` sa chi ha aperto il turno: se è una notifica e non c'è ❓, 👉 o un lavoro finito, dice «una riga sola: niente per te» | Il resoconto di ciò che si dicono le chat | Una notizia utile può finire in una riga troppo corta |
| 6 | Domande su cose che dal telefono non può usare | La regola «SOLO DAL COMPUTER in testa» c'è solo per i passi a mano (`ERRORI.md:44`, E33), non per le domande | 22/12 18:20 B416, il pannello «sul computer» → 18:22 «per il telefonino come funziona?», 18:25 «non posso aprire quel pannello dal telefonino». 21/12 20:07 B376, mod che «sul tuo telefono non compare» → 20:08 «non capisco il senso» | Allargare E33: la riga 📌 della domanda comincia con «SOLO DAL COMPUTER» quando è così | Niente (si allarga una regola che c'è) | Una parola in più in poche domande |

**Come ho provato a farli cadere**
- **1.** Contati solo i casi con: giallo dato dalla chat, POI notifica, POI nessun titolo fino a Mario, almeno 2 minuti fermi. In 10 su 11 il verde è scritto nel registro (`custom-title`). Tre tratti del 22/12 letti a mano: la chat era davvero ferma. Che lui guardi quel colore lo dice lui: 21/12 20:39 «leggo sul telefono il cerchio giallo». Non posso vedere lo schermo del telefono.
- **2.** Rilanciato due volte: rifiuta sempre, perché la memoria «già vista» sta in una copia che si butta. Alle 11:39 il secondo tentativo passò: forse la riga vecchia era stata tolta (non controllato).
- **3.** Provato con da solo acceso e spento, lavoro in sottofondo, Mario che scrive a metà, hook in fila e in parallelo. Rosso solo quando la riga è di ieri.
- **4.** Il conto dal vivo è di due casi in due giorni: pochi, ma tutti e due con la sua reazione subito dopo.
- **5.** I 26 «dopo un hook» sono già misurati altrove (G2-10): qui non li conto come difetto nuovo.

**Come rifare le prove**: `python3 -I archivio/C19/rapporti/G2-12-prova.py <copia del kit> [domanda|casi|matrice|parallelo]`, mai sul progetto vero.
- Kit 122 com'è: `domanda` rosso, `casi` 2 rossi e 1 nota di titolo, `matrice` 78 su 88.
- Con le cure 1-3 (3 file: `titolo-giallo.py`, `domanda.py`, `fine-turno.py`): tutto verde, 88 su 88 anche in parallelo.
- Prove del kit con le cure: verdi `domanda`, `prevolo`, `domande-chiare`, `titolo`, `nota-turno`, `nome-main`, `controlli-rotti`, `da-solo`, `riproponi`. Rossa `titolo-giallo` per il solo caso da cambiare. `fine-turno` è rossa anche SENZA cure: è E89 (mezzanotte), già trovato dalla chat principale.
- Le cure sono scritte in `/tmp/claude-0/s/221577547265/scratchpad/g12/cure2.patch` (copia: `w-g12` nella stessa cartella). Non applicate. Il giro intero delle 93 prove con le cure NON è stato fatto.

## d) Cosa entra in memoria e non serve
Conti dal registro di questa chat, 18-22/12, solo la chat principale. «Caratteri» = quelli scritti nel registro.

| Cosa entra | Quante volte e quanto | Serve ancora? | Danno | Cura alla radice | Chi |
|---|---|---|---|---|---|
| **Preferenze v43** del 04/12 (il kit ha la v51) | A ogni passo: 106 fotografie del prompt su 106, anche dopo che Mario le ha incollate (22/12 21:15) | No, è superata | **Conflitto vero**, vedi sotto | Una riga nel kit: «valgono le Preferenze di `docs/kit-progetto/PREFERENZE-CHAT.txt`, non quelle della nascita della chat». Oggi `REGOLE.md:48` dice «vincono REGOLE e Preferenze», cioè dà forza anche alla v43 | Kit. Una chat nuova le prende giuste (ipotesi) |
| **Istruzioni di claude-artifacts** | 54 volte, 203 mila caratteri; usi 0 | No: i suoi strumenti sono vietati da noi (`permissions.deny`) | Conflitto: «pubblica senza chiedere» contro il nostro divieto | Spegnere il connettore; oppure `deniedMcpServers` in `settings.json` (da provare che tolga anche il testo) | Mario o kit |
| **Sentry e Google Drive** | Istruzioni 107 volte, 160 mila caratteri; 101 nomi di strumenti su 133; usi 0 | No in questo progetto | Peso | Spegnerli per questo progetto | Mario |
| **Skill `nuova-regola` e `pr` intere** | `nuova-regola` 42 volte, `pr` 15; 22/12: 395 mila caratteri in 19 volte | Il testo che torna è VECCHIO | **Conflitto vero**: 8 righe non esistono più, 12 di oggi mancano | Già nel Kit 122 (si leggono dal file). In questa chat continuano a tornare: rileggere il file prima di usarle | Kit (fatto) · piattaforma |
| **Strumenti della piattaforma** | 35 a ogni passo, 138 mila caratteri; 17 usati 0-2 volte in 5 giorni = 70 mila | In parte (`add_repo` è vietato da noi) | Peso | — | Nessuno |
| **«L'utente non ti sente da un po', aggiornalo»** | 590 volte, 108 mila caratteri (22/12: 42) | No | Conflitto con `REGOLE.md:20` | Vince REGOLE, niente da scrivere | Nessuno |
| **«Secondo sguardo»** | 153 avvisi in 142 turni; una riga PARERE nel messaggio in 61 | A metà | Rumore | Ridurlo ai turni con codice cambiato (da misurare) | Kit |
| **«SPRECO TOKEN… dillo a Mario»** | 87 avvisi; 98 righe sui token scritte a Mario in 5 giorni (22/12: 17) | Per Mario quasi mai: non può farci niente | Riga in più nel messaggio | Dirlo a Mario solo se cambia qualcosa per lui; il resto nel conto della settimana | Kit (sì di Mario: C433 è sua) |
| **«CAUSE (voce N): non contate»** (`ponte-riassunto.py`) | 52 volte, 7 mila caratteri, sempre senza numero | No | Peso piccolo | Togliere la riga | Kit |
| **«DA NON RIFARE» e divieti nei riassunti** | In 36 riassunti su 53; circa 750 caratteri l'uno su 12.200 | I comandi vietati no: li ferma già `permissions.deny` | Piccolo: come peso è smentito | In `ponte-riassunto.py:47`: «solo ciò che NON è in REGOLE, skill o divieti» | Kit |
| **Cause ripensate** | 7 voci di `ERRORI.md` su 51 segnate «tornato» (E11, E20, E33, E36, E42, E89, RVC E20) | — | Lavoro doppio. Stanotte E89 l'ho ritrovato anch'io, negli stessi minuti della chat principale. Il rifiuto del difetto 2 è stato riletto 8 volte e poi giudicato «giusto» | Quando lo stesso rifiuto esce 2 volte in un giorno, la domanda è «sbaglio io o sbaglia lui?»: si guarda il programma. Il conto c'è già (`spreco-token.py:65`, ma a 4 volte in 7 giorni) | Kit |

**Le frasi che si scontrano**
- v43 «in chat **una alla volta**, con foto» ↔ `REGOLE.md:36` «in chat **fino a 3**, in fondo».
- v43 «ogni promessa… chiusa solo quando la vedo **io** nell'app» ↔ `REGOLE.md:44` «la chiudo **io** con la prova nell'app» (là «io» è Mario, qui è Claude).
- v43 «solo da …/RVC/… (chiave: request_credential)» ↔ `PREFERENZE-CHAT.txt:50` «solo da …/Kur0ChanX/kit-ynoy/… (pubblico, senza chiave)».
- v43 «Domande nuove: schede nella pagina «Da fare»» ↔ `.claude/progetto.json` `pagina_da_fare: "altro account"` (qui non si apre).
- `nuova-regola` che torna: «li scrive solo il robot che pubblica (`.github/workflows/pubblica-kit.yml`)» ↔ `nuova-regola/SKILL.md:46` di oggi «li scrive solo il robot del **repo pubblico** del kit, di là: qui restano fermi».
- Piattaforma «keep them updated when there's something to tell» ↔ `REGOLE.md:20` «SEMPRE nell'ultimo messaggio del turno (l'app nasconde il testo fra gli strumenti)».

## Provato e a posto
- Tutti gli hook di fine turno insieme, 88 incroci: nessuno chiede il contrario di un altro, a parte il difetto 3. In parallelo, con le cure: 88 su 88.
- Tutto finito, risposta di una riga, da solo con piano libero, domanda nuova con una decisiva di ieri: verdi.
- Parole di Mario citate nel kit con la data di dicembre: 50 trovate nel suo archivio, 7 no. Di queste, 3 sono sue parole un po' cambiate; una (`da-solo.py:47`, B364) è la scelta scritta da Claude a cui lui ha risposto «1»: la decisione è sua, le virgolette no; 3 non le ho trovate (`domande/SKILL.md:73`, `da-solo.py:68` e `:705`), forse dette in un'altra chat. Nessuna lo fa aspettare.
- Oltre alle 12 ore già note, non ho trovato altri numeri di Claude che facciano aspettare Mario.

## Ipotesi
- Le Preferenze sono una fotografia fatta alla nascita della chat: la v43 era il testo del kit quando questa è nata (18/12). Nessuna fonte ufficiale controllata.
- Da solo acceso con una domanda vecchia aperta: `fine-turno.py` dà titolo giallo E sveglia fra 1 minuto. Il banco lo mostra («strano»), nessun hook ferma. Dal vivo non l'ho cercato fino in fondo: non so se Mario lo vede.
- 37 file di sì in `proposte/approvate/` il solo 22/12: molti riguardano pezzi interni che Mario non può giudicare («mi fido di te», 22:00). Forse basta un sì per gruppo. È una difesa scelta da lui il 18/12: decide lui.
- Nell'archivio dei messaggi del 20/12 14:07 un nome di luogo è coperto in una copia e scoperto nell'altra: da guardare se il file diventa pubblico.

## Non guardato
- Le chat degli altri progetti, e l'app vera sul telefono.
- Citazioni di Mario prima del 12/12: l'archivio qui comincia quel giorno.
- Messaggi del 18-19/12, uno per uno: letti solo quelli del 20-22/12 con una reazione di Mario.
- Restano sul disco: la copia `w-g12` (worktree git) e circa 690 cartelle `/tmp/g12-*` del banco. Non le ho cancellate.
