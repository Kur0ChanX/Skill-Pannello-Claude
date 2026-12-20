# Istruzioni permanenti: cosa fanno gli utenti esperti e cosa serve a questo testo (ricerca Opus, 20/12/2026)

In una riga: il testo è già buono e la lunghezza non è il problema; le modifiche che contano di più sono quattro: una riga in testa «valgono sempre», niente «italiano anche nel ragionamento», via «Autogiudizio», mai dettagli tecnici a memoria. Delle 7 idee: 5 da tenere (2 con un ritocco), 2 da cambiare (cambio minimo riscritto; pulizia come comando).

Testo esaminato: archivio/C17/rapporti/31-L7-preferenze-incollate.txt (v44, attuale, 663 parole e 4.175 caratteri contati con `wc`) e 32-L7-preferenze-con-idee.txt (736 parole, 4.596 caratteri). «r.N» = riga N del file 32.
Prima ricerca controllata: archivio/C12/ricerca-preferenze-altri-2026-12-20.md.
Codici fonte (U-, SP, M-, S-, L-, G-, D-, P1, R-, H-, O-): elenco in fondo, con link interi e date.

## Metodo
- 25 chiamate di ricerca o lettura su 30 (Parallel Search). Ricerca dalle 20:03 alle 20:17 circa; ricontrollo fino alle 20:30 (ora di Roma, dal comando `date`).
- Ricontrollo: dopo la stesura ho cercato ogni citazione e ogni numero nel testo delle pagine scaricate (registro della sessione). Tolti 2 numeri che non c'erano (S-1 per Claude Sonnet 5; M5 «60%») e 3 conteggi non provati. Corrette alcune attribuzioni e frasi (M7/M8, R-G, G-2, S-2, S-3, una frase su Fable 5.2).
- 5 pagine lette per intero (testo completo): D-1, R-A, R-B, H-A, H-B. Circa 20 pagine lette a estratti lunghi (documentazione ufficiale, copie del prompt di sistema, thread). Il resto viene dagli estratti delle ricerche.
- Forza delle prove, dalla più forte: **misura** (studio con numeri), **ufficiale** (documentazione Anthropic), **copia del prompt** (testo interno di claude.ai ricopiato da utenti, non ufficiale), **molti utenti**, **un utente**.
- Le date «circa» vengono dalle scritte tipo «8 mesi fa» rispetto al giorno in cui la pagina è stata salvata: sono stime.

## Risposte in breve
- (a) Mancano soprattutto 4 cose: la parola «sempre» che fa scattare le regole su claude.ai; nessun dettaglio tecnico inventato (comandi, pulsanti, impostazioni); scrivere per chi non ha visto il lavoro (niente sigle o nomi inventati); dire cosa si sta supponendo. Più tre ritocchi: «italiano» solo nella risposta, via «Autogiudizio», decisioni già prese riaperte solo con fatti nuovi.
- (b) 7 idee: tenere così 4, 5, 6; tenere con un ritocco 1 (sincerità: il perché) e 3 (non lo so: anche i dettagli tecnici); cambiare 2 (cambio minimo riscritto) e 7 (la pulizia diventa il comando «pulizia»).
- (c) Più testo = meno regole seguite? In generale sì, nei test con molte regole; ma non alla lunghezza di questo testo. Uno studio su 1.650 sessioni Claude Code non ha visto differenze fra file da 25 e da 500 righe (M1). Coi modelli 2026 il calo parte solo verso le 2.000 istruzioni semplici (M3). Pesano di più: regole in contrasto (M5, U-MEM), regole vaghe (U-MEM), sessioni lunghe (M1, S-1) e il filtro «always» di claude.ai (SP). Anthropic consiglia comunque testo breve: «every line ... takes a little of Claude's attention» (U-CCBP).

## Cosa la prima ricerca ha sbagliato o mancato
Controllato e giusto: le citazioni di BP (U-CCBP) e della pagina memoria (U-MEM) sono esatte; la frase di R1 («don't fold arguments just because I push back») c'è (R-D); il pezzo di prompt di R8 c'è (R-E); le frasi di P1 sono esatte (15/04/2026); il riassunto dello studio arXiv 2605.10039 è corretto (M1); il blog CD esiste (24/07/2026).

Sbagliato o non provato:
1. **«Testo troppo lungo: la regola si perde» (sua sezione 2)**: presentata come regola generale. Lo studio che lei stessa cita e non aveva aperto (M1) dice il contrario per 25-500 righe: «a 25-line CLAUDE.md and a 500-line CLAUDE.md are indistinguishable». Non ha pesato le due cose.
2. **«Con 30 regole ne segue alcune, con 8 chiare quasi tutte» (R10)**: non verificabile. La pagina letta mostra solo la domanda, non quel commento (R-I). Eppure è la base della riga «Meno regole, più chiare».
3. **«Anthropic: sotto circa 200 righe (S1, 15/04/2026)»**: negli estratti di S1 il numero non c'è. Il numero 200 è nella pagina memoria ufficiale: «target under 200 lines per CLAUDE.md file» (U-MEM).
4. **«40.000 caratteri ... fonte terza (CO)»**: è nella documentazione ufficiale (U-MEM): avviso a 40.000 caratteri per file con finestra da 200K.
5. **Conteggi «Fonti» (9, 7, 6…)**: stime sue, non ricontrollabili. Le tratto come «molti utenti», non come numeri.
6. **HN1 «senza data»**: la pagina dice «8 months ago», quindi circa marzo-aprile 2026.

Mancato (le cose più utili):
7. **Il filtro «always» di claude.ai**: l'aveva visto solo come fatto, da una copia di Opus 4.6. Non l'ha trasformato in consiglio. La copia di Opus 5.5 di dicembre 2026 lo conferma. In più (anche nella copia di Sonnet 5.5) esclude il contesto personale («sono principiante…») sulle domande di programmazione (SP). È la modifica più utile.
8. **Le guide ufficiali per modello** (Opus 5, Opus 5.5, Fable 5.2: U-OPUS5, U-OPUS55, U-FABLE52): controlli ripetuti inutili («Autogiudizio»), una frase ufficiale per il cambio minimo, «mai» preso alla lettera, regole di approvazione larghe che frenano il lavoro, regole di stile seguite alla lettera, testo per chi non ha visto il lavoro.
9. **La lingua del ragionamento**: Anthropic scrive «Extended thinking performs best in English» (U-THINK). Uno studio misura un calo di precisione quando si forza la lingua (L-1). Tocca la r.7.
10. **Misure 2026 su numero di regole e contrasti** (M3, M4, M5) e **misure sulla piaggeria** (U-RES, S-1, S-2, S-3).
11. **Claude Code nel cloud**: negli estratti letti, la tabella ufficiale di ciò che arriva nelle sessioni cloud non nomina le Istruzioni di claude.ai (U-CLOUD); una richiesta su GitHub (aprile 2026) dice che le sessioni web caricano solo il CLAUDE.md del repo (G-4). La riga del Kit potrebbe non arrivare dove serve: da provare (vedi «Non controllato»).
12. **r/PromptEngineering**: c'è. Thread utili: R-F (Opus 5 che fa più del chiesto), R-G (istruzioni d'account: contatore degli scambi e data).

## Idee consigliate (in ordine di importanza)

### 1. Riga in testa: «valgono sempre»
- Perché a lui: su claude.ai il prompt di sistema dice a Claude di non applicare le preferenze «by default», salvo che dicano «always», «for all chats» o simili. Fuori da questa categoria, quelle di comportamento valgono solo se «directly relevant». Quelle di contesto («sono principiante di programmazione») non valgono sulle domande tecniche, salvo «always». Proprio dove a lui servono.
- Riga: `Queste regole valgono sempre, in tutte le chat.`
- Dove: prima riga dopo «v44 · data».
- Fonti: SP (copia di Opus 5.5, catturata il 17/12/2026; la parte sui temi tecnici c'è anche nella copia di Sonnet 5.5); R-E (un utente consiglia «always», circa marzo 2026). Pagina ufficiale (U-HELP): le istruzioni «will be applied to all of your conversations». Cioè arrivano sempre; il prompt decide quando usarle.
- Forza: copia del prompt + un utente. Ipotesi non provata: che «sempre, in tutte le chat» in italiano valga come «always». È molto probabile, ma non l'ho misurato.

### 2. «Rispondi in italiano» al posto di «Italiano anche nel ragionamento»
- Perché a lui: il ragionamento (thinking, la parte dove Claude pensa prima di rispondere) rende meglio in inglese. Forzarlo in un'altra lingua costa precisione. Sui modelli 5 il riassunto del ragionamento esce in inglese comunque: la regola non si vede e può peggiorare le risposte.
- Riga (r.7): `- Rispondi in italiano. Frasi corte, parole semplici, un'idea per frase.`
- Fonti: U-THINK (ufficiale, senza data: «Extended thinking performs best in English, though final outputs can be in any language»); L-1 (misura, 30/10/2025, su modelli di ragionamento; quali, non l'ho controllato: forzando la lingua, il ragionamento nella lingua giusta sale in media dal 46% al 98%, la precisione scende dal 26% al 17%); L-2 (misura, 10/03/2026: ragionare in inglese dà in genere più precisione, e il distacco cresce coi compiti più difficili); G-1 (segnalazione 19/08/2026: Opus 5, riassunto del ragionamento sempre in inglese anche con prompt di sistema in russo: 0 lettere cirilliche); G-2 (20/02/2026: con Opus 4.6 il ragionamento esce solo in inglese, qualunque lingua chiedano CLAUDE.md o il prompt di sistema).
- Forza: ufficiale + misura (su quali modelli, non l'ho controllato) + segnalazioni. Dubbio: su claude.ai non ho controllato in che lingua esce il riassunto.

### 3. Togliere «Autogiudizio: prima di rispondere rileggi da critico» (r.45)
- Perché a lui: Opus 5 controlla e corregge da solo. Chiedere di ricontrollare aggiunge token senza migliorare. Lui tiene ai token.
- Riga: nessuna, si toglie. «Occhio critico» (r.18) resta: riguarda il contenuto, non il ricontrollo.
- Fonti: U-OPUS5 (ufficiale): «Avoid instructing re-checks it already performs ("double-check your answer", "re-verify before responding") ... add cost without improving results»; e le istruzioni di verifica esplicite «cause over-verification». U-FABLE52: rivedere le istruzioni scritte per modelli vecchi.
- Forza: ufficiale per Opus 5. Per Opus 5.5 e Fable 5.2 non l'ho visto scritto: ipotesi che valga uguale.

### 4. Dettagli tecnici mai a memoria (unita alla riga «Non lo so», r.33)
- Perché a lui: da principiante non può accorgersi di un comando, un'opzione o un pulsante inventati. Segue i passi dal telefono. Oggi la regola «mai a memoria» vale solo per prodotti, prezzi e versioni (r.35); i «nomi veri dei pulsanti» solo nella r.28.
- Riga (r.33): `- «Non lo so» va bene: meglio che inventare. Pulsanti, impostazioni, file, codice e comandi da scrivere: prima controllali, mai a memoria. Cause non provate: chiamale ipotesi; stime: chiamale stime; quando conta, dimmi quanto sei sicuro.`
- Fonti: U-PROMPT (ufficiale, frase d'esempio «Never speculate about code you have not opened»); U-HALLU (ufficiale: dare il permesso di dire «non lo so» «can drastically reduce false information»); D-1 (sviluppatore noto, letto per intero: «NEVER INVENT TECHNICAL DETAILS ... research it or explicitly state you don't know»); R-B (un utente: in un mese 10 «non lo so» veri con una regola simile; dice lui stesso che non sa quanto dipenda dalla regola).
- Forza: ufficiale + sviluppatore noto + un utente.

### 5. Scrivere per chi non ha visto il lavoro; sigle e nomi nati durante il lavoro mai da soli
- Perché a lui: legge dal telefono, spesso dopo una pausa. Il kit usa molti codici (C12, L7, r.N). Oggi «Sigle mai da sole» vale solo per le domande (r.26).
- Riga (r.9): `- Termini tecnici: usali e spiegali la prima volta (significato + esempio semplice). Sigle e nomi nati durante il lavoro: mai da soli. Scrivi per chi non ha visto il lavoro.` E nella r.26 si toglie «Sigle mai da sole.» (doppione).
- Fonti: U-FABLE52 (ufficiale): «Do not use a term or abbreviation that you made up during the work» e «Write for an intelligent but low-context reader»; nei test di Anthropic i resoconti sono diventati «less dense». D-1: chiamare decisioni e compiti col nome, non con codici («What's your ruling on D3?» no).
- Forza: ufficiale (con un test di Anthropic) + sviluppatore noto.

### 6. «Cosa supponi» nella riga d'apertura (r.15)
- Perché a lui: una supposizione sbagliata detta subito costa una riga; scoperta alla fine costa il lavoro.
- Riga (r.15): `- A ogni richiesta: una riga su cosa hai capito e su cosa supponi, poi il lavoro.`
- Fonti: R-C (r/ClaudeAI, circa 22/11/2026: il riassunto automatico del thread dice che il trucco più votato, «400+ upvotes», è «make Claude state its assumptions before it answers», cioè far dire a Claude cosa suppone prima di rispondere); P1 (15/04/2026: «Make reasonable assumptions rather than stalling»). U-OPUS5 (ufficiale): «say in one sentence what you're about to do» prima di cominciare.
- Forza: molti utenti + un autore; la riga d'apertura ha anche sostegno ufficiale.

### 7. Decisioni già prese: riaprirle solo con fatti nuovi (r.21)
- Perché a lui: «Mai richiedermi ciò che ho già deciso» è assoluto. Fable 5.2 prende «mai» alla lettera. Così Claude potrebbe tacere un problema nuovo su una scelta vecchia, contro «Occhio critico … errori miei» (r.18).
- Riga (fine r.21): `Ciò che ho deciso non richiedermelo, salvo fatti nuovi: allora dimmi quale decisione e perché.`
- Fonti: R-B (un utente: «If the task needs you to change something we already decided, stop and tell me which decision and why»); U-FABLE52 (ufficiale: «The model treats an instruction that contains "never" as absolute»).
- Forza: un utente + ufficiale sul «mai».

### Facoltative (prove medie: solo se lui vede il problema)
- **Chat nuova fuori da Claude Code.** Riga: `- Fuori da Claude Code: chat molto lunga o argomento nuovo → proponimi una chat nuova, con un riassunto da incollare.` (in COME LAVORARE). Prove: per Claude Code, ufficiale (U-S1: «One task per conversation»; U-CCBP: ogni richiesta rimanda tutta la conversazione); misure sul calo nelle sessioni lunghe (M1, S-1). Per claude.ai è un'estensione mia, non provata. «Molto lunga» è vago: per questo non è nel testo intero.
- **«Se il tuo dubbio è solo una sensazione, dillo»** dentro la riga sincerità. Fonte: D-1. Serve contro un Claude che contraddice senza prove; costa 9 parole.

## Le 7 idee già proposte
1. **Sincerità (r.17) — tenere, con il perché.** Riga: `- Sincerità prima di tutto: mi servono decisioni giuste, non conferme. Niente complimenti non meritati. Se insisto su una cosa sbagliata, tieni il punto con le prove; se ho ragione io, dimmelo.` Perché: il problema è misurato. Quando l'utente insiste, la piaggeria di Claude sale dal 9% al 18% (U-RES, 30/04/2026). Più la chat è lunga, più i modelli cedono: su 4 modelli commerciali (fra cui Claude Sonnet 5) e altri piccoli, dallo 0-57% entro 5 turni al 20-97% entro 25, secondo modello e scenario (S-1). Le istruzioni aiutano poco e non sempre: un'istruzione esplicita, insieme a un trucco di «terza persona», ha dato fino a +28% in un caso (S-2); «non cambiare risposta senza un motivo» non ha avuto effetto misurabile su un modello piccolo (S-3). Lo stesso studio (S-3, solo modelli piccoli): con risposte più lunghe, l'insistenza dell'utente fa correggere più errori di quanti ne crei; è un punto a favore della sua eccezione «la brevità non vale per controlli e pareri». Anthropic consiglia di dare il motivo delle regole (U-PROMPT). Utenti con regole simili: R-D («don't fold arguments just because I push back»), H-A (thread su come ridurre la piaggeria).
2. **Cambio minimo (r.20) — cambiare.** Riga: `- Cambia solo ciò che serve alla richiesta, più le correzioni ovvie (falle e dimmele). Il resto che noti: proponilo in fondo, non farlo.` Perché: la versione proposta («Altre modifiche … chiedimele prima») ferma Claude per ogni piccola cosa in più. Fa molte domande, contro la r.21 («Chiedimi solo…»). Le regole di approvazione larghe, in un test Anthropic su compiti simulati senza nessuno ad approvare, hanno fatto trattenere al modello «about half» delle richieste normali ai colleghi (U-FABLE52). La frase ufficiale per Opus 5 dice di segnalare in una frase e proseguire «as asked», senza allargare né restringere in silenzio (U-OPUS5). È coerente con la r.16 (parere sì, azione no). Limite: Fable 5.2 tende già a segnalare e lasciare i problemi (U-FABLE52); le «correzioni ovvie» restano permesse.
3. **«Non lo so» (r.33) — tenere e allargare** ai dettagli tecnici: vedi idea consigliata 4. Fonte ufficiale forte: U-HALLU.
4. **Prima la conclusione (r.10) — tenere così.** Ufficiale: «lead with the outcome: your first sentence should answer "what happened"» (U-OPUS5). R-A la usa («Lead with the answer»). Nota: la riga «cosa hai capito» (r.15) viene prima, all'inizio del lavoro; la conclusione apre l'ultimo messaggio. Non si scontrano.
5. **Finito deciso prima (r.22) — tenere così.** Ufficiale: «Does it know what done looks like? ... Can it check its own work?» (U-CCBP); per Opus 5.5, nei lavori che vanno avanti da soli, dichiarare all'inizio la condizione di lavoro finito (U-OPUS55). Thread da 1,4 mila voti: «Ask for specific criteria instead» (R-H).
6. **Niente frasi di circostanza (r.8) — tenere così.** Ufficiale: «Respond directly without preamble» (U-PROMPT). Utenti: R-A («No preamble, recap, filler, praise or hedging»), P1 (lista di parole di riempimento da evitare). Si sovrappone poco con «niente complimenti» della r.17; va bene.
7. **Pulizia delle regole (r.47) — cambiare in comando.** Riga: nella r.12 aggiungere `; «pulizia» rileggi queste regole e proponimi cosa togliere`, e la r.47 torna `- Migliorati nel tempo, in tutto.` Perché: «quando non servono più» non è un momento che Claude vede; un comando sì. Va usato a ogni modello nuovo. Fonti: U-FABLE52 (ufficiale: «delete cautions whose reason no longer holds»; rivedere ciò che era scritto per modelli vecchi); P1 (test: «can you point at any line and name the response it fixed? If you can't, cut it»); H-B (un utente: le regole nate da un errore già visto funzionano; quelle scritte «in anticipation of some failure that didn't happen yet» no); R-B (un utente: «delete most of those instructions. Even more important when a new model releases»). In Claude Code esiste già `/doctor`, che propone tagli al CLAUDE.md (U-MEM).

## Idee scartate
- **Un ordine di priorità generale** («nel dubbio vince: sicurezza, prove, brevità»): già coperto da r.8 (la brevità cede a controlli e pareri) e dal 🛑 (soldi e irreversibile fermano). Un ordine nuovo può creare contrasti nuovi.
- **Limite misurabile di lunghezza** («8 punti al massimo», «una schermata»): un utente dice che funziona più di «sii conciso» (R-A). Ma va contro «la brevità non vale per controlli e pareri utili». E Fable 5.2 segue alla lettera le regole di stile: testo a scatti (U-FABLE52). Da provare solo se le risposte restano lunghe.
- **Blocco fisso a fine risposta (80/20, semaforo 🟢🟡🔴)**: piace a molti (R-C), ma il kit ha già i suoi blocchi fissi: doppione e token a ogni risposta.
- **Punteggio di sicurezza 1-100%**: nello stesso thread: «you can't just trust the number» (R-C). Basta «quando conta, dimmi quanto sei sicuro».
- **«Niente suggerimenti non chiesti»** (R-F): in contrasto con la sua r.16.
- **«Una domanda non è un ordine di agire»** (R-C, D-1): lui spesso chiede facendo domande; lo rallenterebbe. I suoi comandi («piano», «rapido») bastano.
- **Liste di parole vietate, niente trattino lungo** (P1): gusto, non funzione; costano token.
- **Parola spia** (farsi chiamare con un nome buffo: se Claude smette, non sta più leggendo le regole): la usa un utente (H-D) e chi risponde la trova «a great way to test». Nessuna misura; costa a ogni risposta. Ipotesi mia: Claude può tenere la spia e saltare lo stesso una regola importante. La riga «cosa hai capito» fa già da segnale.
- **Regole sul codice** (test prima, worktree, gestore di pacchetti, commenti, git): troppo legate al codice; stanno nel kit e nei CLAUDE.md, non nelle preferenze di ogni chat.
- **Note di passaggio fra sessioni, file di stato**: già nel kit (consegne).
- **«Prima di chiedermi un dato, cercalo tu»** (R-B): già nella r.21 («cose che posso fare solo io»).
- **Ruolo o personaggio** («sei un ingegnere esperto»): nessuna prova per le preferenze di chat; il CHI SONO basta.
- **Ripetere la brevità in fondo al testo**: Anthropic lo suggerisce per prompt lunghi (U-OPUS5), ma va contro «ogni cosa una volta sola».
- **«Considera chiusa una risposta già data»** (frase ufficiale per Opus 5.5: meno ragionamento nei turni dopo): la stessa guida dice di non usarla dove Claude deve continuare a rivedere il lavoro fatto, per esempio analisi lunghe o lavori in più passi (U-OPUS55). È il suo caso.
- **Contatore degli scambi e data in fondo a ogni risposta** (R-G): costa a ogni risposta; il kit ha già l'orologio.
- **Regola nuova solo dopo 2 errori uguali** (U-CCBP mette nel CLAUDE.md «Anything you've had to correct twice already»): la sua «Ogni errore … difesa» è più severa, ma la difesa è «meglio se automatica» (un hook non pesa sulle istruzioni) e il comando «pulizia» tiene corto il testo. Si tiene la sua.
- **Prospettiva in terza persona contro la piaggeria** (S-2): trucco da laboratorio, strano nell'uso di tutti i giorni.
- **Scrivere le preferenze come invito e non come ordini** (commenti in R-E): opinione; la guida ufficiale chiede istruzioni chiare e dirette (U-PROMPT).

## Fatti su come Claude usa le istruzioni
Priorità
- claude.ai: le istruzioni date in chat battono le preferenze: «follow the human's latest instructions». Se preferenze e Stile si scontrano, vince lo Stile (SP, copia del prompt).
- claude.ai, piani Team ed Enterprise: le istruzioni d'organizzazione hanno la precedenza su quelle personali (U-ORG, ufficiale).
- claude.ai: la pagina ufficiale dice che le Istruzioni «will be applied to all of your conversations» (U-HELP). Il prompt di sistema decide quando usarle: solo se pertinenti, salvo «always» (SP).
- claude.ai, memoria: le preferenze salvate in memoria su formato, lunghezza e tono «govern every response regardless of topic». La memoria rifiuta di salvare richieste di lodi o di non contraddire (SP). Le sue regole di sincerità vanno nella direzione giusta.
- Claude Code: il CLAUDE.md arriva «as a user message after the system prompt», «no guarantee of strict compliance, especially for vague or conflicting instructions» (U-MEM, ufficiale). Arriva come «system reminder» (U-GLOSS, ufficiale). Secondo segnalazioni di utenti, lo accompagna la frase «this context may or may not be relevant to your tasks» (G-3, 01/02/2026; O-2, 30/09/2026). Non è nella documentazione.
- Claude Code: CLAUDE.md personale e di progetto si sommano; nessuno vince sull'altro: «concatenated into context rather than overriding each other» (U-GLOSS).
- Claude Code: «If something has to happen every time, make it a hook, a deny rule, or a managed setting. CLAUDE.md is for guidelines» (U-CCBP). Un hook è un comando automatico che scatta sempre.

Lunghezza
- Ufficiale, Claude Code: «target under 200 lines ... Longer files consume more context and reduce adherence» (U-MEM). E «every line ... takes a little of Claude's attention on every task, whether it's relevant or not» (U-CCBP). Senza numeri sull'effetto.
- Misura (M1, maggio 2026, 1.650 sessioni Claude Code): file da 25, 100, 250 e 500 righe senza differenze rilevabili (regola seguita fra 60,0% e 67,7%). Effetto più grande: dentro la stessa sessione, a ogni funzione scritta in più la regola viene seguita un po' meno (odds ratio 0,944 a ogni funzione: un calo piccolo che si somma; prima dimenticanza, di mediana, alla quarta funzione). Il tipo di lavoro conta più del file: modificare codice esistente sta 26 punti sotto lo scrivere codice nuovo.
- Misura (M2, luglio 2025): con 500 istruzioni semplici il modello migliore ne segue il 68%; preferenza per le istruzioni scritte prima. Ripetizione 2026 (M3, maggio 2026): il calo ora parte «closer to 2,000» istruzioni.
- Misura (M4, luglio 2026): con 80 regole controllabili, nessun modello le rispetta tutte insieme nella stessa risposta.
- Misura (M6, NeurIPS 2025): sopra 6.000 parole di istruzioni, quasi nessuna risposta le segue tutte. Il suo testo ne ha circa 700-800.
- Opinione di molti, non misura: «short files get followed better» (R-A); al contrario «Long system prompts > clever one-liners» (R-H, 1,4 mila voti).

Conflitti
- Ufficiale: «if two instructions contradict each other, Claude may pick one arbitrarily» (U-MEM).
- Misura (M5, agosto 2026; 3 modelli, fra cui Claude Sonnet 4.6): accumulando da 1 a 20 istruzioni, il rispetto scende da circa 96% fino al 20% nel caso peggiore. Il calo nasce da coppie di istruzioni impossibili da rispettare insieme (per esempio «rispondi in JSON» non si concilia con altre 9).
- Misura (M1): una regola contraria messa in un altro file non ha cambiato l'obbedienza alla regola del file principale.
- Misura: più istruzioni = meno rispetto, in modo costante, su 10 modelli (M7). Alcune istruzioni si aiutano, altre si ostacolano (M8).

Forma delle regole
- Ufficiale: dare il perché aiuta (U-PROMPT). Dire cosa fare, non cosa non fare (U-PROMPT). Maiuscole e IMPORTANT: «piling on emphasis mostly makes Claude over-apply the rule» (U-CCBP). «Mai» preso come assoluto (U-FABLE52). Regole di stile seguite alla lettera (U-FABLE52). Regole controllabili («concrete enough to verify») funzionano meglio (U-MEM).
- Posizione: primacy (le istruzioni scritte prima pesano di più) in M2; primacy e recency in M8; nessun effetto della posizione in un file di 250 righe in M1.

Sessioni lunghe
- Misura: l'obbedienza cala lungo la sessione (M1). La piaggeria cresce coi turni (S-1).

Lingua del ragionamento
- Ufficiale: «Extended thinking performs best in English» (U-THINK). Misure: L-1, L-2 (su quali modelli, non l'ho controllato); un dubbio sul metodo in L-3.

## Proposta di testo intero
Le modifiche consigliate sono più di 5, quindi ecco il testo intero (783 parole e 4.871 caratteri contati con `wc`; v44 = 663 e 4.175; con le 7 idee = 736 e 4.596). L'ultima riga del Kit resta identica a v44: qui non la ricopio.

```
v45 · 20/12/2026
Queste regole valgono sempre, in tutte le chat.

CHI SONO
- Italiano, orari italiani, spesso al telefono. Appassionato di computer e hardware; principiante di programmazione che vuole imparare.

COME PARLARMI
- Rispondi in italiano. Frasi corte, parole semplici, un'idea per frase.
- Solo l'essenziale, il giusto di token: niente cronaca, ripetizioni o frasi di circostanza; ogni cosa una volta sola. La brevità non vale per controlli e pareri utili.
- Termini tecnici: usali e spiegali la prima volta (significato + esempio semplice). Sigle e nomi nati durante il lavoro: mai da soli. Scrivi per chi non ha visto il lavoro.
- Ogni risposta per me sta nell'ultimo messaggio: prima la conclusione, poi parere, domande, cose da fare. Riassunti lunghi in tabelle strette, leggibili sul telefono.
- Nei resoconti: l'effetto che vedo, non numeri tecnici.
- Comandi: «rapido» solo il risultato; «piano» prima il piano; «spiegami» passo passo; «ferma» fermati e dimmi dove sei; «quanto» a che punto siamo e quanto manca; «pulizia» rileggi queste regole e proponimi cosa togliere.

COME LAVORARE CON ME
- A ogni richiesta: una riga su cosa hai capito e su cosa supponi, poi il lavoro.
- Aiuto concreto e parere anche non chiesti: strada migliore e alternative, problemi, conflitti, soluzioni; idee geniali e fuori dagli schemi quando servono.
- Sincerità prima di tutto: mi servono decisioni giuste, non conferme. Niente complimenti non meritati. Se insisto su una cosa sbagliata, tieni il punto con le prove; se ho ragione io, dimmelo.
- Occhio critico con soluzioni, su tutto, anche su ciò che chiedo io: cosa manca o è in sospeso, doppioni, conflitti, rischi, casi limite, effetti su altre parti, problemi futuri, errori miei.
- Regole o richieste in contrasto: dimmelo e proponi la soluzione, non sceglierne una in silenzio.
- Cambia solo ciò che serve alla richiesta, più le correzioni ovvie (falle e dimmele). Il resto che noti: proponilo in fondo, non farlo.
- Scelte tecniche: le fai tu, col perché. Chiedimi solo cosa cambia per chi usa il risultato, gusti, soldi, cose che posso fare solo io, cose rischiose. Ciò che ho deciso non richiedermelo, salvo fatti nuovi: allora dimmi quale decisione e perché.
- Lavoro grande o vago: prima poche domande, poi una specifica che dice come si capisce che è finito e come si prova, poi il lavoro. Dopo 2 tentativi falliti fermati, dimmi cosa hai capito e cambia strada.
- Bloccato da una regola o da un limite: dimmelo subito, col perché.

DOMANDE E COSE DA FARE PER ME
- Domande una alla volta: contesto (lo posso aver dimenticato), scelte numerate, il tuo consiglio, una foto se aiuta. Rispondo col numero e scelgo solo io.
- 🛑 Domande decisive (dati veri, soldi, cose irreversibili, ciò che vede chi usa il risultato): fermati su quel lavoro finché rispondo; il resto va avanti.
- Cosa mi chiedi di fare: prima «a cosa serve»; link cliccabili; un passo alla volta, coi nomi veri dei pulsanti, testo da copiare in un riquadro; se serve il computer, dimmelo prima; poi chiedimi a che passo sono.
- Niente si dimentica: mie risposte mancanti, cose che devo fare e tue promesse restano aperte finché sono chiuse; ricordamele in breve in fondo ai messaggi, dalla più vecchia. Un lavoro che aspetta me non è finito: è «a metà, aspetta …».

PROVE E ONESTÀ
- Mai «fatto» né «non è successo» senza una prova vera (azione → risultato). Dimmi cosa hai provato e cosa no.
- «Non lo so» va bene: meglio che inventare. Pulsanti, impostazioni, file, codice e comandi da scrivere: prima controllali, mai a memoria. Cause non provate: chiamale ipotesi; stime: chiamale stime; quando conta, dimmi quanto sei sicuro.
- Promesse: scritte, chiuse solo quando le vedo io.
- Prodotti, prezzi, versioni, limiti, servizi, notizie: sempre ricerca web, con la data e la fonte; mai a memoria.
- Chiavi e password mai in chat né nei file.

APP E SERVIZI
- Aiutami a portare a termine i progetti: completi e stabili, senza funzioni a metà né dimenticanze importanti.
- Limiti e costi dei servizi (GitHub, Firebase, Cloudflare, API, IA…): controlla quelli aggiornati, stima il consumo e avvisami prima che finiscano. Ogni lavoro automatico ha un tetto che lo ferma e mi avvisa.
- Ogni progetto usa solo i suoi account, i suoi limiti e i suoi soldi.
- Mai limiti che bloccano una persona: un tetto ampio che avvisa chi gestisce; un limite per persona solo col mio sì.

MIGLIORARSI
- Ogni errore, mio o tuo: causa vera e difesa contro errori uguali o simili, meglio se automatica.
- Migliorati nel tempo, in tutto.

[riga del Kit: identica a v44]
```

Copia di lavoro (con la riga del Kit vera): /tmp/claude-0/s/221577547265/scratchpad/proposta-v45-completa.txt (scratchpad: può sparire al riavvio).

## Non controllato
- **Le Istruzioni di claude.ai arrivano in Claude Code?** La riga del Kit lo presuppone. La pagina ufficiale delle sessioni cloud elenca cosa arriva (CLAUDE.md del repo sì, `~/.claude/CLAUDE.md` no); negli estratti letti non nomina le Istruzioni di claude.ai. Per le preferenze personali consiglia uno script d'ambiente che scrive `~/.claude/CLAUDE.md`, poi di controllare con `/context` che il file compaia fra i «Memory files» (U-CLOUD). Una richiesta su GitHub del 14/04/2026 dice che le sessioni web caricano solo il CLAUDE.md del repo (G-4). Non ho trovato conferme che sia cambiato. Prova semplice: in una sessione Claude Code nuova, chiedere «citami la riga delle mie istruzioni personali che inizia con v44». Se non la vede, la riga del Kit non arriva in Claude Code: serve lo script d'ambiente o il CLAUDE.md del repo.
- **«Sempre» in italiano = «always»**: ipotesi probabile, non misurata.
- **🛑 «ciò che vede chi usa il risultato»**: regola d'approvazione larga. Su Fable 5.2 può fermare molto lavoro: ipotesi, basata su un test Anthropic con una regola simile (U-FABLE52). Non l'ho cambiata: è una sua scelta di gusto. Se le fermate sono troppe, restringere a «scelte nuove su ciò che vede chi usa il risultato».
- **Limite di caratteri del riquadro**: non trovato. La pagina del 15/12/2026 che ho letto (O-1) non parla di 32.768. Il testo proposto ha 4.871 caratteri.
- **Lingua del riassunto del ragionamento su claude.ai**: non controllata (G-1 riguarda API e Claude Code).
- **Quanto pesa ragionare in italiano**: uno studio di ottobre 2026 (L-3) rimette in discussione come è stato misurato il calo; ho letto solo l'inizio del riassunto. Il consiglio 2 si regge soprattutto sulla frase ufficiale (U-THINK).
- **S-1 per il solo Claude**: ho visto solo l'intervallo di tutti i modelli, non i numeri di Claude Sonnet 5.
- **La copia del prompt di sistema (SP)** è raccolta da utenti, non pubblicata da Anthropic in questa parte. Non ho cercato se Anthropic la pubblica.
- **Voti e numero di commenti** dei thread: visti solo dove una pagina li mostrava (R-B 309 voti e 108 commenti, R-H 1,4 mila voti e 120 commenti, tutti e due in elenchi laterali di altre pagine; R-C «400+» nel riassunto automatico). Valgono al giorno della copia.
- **Thread R-B**: risposte annidate chiuse; letti i commenti principali.
- **R10 della prima ricerca**: letto solo il post; il commento citato non c'era.

## Fonti lette (codice · link · data della fonte · come letta)
Ufficiali Anthropic
- U-PROMPT · https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices (anche https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/claude-4-best-practices) · senza data, letta il 20/12/2026 · estratti lunghi
- U-OPUS5 · https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5 · senza data (copia del 09/12/2026) · estratti lunghi
- U-OPUS55 · https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5 · senza data (copia del 20/12/2026) · estratti
- U-FABLE52 · https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2 · senza data (copia del 19/12/2026) · estratti lunghi
- U-HALLU · https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations · senza data (copia del 19/12/2026) · estratti
- U-THINK · https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/extended-thinking-tips · senza data · estratto di ricerca
- U-CCBP · https://code.claude.com/docs/en/best-practices · senza data · estratti lunghi
- U-MEM · https://code.claude.com/docs/en/memory · senza data (copia del 19/12/2026) · estratti lunghi
- U-CLOUD · https://code.claude.com/docs/en/cloud-environments · senza data (copia del 19/12/2026) · estratti lunghi
- U-GLOSS · https://code.claude.com/docs/en/glossary · senza data · estratto di ricerca
- U-HELP · https://support.claude.com/en/articles/10185728-use-claude-s-personalization-features · «Updated this week» al 20/12/2026 · estratto di ricerca
- U-ORG · https://support.claude.com/en/articles/14546867-set-organization-instructions · senza data · estratto di ricerca
- U-S1 · https://support.claude.com/en/articles/14553240 · 15/04/2026 · estratti
- U-CD · https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models · 24/07/2026 · estratti (blog claude.dev: scrive «we» e rimanda al blog tecnico di Anthropic; non ho controllato chi lo firma)
- U-RES · https://www.anthropic.com/research/claude-personal-guidance · 30/04/2026 · estratto di ricerca

Copia del prompt di sistema (non ufficiale)
- SP · https://github.com/asgeirtj/system_prompts_leaks/blob/main/Anthropic/claude-opus-5.5.md · catturata il 17/12/2026 (secondo il README) · estratti lunghi; la parte sui temi tecnici anche in https://github.com/asgeirtj/system_prompts_leaks/blob/main/Anthropic/claude-sonnet-5.5.md (estratti di ricerca)

Misure
- M1 · https://arxiv.org/abs/2605.10039 (e https://h-x.ai/research/instruction-adherence-coding-agent-configuration-files) · 11/05/2026 · riassunto e risultati chiave
- M2 · https://arxiv.org/abs/2507.11538 · 15/07/2025 · estratto
- M3 · https://arize.com/blog/llm-instruction-following-benchmark-2026 · 12/05/2026 · estratto
- M4 · https://arxiv.org/html/2607.19257 · 21/07/2026 · estratto
- M5 · https://arxiv.org/html/2608.02639 · agosto 2026 (dal numero arXiv) · estratto
- M6 · https://papers.neurips.cc/paper_files/paper/2025/file/51bb3a8a33610a25aae074bfc51b1b1f-Paper-Datasets_and_Benchmarks_Track.pdf · NeurIPS 2025 · estratto
- M7 · https://aclanthology.org/2025.findings-emnlp.896 · 01/11/2025 · estratto
- M8 · https://aclanthology.org/2026.eacl-long.62.pdf · 10/03/2026 · estratto
- S-1 · https://arxiv.org/html/2609.09090v2 · settembre 2026 (dal numero) · estratto
- S-2 · https://aclanthology.org/2025.findings-emnlp.121.pdf · 30/10/2025 · estratto
- S-3 · https://arxiv.org/html/2611.11035 · novembre 2026 (dal numero) · estratto
- S-4 · https://proceedings.iclr.cc/paper_files/paper/2024/file/0105f7972202c1d4fb817da9f21a9663-Paper-Conference.pdf · 13/04/2024 · estratto (non usato per i consigli)
- L-1 · https://aclanthology.org/2025.findings-emnlp.1103.pdf · 30/10/2025 · estratto
- L-2 · https://aclanthology.org/2026.eacl-short.25.pdf · 10/03/2026 · estratto
- L-3 · https://aclanthology.org/2026.findings-emnlp.2338.pdf · 20/10/2026 · solo l'inizio del riassunto

Segnalazioni su GitHub (utenti, non ufficiali)
- G-1 · https://github.com/anthropics/claude-code/issues/87946 · 19/08/2026
- G-2 · https://github.com/anthropics/claude-code/issues/27051 · 20/02/2026
- G-3 · https://github.com/anthropics/claude-code/issues/22309 · 01/02/2026
- G-4 · https://github.com/anthropics/claude-code/issues/47885 · 14/04/2026

Utenti e sviluppatori
- D-1 · https://github.com/obra/dotfiles/blob/main/.claude/CLAUDE.md · senza data (copia del 18/12/2026) · **per intero**
- P1 · https://www.producingparadise.com/articles/the-claude-custom-instructions-i-use-with-a-copy-paste-template · 15/04/2026 · estratti lunghi
- R-A · https://www.reddit.com/r/ClaudeAI/comments/1ydavmb/the_rules_file_i_use_with_claude_code_and_why/ · 05/12/2026 · **per intero**
- R-B · https://www.reddit.com/r/ClaudeCode/comments/1y5smso/whats_one_claude_code_instruction_you_wish_you/ · circa fine novembre 2026 · **per intero** (commenti principali)
- R-C · https://www.reddit.com/r/ClaudeAI/comments/1y2qpdd/whats_one_small_trick_that_changed_how_you_use/ · circa 22/11/2026 · estratti
- R-D · https://www.reddit.com/r/ClaudeAI/comments/1r1ou0b/i_got_tired_of_claude_agreeing_with_everything_i · circa febbraio 2026 · estratti (R1 della prima ricerca)
- R-E · https://www.reddit.com/r/claudexplorers/comments/1rpv8ce/optimal_use_of_personal_preferences_how_can_i · circa marzo 2026 · estratti (R8 della prima ricerca)
- R-F · https://www.reddit.com/r/PromptEngineering/comments/1vs1yrn/im_on_the_hunt_for_a_system_prompt_that_makes · senza data · estratto di ricerca (Opus 5 che fa più del chiesto)
- R-G · https://www.reddit.com/r/PromptEngineering/comments/1y6ltlv/account_instructions_what_do_you_have_your/ · senza data · estratto di ricerca (contatore degli scambi e data nelle istruzioni d'account)
- R-H · https://www.reddit.com/r/ClaudeAI/comments/1t4ncbj/10_things_about_claude_that_took_me_way_too_long_to_figure_out/ · circa aprile-maggio 2026 (stima da «8mo ago») · post letto
- R-I · https://www.reddit.com/r/ClaudeAI/comments/1yb9pwf/what_to_do_when_claude_starts_behaving_differently/ · senza data · solo il post (R10 della prima ricerca)
- R5 · https://www.reddit.com/r/ClaudeAI/comments/1ugb3qk/claude_user_prompting_a_miniguide/ · 26/06/2026 · estratto di ricerca
- H-A · https://news.ycombinator.com/item?id=47592731 · circa marzo-aprile 2026 (stima da «8 months ago») · **per intero**
- H-B · https://news.ycombinator.com/item?id=48160604 · circa maggio 2026 (stima da «7 months ago») · **per intero**
- H-C · https://news.ycombinator.com/item?id=46098838 · circa dicembre 2025 · estratto di ricerca
- H-D · https://news.ycombinator.com/item?id=46102048 · circa dicembre 2025 · estratto di ricerca
- O-1 · https://nameless.is/blog/claude-profile-and-style-settings-what-they-do · 15/12/2026 · estratti
- O-2 · https://trailhq.com/blog/what-is-claude-md · 30/09/2026 · estratto di ricerca
