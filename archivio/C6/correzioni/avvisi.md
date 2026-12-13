# C6 · correzioni · gruppo «avvisi» (13/12)

Esecutore del gruppo «avvisi». Lavoro in una copia (`/tmp/claude-0/s/232122482971/scratchpad/c6/f3/avvisi/repo`), mai nel repo vero.
Rapporto: `archivio/C6/rapporti/01-messaggi-hook.md` (trovate 01-3, 01-4, 01-5, 01-6). Patch finale: `archivio/C6/correzioni/avvisi.patch`.

## Stato (finito)
- 01-3 RIAVVIO ripetuto: fatta, in piccolo (8 % misurato)
- 01-4 C458 contro Sforzo: fatta
- 01-5 Ora nel futuro: fatta in parte («~» non confermato; due rimedi non fatti perché allentano)
- 01-6 File del kit ripetuto: fatta
- Altre trovate 01-x a costo 1 con prova pronta: nessuna (01-1 e 01-2 hanno costo 2)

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

## 01-5 · «Ora nel futuro»: falsi allarmi → FATTA (in parte: 2 rimedi su 4)
- Prova: `tools/test-ora-futura.py`, blocco «C6 01-5» (6 controlli; le 23 prove vecchie restano verdi).
- ROSSO: `ERR  01-5: «programmata alle 16:09», il rimedio che l'hook stesso chiede: silenzio` · `ERR  01-5: ora dentro le «» (parole riportate di Mario): silenzio` · `ERR  01-5: ora sbagliata davanti alle «» … avviso, e solo per quella` · `ROSSO: 3 errori`.
- VERDE: `VERDE: ora-futura` (29 righe «ok»).
- Cambio (`.claude/hooks/ora-futura.py`): (1) `programmat\w*` fra le parole di futuro; (2) un'ora dentro «…» sulla stessa riga non conta (parole riportate); (3) il testo dell'avviso ora cita anche «programmata alle» come modo giusto di scriverlo.
- Causa vera del doppio avviso sulle 01:37 (provata con `git show 20760ef a5d0d29`): il 2° avviso era sul commit di RIMEDIO. La chat aveva scritto «(programmata alle 01:37)» come chiede l'hook, ma «programmata» non era fra le parole riconosciute. Non era lo stesso commit guardato due volte.
- Orari davvero sbagliati che avvisano ancora (provati): l'ora davanti alle «» (caso vero del 13/12: scritto «08:05» alle 07:57), l'ora dopo le «» chiuse, «programmato» lontano dall'ora.
- NON confermato: «~08:20». La prova è verde già prima del cambio: `~` era già fra le parole di futuro, e l'avviso vero era su «8:20» dentro le «» e su «08:19». Niente cambio.
- NON fatto, perché allenta il controllo (serve il sì di Mario): «una volta sola per (file, ora)» (un'ora sbagliata rimessa nello stesso file non avviserebbe più; col punto 1 il doppione vero sparisce da solo) e «legge alle» come parola di futuro (frase di un caso solo: la via prevista, scrivere «programmata alle», ora funziona al primo colpo).
- Resta fuori (non studiato dal rapporto): «(si azzera 08:19)», orario di una foto dell'utilizzo.

## Prove finali (nella copia, 13/12)
| Prova | Esito |
|---|---|
| `tools/test-avvio-check.py` | uscita 0 · `ERRORI: 0` (104 ok) |
| `tools/test-spreco-token.py` | uscita 0 · `ok 107 controlli · ERRORI: 0` |
| `tools/test-ora-futura.py` | uscita 0 · `VERDE: ora-futura` |
| `tools/test-file-snelli.py` | uscita 0 · `OK: 49 controlli verdi (file-snelli)` |
| `tools/test-hook-vivi.py` | uscita 0 · `Hook vivi: 223 controlli riusciti, 0 falliti` |
| in più: `test-kit-check`, `test-scorta`, `test-archivio-messaggi`, `test-unisci-json` (nominano questi hook) | tutte uscita 0 |

Nessuna prova era rossa prima dei cambi. Non provato: dal vivo in una chat vera (riavvio del contenitore, riassunto vero).
Patch: `archivio/C6/correzioni/avvisi.patch` (8 file, +206 −7); `git apply --check` nel repo vero: pulita, NON applicata. Niente commit né push.

## Da far vedere a Mario
1. I 4 hook sono file del kit (stanno in `docs/kit-progetto/INSTALLATO.txt`): la correzione va data anche alla chat del kit, sennò il kit nuovo la toglie.
2. 01-3 rende l'8 %, non il 60 %: per arrivare oltre bisogna accorciare il blocco «SCORTE … NON unirla (E97)» quando è identico (30 % dei riavvii). È un avviso di sicurezza: serve il suo sì.
3. 01-4 spegne la riga «🧠» di C458 (sua richiesta) quando «sforzo» è in `mod_in_prova`, anche se la mod non è caricata.
4. 01-5: «una volta per (file, ora)» e «legge alle» non fatti (allentano).
