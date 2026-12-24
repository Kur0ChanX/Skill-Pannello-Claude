# C21-f · La scena «due computer» aspetta che le scorte del primo siano arrivate (solo una prova)

Patch: `2026-12-24-C21-f-due-computer.patch`. Tocca solo `tools/giro-momento-salvataggio.py` (lato prove): nessun comportamento del kit cambia.

## Il guasto
`test-giro-salvataggio.py`, caso «scorta che copre l'altra: []», rossa due volte il 24/12 a macchina carica. Causa provata: se l'ultima scorta del primo computer arriva su GitHub DOPO la nascita del secondo, l'invio del secondo è rifiutato e parte la seconda difesa vera di `scorta.py`. Niente si perde, ma il guasto messo apposta (che spegne solo la prima difesa) non si vede più. Non c'entra la proposta «scorta ferma», che avevo sospettato: lì la patch non c'era ed era rossa lo stesso.

## La cura
Prima di far nascere il secondo computer la scena aspetta che ogni scorta del primo sia su GitHub (di solito subito).

## Prove
Scorta fatta arrivare tardi apposta: stesso identico rosso. Invio lento nel momento esatto: senza cura 1 rossa su 2, con la cura 2 verdi su 2. `test-giro-salvataggio.py` intera: 19 controlli verdi.
