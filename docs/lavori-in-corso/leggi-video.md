# Lavoro: skill leggi-video (chat session_01WTjqUwTK9Kfkh6eEZynp9g)

## Decisioni di Mario (21/12 sera)
- Gemini: piano GRATUITO, livello Flash (gemini-helium, riserva gemini-3.8-flash; mai Pro né Lite).
- Voce della lezione: va bene così.
- Segreti in chiaro nell'ambiente RVC: li tiene, l'ambiente lo vede solo lui. Chiuso.
- leggi-video: solo a comando (`disable-model-invocation: true`, commit f8e993f1) per non appesantire.
- Proposte del kit: «scegli tu». Valutazione mandata alla Casa: sì a C12, API di IA (solo skill), versioni, patch C16.
  Il sì vero lo deve scrivere Mario nella chat della Casa.

## Punto esatto e prossimo passo
- Kit 87 installato (d7305d51), 71 prove verdi. Non messo: .github/workflows/pulisci-scorte.yml (repo = casa del kit).
- 22/12 alle 9:15: il compito programmato fa rileggere 30:00→37:08 (--durata 37:08) alla sessione figlia.
  Riesce → confronto con la scheda dalla trascrizione, pacchetto .skill a Mario. 503 → nessun nuovo tentativo, dirlo (gratuito resta).
- Chiave incollata in chat da Mario: prima chiave nuova nell'ambiente Ynoy (KeyGemini), POI cancellare la vecchia (non prima del 9:15 se è la stessa).

## 21/12 sera, dopo il Kit 87
- Skill: name `youtube` (cartella resta `skill/leggi-video/`), parte con le frasi normali e con `/youtube` (Mario: «con le frasi normali più il comando /youtube»). Va nel kit (Mario: «Facciamola nel kit»): richiesta mandata alla Casa.
- Chiave Gemini: nuova in Ynoy (`KeyGemini`), vecchia cancellata da Mario. Gemini resta gratuito, livello Flash.
- Controllo del codice con l'aiutante: 8 difetti corretti (commit 5f32234d), 43 prove verdi.
- Titoli e ordine delle sessioni: schema mandato alla Casa (icona del progetto resta in testa, niente «Principale», 3 colori, una sessione capo per progetto). Mario: «manda lo schema delle sessioni alla Casa del Kit Però il simbolino mi indirizza molto».
- Metodo di lavoro: letta la guida ufficiale code.claude.com/docs/en/best-practices (16/12/2026); proposta «dieta del kit» mandata alla Casa. Decide Mario da lei.

## 21/12 21:10 · come dividere le chat (parole di Mario)
«Sì, io avrei fatto tipo una principale e poi lei divide i compiti. Magari c'è una chat che fa quel lavoro, che fa solo quelle funzioni lì. C'è una chat che all'incirca come sto facendo io, dai, forse è ottimale già così. Forse bisogna rinominare bene le sessioni. Magari mettere RVC principale, ad esempio, e poi gli aiutanti, insomma, hanno un nome specifico. Tipo, si può chiamare RVC dov'è, RVC concierge, e le altre magari dell'account, cosa ne so, i noi, direttamente dell'account, i noi, boh, i noi Claude principale, qualcosa del genere, non per forza così mi devi aiutare tu in questo per i nomi. Così ho una principale per progetto con ogni sessione gli aiutanti divisi per mansioni. Poi ho i noi, la parte diciamo, dell'account generale di Claude, che magari uno si occupa del kit, uno si occupa delle skill, magari uno, boh, non lo so, delle preferenze forse, o del file MD, Cloud MD, non lo so, questo mi devi aiutare tu, per questo te lo chiedo. Così è divisa, no? C'è un capo che gestisce ogni progetto, che manda il lavoro agli aiutanti, poi c'è il suo lavoro principale, e niente, poi c'è la parte dell'account di Claude, suddiviso sempre. Che ne pensi? Se è una cattiva idea, dimmelo.»
- Mio parere dato: idea buona con 3 correzioni (chat fisse solo per le parti grandi, il resto a compito; la parte dell'account è UNA chat, la Casa del Kit; il capo assegna lavoro solo se cambia la regola «un'altra chat mi chiede: solo col sì di Mario»). Nomi: icona del progetto + funzione, «Capo» al posto di «Principale».
- Domanda B2 a Mario (1 fisse per mansione · 2 solo a compito · 3 mista, consiglio 3). Parole e parere mandati alla Casa del Kit.

## Punto esatto e prossimo passo (coda)
- 22/12 9:15: il compito programmato fa rileggere il video alla sessione figlia (`--cartella studi-video-gemini --durata 37:08`).
  Riesce → confronto con la scheda pubblica, pacchetto `.skill` (name youtube) a Mario. 503 → nessun nuovo tentativo, dirlo. Uscita 2 → la figlia ha ancora la chiave vecchia: Mario la riavvia.
- Niente altro in corso in questa chat.
- Aspetta Mario: risposta alla domanda B2 (come dividere le chat). Alla risposta: girarla alla Casa del Kit e togliere la riga.
- 21/12 21:13 la Casa del Kit ha confermato le richieste delle 20:40-20:56 (skill YouTube nel kit, titoli nuovi, sì senza postino, dieta del kit): le domande a Mario su quei punti le fa lei, una alla volta; io non le rifaccio. La B2 (come dividere le chat) è nata dopo, dalla richiesta diretta di Mario delle 21:10: resta qui e l'esito va girato alla Casa.
- 21/12 21:24 Mario: «Main va bene». Letto così (mia interpretazione, detta a Mario): «Main» è il nome della chat capo di ogni progetto, al posto di «Principale» e del «Capo» che avevo proposto. NON letto come sì a unire la PR 1 in `main`: resta in bozza. La B2 (quante chat) resta aperta. Il nome lo cambia la Casa del Kit in tutti i progetti (regola 🔒 «Titoli»): qui il titolo resta «Principale» finché esce il kit nuovo.
- 21/12 21:3x Mario: «Perché, scusa, perché costa di più se ho, cioè, se ho diverse sezioni? Ce n'è una che ho concierge che è su RVC, che è proprio quasi un'app a sé dentro l'app, poi ne ho una magari che gestisce, cosa ne so, una funzione di dov'è, che fa parte dei pacchi, una che gestisce gli accessi. Se me ne serve qualche altra, cioè con tre forse non bastano. Ma quanti malus ho se ho più sessioni con ognuna un compito diverso? Perché dovrei consumare più token? Non dovrebbero svegliarsi quelle non chiamate Le sessioni non chiamate dal lavoro.»
  - Ha ragione lui, errore mio: avevo scritto «ogni chat costa di più» senza misurarlo. Una chat ferma non consuma; dividere per parti fa rileggere meno a ogni risposta. Tolto il limite di 2-3 chat fisse, B2 riscritta (consiglio: 1, la sua idea).
  - Misurato in questa chat: pausa di 41 minuti = quasi tutto riletto a prezzo ridotto (795 nuovi, 247.332 dalla memoria); pausa di 2 ore e 15 = 294.750 riscritti a prezzo pieno. Prima richiesta della chat: 82.532 in tutto.
  - Fonte: code.claude.com/docs/en/costs e /prompt-caching (copie del 19-20/12/2026): consumano da ferme solo per compiti programmati, messaggi di altre chat, eventi, riassunto da ferma.
  - Alla risposta: UN solo messaggio alla Casa del Kit con la scelta e la correzione sul costo (ogni messaggio la sveglia).
- 21/12 21:4x Mario: «Cosa significa chat a tempo? Ti avevo chiesto questa cosa se si poteva, mi avevi spiegato che continua, scusami, che rilegge token se scade il tempo di una sessione, lui la va a rileggere tutta. Mi avevi dato tipo una cosa così. C'è tipo un tempo che la sessione rimane tipo con la memoria, dopo un po' si disattiva la memoria, la sessione e deve rileggere tutto. Si può migliorare questa cosa?»
  - «Chat a tempo» → da ora «chat per un lavoro solo». B2 riscritta così, sempre aperta.
  - Memoria veloce (prompt cache), da code.claude.com/docs/en/prompt-caching: 1 ora nel piano, è il massimo (5 minuti coi crediti extra); ogni richiesta fa ripartire l'ora; si azzera anche cambiando motore.
  - Misurato oggi qui: 4 riletture intere a prezzo pieno su 2,40 milioni scritti (992.033, il 41%): 17:48Z pausa di 135 minuti (294.750), 18:40Z causa non accertata (242.145, ipotesi: kit appena installato), 19:54Z cambio motore (320.344), 20:24Z cambio motore (134.794). Dopo un riassunto: 72-120 mila.
  - Riassunto da fermo: la guida (settings-reference, 21/12) lo dà per terminale, VS Code e app da computer, NON per le sessioni cloud; qui dopo 135 minuti a 352 mila non è partito. Contrasta con la nota del kit in PROPOSTE.md («lo prepara anche in cloud»).

## PUNTO ESATTO (21/12 21:5x)
- Aspetto da Mario solo la B2. Appena risponde: UN messaggio alla Casa del Kit con: scelta B2 · correzione «una chat ferma non consuma» · riassunto da fermo assente in cloud · proposta: sopra i 200 mila, a fine turno, la chat dice a Mario «se ti fermi oltre un'ora scrivi /compact». Poi tolgo la riga B2 da Da fare.
- 22/12 9:15: compito programmato della lettura Gemini (voce sopra, invariato).
- 21/12 21:5x Mario: «Ovviamente deve avere più pro che contro le scelte che facciamo.» → ogni scelta che gli propongo ha pro e contro accanto (anche nel messaggio alla Casa).
- 21/12 sera Mario, risposta alla B2: «Guarda, l'unica cosa che avrei dei grossi dubbi a non farla è un messaggio ogni ora per tenere la sveglia, non l'avrei fatta. Solo chat per un lavoro solo, no. Quindi non solo chat per un lavoro solo, non neanche un messaggio ogni ora per tenerla attiva. E della domanda B2 ti rispondo 1.»
  - B2 CHIUSA = 1: Main più una chat fissa per ogni parte dell'app, senza numero massimo; lavoretti in una chat per un lavoro solo, poi chiusa. NO a messaggi periodici per tenere sveglia una chat (non riproporlo). Mandato tutto alla Casa del Kit in un messaggio.

## PUNTO ESATTO (sostituisce quello sopra)
- Niente aspetta Mario in questa chat. Titoli, skill nel kit, regole delle chat: li porta avanti la Casa del Kit, che scrive qui l'esito.
- Prossimo passo: 22/12 9:15, compito programmato della lettura Gemini (voce «Punto esatto e prossimo passo» più sopra, invariata).
- 21/12 21:5x Mario: «Sì, ma una chat apposta chiusa lavoro finito, magari in quel momento è finito il lavoro, però poi magari con nuove funzioni quella chat si riattiva. Se si chiude e si riapre, non consuma più token? Boh, dimmi tu.»
  - Risposta data: archiviare e riaprire non costa niente di per sé; costa la rilettura intera se è passata più di un'ora, uguale a una chat lasciata aperta e ferma. Regola precisata: lavoretto finito = archiviata; stesso argomento che torna = si riapre quella, non una nuova; se torna spesso diventa chat fissa; mai eliminarla. Una chat archiviata non riceve messaggi (guida claude-code-on-the-web, 21/12), quindi quelle che la Main deve chiamare restano aperte.
  - Precisazione mandata alla Casa del Kit. Punto esatto invariato (22/12 9:15 lettura Gemini).
- 21/12 22:5x Mario: «Riesci a mandarmelo tu il kit 48? Scusami, la preferenza è 48?» → dato in chat il testo intero di `docs/kit-progetto/PREFERENZE-CHAT.txt` dal ramo della Casa (v48, Kit 93), passi B3. Cambia dalla v47: domande in fondo fino a 3, prove dell'app le fa Claude. Al «fatto»: togliere la riga B3 e UN messaggio alla Casa del Kit (v48 incollata, in quanti account), così non gliela ridà.

## PUNTO ESATTO (21/12 22:55, sostituisce quelli sopra)
- Aspetta Mario: solo B3 (incollare le Preferenze v48). Prima il suo «fatto», poi tolgo la riga e mando UN messaggio alla Casa del Kit.
- 22/12 9:15 parte il compito programmato: PRIMA la lettura Gemini nella sessione figlia, POI confronto schede, pacchetto `.skill` (name youtube) a Mario, prova d'uso di `/youtube`, giro completo e unione della PR 1. 503 → nessun nuovo tentativo. Uscita 2 → Mario riavvia la figlia.
- Decisioni da non rifare: Gemini gratuito; niente messaggi periodici per tenere sveglia una chat; Main più una chat fissa per ogni parte; lavoretti archiviati e riaperti se l'argomento torna.
- Aiutanti e comandi in sottofondo aperti: nessuno.
- Nello stesso messaggio alla Casa, un falso allarme: `domande-chiare.py` («Cose rimaste indietro») ripropone anche la voce 👉 nata nello stesso messaggio che la mostra per intero (visto con B3 il 21/12).

## PUNTO ESATTO (22/12 02:00, sostituisce quelli sopra)
- B3 CHIUSA: Mario 22/12 01:55 «fatto» = Preferenze v48 incollate (la sua pagina non la vedo: vale la sua parola). Detto alla Casa del Kit in un messaggio, col falso allarme di domande-chiare.
- Preferenze v49 uscita intanto: una riga sola cambiata (promesse). Consiglio dato a Mario: non incollarla adesso, aspettare la casa nuova del kit (B381), che può cambiare l'ultima riga: così incolla una volta sola. Gliela dà la Casa.
- B378 = 1 (Mario, nella Casa): «Main» è regola dal Kit 94. Qui il Kit 100 si installa da solo a fine turno (controllo ogni 2 ore): dopo, il titolo diventa «Main».
- 22/12 9:15: PRIMA lettura Gemini nella sessione figlia, POI confronto schede, pacchetto `.skill` (name youtube) a Mario, prova d'uso di `/youtube`, giro completo e unione della PR 1. 503 → nessun nuovo tentativo. Uscita 2 → Mario riavvia la figlia.
- Niente aspetta Mario in questa chat. Aiutanti e comandi in sottofondo: nessuno.
- 22/12 02:0x Mario: «mandarmela tutta copiabile tanto ci metto 2 secondi» → testo intero v49 dato in chat, voce B5. Al «fatto»: togliere la riga e dirlo alla Casa del Kit (la sua voce C12 vuole dargliela lei).
- Kit 100 pronto, 2 file da unire (`docs/kit-progetto/DA-UNIRE.txt`): `.claude/settings.json` (solo 2 righe in più: nota-turno.py a Stop e UserPromptSubmit) e `CLAUDE.md` (esempio del titolo «Main r12» al posto di «Principale 12»; la sezione «App con prove» non serve qui). Domanda B4. Col sì: unire i 2 file, togliere le righe da DA-UNIRE.txt, il resto lo installa l'hook; poi titolo «Main».
- 22/12 Mario: «fatto, unisci adesso il kit» → B5 chiusa (Preferenze v49 incollate) e B4 = 1 (unire adesso il Kit 100). Uniti `.claude/settings.json` (2 righe di nota-turno.py) e `CLAUDE.md` (titolo «Main r12»).
- Kit 100 INSTALLATO il 22/12 (60 file, niente da unire), 76 prove verdi su 76, 43 della skill video verdi. Copia di prima di settings.json e CLAUDE.md nel commit e7d33298.

## PUNTO ESATTO (22/12, dopo il Kit 100; sostituisce quelli sopra)
- Niente aspetta Mario in questa chat. La chat si chiama «Main».
- Programmata alle 9:15 del 22/12: PRIMA lettura Gemini nella sessione figlia, POI confronto schede, pacchetto `.skill` (name youtube) a Mario, prova d'uso di `/youtube`, giro completo e unione della PR 1. 503 → nessun nuovo tentativo. Uscita 2 → Mario riavvia la figlia.

## PUNTO ESATTO (22/12 09:16, sostituisce quelli sopra)
- Lettura vera LANCIATA: comando mandato alla sessione figlia (session_01WTjqUv1CUy847fhMBSUrgM) una volta sola, mai un secondo tentativo. Aspetto il suo messaggio con uscita, note, scheda e trascrizione.
- Uscita 0 → confronto con `studi-video/19HDQ9HppOA/scheda.md`, pacchetto `.skill` (name youtube) a Mario, prova d'uso di `/youtube`, poi giro completo e PR 1. 503 → lo dico a Mario e basta. Uscita 2 → Mario riavvia la figlia.
- Ramo `claude/nifty-mendel-9r3a4n` (mod sessioni e sforzo, di un'altra chat): non lo unisco, non serve a questo lavoro.

## PUNTO ESATTO (22/12 09:20, sostituisce quelli sopra)
- Lettura delle 9:15: uscita 2, Google 401 «API key not valid». Un solo tentativo, nessun file nuovo. Nella sessione figlia restano i pezzi vecchi fino a 29:53.
- Mio errore di piano: «Mario riavvia la figlia». La documentazione dell'ambiente (letta il 22/12) dice che una variabile d'ambiente nuova vale solo in una SESSIONE NUOVA. La figlia è nata il 21/12 alle 15:09, la chiave è stata cambiata verso le 20:46.
- IPOTESI (non provata): la figlia usa ancora la chiave vecchia, cancellata. Altra possibilità: chiave nuova copiata male. Le distingue la lettura in una sessione nuova.
- Aspetta Mario: B6. Col 1 → `create_session` nell'ambiente env_01V9bMMsKNNAJk7HcFdd6RzK (Ynoy), ramo claude/eager-fermi-ej46ed, stesso comando una volta sola, niente commit né push; dire a Mario che la vecchia si può archiviare. Ancora 401 → chiave da rifare, a Mario i passi. Col 2 → niente.

## PUNTO ESATTO (22/12 09:50, sostituisce quelli sopra)
- Questa chat si chiama «Skill» (non più «Main»): parole di Mario del 22/12 09:15 nella Casa del Kit, verificate in `archivio/messaggi-mario/2026-12.md` riga 1917 del ramo claude/kit-ramo-definitivo. Fatto: contatore `.claude/riassunti/Skill.json` (r6), tabella «Catene», righe di «Aspetta Mario». Il titolo nella forma nuova «🧩 📒 Skill r6» lo rifiuta ancora il controllo del Kit 100: fino al Kit 108 resta «📒 🧩 Skill r6» (accettato il 22/12).
- Aspettano Mario: B6 (sessione nuova per la lettura Gemini, passi nel punto delle 09:20) e B7 (Kit 108).
- B7 = 1 → unire `.claude/conta-minuti.py`, `tools/scegli-giro.py`, `tools/test-guardia.py`: basta il testo del kit (`tools/scarica-kit.py --leggi <file>`), confrontati il 22/12: il nome del repo si legge da origin, nessuna riga nostra da salvare. Poi via DA-UNIRE.txt, `tools/installa-kit.py`, `tools/tutte-le-prove.py`, e in `CLAUDE.md` la riga dei titoli nella forma nuova (icona, colore, nome, versione; colore = libro 📗 📒 📕).
- Il ramo claude/kit-ramo-definitivo NON si unisce in questo: il kit entra solo con l'installatore.
- 22/12 09:52 · la Casa ha consigliato di unire il suo ramo al posto dell'installatore. Provato con `git merge-tree`, senza unire: 95 conflitti, 820 file estranei nella PR 1, 51 righe in più in settings.json; `casa/elenco.txt` sta solo nel suo ramo, non qui né in main. Quindi NO: resta l'installatore, e B7 resta di Mario. Detto alla Casa.
- 22/12 10:25 · Mario: «Domanda B7, vai come consiglio.» → B7 = 1, unisco e installo il Kit 108. B6 ancora aperta: non ha risposto.

## PUNTO ESATTO (22/12 10:29, sostituisce quelli sopra)
- Kit 108 INSTALLATO (82 file, niente da unire): 78 prove del kit verdi su 78, 43 della skill verdi. Copia di prima: commit 14fa7cbd.
- Titoli nuovi: `.claude/progetto.json` con forma «libri» e capo «Casa del Kit», come nel ramo della Casa (forme approvate da Mario 22/12 09:21, C17-casa-del-kit.md riga 874); esempio in `CLAUDE.md` corretto. Titolo: «🧩 📒 Skill r6 …».
- Aspetta Mario: solo B6 (sessione nuova per la lettura Gemini; passi nel punto delle 09:20). Dopo la lettura: pacchetto `.skill`, prova di `/youtube`, giro completo, PR 1.

## CONFRONTO CON E SENZA KIT (30/12, priorità massima di Mario)
- Mario 30/12 04:13: ha mandato lo studio `confronto-senza-kit.md` (copia identica già nel ramo della Casa: `archivio/C25/confronto-senza-kit/`). Poi: «Ok, la B6 però di quale progetto parliamo?» e «Sì, massima priorità e massima cura, attenzione allo studio e nel confronto, massima cura, attenzione, prenditi tutto il tempo che vuoi, dettagli per dettagli, valuta tutto.»
- Il «Sì» NON è la risposta alla B6: resta aperta. Nella B6 mancava il nome del progetto: aggiunto.
- La Casa ha già fatto il conto su sé stessa (caso peggiore) e aspetta la MC529. Qui: stesso conto su questa chat, prima (fino alle 19:07) e dopo il kit (dalle 19:21 del 21/12). Rapporto in `archivio/leggi-video/confronto-chat-skill.md`.
- MISURE FATTE (30/12, programmi nello scratchpad `conf/`): conti dello studio tutti giusti; il 21% di azioni inutili senza le azioni di servizio scende al 10% (quasi tutte della chat A, app per computer). Qui prima del kit 229 azioni, dopo 212. Carte del kit (registri, titoli, fermate) da 2% a 41% delle azioni. Riletti per scritto 176 prima, 206 dopo: il «doppio» visto dalla Casa c'era già senza kit. 37 fermate col kit: 9 utili a Mario o alla sicurezza, 2 della piattaforma, 26 a vuoto o di sola forma. Dopo le 21:16 del 21/12 nessun fine turno respinto.
- SECONDO GIUDICE (aiutante, cieco sui miei numeri): 10 messaggi su 50 con correzione o ripetizione (6 su 24 prima, 4 su 26 dopo: può essere il caso); 3 «pronto» falsi (1 prima, 2 dopo); 6 informazioni sbagliate (2 e 4); 26 richieste: 17 finite, 6 a metà, 1 dopo sollecito, 1 aspetta un sì, 1 non lo so.
- PROSSIMO PASSO: scrivere `archivio/leggi-video/confronto-chat-skill.md`, commit e push, POI un messaggio unico alla Casa (session_01WTjqUxA9Z1yqgvFDZo6wYt), POI il resoconto a Mario. La MC529 si risponde nella Casa: qui solo il mio parere.

## PUNTO ESATTO (30/12, dopo il confronto, sostituisce quelli sopra)
- FATTO: rapporto `archivio/leggi-video/confronto-chat-skill.md` (commit 139660a3), messaggio unico alla Casa consegnato, con le due proposte del 21/12 che avevo perso (regole dei modelli vecchi, pulizia settimanale degli errori).
- Mio parere sulla MC529 (si risponde nella Casa): scelta 3, ma dimezzare insieme registri, titoli e fermate a vuoto.
- Aspetta Mario qui: solo B6 (skill YouTube, sessione nuova per la lettura con Gemini).
- Il Kit qui è il 108, quello pubblicato è il 111 e la Casa lavora al 148 (kit in un posto solo): non installo niente a mano, lo decide la Casa.

## PUNTO ESATTO (30/12 mattina, dopo la parte 7, sostituisce quelli sopra)
- Mario 30/12 ha mandato lo studio aggiornato (`confronto-senza-kit_1.md`, copia già nella Casa, commit 37e83b61): nuova solo la parte 7, lavoro guidato allo schermo. Valutata nel rapporto `archivio/leggi-video/confronto-chat-skill.md`, detto alla Casa.
- MC529 = 3 e MC530 = 1: Mario ha già risposto nella Casa. Lì si aspetta il resoconto della prova del kit piccolo sul PC. Qui non c'è altro da fare sul confronto.
- Aspetta Mario qui: solo B6 (skill YouTube, sessione nuova per la lettura con Gemini).

## PUNTO ESATTO (30/12 15:11, SOSPESA, sostituisce quelli sopra)
- MARIO 30/12 15:11 (parole intere): «Per ora la skill che registra YouTube la mettiamo, la sospendiamo per ora. Ti avviso io quando continuare.»
- La B6 è superata: non si richiede più. Niente chat di prova, niente promemoria. Nessuna sveglia e nessun lavoro automatico di questo progetto usa la skill o Gemini (guardato il 30/12).
- DOVE SIAMO: programma e scheda pronti, 43 prove della skill verdi il 22/12. MANCA: una lettura vera con la chiave nuova (l'ultima, 22/12 9:15, rifiutata da Google), poi pacchetto `.skill`, prova di `/youtube`, giro completo, unione della PR 1 (aperta, in bozza).
- ALLA RIPRESA: chat nuova nell'ambiente Ynoy, UNA volta `python3 skill/leggi-video/scripts/leggi_video.py "https://youtu.be/19HDQ9HppOA" --cartella studi-video-gemini --durata 37:08`, senza commit né push; confronto con `studi-video/19HDQ9HppOA/scheda.md`; poi l'elenco «⏸️» in `docs/DA-FARE.md`.
- Kit 148: 4 file aspettano il sì di Mario. Confrontati: nessun divieto tolto, 3 aggiunti; da tenere il nostro `effortLevel` medium e le righe del progetto in CLAUDE.md.
- Aspetta Mario: solo B8 (Kit 148 adesso o alla ripresa; mio consiglio: alla ripresa).
