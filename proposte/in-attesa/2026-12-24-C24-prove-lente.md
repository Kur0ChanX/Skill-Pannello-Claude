# C24-d · Una prova lenta non è una prova rossa (Kit 130)

**Patch**: `2026-12-24-C24-prove-lente.patch` (`tools/tutte-le-prove.py` e la sua prova; non tocca la guardia; entra SOPRA il 129, da sola sul ramo no).

**Da dove viene**: il giro completo rosso quando la macchina lavora anche ad altro. Il 24/12, con 4 programmi pesanti accanto: 118 prove, 113 verdi, 5 rosse, tutte e cinque solo per tempo scaduto a 240 s, nessun controllo fallito.

**Causa**: il giro non distingueva una prova lenta da una bloccata: scaduto il tempo, rossa.

**Cosa fa adesso**: chi scade si rifà a fine giro, una alla volta, senza niente accanto e col doppio del tempo.
- Verde → riga «LENTA test-… · oltre 240 s nel giro, verde da sola in … s»; il giro resta verde.
- Fallisce → rossa col suo motivo vero. Scade di nuovo → rossa, con tutti e due i tempi.
- Tetto: 900 s in tutto per rifarle; oltre, restano rosse e lo dicono.

**Scartato**: più tempo per tutte. Una prova bloccata fermerebbe il giro più a lungo, e con più carico si tornerebbe da capo.

**Prove**: rossa prima, verde dopo (102 controlli); 6 guasti finti, 6 visti. Verdi anche lavoro, kit-pulito, copia-pubblico, tetti, registro.
**NON BASTA (24/12 23:03)**: giro completo sotto lo stesso carico con la correzione dentro: 9 rosse su 118, 8 solo perché i 900 s per rifarle erano finiti. Patch da rifare: via il tetto, ci si ferma alla prima che scade di nuovo da sola. Fino ad allora NON si applica.
