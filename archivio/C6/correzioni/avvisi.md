# C6 · correzioni · gruppo «avvisi» (13/12)

Esecutore del gruppo «avvisi». Lavoro in una copia (`/tmp/claude-0/s/232122482971/scratchpad/c6/f3/avvisi/repo`), mai nel repo vero.
Rapporto: `archivio/C6/rapporti/01-messaggi-hook.md` (trovate 01-3, 01-4, 01-5, 01-6). Patch finale: `archivio/C6/correzioni/avvisi.patch`.

## Stato
- 01-3 RIAVVIO ripetuto: in corso
- 01-4 C458 contro Sforzo: da fare
- 01-5 Ora nel futuro: da fare
- 01-6 File del kit ripetuto: da fare

## 01-3 · RIAVVIO ripetuto → FATTA (in piccolo: solo 3 frasi fisse)
- Prova: `tools/test-avvio-check.py`, blocco «C6 01-3» (13 controlli sulla funzione + 3 a ciclo intero con due «resume» e un riassunto).
- ROSSO (prima): `ERR  01-3: avvio-check.py ha accorcia_riavvio e riassunti …` e `ERR  01-3 intero: secondo RIAVVIO → rimando al posto della frase fissa …` · `ERRORI: 2`.
- VERDE (dopo): 104 righe «ok», `ERRORI: 0`. Esempio: `RIAVVIO del contenitore (12:46): il resto come al riavvio delle 12:12. SCORTA della chat p…`.
- Cambio (`.claude/hooks/avvio-check.py`): `riassunti(dati)` conta i riassunti nel registro; `accorcia_riavvio()` toglie SOLO le frasi dell'elenco chiuso `FISSE` (frase «RIAVVIO del contenitore…», «Avvio: ramo X allineato a GitHub. Fetch e merge già fatti…», «PROMESSE APERTE a Mario: N.») se identiche a una già stampata intera nella stessa sessione dopo l'ultimo riassunto. Memoria in `.git/avvio-riavvio-frasi.json`.
- Sempre interi: SCORTA e SCORTE (E97), ogni ATTENZIONE, messaggi dopo l'handoff, 🛑 DECISIVE, Aspetta Mario, il ramo «avanti (commit da inviare)», e ogni frase non in elenco.
- Tutto intero di nuovo: riassunto nuovo, sessione diversa, sessione ignota, registro illeggibile, frase oltre i 9.000 caratteri (non conta come «già detta»).
- Misura onesta sui 14 riavvii veri (`hookmsg.json`): le 3 frasi fisse dal 2° in poi = 3.029 caratteri, rimandi 923 → risparmio netto 2.106 su 25.070 = **8 %**, non il 60 % del rapporto. Il grosso ripetuto è il blocco «SCORTE con lavoro non presente… (E97)» (7.488 caratteri = 30 %) e le righe d'azione: quelli restano interi per regola (avviso di sicurezza). Toglierli quando identici = serve il sì di Mario.
- `.git/` resiste ai riavvii: nel repo vero i file di `.git` sono del 12/12 08:36, i 14 riavvii sono dopo (prova: `ls -la --time-style=long-iso .git`).
- Errore mio nella prova, corretto: due controlli chiamavano `giro()` dentro `all(...)` (una chiamata per pezzo → il 2° giro era già corto). Non era l'hook.
- `avvio-check.py` è un file del kit: la correzione va passata anche alla chat del kit.

## 01-4 · C458 contro la mod Sforzo → FATTA
- Prova: `tools/test-spreco-token.py`, blocco «C6 01-4» (3 controlli).
- ROSSO: `FALLITA: 01-4: mod Sforzo in prova → niente «MOTORE E IMPEGNO» · … "MOTORE E IMPEGNO (C458): questa chat lavora con Opus · Medio. Scrivi a Mario UNA riga «🧠 Opus · Medio»…`.
- VERDE: `ok 107 controlli · ERRORI: 0`.
- Cambio (`.claude/hooks/spreco-token.py`): `mod_sforzo()` legge `.claude/progetto.json` › `mod_in_prova`; se c'è «sforzo» la riga «MOTORE E IMPEGNO» non si stampa. Resta la riga «FABLE PENSA, OPUS ESEGUE» al cambio di motore (provato) e il motore «visto» si aggiorna lo stesso.
- Perché: `sforzo/hooks/register.tsx:333` dice «Le righe … 🧠 Sforzo … non scriverle mai»: due ordini opposti nello stesso turno.
- Da dire a Mario: C458 è una sua richiesta del 04/11; con la mod in elenco ma spenta (non caricata) la riga «🧠» non la scrive nessuno. File del kit.

## 01-6 · «File del kit» ripetuto → FATTA
- Prova: `tools/test-file-snelli.py`, blocco «C6 01-6» (4 controlli).
- ROSSO: `FALLITA: 01-6: secondo Edit dello stesso file del kit → zitto`.
- VERDE: `OK: 49 controlli verdi (file-snelli)`.
- Cambio (`.claude/hooks/file-snelli.py`): `file_del_kit()` ricorda nella memoria che c'è già (`file_memoria()`, chiave `_kit`) i file già detti in questa sessione: uno stesso file avvisa una volta per sessione; un altro file del kit o una sessione nuova avvisano ancora. Gli avvisi «📏 File snelli» non cambiano (provato).
- Limite: dopo un riassunto, nella stessa sessione, lo stesso file non riavvisa. È un promemoria, non una difesa. File del kit.
