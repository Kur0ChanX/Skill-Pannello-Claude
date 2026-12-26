# La riga di una prova rossa dice sempre il perché (C29)
- Cosa è successo: il Kit 136 si è fermato di là su `test-kit-check.py` e alla casa è arrivato solo «esce 1», senza motivo.
- La correzione, in due pezzi: (1) la riga ROSSA porta la prima riga FALLITA: già nel ramo col commit 036f14de; (2) se FALLITA non c'è, porta l'ultima riga scritta: è nella `.patch` qui accanto.
- La prova: `tools/test-tutte-le-prove.py`, 108 controlli verdi col pezzo 2; senza, il caso «caduta senza FALLITA» è rosso.
- Il sì: MANCA per tutti e due. Il file `approvate/2026-12-26-C29-esito-si.md` porta la frase di Mario delle 16:11, che parlava dei lavori dimenticati e non di questo programma: non vale come sì. Finché Mario non risponde il Kit 136 non esce, perché `tools/tutte-le-prove.py` viaggia nei progetti.
