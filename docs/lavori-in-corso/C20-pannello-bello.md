# C20 · Pannello Sessioni 0.12: ordinato per urgenza

**Parole di Mario (22/12 11:19, intere):** «Adesso io il pannello sessioni, quello che sta solo nel computer, io non lo vedo perché sono dal telefonino, però mi raccomando, fallo bello ordinato, chiaro, proprio deve essere una piccola opera d'arte, curata bene, non amatoriale, fallo proprio fatto bene, senza cose doppie, in base tutto alle priorità, che devo vedere a colpo d'occhio le cose in base alla priorità di urgenza, tutto chiaro, schematico, ripeto, super ordinato, fatto con cura e intelligenza.»

**Mario 22/12 11:22 (parole intere):** «Mi raccomando, cura anche il colpo d'occhio del pannello sessioni del PC, cioè deve essere anche un ordine visivo, ci deve essere come impaginazione, come colori, come ordine proprio, ordine in generale. E poi deve essere performante, deve essere funzionale, proprio mi deve dare una grossa mano.»

**Mario 22/12 11:24 (parole intere):** «studiati una bella grafica super ordinata e molto professionale e moderna, molto moderna, come se fosse, dai, futuristica. Cioè, andiamo al passo con i tempi e guardiamo anche oltre che cosa si può fare per la voglio proprio curata e a colpo d'occhio vedo subito quello che mi interessa, senza avere un disordine e un caos.»

**Mario 22/12 11:38 (parole intere, risposta alla B411):** «sì, e metti anche le risposte col clic Per attenzione futuristica intendo cioè non solo i colori, ma la grafica. Adesso è fatto tutto molto scuro e riesco a differenziare meno le cose, e meno visivamente, e meno intuitivo, ecco, con i colori così scuri. Quando dicevo futuristica dicevo a livello proprio di disegno, di template, ecco, super moderno. Però i colori li hai praticamente tolti tutti e sembra tutta la stessa cosa. Non riesco bene a differenziare, non è schematico, non lo vedo ordinato.»
- Deciso: risposte col clic SÌ (punto 14 della specifica). Il disegno scuro NO: troppo scuro, colori tolti, gruppi tutti uguali. «Futuristico» = la struttura, non il buio. Quindi: colori pieni, icone, gruppi che si riconoscono da soli. I punti 1, 6, 10 e 12 si riscrivono sul disegno scelto con la domanda nuova.

**Mario 22/12 12:14 (parole intere, risposta alla B412):** «Allora, va bene come tuo consiglio, avrei semplicemente fatto i colori più meno pastello, cioè più moderni. Così sembra proprio un gioco per bambini. E anche la parte di sotto, quella in attesa, differenziali un po'. La parte finale, quella dove c'è scritto da provare più tardi, fatte, forse perse.»
- Deciso: disegno B a corsie, colori meno pastello e più moderni, le quattro caselle in fondo ben diverse fra loro. Disegno finale: `archivio/C20/7-disegno-scelto.png` e `8-disegno-scelto-riga-aperta.png` (codice: `archivio/C20/lavoro/disegno-scelto.cjs`).

## Cosa non va oggi (letto dal codice, 0.11.2)
- Una chat può stare in 4 posti: «Errori», «Lavorano», «Da fare per te», «In cima» e poi «Tutte».
- L'urgenza è spezzata: gli errori sopra, chi lavora in mezzo, le domande sotto.
- 3 tasti su ogni riga, 5 filtri per tipo, un menu d'ordine e «Una alla volta»: molto rumore per scegliere un ordine che può essere uno solo.
- I numeri in alto contano TUTTE le chat del progetto (es. 214), non quelle che aspettano Mario.

## Specifica
1. **Testata**: «N cose ti aspettano» e il tasto aggiorna; sotto i progetti, quadratino di colore e nome. Zero: «Niente ti aspetta».
2. **Progetti**: pallino di colore, nome corto, numero = cose che aspettano Mario (non le chat).
3. **Adesso** (corsia rossa, fulmine): permessi, decisive 🛑, chat in errore o bloccate. Ogni corsia: a sinistra la fascia piena con icona, numero e nome, a destra le righe. Il numero sta SOLO lì.
4. **Ti chiedono** (giallo): domande e passi a mano. Prima le chat ferme per Mario, poi le più vecchie. Da più di un giorno: tempo in giallo.
5. **Lavorano** (verde): una riga per chat, cosa fa, da quanto.
6. **In fondo**: quattro caselle, ognuna col suo colore e la sua icona (Da provare blu, Più tardi viola, Fatte grigio, Forse perse prugna), nome e numero; a zero sono spente. Poi la ricerca fra tutte le chat, che dentro ha fissate, chiuse e catene.
7. **Una chat sta in un posto solo**, il più urgente che merita; più cose della stessa chat stanno nella stessa scheda.
8. **Clic sulla scheda** = si apre: testo intero, scelte, e solo lì i tasti «Apri la chat», «Fatto», «Più tardi».
9. La domanda di QUESTA chat resta in cima, com'è oggi, nella stessa forma.
10. **Aspetto**: sfondo blu ardesia, righe chiare, angoli poco tondi, icone a linea sottile; il colore non è mai da solo, c'è sempre la scritta. Da provare sull'app del PC col tema chiaro.
11. **Impaginazione**: una colonna sola, margini uguali, spazi sempre dalla stessa scala, tre grandezze di testo (titolo, riga, nota). Tempi e numeri allineati a destra.
12. **Colori**: rosso `#c4163a`, ambra `#f29a02` con scritta `#231500`, petrolio `#007a6c`, sfondo `#1a1f2b`, caselle `#2a3142`, righe `#f6f7f9`; in fondo `#0062c4`, `#5b3fd1`, `#566074`, `#a8325f`; progetti Jona `#a35a00`, Mod Claude `#5b3fd1`, RVC `#0062c4`.
13. **Veloce**: si apre con l'elenco salvato e si aggiorna dopo; di ogni cassetto chiuso si calcola solo il numero; al massimo 60 righe disegnate. Si misura prima e dopo con 2000 chat finte.
14. **Una grossa mano** (idea, la decide Mario): dentro la scheda ogni scelta numerata è un tasto; il clic copia la risposta («B38: 1») e «Apri la chat» porta lì, resta da incollare.
- **Spariscono** (coperti dall'ordine unico): filtri per tipo, menu «Ordine», «Una alla volta», «In cima».
- **Resta uguale sotto**: letture, memoria comune, postino, aggiornamento da solo. Cambia solo il disegno, più una funzione pura che divide in gruppi, con le sue prove.

## Come fanno i migliori (ricerca del 22/12/2026)
- Linear, «A calmer interface for a product in motion» (linear.app/now/behind-the-latest-design-refresh): chi non serve adesso si abbassa di tono; meno icone, più piccole.
- NN/g, gerarchia visiva e cruscotti: togliere il superfluo vale più che aggiungere enfasi; rosso solo per gli avvisi; mai il solo colore.
- Cuelore, 12 cruscotti (17/12/2026): un numero grande in cima, colore solo col significato, il resto al clic.
- Cosa permette l'app del PC (tipi del motore 2.1.355): `Svg` (anche animato), `Button` che contiene una scheda intera, `$.ui.copy`.

## Prove da fare
- Prova rossa prima: la stessa chat con errore, domanda e lavoro in corso compare UNA volta. Ordine dei gruppi. Zero cose. 60 cose. Titolo lunghissimo. Senza rete.
- Foto dal codice vero (non dal disegno) prima di pubblicare; `tools/allineamenti.mjs`.

## Diario
- 22/12 11:22 · Disegno fatto con dati di esempio (`archivio/C20/lavoro/primo-disegno.png`), allineamenti a posto a 430 px. Codice non ancora toccato.
- 22/12 11:24 · Secondo disegno, moderno, dopo le parole di Mario: `archivio/C20/lavoro/secondo-disegno-*.png`, allineamenti a posto a 430 px.
- 22/12 11:32 · Disegno moderno e domanda mandati a Mario (riga in Aspetta Mario).

- 22/12 11:38 · Terzo disegno, due strutture a colori pieni: A a blocchi chiari, B a corsie blu (`archivio/C20/4`, `5`, `6`). Allineamenti a posto a 444 px.
- 22/12 12:19 · PASSO 1 FATTO: sessioni/hooks/corsie.ts (corsie, scelte, risposta: solo logica) e corsie.test.ts, 13 prove; rosse se si toglie la regola «una chat in un posto solo». File a parte perché register.tsx è a 164 mila caratteri e i pannelli vecchi rifiutano file oltre 200 mila; va aggiunto all'elenco «file» di pubblicata.json (tetto 12) con la 0.12.0. Decisioni: ogni cosa è una riga, le cose della stessa chat vicine; una chat con una 🛑 porta in Adesso tutte le sue cose; i 🔎 solo nella casella Da provare; le cose oltre 7 giorni restano una riga «altre N più vecchie» in fondo a Ti chiedono (mai nascoste in silenzio).
- 22/12 12:36 · PASSI 2, 3 e 4 FATTI. Disegno in `sessioni/hooks/disegno.tsx` (solo aspetto), collegato in `register.tsx` (da 163 a 145 mila caratteri: via filtri per tipo, menu Ordine, Una alla volta, In cima). 44 prove, 4 file (`corsie`, `disegno`, `lettura`, `aggiorna`): il pannello vero montato con chat finte, clic compresi. Allineamenti a posto a 380, 460, 620 px.
- 22/12 12:36 · Velocità con 2000 chat finte, un disegno: prima 257 ms, dopo 40 ms (stessa macchina, mediana di 12; i conti sui titoli si fanno una volta sola).
- 22/12 12:36 · Difetti vecchi trovati dalle prove e corretti: le domande col codice («DOMANDA B7») e i blocchi in grassetto non venivano lette; «Aspettano te» col formato di oggi pure; chat rimpiazzate («r52» → «r53») e titoli gialli non riconosciuti; scelte «1 · **Testo**» vuote; senza rete diceva «Niente ti aspetta»; stessa domanda (stesso codice) in due chat contata due volte.
- 22/12 12:36 · Scelte mie: «ferma» = solo quello che dice il server (il giallo ce l'hanno tutte le chat con una domanda); sotto ogni scelta anche la sua spiegazione; `tools/test-manda-pannello.py` controlla i nomi dei clienti in tutti i file del pannello.
- Foto dal codice vero: `archivio/C20/9`, `10`, `11` (albero vero di `ui.drawn()` tradotto in pagina da `archivio/C20/lavoro/albero.cjs`: spazi e caratteri dell'app del PC sono una stima).

- 22/12 16:20 · MARIO: «sì, pubblica il pannello nuovo» (B413 = 1). Giro intero del commit f02ad3b verde (92 su 92, 78 su 78), da rifare sull'ultimo.
- 22/12 16:22 · Versione pronta in locale (worktree pub-w della scratchpad): 88182d9 file, 33bc82a puntatore, da main 5278466; test-pubblicata verde. Salto dalla 0.11.2 installata alla 0.12.0 provato con rete e disco finti: 6 file, il codice penultimo, il numero per ultimo. I file di prova non vanno su main.
- 22/12 16:26 · PUBBLICATA la 0.12.0: giro intero su 7c15be1 verde (92 su 92, 78 su 78), PR 4 unita con merge (8b88d5d), robot «Manda il pannello» verde, da fuori kit-ynoy 72b5fa28c505 con 6 file su 6 uguali, casa finta passata da sola da 0.11.2 a 0.12.0. Ramo riallineato a main.
- 22/12 16:47 · MARIO 22/12 16:46 (intero): «mi piace molto le chat cliccabili e mi piacerebbe avere anche le domande cliccabili e ti manda nella chat e nella pagina della domanda completa». Oggi (0.12.0): un tocco sulla riga la apre lì sotto col testo intero, le scelte e «Apri la chat ↗» (disegno.tsx, dentro e riga).
- 22/12 16:49 · MARIO 22/12 16:48 (intero): «anche nelle sessioni non solo pannello»; 16:49 (intero, con la foto del mio «DA FARE TU» dove «Main r76» è un link): «come hai fatto qui ma migliorando ulteriormente». SCELTA MIA: la «pagina della domanda» = docs/domande/B<n>.md su GitHub, perché tools/domanda.py salva già lì ogni domanda intera (oggi .txt), vale in ogni progetto, zero token, va anche col repo privato (Mario entrato in GitHub); scartata la pagina web claude.ai/artifact (gli strumenti qui sono vietati, andrebbe riscritta a ogni domanda). Un link apre UN posto: quindi due link, chat e domanda, e in testa alla pagina il link alla chat. Esempio vero: B414.md.
- 22/12 17:44 · B414 = 1 (MARIO 17:40, intero: «sì, in tutte le chat e nel pannello»), poi MARIO 17:4x (intero, con la foto della pagina GitHub): «Se clicco la domanda mi apre questa pagina, non mi apre la pagina della sessione che mi fa vedere la domanda.» FRAINTESO MIO: «pagina della domanda completa» = la chat aperta dove si vede la domanda. SCARTATA la pagina GitHub (B414.md e tools/pagina-domanda.py tolti, mai pubblicati nel kit). FATTO PROVATO (guida di Claude «Open the Claude mobile app with a link», 06/05/2026, e code.claude.com/docs/en/mobile, letti il 22/12): un link apre la SESSIONE (claude.ai/code/session_…), nessun parametro per un messaggio preciso; quindi la domanda deve stare in fondo all'ultimo messaggio. Fatto nel codice, non ancora su GitHub nel kit: avvio-check.py link_chat e voce_coi_link (tutta la voce di «Aspettano te» è un link alla chat, dal contatore .claude/riassunti/<Nome>.json), nome della chat anche per le catene vecchie.
- 22/12 17:52 · KIT: d0e097a su GitHub (voci di «Aspettano te» = link alla chat; skill domande: ogni chat o domanda nominata è un link), prove 90 su 90, Kit 115 in uscita dal robot. PANNELLO pronto nel ramo, NON pubblicato: disegno.tsx, il titolo è il link alla chat (↗ con spazio che non va a capo), a destra un tasto con la freccetta apre e chiude le risposte; tolto «Apri la chat ↗» da dentro (doppione); 47 prove con la foto, 46 senza; allineamenti a posto a 380, 460, 620; foto archivio/C20/12-domande-cliccabili.png. Scartato il tasto con scritto «Rispondi»: schiacciava la riga.
- 22/12 18:17 · Mario 18:12 (video): «i link, quelli blu, clicco ma non aprono proprio, cioè nessuno funziona, mi aprono anche pagine». VISTO nel video: B416 e B415 toccati 5+3 volte, niente (link alla chat già aperta); B25 → «Impossibile caricare · Questa sessione non è disponibile» (chat dell'account vecchio; get_session: not found). CORRETTO: avvio-check.py voce_coi_link (chat aperta → «è in questa chat»; altro account → «rispondi qui»; stesso account → link), skill domande, E77; pannello: la riga della chat aperta non è un link, il titolo apre le risposte, scritta «questa chat»; prove nuove nei due posti. Account riconosciuto dai primi 7 segni dell'id (461 commit Rwcxc 12-18/12, 641 WTjqU dal 18/12): ipotesi forte, se cambia si perde solo un link. La scritta grigia nella casella («sì, pubblica il pannello e metti la domanda in fondo») è un suggerimento dell'app: NON è una risposta.

PUNTO ESATTO (22/12 18:17): Giro intero e push della correzione (file del sì 2026-12-22-C20-link-che-si-aprono.md nello stesso push) → Kit 116, controllarlo con attendi-kit.sh 116. Poi aspetta B416 🛑 (pannello 0.13.0) e B415 (domanda in fondo), passi scritti nel punto esatto delle 17:52 qui sopra.
