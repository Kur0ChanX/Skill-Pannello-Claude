# C6 · correzioni · gruppo «sforzo» (Mod Sforzo 0.8.0 → 0.8.1)

Lavoro nella copia `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/sforzo/repo` (mai nel repo vero). Rapporto: `archivio/C6/rapporti/04-sforzo.md`.
Patch: `archivio/C6/correzioni/sforzo.patch` (4 file, +158 −14). `git apply --check` nel repo vero: esito 0. NON applicata, nessun commit.
Fatte: 04-1, 04-2, 04-3, 04-6. Non fatte per scelta: 04-4 (serve il sì di Mario), 04-5 (pulizia, dopo).
Prove: `cd sforzo && timeout 300 claude plugin test .` (uscite in `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/sforzo/t*.txt`).

## 04-1 · per passo spento · FATTA
- Prova nuova (`sforzo/hooks/sforzo.test.tsx`): «C6 04-1: a metà turno la mod non chiede livelli che il motore non manda; riga e conto non contano passi».
- ROSSA prima: `(fail) nella chat > C6 04-1 …` · `Expected: ["xhigh", "xhigh", "xhigh"]` · `Received: ["xhigh", "high", "high"]` · `43 pass 1 fail`.
- Cambio (`register.tsx`): `export const PER_PASSO = false`; `perPassoAcceso()` davanti al ramo per passo di `turn.step`, alla riga «Passi … alleggeriti» di `testoConto` e al salvataggio di `conto.passi` in `turn.complete`. La riga «N passi su M» sparisce da sola (`giuTurno` resta 0). I numeri vecchi nell'archivio (21 su 37) non si mostrano più.
- VERDE dopo: `(pass) nella chat > C6 04-1: a metà turno la mod non chiede livelli che il motore non manda; riga e conto non contano passi`.
- Interruttore di prova: la mod sotto prova gira a parte. Provato con 2 giri rossi: né una variabile del modulo né `globalThis` arrivano alla mod. Unico filo: l'archivio. Chiave `prova-per-passo`, letta all'avvio della sessione; la scrivono solo le prove (`avvio(…, perPasso = true)`), nessun comando della mod.
- Prove vecchie cambiate:
  - «messaggio alleggerito che diventa un lavoro lungo»: atteso `'xhigh'` invece di `'high'` (col per passo spento, dopo 10 passi torna il livello della chat, non «routine → Alto»).
  - «per passo: dopo un comando riuscito Alto, dopo un errore Extra per 3 passi, la riga conta i passi» e «per passo: lo stesso errore due volte…»: stesso corpo e stessi attesi, ma avviate col per passo riacceso (`avvio($, on, visti, 1000, false, true)`). Motivo: il codice resta (lo toglie 04-5) e, spento, la seconda passerebbe a vuoto: così restano prove vere.
  - Nessuna prova cancellata.

## 04-2 · messaggio a metà turno · FATTA
- Prova nuova: «C6 04-2: per passo riacceso, un messaggio di Mario arrivato a metà turno non parte un gradino sotto la chat».
- ROSSA prima (per passo riacceso nella prova): `Expected: ["max", "max", "xhigh"]` · `Received: ["max", "xhigh", "xhigh"]` · `44 pass 1 fail`.
- Cambio: in `prompt.submit`, ramo `inCorso`: `pienoPassi = Math.max(pienoPassi, 1)`.
- VERDE dopo: `(pass) nella chat > C6 04-2: per passo riacceso, un messaggio di Mario arrivato a metà turno non parte un gradino sotto la chat`.
- Nella mod vera (per passo spento) il guasto è già sparito con 04-1: la difesa vale se un giorno si riaccende.

## 04-3 · scatola nera e scarti · FATTA
- Prova nuova: «C6 04-3: scatola nera, una riga per passo nell’archivio (ultime 300), e il conto tiene gli scarti».
- ROSSA prima: `Expected: 300` · `Received: 299` (le 299 righe finte messe dalla prova: la mod non ne aggiungeva) · `45 pass 1 fail`.
- Cambio: in `turn.step` una riga per passo in memoria `{ora, turno, passo, visto, chiesto, messaggi}` (`ora` in formato ISO, come il registro della chat); a `turn.complete` va in coda alla chiave `nera` dell'archivio, ultime 300. Zero token: niente esce nella risposta né nel contesto. Tutto dentro `try`: un guasto non tocca la chat. Tipo `Nera` in `types/index.d.ts`.
- Scarti: `conto.scarti` +1 per ogni turno in cui al primo passo `chiesto` è diverso da `visto`. «/sforzo conto» lo mostra solo se > 0.
- VERDE dopo: `(pass) nella chat > C6 04-3: scatola nera, una riga per passo nell’archivio (ultime 300), e il conto tiene gli scarti`.
- Non fatto: lo script in `tools/` che unisce la scatola nera al registro (fuori dai file permessi).

## 04-6 · passi nel conto · FATTA (è rimasta semplice)
- Prova nuova: «C6 04-6: la prova di confronto conta i passi per messaggio».
- ROSSA prima: `Expected: [1, 3, 1]` · `Received: [1, undefined, undefined]` · `46 pass 1 fail`.
- Cambio: `Gruppo` ha due campi in più, facoltativi: `passi` e `conPassi` (messaggi contati coi passi). `piu()` li somma; `testoConto` aggiunge «· Passi per messaggio: alleggeriti X · pieni Y» solo se c'è almeno un messaggio contato coi passi. I messaggi contati prima della 0.8.1 non entrano nella media (sennò sarebbe falsa).
- VERDE dopo: `(pass) nella chat > C6 04-6: la prova di confronto conta i passi per messaggio`.

## Prove finali (nella copia)
| Prova | Esito |
|---|---|
| `timeout 300 claude plugin test .` | `47 pass · 0 fail` (erano 43 nella 0.8.0: +4 nuove) |
| `claude plugin validate .` | esito 0, `Validation passed with warnings`: gli stessi 2 avvisi di prima dei cambi (confronto con `git stash`) |
| `npx --no-install tsc --noEmit -p .` | ROSSA GIÀ PRIMA: `error TS5057: Cannot find a tsconfig.json` (in `sforzo/` il file non c'è). Stessa riga con i miei cambi messi da parte (`git stash`) |
| tsc con un `tsconfig.json` provvisorio nello scratchpad (`strict`, tipi di Claude Code 2.1.346) | 0 errori prima e 0 dopo |
| `python3 -I tools/test-hook-vivi.py` | `Hook vivi: 223 controlli riusciti, 0 falliti` |
| `git apply --check` nel repo vero | esito 0 |

Non provato: la mod col motore vero (costa token e la mod accesa non si tocca). La scatola nera serve a questo: dopo un giorno di 0.8.1, unirla al registro.

## Da far vedere a Mario
1. Significato di «scarti»: conto i turni in cui al primo passo la mod chiede un livello diverso da quello che il motore le porta (cioè ogni turno alleggerito, alzato o fisso). La mod non può leggere cosa il motore manda davvero alla conversazione principale: per quello serve unire `nera` al registro. Se «scarti» doveva voler dire «il motore non ha obbedito», dalla mod non si può misurare.
2. Chiave `prova-per-passo` nell'archivio: riaccende il per passo. Nessun comando la scrive, ma è un interruttore nascosto. Se non piace, l'altra strada è un'opzione della mod (`userConfig`), che però Mario vedrebbe nelle impostazioni.
3. `tsconfig.json` manca in `sforzo/`: la prova `tsc -p .` non può girare. Non l'ho aggiunto (non è tra i file permessi).
4. Il «torna al livello della chat dopo 10 passi» arriva su un passo con soli esiti: per la regola M6 del rapporto forse il motore non lo manda. Non toccato: da guardare con la scatola nera.
