# C19 · Revisione del kit completo: conflitti, problemi, idee nuove, kit che si migliora da solo

Chat: Casa del Kit (Fable in chat dal 19/12, messo da Mario), ramo `claude/kit-ramo-definitivo`. Nato il 19/12 00:33. Niente codice in questo lavoro: le proposte entrano poi dal cancello di C17 (`proposte/in-attesa/`), le rosse col sì di Mario.

## Parole di Mario (intere)
- 18/12 23:48: «Continua e finisci tutto al meglio ottimizzato al massimo usa anche fable al massimo se ti serve»
- 19/12 00:28: «Verifica in tutte le parti del kit completo se si può fare di meglio pensando a soluzioni innovative smart e intelligenti verifica presenza conflitti e problemi con massima cura e intelletto»
- 19/12 00:29: «IL KIT È IL CUORE DI CLOUDE DEVE FUNZIONARE AL MEGLIO E AUTOMIGLIORARSI NEL TEMPO»

## Cosa ho capito e come lo faccio
- Revisione di TUTTE le parti: regole e testi, controlli (hook) e impostazioni, strumenti, aiutanti, il piano C17, e il modo in cui il kit impara da solo (C14, passo L9 di C17).
- Non si rifanno gli studi fatti (C6, C9, C10, C12, C14, C16; mappa: `docs/per-il-kit/RECAP-2026-12-18.md` sezione 7): si parte dai loro numeri e si cerca ciò che manca, ciò che è cambiato dal 15/12 e i fatti visti dal vivo.
- Cinque angoli (R1-R5). Rapporto intero su file in `archivio/C19/rapporti/`, in chat 12 righe. Sintesi, conflitti fra angoli e idee: Fable in chat. A Mario UNA tabella: cosa, perché, verde o rossa, costo, e le scelte per le proposte grandi.

## Fatti visti dal vivo il 18-19/12 in questa chat (prove nel registro della sessione 01WTjqUtM4X1; sono ipotesi finché un esperimento non le conferma)
- F1 · Titolo «❓N»: il controllo di fine turno mi ha fatto togliere «❓1», poi rimetterlo, poi «❓2»: 4 correzioni in un giorno. Il titolo lo scrivo io a mano e lo conta un programma: lo dovrebbe scrivere il programma.
- F2 · Fine turno «modifiche non salvate: commit e push» contro `piano.py`, che vieta il push dei passi 💎 fatti da un aiutante Fable se la chat è Opus: due controlli in conflitto diretto (18/12 19:5x e 20:36).
- F3 · Modo «da solo»: chiede la sveglia a 1 minuto anche quando aspetto aiutanti in sottofondo (ripartenze a vuoto); l'avviso «da solo CHIUSO (DOMANDA)» è codice più vecchio della skill `domande` (B27 = 2).
- F4 · `domande-chiare` e `titolo-giallo` scattano DOPO il messaggio (Mario l'ha già letto): 3 righe di correzione in chat in un giorno.
- F5 · E20 (ora scritta a mano) tornato 3 volte in un giorno; E4 (riga «🧠 Sforzo» copiata da me) tornato almeno 5 volte fra 18 e 19/12, anche dopo averlo segnato: difese che non tengono.
- F6 · Quiz L4 saltato al riassunto delle 17:17: il promemoria stava in testa al file, il ponte del riassunto mostra la coda.
- F7 · `numero-scheda.py` ridà numeri già usati (E40).
- F8 · Schede della pagina «Da fare»: in questa sessione lo strumento è negato (modo auto: `mcp__claude-artifacts__*`): B346 e B347 esistono solo in chat e in `DA-FARE.md`. La regola «ogni domanda ha la scheda» qui non si può rispettare.
- F9 · Avvio dopo il riavvio del contenitore (18/12 23:48): avviso «ramo X non allineato a X» (lo stesso nome due volte); `origin/<ramo>` mancava finché non ho fatto `git fetch origin <ramo>` per nome.
- F10 · «CHIAVE DEL KIT mancante (404)» a ogni avvio: con la casa pubblica è rumore finché K10-K11 non cambiano la fonte.
- F11 · `spreco-token.py`: «4 aiutanti in un turno» mentre Mario chiede «usa Fable al massimo»: l'avviso non sa del via di Mario. Il turno da «318k token» nasce da rapporti lunghi rientrati in chat.
- F12 · K6: 4 giri di analista persi finché il programma provava a «capire» testi e codice; regge la versione che non capisce (verde = solo una prova nuova). Lezione: controlli semplici e chiusi battono controlli intelligenti. Costo: 6 verificatori, stima ~900k token.
- F13 · Trasporto fra chat: `send_message` cambia i caratteri («›» → «&gt;»); la difesa gzip + base64 + sha256 ha funzionato al primo colpo: da rendere strumento del kit.
- F14 · `avvio-check.py` qui è 69,8 KB; in RVC è stato diviso (`avvio_liste.py`): due rami dello stesso file (K4).
- F15 · «File snelli» (tetto 400 caratteri per voce) contro il passo L10 («ogni voce con la data del controllo e il prossimo passo»): righe allungate e subito riaccorciate.
- F16 · Lo stesso blocco di Python per «riga nel Diario + punto esatto + commit + push» riscritto a mano almeno 15 volte in un giorno (~400 token l'una).
- F17 · Scorta: dopo il riassunto l'avvio chiede «SCORTA DA UNIRE: git merge … (prima un commit del lavoro in corso)». Ma la scorta (22 file, 19/12 00:38) contiene il lavoro A METÀ di due aiutanti: controlli vivi cambiati (K4, serve il sì di Mario) e K6 non finito. Unirla = mettere nel ramo codice non provato; unirla dopo = rischio di conflitto «file nuovo da tutte e due le parti». I messaggi di Mario vivono solo lì (e in `.git/scorta-archivio.md`). L'avviso non distingue «messaggi da salvare» da «lavoro a metà».
- F18 · Quiz L4 (19/12 00:36): il riassunto teneva UNA riga del metodo (esaminatore, 10 domande, chiave) e non i passi dopo (commit delle risposte, fino a 10 ricerche, secondo esaminatore): ho letto la chiave nello stesso comando delle risposte e la fase «con ricerca» è saltata. Dalle risposte a memoria: il riassunto perde i numeri di mezzo (87 casi, 589 righe, 22 tentativi) e tiene solo gli ultimi; sposta le ore (un blocco delle 17:40 ricordato solo alle 19:5x). Voti in `docs/misure/` (secondo esaminatore).
- F19 · Dopo ogni riassunto il ponte mette in chat due parti lunghe (indice, salvataggi, code, promesse, 5 cose da fare: titolo, `registro.py porta`, contatore, scorta, controllo dei messaggi). Peso in caratteri e quante di quelle cose potrebbe farle il programma da solo: da misurare (R2, R3).
- F20 · Titolo dopo il riassunto (19/12 00:44): la chat passa da «r4» a «r5»; le righe di «Aspetta Mario» portano ancora «r4», il conto delle domande va a 0 e il controllo fa TOGLIERE «❓2» con due righe ancora aperte (una 🛑). Corretto a mano (righe a «r5»). Quinta correzione del titolo in un giorno; nel registro anche 4 «no» di fila in 42 secondi sulla forma del titolo (R3).
- F21 · E4 era un falso errore (PROVATO 19/12 00:48): la riga «🧠 Sforzo» che si vede nei messaggi salvati la mette la mod (`sforzo/hooks/register.tsx:248-258`: toglie ogni riga copiata e aggiunge la sua). Nel registro: 22 messaggi con la riga, 0 con due righe. Vederla nei propri messaggi non prova d'averla scritta: i «ritorni» del 18/12 nascono da un'autoaccusa senza prova. Lezione per il giro che impara: un errore si conta con una prova, non con il ricordo.
- F22 · Numeri di R3 (18/12, un giorno di questa chat): aiutanti 154 $ a listino contro 58 $ della chat (73 % della spesa); K6 da solo 82 $ (9 aiutanti; un aiutante Fable costa circa 10 volte un Opus e 50-100 volte un Sonnet); `spreco-token.py` guarda i token del turno e quanti aiutanti, non il loro motore. Fine turno: fermato 1 turno su 5 (15 su 78; nei giorni prima 1 su 4), e in 11 casi su 15 la risposta è un rito (titolo, una riga, uno strumento), 0 messaggi riscritti. Peso dei controlli in chat: piccolo (367 caratteri a turno); il costo vero è il turno in più. `registro.py blocchi` è rotto (motore senza prezzo nel listino). Promesse aperte: 9 → 17 in 5 giorni, non si chiudono.
- F23 · PROVATO dal vivo (R6, Claude Code 2.1.353, cartella finta): un controllo può scrivere il titolo (`sessionTitle`; resta da provare che cambi l'elenco delle chat che vede Mario); a fine turno riceve il testo dell'ultimo messaggio (`last_assistant_message`); parte solo sul comando giusto (`if`); riscrive un comando prima che giri (`updatedInput`); cambia il testo MOSTRATO senza toccare quello salvato (`MessageDisplay`, `displayContent`: nell'app non provato); mette testo dentro il riassunto (`PreCompact`) e riceve il riassunto fatto (`PostCompact`: un programma può controllarlo). Regole a percorso: non provabile nella scratchpad.
- F24 · (R1) La scheda delle domande è vietata dal kit stesso: `settings.json:493` nega `mcp__claude-artifacts__*` (dal Kit 76, nessun motivo scritto). La regola «ogni domanda ha la scheda» qui non si può rispettare, e le righe «📮» di «Aspetta Mario» dicono una scheda che non c'è (il controllo le lascia passare).
- F25 · (R1) Conflitti fra testi: dove scrive il rapporto un aiutante (`chat-parallela:47`, `analista.md:12`, `cercatore.md:14`: «solo scratchpad»; `fable-opus:41`: «in archivio»); tre tetti diversi per `REGOLE.md` (6.740, 7.160, 7.320 token); il «❓N» spiegato in 8 righe di 3 file e 2 controlli; `ponte-riassunto.py:603` («commit del lavoro in corso») contro `REGOLE.md:77` («finito e provato»); i comandi «rapido, piano, spiegami, ferma» mai usati (0 su 63 messaggi contati). Carico fisso a ogni chat: circa 10.760 token, più `ERRORI.md` a ogni avvio (4.992 token, +54 % in 5 giorni).
- F26 · `ReadNotifications` funziona solo dalla chat principale (provato 19/12 01:22 con un ramo `fork`: «can only be called from the main conversation»). I messaggi grossi di un'altra chat entrano quindi per forza nel contesto: stanotte 113 KB (circa 34k token) in due letture, e la chat è arrivata all'avviso del riassunto in un turno solo. Per passare file grossi fra chat serve un'altra via (file scaricabili con la chiave del kit, o un posto comune), non i messaggi.
- F27 · Base64 ricopiato a mano da un aiutante dell'altra chat: 2 pezzi sbagliati su 18 (uno con un errore locale, uno col testo di un altro blocco) e 1 messaggio troncato. La sha256 per pezzo li ha scoperti tutti; senza, sarebbero entrati nel kit. Da tenere come regola dei passaggi: impronta per pezzo e per l'intero, controllata da un programma.
- F28 · Chiave del kit mancante in questo ambiente: `python3 -I tools/scarica-kit.py --versione` → «CHIAVE DEL KIT mancante: RVC risponde 404» (19/12 01:27). Con la chiave i file del Kit 82 si scaricherebbero col programma ufficiale e si controllerebbero con le sha256 dell'elenco, senza messaggi.
- F29 · Soglia del riassunto: avvisi dell'hook a 254k e a 271k («fra circa 30k token la chat si riassume»), non a 345-360k come diceva il riassunto n. 5 (erano le misure dei riassunti passati). Dopo il riassunto n. 5 la chat ripartiva già da circa 190k (misura del ramo `fork`): restano circa 100k di lavoro per tratto. Da guardare in `.claude/riassunto.json` e da contare in L8 (alleggerire la base).
- F30 · Fable in chat ha ricopiato base64 «a occhio» nel pensiero (E41): 101k token scritti in un turno. `spreco-token.py` lo dice solo a turno finito. Idea da pesare: un avviso DURANTE il turno, quando i token scritti passano una soglia. In più la guardia ha fermato due volte un mio comando (19/12 01:32 e 01:35): la cancellazione forzata di una cartella della scratchpad, poi lo stesso comando scritto solo come testo in una nota. La difesa ha funzionato; la seconda fermata è un falso allarme (testo, non comando).
- F31 · Fermo dell'utente e controlli di fine turno: dopo il fermo di Mario (19/12 01:40) tre controlli di fine turno hanno chiesto lavoro (titolo, salvataggio, notifiche) e il controllo dei permessi dell'auto mode ha negato il salvataggio dei 2 pezzi di O13 («Undermining Oversight»). Mario: «quello che è stato bloccato è stato per errore riparti». Manca una regola sola per il fermo: cosa si fa comunque (mettere al sicuro ciò che è arrivato, leggere le notifiche) e cosa aspetta. Costo misurato: 2 turni in più e una domanda a Mario.
- F32 · Titolo dopo il riassunto, ancora: il controllo ha fatto togliere «❓1» (la riga B346 diceva r6); portata la riga a r7 il titolo giusto torna «❓1». Due rinomine a ogni riassunto (è il primo difetto del gruppo 1).
- F33 · Numeri delle domande fra progetti: la Principale di RVC ha usato «B349» mentre qui era scritto nei piani come numero di una domanda futura. Un numero si prende dallo strumento quando la domanda parte, non si scrive prima nei piani.
- F34 · Chiave del kit: Mario l'ha messa da solo («Key KitYnoy») dopo aver letto in chat che mancava; da qui il programma risponde ancora 404 (19/12 01:59 e 02:00; causa non provata). Dire «manca la chiave» senza aprire subito il modulo sicuro lascia la strada a lui: i passi dell'avviso «CHIAVE DEL KIT» vanno dati nello stesso messaggio. RISOLTO alle 02:06 col modulo sicuro (sito e prefisso già compilati): ora risponde «Kit 82».
- F35 · Quiz L4 finito: 5,5 · 8 · 9,5 a memoria (tratti di 171, 71 e 47 chiamate). Il promemoria «DOPO OGNI RIASSUNTO» è arrivato dopo il riassunto solo perché stava anche nel riassunto e nella coda di questo file, non perché il ponte lo porti in cima (I6 resta valida).
- F36 · Commit col titolo non vero (`625249d`): comando composto dove il commit non dipendeva dall'esito del programma prima («;» e non «&&»). Un commit va in un comando legato all'esito, o in un comando suo dopo aver visto l'esito. È un errore TORNATO (RVC E20, E36 in `docs/ERRORI.md`): la difesa a parole non ha tenuto, serve un controllo (per esempio la guardia che avvisa quando un commit sta nello stesso comando di un programma senza dipendere dal suo esito).

## Idee di Fable (ipotesi da verificare, non decisioni)
- I1 · «Pre-volo»: un comando solo che fa girare sul messaggio in bozza tutti i controlli di fine turno PRIMA di mandarlo (toglie F4).
- I2 · Strumento unico del lavoro (`diario`, `punto`, `spunta`, `salva`): l'ora la mette il programma (E20 alla radice), niente Python a mano (F16).
- I3 · Un arbitro: tabella unica «chi comanda su cosa» (titolo, salvataggio, domande, sveglie) e i controlli la leggono: toglie i conflitti a coppie (F1, F2, F3).
- I4 · Errore tornato 2 volte = difesa bocciata: da «avviso dopo» a «impossibile per costruzione»; conto automatico dei ritorni in `ERRORI.md`.
- I5 · Il kit che impara parte dai dati che ha già: per ogni controllo, quante volte ha fermato, quante erano false, quanti token ha messo in chat; classifica a settimana; proposte a gruppi dal cancello (C14, L9).
- I6 · Ponte del riassunto: porta in cima le righe «DOPO OGNI RIASSUNTO» dei file del lavoro (F6).
- I7 · Regole a strati: ciò che un controllo garantisce già esce dal testo sempre caricato (resta una riga).
- I8 · Aiutanti: incarico su file e prompt corto, rapporto su file e 12 righe in chat (provato qui); prima il disegno semplice «verso il rosso», poi UNA verifica avversaria, non sei (F12).
- I9 · Avvio: `git fetch origin <ramo>` per nome prima di ogni confronto (F9).

## Incarico comune (vale per R1-R5)
- Italiano, frasi corte. SOLA LETTURA: nessun file del repo cambiato, niente commit. L'unico file che scrivi è il tuo rapporto in `archivio/C19/rapporti/` (crea la cartella se manca).
- Leggi il kit dall'istantanea `/tmp/claude-0/s/221577547265/scratchpad/kit-HEAD/` (se manca: `mkdir -p` e `git -C /home/user/Skill-Pannello-Claude archive HEAD | tar -x -C <quella cartella>`): nel repo vivo un altro aiutante sta cambiando dei file.
- Non rifare gli studi fatti: prima guarda cosa dicono (`docs/lavori-in-corso/` C6, C9, C10, C12, C14, C16; `archivio/C6/rapporti/`, `archivio/C9/`; `docs/ERRORI.md`, `docs/ERRORI-STORIA.md`), citali e parti da lì. Leggi con grep e a pezzi.
- Ogni fatto con la prova (file:riga, oppure comando e uscita). Senza prova è «ipotesi». Dato non trovato: «non risulta».
- Per ogni problema: cosa · prova · danno (token, tempo, errore, rumore per Mario) · rimedio più semplice · verde o rossa (C17, «Già deciso» 12: verde solo una prova nuova) · costo e rischio da 1 a 3.
- Cerca anche cosa si può TOGLIERE: controlli doppi, regole morte, codice mai usato.
- «Fatti visti dal vivo» e «Idee di Fable» qui sopra: confermali o smontali con le prove, non darli per veri.
- Repo pubblico: niente indirizzi di posta, chiavi, nomi di colleghi, testi dell'hotel.
- In testa al rapporto una tabella coi 10 punti più importanti (ordine: valore su costo). A chi coordina tornano al massimo 12 righe.

### R1 · Regole e testi (analista, pensiero alto) → `archivio/C19/rapporti/R1-regole-e-testi.md`
`docs/kit-progetto/REGOLE.md`, `CLAUDE.md`, `docs/kit-progetto/PREFERENZE-CHAT.txt`, `.claude/skills/*/SKILL.md`, `.claude/agents/*.md`. Cerca: regole in conflitto fra loro, con le skill o con le Preferenze; doppioni; regole che un controllo fa già rispettare (possono uscire dal testo sempre caricato); regole che non si possono rispettare (strumento che manca: F8); skill troppo lunghe o mai richiamate (conta le chiamate `Skill` nei registri, se riesci); peso in token di ciò che è sempre caricato e una proposta di strati.

### R2 · Controlli e impostazioni (analista, pensiero alto) → `archivio/C19/rapporti/R2-controlli.md`
`.claude/settings.json` e tutti i `.claude/hooks/*.py`. Mappa: evento → controlli in ordine → cosa può fermare o far riscrivere → quanti caratteri mette in chat. Cerca: coppie in conflitto (uno chiede X, l'altro vieta X); controlli doppi; controlli che arrivano a fine turno e potevano arrivare prima; errori ingoiati (`|| true`, `2>/dev/null`); tempo per turno (misura con `time`, ingresso finto, sempre `</dev/null` e `timeout 20`); righe messe in chat a ogni turno (token fissi).

### R3 · Misure dai registri (cercatore, pensiero medio) → `archivio/C19/rapporti/R3-misure.md`
Registri delle chat (`~/.claude/projects/*/*.jsonl`, `~/.claude/registri-chat/`), `tools/registro.py` (`misura`, `bolletta`, `porta`), `docs/misure/`, `docs/ERRORI.md`. Conta, per la sessione 01WTjqUtM4X1 e per le altre che trovi: quante volte ogni controllo ha fermato o fatto riscrivere; quante di quelle erano «false» (stesso comando rifatto uguale, o solo una riga di correzione); token messi in chat dai controlli per turno; quali errori di `ERRORI.md` sono «tornati» e quante volte; costo degli aiutanti per lavoro (K6: sei verificatori). Solo numeri e fonti, senza giudizi.

### R4 · Il piano C17 e il kit che impara (Fable, in chat o aiutante) → `archivio/C19/rapporti/R4-piano-e-apprendimento.md`
Passi aperti di `docs/lavori-in-corso/C17-casa-del-kit.md` dopo D6 = 5 e K6 stretto: conflitti fra passi, passi che non servono più, ordine migliore, cosa si può tagliare. E C14 / L9: il disegno minimo di un kit che impara, a partire dai numeri di R3.

### R5 · Cosa offre oggi Claude Code che il kit rifà a mano (cercatore, pensiero medio) → `archivio/C19/rapporti/R5-claude-code-oggi.md`
Parti da `archivio/C17/rapporti/10-come-fanno-i-professionisti.md` (non rifarlo). Dalla documentazione ufficiale di oggi (code.claude.com/docs, Context7): tutti gli eventi degli hook, hook `async`, hook che riscrivono l'ingresso o aggiungono contesto, hook dentro skill e aiutanti, `ConfigChange`, regole a percorso (`.claude/rules/` con `paths`), campi nuovi delle skill, aiutanti con motore e pensiero, plugin nel cloud, script d'avvio dell'ambiente. Per ognuno: quale pezzo fatto a mano del kit può sostituire o semplificare (nomi dei nostri controlli da `.claude/settings.json`), con la fonte (indirizzo e data).

### Come lanciarli (prompt corto)
«Sei l'aiutante R<n> della revisione C19 del kit. Il tuo incarico è nel file /home/user/Skill-Pannello-Claude/docs/lavori-in-corso/C19-revisione-kit-completo.md: leggi "Incarico comune" e "R<n>", poi "Fatti visti dal vivo" e "Idee di Fable". Fai quello, scrivi il rapporto nel file indicato e torna con massimo 12 righe.»

## Sintesi di Fable (19/12 00:55) · dai rapporti R1-R6 in `archivio/C19/rapporti/`

**Diagnosi.** Il kit è cresciuto per aggiunte: a ogni errore una regola o un controllo in più (41 controlli, 13 skill, circa 10.760 token sempre caricati). Tre segni dicono che aggiungere non aiuta più:
- 1 turno su 4-5 è fermato a fine turno, quasi sempre per un rito (11 casi su 15; nessun messaggio riscritto). Ogni fermata è un turno in più che rilegge tutta la chat.
- Gli stessi errori tornano (ora a mano, numero delle domande, titolo), perché la difesa è un testo da ricordare.
- I controlli si contraddicono a coppie: 5 casi provati (titolo e riassunto; salvataggio e piano; scorta e regola del commit; spreco e ordine di Mario; dove scrive un aiutante).
Causa comune: le cose si fanno a mano e si controllano dopo, e ogni controllo vede solo il suo pezzo.
Il costo più grande di ieri però non sono i controlli: sono gli aiutanti (73 % della spesa; K6 da solo 82 $ a listino).

**Cura, in gruppi** (tutti «rossi»: toccano controlli, strumenti o testi del kit, quindi serve il sì di Mario; ogni cambio con la sua prova rossa prima e verde dopo, uno alla volta).

| Gruppo | Cosa | Cosa cambia per Mario | Peso (stima) |
|---|---|---|---|
| 1 · Difetti provati | 10 correzioni piccole: il «❓» che sparisce dopo ogni riassunto; 11 controlli che, se si rompono, lasciano passare tutto in silenzio; l'avviso d'avvio sbagliato; il numero delle domande doppio; lo strumento dei conti rotto; avvisi che arrivano a fine turno e possono arrivare prima | titolo giusto, numeri mai doppi, meno turni persi | 1 giorno |
| 2 · Testi | 9 conflitti e doppioni tolti da regole e skill (elenco in R1) | regole più corte e senza contraddizioni | mezza giornata, più la tua lettura |
| 3 · Comandi che escono giusti | titolo scritto dal programma; uno strumento per diario, punto esatto e salvataggio; uno per le domande, col controllo della bozza prima di mandarla; uno per i file fra chat | meno correzioni in chat; domande sempre nella forma giusta | 2-3 giorni |
| 4 · Il kit che impara | ogni settimana un conto: quali controlli aiutano e quali fanno rumore, quali errori tornano, quanto costano gli aiutanti; un errore tornato due volte fa salire la difesa di un gradino; il riassunto controllato da un programma | una riga a settimana con i numeri e una proposta alla volta | 1-2 giorni per il primo gradino |
| 5 · Aiutanti | regola di costo: Fable come aiutante solo per i passi delicati, una sola verifica avversaria, ricerche e conti ai motori leggeri; l'avviso dello spreco conta il costo per motore | limiti dell'account che durano di più | subito (è il mio modo di lavorare), più una riga di skill |
| 6 · Piano della casa | correggo io i difetti trovati nel piano (programma «installa» e controllo che aggiorna: 4 punti), tolgo 19 frasi vecchie, divido i passi che possono partire subito | la casa arriva prima, con meno passi delicati | lo faccio subito: è il mio piano |

**Cosa NON fare**: controlli che «capiscono» i testi (K6: 4 giri persi); una regola nuova per ogni errore; sei verifiche avversarie; segnare un errore «tornato» senza una prova (E4).

**Limiti di questa revisione**: numeri di UN giorno di UNA chat (più 3 giorni di storia sui fine turno); titolo e testo mostrato provati in una cartella finta, non nell'app; fatta sul kit senza il blocco delle sessioni unito (K4) e senza i 18 file che deve mandare l'Officina: quei punti si rileggono dopo.

**Ordine che consiglio**: gruppo 6 e 5 subito (non serve il sì); gruppi 1 e 2 prima dei passi della casa (i rimedi entrano nel kit che la casa pubblicherà); gruppi 3 e 4 a pezzi, alternati ai passi della casa.

**Domanda per Mario (B348)**: a quali gruppi dice sì. 1 · tutti e quattro (1, 2, 3, 4), nell'ordine qui sopra (consiglio) · 2 · solo difetti e testi (1 e 2), il resto dopo la casa · 3 · dimmi tu quali.

## Diario
- 19/12 00:33 · Fable (chat): file nato, istantanea del kit in `kit-HEAD/` nella scratchpad. Da lanciare: R1, R2 (analista, alto), R3, R5 (cercatore, medio); R4 lo fa Fable.
- 19/12 00:39 · Fable (chat): dopo il riassunto n. 4. Quiz L4 fatto (risposte a memoria prima della chiave; voti dal secondo esaminatore; fase «con ricerca» saltata: F18). Skill `fable-opus` letta: C19 resta a Fable (è pensiero, nessun passo per Opus); gli aiutanti cercano e provano, i giudizi li dà Fable. Scorta NON unita adesso (F17): si unisce dopo i commit veri di K6 e K4. Lanciati R1, R2, R3, R5.
- 19/12 00:43 · Fable (chat): R5 tornato (fatti dalla documentazione, nessuna prova dal vivo): `archivio/C19/rapporti/R5-claude-code-oggi.md`. Scoperta: C19 non è nuovo, è il passo L11 di C17 (Mario 18/12) più la misura di L9 / C14 (Mario 16/12): terza richiesta in 4 giorni. Prima bozza di R4 con le idee di Fable: `archivio/C19/rapporti/R4-piano-e-apprendimento.md` (il filo «dal controllare al costruire», la scala delle difese, lo stato unico della sessione).
- 19/12 00:48 · Fable (chat): R3 tornato (`archivio/C19/rapporti/R3-misure.md`): F22. Trovati F20 e F21. Lanciati R4b (analista: lettura a freddo del piano C17, rapporto `R4b-lettura-a-freddo-del-piano.md`) e R6 (cercatore: prove dal vivo delle funzioni di R5, rapporto nella scratchpad `r6/`). Aspetto R1, R2, R4b, R6, e i Fable di K6 e K4.
- 19/12 00:49 · Fable (chat): tornati R1 (`R1-regole-e-testi.md`) e R6 (`R6-prove-dal-vivo.md`): F23-F25. Aperti: R2 (controlli), R4b (lettura a freddo del piano), Fable K6 e K4 (K4 sta scrivendo in C17: non tocco quel file finché non torna).

- 19/12 00:56 · Fable (chat), APPUNTO PRIMA DEL RIASSUNTO n. 5 (decisioni e cose non ancora scritte):
  - Domande a Mario: UNA alla volta, a FINE lavoro della notte (con una domanda nell'ultimo messaggio il modo «da solo» si chiude; Mario dorme). Ordine: B348 (gruppi di C19, tabella della Sintesi) → B349 (K4: blocco 🔒 delle sessioni) → B350 (K4: D5, le 9 rosse). Nel messaggio scrivere «rispondi con un numero: vale per B348» (il suo «1» del 19/12 fu ambiguo). B346 resta aperta. Prima di scriverle: skill `domande` e riga in «0. Aspetta Mario» con «Casa del Kit r<N>» di ADESSO (F20).
  - R2 chiama «verdi» i suoi rimedi: per la regola di C17 sono ROSSI (codice dei controlli): così li conta la Sintesi.
  - E7 (12/12): la difesa `"pagina_da_fare": "altro account"` NON c'è in `.claude/progetto.json` (grep vuoto, 19/12 00:51): va nel gruppo 1 o 2, insieme a F24.
  - Context7: quota del mese finita (lo dice R2, 19/12 00:45): fino a fine mese `ricerca-aggiornata` parte da Parallel Search. Da dire a Mario in una riga.
  - Dal rapporto di K4 (in chat, non tutto su file): le righe 24 e 31 di `chat-parallela/SKILL.md` vengono dal Kit 78: se Mario tiene il NOSTRO blocco delle sessioni, la 31 va riletta; per K5 i file «uguali» all'elenco sono 93 su 97 (4 cambiati da noi con C18 e K14); `avvio_liste.py` va in `casa/tolti.txt` (K31); non provato l'avvio vero di una sessione nuova con E708.
  - Aiutanti aperti: UNO, il Fable del sesto giro di K6 (id a08dbbafc8768f58f): aspetto un rapporto di 8 righe. Poi: `python3 -I tools/test-classe-cambio.py`, file del sì lettera (g) (formato: `proposte/approvate/2026-12-19-piano-C17-K4.md`), spunta K6, commit e push, chiudere la riga B347, titolo a «❓1», unire la scorta.
  - Gruppo 6 (lo fa Fable, non serve il sì): i punti 1-4 di `R4b` su K12 e K13 (righe 266-293 di C17, 22.796 caratteri: leggerle DOPO il quiz), poi i 19 testi vecchi (sezione 4 di `R4b`) in un commit di pulizia.
  - Salvato fin qui: HEAD = origin `4889d31` (K4 in `ec522df`).

- 19/12 01:08 · Fable (chat): K6 FATTO e salvato (`12548e2`), B347 chiusa, titolo «❓1». Scorta UNITA (`681ea62`): l'unione ha cambiato solo i 6 file dei messaggi e del consumo, nessun conflitto: il timore di F17 («file nuovo da tutte e due le parti») non si è avverato, perché i file di lavoro erano già uguali nel ramo. Resta vero il difetto del testo dell'avviso. Nessun aiutante aperto. In arrivo: messaggi 2, 3, 4 dell'Officina (O13).

## PROSSIMO PASSO (coda mostrata dal ponte dopo il riassunto)
Scritto il 19/12 02:05 (chat r7, Fable).
1) Il quiz L4 è FINITO (3 su 3, `docs/misure/quiz-L4.md`): dopo un riassunto NON si rifà, si riparte subito dal punto 2.
2) O13: 18 pezzi su 18 verificati in `archivio/C17/rapporti/16-O13/pezzi/`. Da fare, nell'ordine della riga «PUNTO ESATTO» di C17: controllo della patch intera (144.286 byte); unione meccanica dei 2 file nuovi in una COPIA, mai nel repo vivo (`16-O13/copioni/o13-unisci.py`); giudizio sui file in conflitto con UN aiutante Fable (`Agent` `general-purpose`, `model: fable`, `effort: high`, incarico `archivio/C17/rapporti/17-O13-unioni/INCARICO.md`); poi applico io, prove, file del sì (h), commit, «O13 chiusa» all'Officina. Ciò che tocca guardia, divieti, permessi, chiavi, regole 🔒, Preferenze, motori NON entra: lista per Mario, come la D5.
3) Gruppo 6 (lo fa Fable, non serve il sì): i punti 1-4 di `archivio/C19/rapporti/R4b-lettura-a-freddo-del-piano.md` su K12 e K13 (righe 266-293 di C17), poi i testi vecchi rimasti (sezione 4 di `R4b`) in un commit di pulizia.
4) A fine lavoro della notte: la Sintesi qui sopra a Mario in UNA tabella con la domanda sui gruppi (skill `domande`; il numero dallo strumento, NON dai piani: vedi F33; riga in «0. Aspetta Mario» con «Casa del Kit r<N>» di adesso; scrivere «rispondi con un numero»). Poi, una alla volta, le due domande di K4 (blocco 🔒 delle sessioni; D5, 9 rosse). Da dirgli in una riga: F26 (i messaggi grossi fra chat), Context7 finito per questo mese.
5) Aperti: B346 (Mario). Chiave del kit: FUNZIONA dal 19/12 02:06 (modulo sicuro): `scarica-kit.py --leggi <percorso>` legge i file del ramo di RVC; usarla per la controprova dei 18 file di O13. Se l'avvio dice «KIT NUOVO»: qui NON si installa il pacchetto, l'aggiornamento passa per O13 e K4, e lo si dice a Mario. Proposta del logo YNOY dalla Principale di RVC: Diario di C17, 19/12. Sveglie: K22 19/12 07:10 · C7 20/12 10:20 · «da solo» fino alle 04:22.
