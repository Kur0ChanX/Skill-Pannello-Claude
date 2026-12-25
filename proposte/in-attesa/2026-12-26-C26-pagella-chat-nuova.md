# La pagella dei consumi non cade più in una chat appena nata (C26)

**Cosa è successo.** `python3 -I tools/registro.py pagella` si fermava con «no median for empty data» quando in una chat il contesto non era mai cresciuto (visto il 24/12 e il 25/12).
**La causa.** `tools/gemello-token.py`, `delta_med`: controllava la lista intera, non quella filtrata, che può essere vuota.
**La correzione.** Il controllo sulla lista filtrata; senza passi in crescita vale 0.
**La prova.** `tools/test-gemello-token.py`, caso `prova_ferma`: rossa prima, verde dopo. File: `.patch` con lo stesso nome.
