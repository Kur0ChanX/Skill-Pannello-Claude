# C24-f · Ponte del riassunto: mai più muto, mai più vecchio (rossa: codice di hook)

Prende il posto di `2026-12-23-C24-ponte-ordine` (il suo contenuto è qui dentro). Patch: `2026-12-24-C24-ponte-nuovo.patch` (da `555bf4d9`; entra anche sulla punta del ramo). Storia e rapporti: `archivio/C24/rapporti/` 27, 29, 34, 37.

## Cosa è successo
1. **Ponte muto.** Con la chat pesante (oltre 200 MB) `prima` rileggeva tutto: 0,8 → 23,7 s in sei giorni, tetto 30 s. Fermato dal motore, non lasciava lo stato, e il giro dopo era uguale. In RVC circa 40 riassunti senza ponte; qui 3 pezzi scaduti fra il 23 e il 24/12.
2. **Ponte vecchio.** In 40 riassunti su 72 il riassunto si prepara in sottofondo e la chat lavora ancora, fino a 22 minuti. Il ponte restava fermo a `prima`. Riassunto n. 78: «ULTIMA RICHIESTA VERA» era una frase di 22 minuti prima; la vera era 208.942 byte prima della fine del registro e il soccorso ne guardava 200.000.
3. **Ordine sbagliato** (da RVC): `fondi` leggeva prima la storia e poi il registro e poteva dare come ultima una richiesta di due giorni prima.
4. **Nove difetti** trovati da una rilettura avversaria: pronto vecchio preso per buono, numero del riassunto sbagliato in silenzio, attese senza limite, un errore qualsiasi = nessun ponte, e altri.

## La correzione
- **Niente in un hook cresce col peso della chat**: oltre 60 MB lo stato lo fa un processo a parte, l'hook legge solo la fine del registro.
- **Il ponte descrive il registro di adesso**: il pronto di `prima` dice fin dove ha letto (byte); se dopo c'è lavoro, `dopo` rifà il calcolo; se il calcolo cade esce il pronto con la riga «FERMO ALLE».
- **Mai muto**: un errore o un taglio danno un ponte corto con l'ultima richiesta vera e il comando per il resto; la riga del diario si scrive sempre.
- Ordine giusto fra storia e registro; contatore delle versioni scritto in un colpo; numero «?» quando non si sa, invece di un numero sbagliato.

## Prove
- Rosse prima, verdi dopo: 28 prove nuove del rinfresco, più quelle dei difetti; tolta ogni difesa la sua prova torna rossa.
- Misure mie del 24/12 sul registro vero (217 MB) in una copia: `prima` 0,17 s, `dopo` 0,19 s, `dopo2` 0,27 s; lo stato si ricostruisce in 3,3 s. Sul riassunto n. 79 il ponte nuovo dice «tratto 02:04→02:53» e «il riassunto si ferma alle 02:35»; il vecchio si fermava alle 02:35.
- Le tre prove (`test-ponte-riassunto`, `test-cerca-chat`, `test-avvio-check`) e il giro completo: esito nel file del lavoro `docs/lavori-in-corso/C24-fable-dalla-radice.md`.

## Non provato
- L'hook dentro un riassunto vero del motore: si vede al primo riassunto di questa chat dopo che la correzione è nel ramo, prima che il kit esca.
- Il registro di RVC (366 MB): lo prova RVC all'arrivo del kit.

## Cosa cambia per chi usa le chat
Dopo un riassunto la chat riparte dalla richiesta giusta anche quando ha lavorato mentre il riassunto si preparava, e non resta più senza ponte nelle chat lunghe.
