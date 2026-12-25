# Ultima risposta di Claude (25/12/2026 18:44 ora italiana)

Ho capito: vado avanti da solo e cerco la causa della prova rossa. **La causa non l'ho ancora trovata**, ma il campo si è ristretto.

✅ FATTO

Il guasto è nella prova che controlla i consumi (`test-registro.py`): rossa una volta sola, verde 27 secondi dopo. Ecco cosa ho escluso rifacendo le condizioni apposta:

| Sospettato | Esperimento | Esito |
|---|---|---|
| Computer carico | 16 lanci, 8 alla volta | Tutti verdi |
| Ambiente del giro | 85 lanci in copie uguali alle sue | Tutti verdi |
| L'ora che scatta alle 18:00 | 7 lanci con l'orologio finto | Tutti verdi |
| Limite di 10 secondi | …
