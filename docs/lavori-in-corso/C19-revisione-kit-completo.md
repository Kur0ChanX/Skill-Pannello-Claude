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

## Diario
- 19/12 00:33 · Fable (chat): file nato, istantanea del kit in `kit-HEAD/` nella scratchpad. Da lanciare: R1, R2 (analista, alto), R3, R5 (cercatore, medio); R4 lo fa Fable.
- 19/12 00:39 · Fable (chat): dopo il riassunto n. 4. Quiz L4 fatto (risposte a memoria prima della chiave; voti dal secondo esaminatore; fase «con ricerca» saltata: F18). Skill `fable-opus` letta: C19 resta a Fable (è pensiero, nessun passo per Opus); gli aiutanti cercano e provano, i giudizi li dà Fable. Scorta NON unita adesso (F17): si unisce dopo i commit veri di K6 e K4. Lanciati R1, R2, R3, R5.
- 19/12 00:43 · Fable (chat): R5 tornato (fatti dalla documentazione, nessuna prova dal vivo): `archivio/C19/rapporti/R5-claude-code-oggi.md`. Scoperta: C19 non è nuovo, è il passo L11 di C17 (Mario 18/12) più la misura di L9 / C14 (Mario 16/12): terza richiesta in 4 giorni. Prima bozza di R4 con le idee di Fable: `archivio/C19/rapporti/R4-piano-e-apprendimento.md` (il filo «dal controllare al costruire», la scala delle difese, lo stato unico della sessione).
- 19/12 00:48 · Fable (chat): R3 tornato (`archivio/C19/rapporti/R3-misure.md`): F22. Trovati F20 e F21. Lanciati R4b (analista: lettura a freddo del piano C17, rapporto `R4b-lettura-a-freddo-del-piano.md`) e R6 (cercatore: prove dal vivo delle funzioni di R5, rapporto nella scratchpad `r6/`). Aspetto R1, R2, R4b, R6, e i Fable di K6 e K4.
- 19/12 00:49 · Fable (chat): tornati R1 (`R1-regole-e-testi.md`) e R6 (`R6-prove-dal-vivo.md`): F23-F25. Aperti: R2 (controlli), R4b (lettura a freddo del piano), Fable K6 e K4 (K4 sta scrivendo in C17: non tocco quel file finché non torna).

## PROSSIMO PASSO (coda mostrata dal ponte dopo il riassunto)
1) PRIMA DI TUTTO, senza leggere file, quiz L4 n. 2 di 3: a) `cercatore` esaminatore legge il passo L4 di C17 e solo il registro del tratto, scrive domande e chiave nella scratchpad, torna con le sole domande; b) risposte a memoria in `docs/misure/quiz-L4.md` e COMMIT; c) fino a 10 ricerche contate, riscrivo solo quelle, commit; d) un `cercatore` NUOVO dà i due voti. La chiave non la leggo mai io. 2) C19: tornati R1, R3, R5, R6; aperti R2 (controlli) e R4b (lettura a freddo del piano): rapporti in `archivio/C19/rapporti/`; se uno manca e non è in «IN SOSPESO», rilancialo. Poi R4 e sintesi: Fable; a Mario UNA tabella. 3) K6 (sesto giro) e K4: aiutanti Fable; al rapporto prova, file del sì, spunta, commit, push; K4: tabella e D5 a Mario. 4) Scorta: si unisce dopo i commit veri di K6 e K4 (F17). B346 aspetta Mario.
