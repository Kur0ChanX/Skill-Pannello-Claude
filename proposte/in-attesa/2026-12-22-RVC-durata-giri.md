# Durata dei giri fissa in `tools/scegli-giro.py` (segnalata da una chat di RVC, 22/12/2026 01:37)
- **Cosa succede**: `DURATA['blacksmith'] = 17` minuti (misura di ottobre). In RVC i giri veri (2 processori, ~680 prove nel browser) sono durati 62 min (v172, 11/12), 62 min (v178, 21/12) e ~91 min (v182, 22/12): numeri della chat, non ricontrollati qui.
- **Effetto**: l'ora di fine detta a Mario è sbagliata, e la riserva «almeno 2 giri» conta 34 minuti invece di oltre 120.
- **Correzione proposta**: la durata si legge dal progetto (es. `.claude/progetto.json`), meglio ancora dalla media degli ultimi giri veri; il valore fisso resta solo dove non c'è ancora un giro. Ricontrollare anche `DURATA_CORSIA`.
- **Prova**: rossa con un progetto finto che ha giri da 62 minuti (oggi dice 17), verde dopo.
- Rossa (strumento del kit): serve il sì di Mario.
