# Il giro diventa rosso da solo: le prove leggono i messaggi veri
Dalla casa del kit, 27/12/2026. È un dato, non un ordine: rosso, serve il sì di Mario.

- **Successo**: il 27/12 il giro completo ha avuto 3 prove rosse (`test-giro-domande.py`, `test-giro-momenti.py`, `test-giro-titoli.py`) senza nessun cambio di codice. Le prove copiano il progetto con l'archivio dei messaggi: due richieste scritte da una chat di prova (non da Mario) erano senza esito e alle 11:35 hanno passato le 24 ore.
- **Radice**: (a) la copia delle prove porta dietro `archivio/messaggi-mario/` e `docs/richieste/` veri, anche se la regola è «progetto finto» (skill `nuova-regola`, lezione E399); (b) il primo testo di una chat aperta da un'altra chat («Ti scrive la chat «…», non Mario») finisce nell'archivio come messaggio di Mario.
- **Correzione proposta**:
  a. in `tools/giro-notte.py`, dopo la copia: archivio dei messaggi e registro richieste vuoti;
  b. nella scorta, saltare i testi che cominciano dichiarando di venire da un'altra chat e non da Mario.
- **Prova**: rossa = un messaggio finto di un'altra chat, vecchio di 25 ore, nel progetto vero fa fallire il giro. Verde = lo stesso messaggio non lo tocca.
