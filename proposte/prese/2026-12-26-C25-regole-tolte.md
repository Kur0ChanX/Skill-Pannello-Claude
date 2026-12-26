# C25 · Via gli ultimi resti delle regole tolte (motori, aiutanti, pannello)

- Da: chat «NZXT LOCALE CASA», 26/12/2026, due messaggi. Riferisce Mario: «rimane rumore su claude su regole tolte… la riga del motore alla fine delle sessioni cè ancora». Il suo sì di là vale per MANDARE la proposta, non per applicarla.
- Patch 1 (`2026-12-26-C25-regole-tolte.patch`, 13 file): `piano.py` dice solo «🛑 Ora metti Opus», un «2» da solo non sceglie più Fable, via i rami morti dei 20 minuti di silenzio; `spreco-token.py` 3 aiutanti per tutti; `aiutanti.py`, `workflow-motore.py`, skill `chat-parallela` senza Sonnet né «Fable solo col piano»; `controlla-nuova-sessione.py` segue l'Opus della chat (riserva `claude-opus-5-6`); «Bacheca del mattino» → «📊 Quadro».
- Patch 2 (`2026-12-26-C25-regole-tolte-guardia.patch`, 🔒: guardia in due copie e skill `compattazione`): l'impegno lo sceglie Mario dal selettore; niente `/compact` a mano al cambio di motore.
- Controllato qui: base 67646ddc, si applicano con `git apply --unidiff-zero`, 16 impronte uguali su 16. Prove del kit in una copia: esito nel diario di C25.
- Rosse: vogliono il sì di Mario dato qui, e per la guardia un sì in ogni progetto.
