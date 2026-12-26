# C23 · La regola su Gemini coi nomi nuovi

- Cosa è successo: Google ha cambiato i nomi dei motori. La regola dice «solo Flash, mai Pro né Lite», ma nella famiglia Gemini 4 «Flash» e «Pro» non ci sono più: una chat può scegliere male. Segnalata da Jona Main il 23/12.
- Letto dalle pagine ufficiali il 26/12/2026: `archivio/C23/2026-12-26-nomi-gemini.md`.
- Correzione (`2026-12-26-C23-nomi-gemini.patch`, una riga di `.claude/skills/ricerca-aggiornata/SKILL.md`): stessi divieti di Mario del 21/12, livelli detti per quello che sono (di mezzo, alto, leggero) coi nomi di oggi; pensiero basso scritto nella chiamata; controllo sui nomi ritirati, che possono passare al Lite senza errore.
- Prova: è testo di una skill, la segue Claude. `git apply --check` esce 0. Dopo: `tools/test-rimandi-regole.py` e le prove del kit col numero nuovo.
- Rossa: vuole il sì di Mario (B500).
