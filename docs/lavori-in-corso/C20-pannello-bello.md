# C20 · Pannello Sessioni 0.12: ordinato per urgenza

**Parole di Mario (22/12 11:19, intere):** «Adesso io il pannello sessioni, quello che sta solo nel computer, io non lo vedo perché sono dal telefonino, però mi raccomando, fallo bello ordinato, chiaro, proprio deve essere una piccola opera d'arte, curata bene, non amatoriale, fallo proprio fatto bene, senza cose doppie, in base tutto alle priorità, che devo vedere a colpo d'occhio le cose in base alla priorità di urgenza, tutto chiaro, schematico, ripeto, super ordinato, fatto con cura e intelligenza.»

**Mario 22/12 11:22 (parole intere):** «Mi raccomando, cura anche il colpo d'occhio del pannello sessioni del PC, cioè deve essere anche un ordine visivo, ci deve essere come impaginazione, come colori, come ordine proprio, ordine in generale. E poi deve essere performante, deve essere funzionale, proprio mi deve dare una grossa mano.»

**Mario 22/12 11:24 (parole intere):** «studiati una bella grafica super ordinata e molto professionale e moderna, molto moderna, come se fosse, dai, futuristica. Cioè, andiamo al passo con i tempi e guardiamo anche oltre che cosa si può fare per la voglio proprio curata e a colpo d'occhio vedo subito quello che mi interessa, senza avere un disordine e un caos.»

**Mario 22/12 11:38 (parole intere, risposta alla B411):** «sì, e metti anche le risposte col clic Per attenzione futuristica intendo cioè non solo i colori, ma la grafica. Adesso è fatto tutto molto scuro e riesco a differenziare meno le cose, e meno visivamente, e meno intuitivo, ecco, con i colori così scuri. Quando dicevo futuristica dicevo a livello proprio di disegno, di template, ecco, super moderno. Però i colori li hai praticamente tolti tutti e sembra tutta la stessa cosa. Non riesco bene a differenziare, non è schematico, non lo vedo ordinato.»
- Deciso: risposte col clic SÌ (punto 14 della specifica). Il disegno scuro NO: troppo scuro, colori tolti, gruppi tutti uguali. «Futuristico» = la struttura, non il buio. Quindi: colori pieni, icone, gruppi che si riconoscono da soli. I punti 1, 6, 10 e 12 si riscrivono sul disegno scelto con la domanda nuova.

## Cosa non va oggi (letto dal codice, 0.11.2)
- Una chat può stare in 4 posti: «Errori», «Lavorano», «Da fare per te», «In cima» e poi «Tutte».
- L'urgenza è spezzata: gli errori sopra, chi lavora in mezzo, le domande sotto.
- 3 tasti su ogni riga, 5 filtri per tipo, un menu d'ordine e «Una alla volta»: molto rumore per scegliere un ordine che può essere uno solo.
- I numeri in alto contano TUTTE le chat del progetto (es. 214), non quelle che aspettano Mario.

## Specifica
1. **Testata**: un anello luminoso col numero grande delle cose che aspettano Mario, diviso per urgenza (rosso, giallo); accanto le tre righe «da fare adesso», «ti chiedono», «chat al lavoro», che sono anche la legenda dei colori. I conti stanno SOLO qui: i titoli dei gruppi non li ripetono. Zero: anello verde intero, «Niente ti aspetta».
2. **Progetti**: pallino di colore, nome corto, numero = cose che aspettano Mario (non le chat).
3. **Adesso** (rosso): permessi, decisive 🛑, chat in errore o bloccate.
4. **Ti chiedono** (giallo): domande e passi a mano. Prima le chat ferme per Mario, poi le più vecchie. Da più di un giorno: tempo in giallo.
5. **Lavorano** (verde): una riga per chat, cosa fa, da quanto.
6. **In fondo**: quattro caselle uguali (Da provare, Più tardi, Fatte, Forse perse; a zero sono spente) e la ricerca fra tutte le chat, che dentro ha fissate, chiuse e catene.
7. **Una chat sta in un posto solo**, il più urgente che merita; più cose della stessa chat stanno nella stessa scheda.
8. **Clic sulla scheda** = si apre: testo intero, scelte, e solo lì i tasti «Apri la chat», «Fatto», «Più tardi».
9. La domanda di QUESTA chat resta in cima, com'è oggi, nella stessa forma.
10. **Aspetto**: sfondo quasi nero suo, bordi sottili, angoli tondi, niente emoji; il colore non è mai da solo, c'è sempre la scritta. Da provare sull'app del PC col tema chiaro.
11. **Impaginazione**: una colonna sola, margini uguali, spazi sempre dalla stessa scala, tre grandezze di testo (titolo, riga, nota). Tempi e numeri allineati a destra.
12. **Colori**: tre soli colori di urgenza (rosso, giallo, verde) e un pallino per progetto; tutto il resto neutro.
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

PUNTO ESATTO (22/12 11:39): ASPETTO MARIO: quale disegno (1 = B a corsie; 2 = A a blocchi; 3 = corsie con sfondo chiaro; 4 = nessuno). Risposte col clic già decise. Poi: riscrivere i punti 1, 6, 10, 12, prova rossa «una chat in un posto solo», funzione pura che divide in gruppi, disegno in sessioni/hooks/register.tsx, misura con 2000 chat finte, foto dal codice vero prima di pubblicare la 0.12.0.
