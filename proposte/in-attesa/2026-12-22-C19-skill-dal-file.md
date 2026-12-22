# Le skill si leggono dal file (C19, G4)
**Cosa è successo.** Una skill aperta con lo strumento Skill torna INTERA in chat dopo ogni riassunto e si ripaga a ogni passo. Misura sul registro (voci `invoked_skills`): media 1.664-5.536 caratteri nei giorni dal 18 al 21/12, 20.398 il 22/12 (`pr` 11.804 + `nuova-regola` 11.217), per 1.358 passi. Costo stimato: circa 4-5 dollari quel giorno.
**La correzione.** `docs/kit-progetto/REGOLE.md`, seconda frase: le skill si leggono per intero dal file, non con lo strumento. Dopo un riassunto il testo esce dalla chat e, se serve, si rilegge.
**Il rischio.** Dopo un riassunto la skill non c'è più: a metà di un lavoro lungo va riletta. Accettabile: la regola dice già di leggerla prima di quel lavoro.
**La prova.** `test-tetti.py`, `test-rimandi-regole.py` e `test-kit-check.py` verdi. Il numero da guardare dopo: caratteri medi di `invoked_skills` al giorno.
**Classe.** Rossa (regole): aspetta il sì di Mario, nel gruppo con `C19-pagella-giusta` e `C19-guardia-python`.
