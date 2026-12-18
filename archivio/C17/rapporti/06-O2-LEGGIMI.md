# C17 · O2 dall'Officina (18/12, 15:26-15:37): confronto Kit 76 puro / Kit 81 / questo ramo

- `06-O2-a-elenco.txt`: 157 file, classe (U uguale · N solo nostro · R cambiato in RVC · D cambiato da tutti e due · M solo noi · S modello con segnaposto) e impronta sha256/16 del file del Kit 81. sha256 intera giusta.
- `06-O2-d-IMPRONTE.txt`: impronte del pacchetto del Kit 81. sha256 intera giusta.
- `06-O2-b-differenze.patch`: Kit 76 puro → Kit 81, dei 18 file R e D (intestazioni «a.percorso», senza «/»). La sha256 intera non torna (62.089 byte invece di 62.098: ipotesi, caratteri persi nel trasporto). Prova file per file (applicata e confrontata con l'impronta di `a-elenco`): 12 su 18 danno il file giusto del Kit 81. Non provati, perché qui manca la base «Kit 76 puro» del pacchetto: `da-solo.py`, `settings.json`, `chat-parallela/SKILL.md`, `PROPOSTE.md`, `REGOLE.md`, `test-da-solo.py`. Al trasloco (K4) quei 6 si prendono interi dalla fonte.
- `06-O2-c-differenze-modelli.patch`: nostro file → modello del Kit 81 dei 6 file S. Prova file per file: 6 su 6 base giusta, modello giusto (la sha256 intera non torna, ma ogni file ricostruito ha l'impronta giusta).
- Programmi della prova (fuori dal repo): `prova-b.py` e `prova-c.py` nella scratchpad della chat Casa del Kit r2; si rifanno in poche righe con `patch -p1` e `sha256[:16]`.
