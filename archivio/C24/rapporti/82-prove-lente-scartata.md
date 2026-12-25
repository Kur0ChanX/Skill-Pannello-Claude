> ⛔ **NON APPLICARE** (25/12 00:37): giro sotto carico ancora rosso, 111 verdi su 118 (`archivio/C24/rapporti/81-giro-sotto-carico.md`). Strada nuova: contare il lavoro del processore, non l'orologio.

# C24-d · Una prova lenta non è una prova rossa (Kit 130)

**Patch**: `2026-12-24-C24-prove-lente.patch` (`tools/tutte-le-prove.py`, la sua prova e `tools/test-prove-nel-finto.py`; non tocca la guardia; entra SOPRA il 129, da sola sul ramo no).

**Da dove viene**: il giro completo rosso quando la macchina lavora anche ad altro. Il 24/12, con 4 programmi pesanti accanto: 118 prove, 113 verdi, 5 rosse, tutte e cinque solo per tempo scaduto a 240 s, nessun controllo fallito.

**Causa**: il giro non distingueva una prova lenta da una bloccata: scaduto il tempo, rossa.

**Cosa fa adesso**: chi scade si rifà a fine giro, una alla volta, senza niente accanto e col doppio del tempo.
- Verde → riga «LENTA test-… · oltre 240 s nel giro, verde da sola in … s»; il giro resta verde.
- Fallisce → rossa col suo motivo vero. Scade di nuovo → rossa, con tutti e due i tempi, e ci si ferma lì: le altre scadute restano rosse e dicono perché. Una prova bloccata davvero costa quindi una volta sola.
- Le prove lunghe per natura (900 s) si rifanno col loro tempo, non col doppio.
- `tools/test-prove-nel-finto.py` lancia prove dentro di sé con un limite suo: da 170 a 340 s.

**Scartato**: più tempo per tutte (una bloccata fermerebbe il giro più a lungo). Un tetto di 900 s in tutto per rifarle: provato sotto carico il 24/12, se ne rifacevano 2 su 10 e il giro restava rosso (109 verdi su 118).

**Prove**: rossa prima, verde dopo (104 controlli); 7 guasti finti, 7 visti.
**Manca**: il giro completo sotto carico con questa forma, senza altre prove accanto. Fino ad allora NON si applica.
