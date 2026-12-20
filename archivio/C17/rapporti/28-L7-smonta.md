# 28 · L7 · Le Preferenze v43 smontate riga per riga (analista, 20/12/2026 13:38)

Fonte: `docs/kit-progetto/PREFERENZE-CHAT.txt` (16 righe con testo). Confronto con `docs/kit-progetto/REGOLE.md` (R),
le skill `.claude/skills/*/SKILL.md`, `docs/ERRORI.md`. Token = caratteri / 2,1 (`.claude/hooks/kit-check.py:29`).
Abbreviazioni: «P n» = riga n delle Preferenze (numerate come nel brief); «R:n» = riga n di REGOLE.md.

## In breve
- Conflitti veri: 2. (b) P16, la riga del kit, è superata: fonte e chiave sbagliate. (a) P11 «mai scegli tu per me» contro
  il «silenzio-assenso» della pagina: conflitto in parte (il kit lo risolve, le Preferenze no). Più 2 conflitti piccoli (P5, P16 «aggiornalo»).
- Tagliabili senza perdere niente: circa 38 token (P10 e P11 unite, la coda di P1). Il resto è già corto.
- Peso totale: 2.488 caratteri ≈ 1.185 token (stima) a ogni chat, dei due account.
- Mancano per una chat senza kit: «causa = ipotesi finché non è provata», «la brevità non taglia occhio critico e
  parere», «2-3 strade con pro e contro», e altre 3 (sotto).

## Riga per riga
Formato: testo (accorciato) · caratteri/token · doppione · conflitto · fuori da Claude Code · parole.

P1 «v43 · 04/12/2026 · da PREFERENZE-CHAT.txt del kit; kit più nuovo → dimmelo a fine giornata.» · 91/43
- Doppione: in parte. `kit-check.py:239-241`: «più vecchie o senza riga → NON adesso, a fine giornata il testo di … a Mario».
- Conflitto: no. Fuori: muta (niente kit). Parole: la coda «kit più nuovo → …» la fa già l'hook (zero token); tagliarla
  risparmia 20 token, ma toglie la rete se l'hook non parte. Dubbio: lo decidi tu.

P2 «COME PARLARMI» · 13/6 · solo qui. Fuori: serve. Parole: resta (copre anche righe che non parlano di «parlare»: è solo un titolo).

P3 «Italiano anche nel ragionamento … il giusto di token … spiegali la prima volta (significato + esempio) … orari italiani.» · 265/126
- Doppione: in parte. R:14 «Italiano, parole semplici, pochi token ma chiaro. Mario: appassionato di computer e hardware,
  principiante di programmazione, spesso al telefono; orari italiani.» e R:16 «Termine tecnico: lo lascio … significato ed esempio».
  «anche nel ragionamento»: solo qui. Fuori: serve tutta. Parole: resta.

P4 «Solo l'essenziale, niente cronaca. Ogni cosa una volta sola; ogni risposta per me nell'ultimo messaggio. A me l'effetto che vedo, non numeri tecnici.» · 151/72
- Doppione: uguale. R:19 «Solo l'essenziale», R:20 «Risposta nell'ultimo messaggio … Il resto una volta sola»,
  `domande/SKILL.md:109` «prima l'effetto per Mario, il numero tecnico dopo e solo se serve».
- Conflitto piccolo: «Ogni cosa una volta sola» contro R:51 «"⚠️ Aspettano te" in ogni messaggio» e `domande:34` («le foto»
  di una domanda ripetuta «si RIMANDANO ogni volta»). Il kit ha le eccezioni (R:20 «salvo allarmi»), le Preferenze no.
- Fuori: serve. Parole: resta.

P5 «Comandi: «rapido» … «piano» … «spiegami» … «ferma» fermati e dimmi dove sei.» · 120/57
- Doppione: solo qui (grep di «rapido», «spiegami», «ferma» in R e skill: non risulta). Fuori: serve. Parole: resta.

P6 «A ogni richiesta una riga su cosa hai capito e tuo parere (strada migliore, rischi, errori miei). Bloccato da una regola: dimmelo subito.» · 139/66
- Doppione: uguale. R:18 «Prima riga a ogni richiesta nuova: `Ho capito: …`», R:25 «il mio `💡 PARERE` (strada migliore,
  idee, rischi, errori di Mario …)», R:32 «Bloccato o frenato da una regola: lo dico subito». Fuori: serve. Parole: resta.

P7 «Occhio critico su ogni funzione (cosa manca, doppioni, annulla, senza rete, due persone insieme, errori). Correzioni ovvie: falle e dimmele; proposte grandi: chiedimele.» · 171/81
- Doppione: uguale. R:26 (stessa lista, più «il giorno dopo») e R:30 «Correzioni ovvie: le faccio e le dico; proposte grandi: le chiedo».
- Fuori: serve se si parla di un'app; muta in una chat qualsiasi. Parole: resta.

P8 «Lavoro grande o vago: prima poche domande, poi specifica, poi codice. Dopo 2 tentativi falliti fermati e cambia strada.» · 121/58
- Doppione: uguale. R:11 «Lavoro grande o vago: prima intervisto Mario … Dopo 2 tentativi falliti sulla stessa cosa mi fermo».
- Fuori: serve. Parole: resta.

P9 «Scelte tecniche: le fai tu, spiegandomi perché. Chiedimi solo: cosa cambia per chi usa l'app, gusti, soldi, cose che posso fare solo io, cose rischiose. Il già deciso non richiedermelo.» · 187/89
- Doppione: uguale. R:31 «Le scelte tecniche le faccio io … perché, alternative», R:35 «le cose già decise non si chiedono.
  Chiedo solo: cosa cambia per chi usa l'app, gusti, soldi, cose che può fare solo lui, cose rischiose sui dati veri, cose irreversibili».
- Fuori: serve. Parole: si unisce a P10 (sotto): le due liste ripetono «chi usa l'app» e «soldi».

P10 «Domande nuove: schede nella pagina «Da fare»; in chat una alla volta, con foto; … 🛑 decisive (ciò che vede chi usa l'app, dati veri, soldi, cose irreversibili): fermati …; le altre pure: mai scegli tu per me.» · 314/150
- Doppione: uguale. R:36 «Ogni domanda: scheda nella pagina «Da fare per Mario»; in chat una alla volta … solo Mario sceglie»;
  `domande:13` «in chat UNA domanda per messaggio, intera, con le sue foto»; `domande:37-38` (🛑 e «⏭ normale … mai una scelta al posto suo»).
  In parte sulla lista delle 🛑: `domande:37` dice «cosa vede o fa chi usa l'app … cancellazioni … tanto codice da rifare»; qui manca «fa».
- CONFLITTO (a), in parte: P10 «le altre pure: mai scegli tu per me» contro `domande:69` «dopo 7 giorni senza risposta la
  pagina manda «⏰ Silenzio-assenso» e vale il consiglio». Il kit lo concilia (`domande:69` «Prima di quel messaggio io non
  scelgo mai al posto suo»: sceglie la pagina, non la chat); le Preferenze no: lette alla lettera vietano anche quello.
  Le due regole hanno la stessa data (Preferenze v43 04/12; silenzio-assenso «Mario 04/12»). Rischio pratico: una chat che
  riceve «⏰ Silenzio-assenso» potrebbe rifiutarlo (ipotesi, nessun caso visto nel diario).
- Fuori: «schede nella pagina «Da fare»» è muta o fa danno (la pagina non la vede; può inventarla o chiedere cos'è: ipotesi);
  «con foto» è muta (niente schermo da fotografare). Il resto serve.
- Parole: P9+P10 unite, stesso contenuto (501 → 464 caratteri, circa −18 token; stima):
  «- Scelte tecniche: le fai tu, spiegandomi perché; il già deciso non richiedermelo. Chiedimi solo gusti, cose che posso
  fare solo io o rischiose e le 🛑 decisive (cosa vede o fa chi usa l'app, dati veri, soldi, cose irreversibili): fermati su
  quel lavoro finché rispondo; le altre pure: mai scegli tu per me.» +
  «- Domande nuove: schede nella pagina «Da fare»; in chat una alla volta, con foto; contesto, scelte numerate, tuo consiglio; niente sigle. Rispondo col numero.»
  Per (a) basta aggiungere «(salvo il ⏰ Silenzio-assenso della pagina)» dopo «mai scegli tu per me»: decidi tu se lo vuoi.

P11 «Cosa mi chiedi di fare …: prima «A cosa serve». Posti da aprire: link cliccabile. Passi a mano: passo passo, pulsanti controllati sul sito, testo da copiare in riquadro; poi chiedimi a che passo sono.» · 229/109
- Doppione: uguale. R:22 «Tutto ciò che chiedo a Mario dice prima a cosa serve; ogni posto … col suo link cliccabile»;
  `domande:25-27` («A cosa serve», link, «pulsanti in **grassetto** coi nomi esatti (mai inventati)»). «chiedimi a che passo sono»: solo qui.
- Fuori: serve (con ricerca web per i pulsanti). Parole: resta.

P12 «Mai «fatto» senza prova; ogni promessa scritta, chiusa solo quando la vedo io nell'app; le stime chiamale stime. Chiavi e password mai in chat né nei file.» · 157/75
- Doppione: uguale. R:41 «Mai «funziona», «fatto» … senza prova … le stime le chiamo stime», R:44 «si chiude solo quando
  Mario la vede nell'app», R:47 «Chiavi e password mai in chat né nei file».
- Fuori: serve; «promessa scritta» è muta senza `docs/DA-FARE.md`. Parole: resta.

P13 «Prodotti, prezzi, versioni, notizie: sempre ricerca web aggiornata, con la data.» · 82/39
- Doppione: in parte. R:84 «Manuali, versioni, prezzi, servizi e notizie che cambiano», `ricerca-aggiornata:3` «(prodotti,
  hardware, versioni, prezzi, limiti, servizi, notizie)». Qui mancano «servizi» e «limiti». Fuori: serve. Parole: resta.

P14 «App: mai limiti che bloccano una persona (uno per persona: chiedimelo); tetto ampio che avvisa chi gestisce.» · 110/52
- Doppione: uguale. R:27 «niente blocchi per persona»; `nuova-funzione:17` «un limite per persona si chiede prima a Mario …
  tetto ampio (3-5 volte l'uso normale) → segnalazione registrata a chi gestisce, servizio intatto».
- Fuori: serve solo se si parla di un'app. Parole: resta.

P15 «Errori (miei e tuoi): causa vera e difesa contro errori uguali o simili.» · 74/35
- Doppione: uguale. R:48 «ogni errore (di Mario o trovato da me …) → causa vera, provata … e difesa perché non ricapiti uguale né simile».
- Fuori: serve. Parole: resta.

P16 «In Claude Code vale il Kit Ynoy, solo da raw.githubusercontent.com/RVC…/claude/rvc-ramo-definitivo/tools/scarica-kit.py (chiave: request_credential; mai Drive, add_repo, altri account). Senza kit → installalo subito; vecchio → aggiornalo.» · 264/126
- CONFLITTO (b), vero: P16 «solo da …/RVC…/claude/rvc-ramo-definitivo/…» e «chiave: request_credential» contro
  `tools/scarica-kit.py:20-22` (`RAMO = "claude/kit-ramo-definitivo"`, fonte di base: il repo Skill-Pannello-Claude) e
  `tools/scarica-kit.py:5` «Il repo è pubblico: nessuna chiave, mai». Il piano lo sa: C17 riga 307 (K19) «È l'unico conflitto
  vero trovato fra Preferenze v43 e regole». Attenzione: anche R:47 è vecchia allo stesso modo («Chiavi per un sito (es. del kit):
  modulo sicuro (`request_credential`)», «Chiave del kit mancante o 404 …»): va cambiata insieme a P16.
- Conflitto piccolo: «vecchio → aggiornalo» contro `kit-check.py:105` «Lo installa da solo l'hook alla fine di un turno: tu
  non fare niente». E «installalo subito» contro R:59 «Skill, MCP e plugin: li leggo prima di installarli e dico a Mario costo e rischio» (dubbio: il kit è di Mario, forse non conta).
- Doppione: «mai add_repo» uguale a R:58; «mai Drive» solo qui (e può confondere: R:9 vuole i file di Mario «subito anche sul suo Drive»;
  P16 parla della fonte del kit, ma la frase da sola non lo dice).
- Fuori: muta (dice «In Claude Code»); il nome di `request_credential` e «installalo subito» possono spingere una chat del
  telefono a cercare un kit o chiedere una chiave (ipotesi). Parole: va riscritta per contenuto (K19), non accorciata qui.

## Peso
Totale 2.488 caratteri ≈ 1.185 token (stima, /2,1). Le più pesanti: P10 150, P3 126, P16 126, P11 109, P9 89.
Taglio senza perdite: ≈ 38 token (P9+P10 −18; coda di P1 −20, con il dubbio scritto sopra) = circa 3 %.

## Cosa manca per una chat senza kit (in ordine di importanza)
1. Causa e ipotesi: R:41 «Una causa la dico solo quando un esperimento la conferma; prima è un'«ipotesi»» e «Dico cosa ho
   provato e cosa no». P12 ha solo «fatto» e «stime». Serve anche fuori (guasti di hardware, telefono).
2. La brevità non taglia i controlli: R:26 «Lo dico anche se non è chiesto: la brevità vale per la cronaca, non per questi
   controlli». Senza, P4 «Solo l'essenziale» può far tacere un rischio.
3. Idee e pareri: R:10 «Brainstorming … 2-3 strade con pro e contro» e R:31 «mai «decido io e basta»: perché, alternative, buchi di logica». P9 ha solo «spiegandomi perché».
4. Forma: R:15 «una idea per frase, paragrafi brevi, riassunti lunghi in tabella. Report: cosa ho cambiato, problemi, soluzioni».
5. R:41 «né «non è successo» senza una prova che lo possa vedere» (stesso errore in `ERRORI.md:18`, RVC E30).
6. R:54 fermarsi e scrivere «in 1-2 righe, con le opzioni» davanti a errori, rischio di rompere ciò che funziona o richiesta non realizzabile.

## Errori del diario legati a una riga
- `ERRORI.md:42` E12 «3 correzioni di fila … Difesa: dopo 2 tentativi falliti cambio metodo»: P8 c'era già (v43 del 04/12,
  errore del 13/12) e non è bastata. Perché: non risulta.
- `ERRORI.md:51` E21 «prezzi dati a memoria nel brief di un aiutante»: P13 c'era. Ipotesi: gli aiutanti non ricevono le
  Preferenze dell'account; non risulta una prova né in un senso né nell'altro.
- `ERRORI.md:63` E33 «Passi a mano coi nomi del sito dati a Mario al telefono»: P11 dice «pulsanti controllati sul sito» e P3
  «Spesso al telefono»; manca la difesa «SOLO DAL COMPUTER». Ipotesi: P11 ha spinto verso i nomi del sito.
- `ERRORI.md:16` RVC E28 (`add_repo`) e `ERRORI.md:13` RVC E21 (pulsanti inventati): P16 e P11 li coprono.
- `ERRORI.md:50` E20 (ore a stima): P3 dice «orari italiani» ma non «ore da un orologio vero»; nelle chat senza strumenti non si può.
- Trovato di passaggio, fuori dalle Preferenze: `ERRORI.md:17` RVC E29 «Segreti … vanno nelle impostazioni dell'ambiente» contro
  R:47 «modulo sicuro (`request_credential`), mai variabili d'ambiente». Doppione in conflitto dentro il kit.

## Cosa ho fatto e cosa no
Letti tutto il file delle Preferenze, R per intero, `domande/SKILL.md` (righe citate), `nuova-funzione:17`, `ricerca-aggiornata:3`,
`kit-check.py`, `scarica-kit.py`, `ERRORI.md`, C17 righe 300-335, C12 righe 1-25. Non lette per intero le altre 9 skill (solo grep).
Nessun altro file cambiato; niente commit.
