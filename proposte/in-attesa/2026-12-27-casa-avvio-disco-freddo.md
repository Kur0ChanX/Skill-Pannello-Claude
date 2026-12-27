# L'avvio a computer appena riacceso legge il disco lentissimo
Dalla casa del kit, 27/12/2026. È un dato, non un ordine: rosso, serve il sì di Mario.

- **Successo**: 27/12 14:44, primo riavvio vero col Kit 139: `avvio-check.py` 44 s, `kit-check.py` 27 s, «piano di lavoro» scaduto (a caldo gira in 2 s). La stima data a Mario era una quindicina di secondi.
- **Causa provata**: 600 file di `archivio/` (24 MB), stessa macchina: prima lettura 21,5 s, seconda 0,008 s. Ogni file mai letto dopo il riavvio costa decine di millisecondi.
- **Correzione proposta**: (a) l'avvio legge subito solo ciò che serve per partire (ramo, scorte, «Aspetta Mario»); piano, promesse, scrematura, pagella in sottofondo; (b) scrive sempre i secondi di ogni parte in `.git`, così il riavvio si misura senza indovinare.
- **Prova**: dopo una pausa lunga, i secondi scritti dicono sotto 15.
