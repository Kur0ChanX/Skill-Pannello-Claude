# C24-zx · Gli allineamenti vedono l'icona attaccata alla sua scritta (Kit 130)

**Patch**: `2026-12-24-C24-icona-attaccata.patch` (`tools/allineamenti.mjs`, la sua prova, una riga della skill `nuova-funzione`; non tocca la guardia; si mette sopra il 129, dopo o prima di `errori-ripetuti`).

**Da dove viene**: RVC Main r176, 24/12 (trovato dalla chat Concierge): 4 tasti con l'icona a 0 px dalla scritta, detti «a posto» e andati online.

**Causa, controllata nel codice**: il controllo «staccato» guardava solo i figli di una riga flessibile. Una scritta nuda (lettere senza un contenitore loro) non è un figlio: non la vedeva in un tasto `inline-block` e nemmeno in uno `flex`, caso che la segnalazione non diceva.

**Cosa fa adesso**: per ogni icona (`svg` o `img`, alta al massimo 64 px) misura lo spazio con la scritta prima e dopo, sulla stessa riga: almeno 4 px; almeno 2 dentro un tasto piccolo (fino a 160 × 64: lì il file diceva già «è grafica sua») o con uno spazio scritto in mezzo.
**Non segnala**: «icona», (icona …), icona seguita da un punto, tasti a segmenti, icone messe sopra, scritta a capo sotto l'icona, `data-allinea="libero"`.

**Prove**: 7 scene storte, 7 corrette, 7 da non segnalare; rosse prima, verdi dopo; 7 guasti finti, 7 visti. Su 4 pagine pubbliche vere (Wikipedia, GitHub, MDN, Python), a 390 e 1366 px: una sola segnalazione, giusta (guardata nella foto).
**Non provato**: l'app di RVC. Dopo il Kit 130 lì può uscire qualche rosso nuovo: è un'icona attaccata davvero o un caso da aggiungere qui.
