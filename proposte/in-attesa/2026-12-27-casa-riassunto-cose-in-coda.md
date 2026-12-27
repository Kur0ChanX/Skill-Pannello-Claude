# Al riassunto non deve perdersi niente di ciò che è in coda, scritto o programmato
Dalla casa del kit, 27/12/2026. Parole di Mario 27/12: «attenzione alla compattazione che si perda qualcosa in coda o scritto o programmato». È un dato finché non c'è il sì (domanda B512).

- **Successo**: in RVC un aiutante chiesto da Mario è stato rimandato a dopo il riassunto (giusto: lanciato oltre 270k si perdeva), ma niente garantisce che la richiesta rimandata sopravviva. Alla casa, due riavvii del 27/12: «PIANO DI LAVORO non letto: TimeoutExpired».
- **Radice (letta nel codice)**: l'avviso dei 270k (`soglia-riassunto.py`) chiede di scrivere decisioni, punto e aiutanti aperti, non le cose chieste e rimandate; `ponte-riassunto.py` `in_sospeso` elenca solo Bash e Agent in sottofondo del tratto (ultimi 5): niente sveglie, niente copioni (Workflow), niente lanci di tratti prima ancora aperti.
- **Correzione proposta**: (a) l'avviso chiede anche «cosa hai rimandato a dopo il riassunto» nel file del lavoro; (b) il ponte elenca in sospeso anche sveglie e copioni, di tutta la sessione; (c) a computer appena riacceso il piano della coda si legge in sottofondo (con `casa-avvio-disco-freddo`).
- **Prova**: registro finto con un copione e una sveglia aperti di un tratto prima: il ponte li nomina (rossa prima, verde dopo).
