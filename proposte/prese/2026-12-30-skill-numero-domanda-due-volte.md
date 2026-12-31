# Un numero di domanda dato due volte · dalla chat Skill · 30/12/2026

Colore: **rossa** (cambia due strumenti). Aspetta il sì di Mario col Kit 150.

**PRESA col Kit 149** (sì di Mario 31/12/2026 02:20, MC532).
- **Cosa succede**: `tools/numero-scheda.py` cerca il numero più alto in Da fare, nelle fatte, nei lavori in corso e nel conto, ma non fra i file di `docs/domande/`. Se il conto non ha quel numero e la riga è già uscita, lo ridà. Poi `tools/domanda.py:313` apre il file in scrittura senza guardare se c'è: la domanda vecchia sparisce dal file (resta in git).
- **Visto dal vivo** nella chat Skill (30/12): la B7 del 22/12 coperta da una nuova; rimessa da git, la nuova è B8.
- **Prova rossa, qui il 30/12**: progetto finto con `docs/domande/B7.txt` e il conto fermo a 6 → `numero-scheda.py --guarda` dà «B7». Verde = «B8». La scrittura sopra il file è letta nel codice, non rifatta.
- **Correzione**: (1) nel numero più alto anche i nomi dei file in `docs/domande/`, con qualunque lettera; (2) `domanda.py` si ferma, senza scrivere, se il file c'è già.
- **Rischio**: basso. Da provare insieme al cambio di lettera (B520 → MC520), che rinomina quei file.
- **Mod Claude oggi non è toccata**: il conto è a 531, sopra tutti i file.
