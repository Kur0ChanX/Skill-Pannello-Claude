# C24 · Dopo un riassunto la chat riparte dall'ultima richiesta vera, e il ponte non salta più per tempo scaduto

**Cosa è successo** (giro di lettura C24, `archivio/C24/rapporti/05-messaggi-a-turno-aperto.md`, M1 e M2):
1. **Il ponte può dare per «ultima richiesta vera» una richiesta vecchia di giorni.** `tools/cerca-chat.py` leggeva la storia salvata e poi il registro vivo, e prendeva quell'ordine per ordine di tempo. Dopo la seconda rotazione della storia (oltre 100 MiB) le righe più vecchie restano solo nel registro vivo e uscivano per ultime. Nella casa del kit non è ancora successo (storia a 83 MB); in RVC è probabile (ipotesi: là non l'ho misurato).
2. **Il ponte può mancare del tutto.** Leggeva storia e registro circa 8 volte (22-30 secondi): oltre il tetto di 30 secondi dell'hook viene annullato e la chat riparte senza le parole di Mario. Successo il 23/12 alle 17:44.

**Correzione**: l'ordine lo dà il registro vivo (quello in cui le righe sono state scritte); una riga che sta solo nella storia entra prima della prima riga viva più nuova. Le ore da sole non bastano: nel registro vero tornano indietro 3.572 volte, fino a 38 minuti (misurato; la fusione per ora è stata scritta, misurata e scartata). Il ponte legge storia e registro una volta sola per lancio e li tiene in memoria. Tetto di 30 secondi intatto, nessun file di stato nuovo.
**Prove**: `test-cerca-chat.py` e `test-ponte-riassunto.py`, casi nuovi rossi sul codice di prima (2 e 6) e verdi dopo, rifatti il 23/12 21:10 nella casa; 9 prove su 9 che nominano i due file verdi. Sul registro vero (212 MB più 194 MB di storia), 3 lanci: `prima` da 29-33 a 6-8 secondi; `dopo` da 27-42 a 11-13; le due parti insieme da 48 e 51 a 14 e 10.
**Costo**: memoria di picco da 114 a circa 620 MB per lancio (due parti insieme: 1,2 GB). Da ridurre prima di applicarla: togliendo dalle righe in memoria 4 campi che il ponte non legge il picco misurato scende a 448 MB.
**Resta** (uguale a prima, raro): due rotazioni, poi lo stato della storia perso, poi il registro ripartito corto: le righe più vecchie tornano in coda. Non provati: l'hook dentro un riassunto vero, il registro di RVC, la macchina carica.

File: `tools/cerca-chat.py`, `.claude/hooks/ponte-riassunto.py`, `tools/test-cerca-chat.py`, `tools/test-ponte-riassunto.py`.
