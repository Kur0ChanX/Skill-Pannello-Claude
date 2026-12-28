# Proposta dal progetto Magic Cross (Kit 140), 27/12/2026

## 1. tools/richieste.py · righe «rotte» prese da un'altra chat (trovato e provato dalla chat Gameplay)
- Cosa non va: in `coda()` l'insieme `rotte` è fatto con (quando, parole) senza la chat. Una riga rotta della chat A rende «da rifare» la riga FATTA della chat B con la stessa ora e le stesse parole (due chat dello stesso progetto con lo stesso messaggio di Mario).
- Prova: richiesta 25/12 19:51 «Continua con tutto quello che puoi da solo». Chat B: riga «fatta» con prova di file, `regge('')` vuoto. Chat A: riga «metà», `regge` = «in DA-FARE non c'è una voce con 25/12 19:51». Eppure `coda('.', <sessione B>)` dà la voce di B come «rotta» e `da-solo.py` la mette in testa al piano di B.
- Correzione proposta: `cadute()` restituisce anche il nome del file e `coda()` confronta (file, quando, parole); oppure `rotte` solo dalle righe delle chat in `mie`.
- Prova da aggiungere in `tools/test-richieste.py`: due file di chat con la stessa riga, una fatta e una rotta → la fatta non è «da rifare» (rossa oggi, verde dopo).

## 2. Cancello del fatto · non conta le prove del progetto (E92 del progetto)
- Cosa non va: `cancello-fatto.py` (`PROVA`) non conta le prove del gioco (`node cruciverba/test/*.js`) né i controlli in `cruciverba/tools/test-*.py`: il 25/12 due turni rifatti con le prove già verdi.
- Proposta: le prove del progetto elencate in `.claude/progetto.json` (es. "prove": ["node cruciverba/test/*.js", "python3 cruciverba/tools/test-*.py"]) contano come prova per il cancello.

## 3. fine-turno.py · domanda riproposta senza messaggi nuovi (E93 del progetto)
- Cosa non va: il FONDO di `fine-turno.py` fa ricopiare la domanda «🔁 te la ripropongo» anche se Mario non ha scritto dopo l'ultima volta, e il controllo «doppione» di `domande-chiare.py` la boccia: le due regole si scontrano.
- Proposta: senza messaggi nuovi di Mario dopo l'ultima volta che la domanda è stata scritta, il FONDO non la ripropone.

Nota: la vecchia segnalazione «test-kit-check.py rossa dentro tutte-le-prove.py» è superata: oggi `python3 -I tools/test-kit-check.py` dà «OK: 230 controlli della versione del kit passati».
