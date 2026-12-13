# C6 · Kit, Compattazione Ynoy e Sforzo al massimo

## Parole di Mario (intere)
- 13/12 07:52: «Oggi ho una sacco di token da smaltire usali per migliorare al massimo il kit in generale anche quello ynoy compattazione e quello dello sforzo vai avanti da solo alla massima potenza e intelligenza genialità pensa anche soluzioni nuove se sono valide voglio un lavoro a regola d'arte vai avanti sempre da solo e scegli tu il meglio»
- 13/12 07:58: «vai in ultracode al massimoooo fella genialità e soluzioni da ora in poi e ti fermi alle 14 di oggi»

## Piano (Fable, Principale r6, 13/12 07:57) · Stato: F1 in corso
### Già deciso (chi esegue non lo riapre)
- **Resta a Fable fino alle 14:00** (Mario: avanti da solo, token da smaltire, ultracode). Io penso, decido e collaudo; gli aiutanti Opus eseguono solo i passi che una prova scritta può smentire.
- **Prima si misura, poi si cambia**: ogni intervento nasce da un numero (registro della chat, `archivio/consumo/`, prove). Lezione di E10: «provato» solo se l'esperimento vede il colpevole.
- **Il kit vive in RVC** (altro account, `add_repo` vietato): le migliorie si fanno e si provano qui, poi vanno in `docs/per-il-kit/` come patch con le prove, e un messaggio alla chat del kit.
- **Regole 🔒**: mai ammorbidite; una proposta che le tocca diventa una scheda per Mario, non un cambio.
- **Mod**: prove verdi nella copia di prova prima della mod accesa; niente pubblicazione su `main` senza il sì di Mario.
- Alle 14:00 mi fermo: resoconto a Mario, stato e prossimo passo qui.

### Fasi
- **F1 · Studio con misure** (6 pensatori Fable + 6 controllori Opus, copione «audit-kit»): rapporti in `archivio/C6/rapporti/`:
  01 messaggi degli hook · 02 velocità e robustezza · 03 Compattazione Ynoy · 04 Sforzo · 05 testi di regole e skill · 06 novità del motore (mod).
- **F2 · Scelta** (io): tabella degli interventi per valore, costo, rischio.
- **F3 · Esecuzione a onde**: file separati per aiutante, prove «dato → atteso», collaudo mio.
- **F4 · Collaudo finale**: tutte le prove, patch per il kit, messaggio alla chat del kit, resoconto.

### Punto esatto
- 07:58 F1 lanciata. **Prossimo passo**: all'arrivo dei risultati leggere le sintesi (non i rapporti interi), fare la tabella di F2 qui sotto.

## 13/12 07:58-08:02 · ordini arrivati a turno in corso (interi)
- «metti più aiutanti»
- «sfrutta al massimo i token fino al riavvio delle 14» + foto `archivio/C6/mario-2026-12-13-0759-utilizzo.jpg` (contesto 264,9k di 395k; limite della settimana: tutti i modelli 45% usato, solo Fable 2% usato, si azzerano alle 14:00). Letto come: usare molto Fable e molti aiutanti fino alle 14:00, sempre per lavoro vero.
- Scelta: da 6 a 13 temi (13 pensatori Fable + 13 controllori Opus). Il kit a 275k dice «niente aiutanti nuovi fino al riassunto»: vale l'ordine di Mario, ma PRIMA ho scritto qui lo stato, così il riassunto non perde gli aiutanti.

### Aiutanti aperti (copione «audit-kit», 2 alla volta per lancio; il risultato arriva da solo come notifica)
- Copione: `/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e/workflows/scripts/audit-kit-wf_41b0b070-92f.js` (si rilancia con `Workflow({scriptPath, args: [...]})`).
- Lancio A `wf_41b0b070-92f`: temi 01 messaggi degli hook, 02 velocità e robustezza.
- Lancio B `wf_8b81bcdd-d05`: 03 compattazione, 04 Sforzo, 07 skill · Lancio C `wf_9baa87b0-5dc`: 05 testi, 06 novità del motore, 08 errori · Lancio D `wf_399209b0-8eb`: 09 idee dal web, 10 guardia, 11 avvio e scorta · Lancio E `wf_fa14d411-daa`: 12 Sforzo da zero, 13 memoria da zero (pensiero al massimo). Partiti tutti alle 08:02.
- Da ognuno aspetto: rapporto in `archivio/C6/rapporti/<NN-tema>.md` (con la sezione «Verifica») e, nella notifica, sintesi + trovate con verdetto (confermata / smontata / in parte). Gli aiutanti NON fanno commit: i rapporti li salvo io.

### Idee mie da pesare in F2 (ancora ipotesi, niente è provato)
1. Cancello unico di Stop (tutte le mancanze in un blocco solo) e un comando «prima del messaggio finale».
2. Titolo che si colora da solo (hook o mod) invece di tre hook che sgridano.
3. «Centralino»: un processo solo per evento, per la velocità.
4. Compattazione: mod su `session.compact`; fotografia prima del riassunto (PreCompact); quiz con la verità estratta prima; «provato / ipotesi» nei file di lavoro.
5. Sforzo: scatola nera per passo nell'archivio (classe, livello, token) per misurare davvero; livello più basso per gli aiutanti di sola ricerca; Max dopo un giro a vuoto con la regola detta in quel momento (`prompt.compose`).
6. Una mod «kit» nel negozio ynoy solo per ciò che il motore fa meglio a zero token (pubblicazione solo col sì di Mario).
- Sforzo dal vivo (02:05): conto passi `{giu 3, tot 3, rotture 0}`; dopo il riavvio delle 07:52 la mod 0.8.0 è accesa (segno nuovo nell'archivio).

### Punto esatto (08:02)
- F1 in corso. **Prossimo passo**: a ogni notifica di un lancio finito → `git add archivio/C6 && commit`, leggere SOLO sintesi e trovate, riempire la tabella F2 qui sotto (tema · trovata · verdetto · valore/costo/rischio · decisione). Finiti tutti: scegliere le onde di F3 (file separati per aiutante, aiutanti senza commit, prove «dato → atteso», collaudo mio). Vincolo d'ordine: prima i difetti confermati con prova, poi le idee nuove. Stop alle 14:00 col resoconto.
