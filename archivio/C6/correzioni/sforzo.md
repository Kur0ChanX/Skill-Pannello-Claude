# C6 · correzioni · gruppo «sforzo» (Mod Sforzo 0.8.0 → 0.8.1)

Lavoro nella copia `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/sforzo/repo` (mai nel repo vero). Rapporto: `archivio/C6/rapporti/04-sforzo.md`.
Trovate da fare: 04-1, 04-2, 04-3, 04-6. Non fatte per scelta: 04-4 (serve il sì di Mario), 04-5 (pulizia, dopo).
Prove: `cd sforzo && timeout 300 claude plugin test .` (uscite in `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/sforzo/t*.txt`).

## 04-1 · per passo spento · FATTA
- Prova nuova (`sforzo/hooks/sforzo.test.tsx`): «C6 04-1: a metà turno la mod non chiede livelli che il motore non manda; riga e conto non contano passi».
- ROSSA prima: `(fail) nella chat > C6 04-1 …` · `Expected: ["xhigh", "xhigh", "xhigh"]` · `Received: ["xhigh", "high", "high"]` · `43 pass 1 fail`.
- Cambio (`register.tsx`): `export const PER_PASSO = false`; `perPassoAcceso()` davanti al ramo per passo di `turn.step`, alla riga «Passi … alleggeriti» di `testoConto` e al salvataggio di `conto.passi` in `turn.complete`. La riga «N passi su M» sparisce da sola (`giuTurno` resta 0). I numeri vecchi nell'archivio (21 su 37) non si mostrano più.
- VERDE dopo: `(pass) nella chat > C6 04-1: a metà turno la mod non chiede livelli che il motore non manda; riga e conto non contano passi [33.17ms]`.
- Interruttore di prova: la mod sotto prova gira a parte (provato: né una variabile del modulo né `globalThis` arrivano alla mod; 2 giri rossi). Unico filo: l'archivio. Chiave `prova-per-passo`, letta all'avvio della sessione; la scrivono solo le prove (`avvio(…, perPasso = true)`), nessun comando della mod.
- Prove vecchie cambiate:
  - «messaggio alleggerito che diventa un lavoro lungo»: atteso `'xhigh'` invece di `'high'` (col per passo spento, dopo 10 passi torna il livello della chat, non «routine → Alto»).
  - «per passo: dopo un comando riuscito Alto, dopo un errore Extra per 3 passi, la riga conta i passi» e «per passo: lo stesso errore due volte…»: stesso corpo, ma avviate col per passo riacceso (`avvio($, on, visti, 1000, false, true)`). Motivo: il codice resta (lo toglie 04-5) e spento la seconda passerebbe a vuoto: così restano prove vere.

## 04-2 · messaggio a metà turno · in corso
- Prova nuova: «C6 04-2: per passo riacceso, un messaggio di Mario arrivato a metà turno non parte un gradino sotto la chat».
- ROSSA prima (per passo riacceso nella prova): `Expected: ["max", "max", "xhigh"]` · `Received: ["max", "xhigh", "xhigh"]` · `44 pass 1 fail`.
