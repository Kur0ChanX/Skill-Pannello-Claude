# K25 · misura «dopo» della tappa 1 (C10) · raccolta, 20/12/2026

PRIMA = misura 3 del 15/12 sulla chat «Principale» (registro 12/12 09:36 → 15/12 15:48 it.), `docs/lavori-in-corso/C10-fusione-a-tappe.md` righe 135, 219, 226.
DOPO = chat «Casa del Kit» (registro 18/12 12:41Z → 20/12 11:35Z, 54 file, 1.604 chiamate chat + 1.825 aiutanti), `docs/misure/riti.json` (20/12 12:36 it.) e `registro.py bolletta`.

| numero | prima (valore · fonte) | dopo (valore · comando) | stessa regola | nota |
|---|---|---|---|---|
| 1 analista oltre 60 passi | 24 % = 350 passi oltre 60 su 1.428 passi (rapporto 25 di C9, `archivio/C9/rapporti/25-base-e-aiutanti.md`:52; citato C10 riga 135). Corse con più di 60 passi: non risulta | corse: 3 su 12 = 25 % (90, 90, 96 passi); passi oltre 60: 96 su 508 = 18,9 % · `aiutante-numeri.py` su 12 analisti | NO | il 24 % del prima conta i PASSI oltre il 60, non le corse; il «dopo» per passi è 18,9 %. Quota di corse nel prima: non risulta |
| 2 chiamate meccaniche di Fable (serie) | 29 serie · 521 chiamate · 39,94 $ (C10 righe 219, 407; regola `corse_meccaniche` del gemello) | serie da 8 in su: 28 · 427 · 54,82 $ (18-20/12). Solo Fable per impegno: high 125 · 18,46 $; max 228 · 59,09 $; xhigh 268 · 44,06 $ = 621 chiamate · 121,61 $ · `bolletta --giorno 2026-12-15:2026-12-20` | sì per le serie (A3, stessa bolletta); no per le righe «Fable per impegno» (nel prima non esistono) | periodo dopo 3 giorni (da 18/12 pomeriggio) contro 3,3 del prima; il prima dice «serie», non «solo Fable»: non verificato quali motori contava |
| 3 quota riti | 31,9 % (carta 18,2 · chat 11,9 · pagina 1,8) · C10:226 | 24,8 % (carta 11,7 · chat 13,1 · pagina 0,0) · `riti.json` voci.riti_pct | sì per il comando (`misura`); codice cambiato (vedi sotto) | spesa chat dopo 248,34 $ |
| 4 fine turno respinti | 63 su 245 · hook: titolo-giallo 26, promesse 23, da-solo 16, notifiche-lette 7, domande-chiare 4, senza numero 2, foto-chieste 1 · C10:226 | 27 su 161 · titolo-giallo 9, notifiche-lette 8, promesse 7, piattaforma 6, domande-chiare 3, giri-fermi 2, consegne-push 1 · `riti.json` voci.fine_turno | in parte | gli hook sommano più dei respinti (un fine turno può avere più hook): prima 79 su 63, dopo 36 su 27. Nuovi nel dopo: piattaforma, giri-fermi, consegne-push; sparito: da-solo (B27 del 16/12 lo ha cambiato); «senza numero» e «foto-chieste» non compaiono. Bolletta dà 36 blocchi in 16 turni su 43 (altra regola: turni di bolletta) |
| vai avanti | 13 su 134 messaggi di Mario | 5 su 43 (`voci.vai_avanti`, `messaggi_di_mario`) | sì (stessa voce) | `messaggi.spinte.vai_avanti` dice 44 su 200 messaggi visti: è un'altra cosa (tutti i file messaggi, 8 giorni) |
| turni oltre 10 min | 26 su 182 | 22 su 134 (`voci.turni_oltre_10_minuti`, `turni`) | sì | |
| parte fissa | 71.795 token | 81.549 token (`voci.parte_fissa`) | sì | |
| quota aiutanti | 86,0 % delle chiamate della chat | 84,8 % (`voci.aiutanti_pct_della_chat`) | sì | |

## Righe di docs/misure/riti-storia.jsonl (6 righe, tutte «misura 3»)
fine turno fermati su totali · «vai avanti» su messaggi · turni >10 min su turni · riassunti
- 15/12: 63/245 · 13/134 · 26/182 · 30 (è il «prima»)
- 16/12: 68/279 · 15/144 · 34/211 · 38
- 17/12: 72/296 · 16/157 · 36/224 · 40
- 18/12: 5/22 · 0/5 · 0/17 · 1
- 19/12: null (riga dell'18/12 23:40Z, solo avvisi hook 5)
- 20/12 (00:14Z): 25/141 · 5/38 · 15/116 · 11
La riga non ha i riti in percento (solo conti); le righe 15-17/12 sono ancora la chat Principale, dal 18/12 la Casa del Kit. Valori «prima»/«dopo» di riti: solo in riti.json e in C10:226.

## Definizioni cambiate dal 15/12 (git log --since=2026-12-15)
`tools/registro.py`: 8a5990f (14:46Z `porta`), 4187a8a (18:21Z, nomi dei fine turno respinti per ogni giorno), 8f501a8 (18:33Z, strumenti negati «fino al riuso»), 7e84c8a (19/12, `pagella`, +255 righe). `tools/gemello-token.py` o `cerca-chat.py`: 2e8eefc (19/12, prezzo di Opus 4.8 nella tabella: può cambiare i $). `archivio/C10/aiutante-numeri.py`: ultima modifica 2890c53 (15/12 18:42Z), il «prima» non lo usava (veniva da rapporto 25 di C9). Il prima di riti/fine turno è stato misurato prima di 4187a8a/8f501a8: i nomi dei hook possono contare diverso.
Orari dei commit in git sono segnati +00:00 (18:21, 18:33, 18:42); la tua finestra 17:22-18:42 it. non coincide: non verificato.

## Comandi lanciati (git status prima e dopo: invariato, solo `.claude/riassunti/Casa-del-Kit.json` e `docs/misure/riti.json` già modificati prima di cominciare)
- `python3 -I tools/registro.py --help` · opzioni lette; `bolletta` non scrive file.
- `python3 -I tools/registro.py bolletta --giorno 2026-12-15:2026-12-20` · giorni con dati 18, 19, 20/12; totale 460,63 $ = gemello (scarto 0,000 %); analista: 12 corse, passi mediana 29, 90 % 90.
- `python3 -I archivio/C10/aiutante-numeri.py <cartella>/02fc46b3-…/subagents <12 id analista>` (id da `*.meta.json` con agentType analista): risposte per corsa 24, 29, 25, 19, 24, 90, 35, 90, 19, 96, 28, 29 (somma 508). Con «strumenti» invece di «risposte»: 25-98, somma 521, oltre 60 sempre 3 corse; passi oltre 60 = 101/521 = 19,4 %. Lo script non cerca da solo gli aiutanti: vuole la cartella `subagents` accanto al registro (161 file, 54 aiutanti: 12 analista, 17 cercatore, 20 general-purpose, 2 Plan, 2 claude-code-guide, 1 fork).
- Letti: `riti.json`, `riti-storia.jsonl`, C10 righe 135, 219, 226, 407.

## Cosa non ho trovato
- Quota di corse dell'analista oltre 60 nel prima (solo il 24 % sui passi).
- Prima dei «Fable chiamate meccaniche per impegno»; prima di quali motori contavano le serie.
- Prima dei riti in percento nelle righe di riti-storia (non ci sono).
- Stesso periodo di confronto: il dopo ha solo 18-20/12 (registro parte il 18/12 12:41Z); il giorno 15-17/12 della bolletta è «—».
