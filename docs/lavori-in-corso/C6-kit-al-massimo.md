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

## 13/12 08:02-08:07 · ordini nuovi (interi) e seconda ondata
- 08:02 «20m per il reset sella sessione corrente e ripristino potenza massima per sfruttare anche questi token»
- 08:05 «alle 14 voglio che hai finito i token di questa settimana e alle 8:20 quelli della sedsione corrente vai al massimo e da solo per un lavoro a regola d'arte»
- 08:04 foto dell'utilizzo (`archivio/C6/mario-2026-12-13-0804-utilizzo.jpg`): sessione corrente 37% (si azzera 08:19), settimana 49% tutti i modelli e 10% solo Fable (si azzerano 13:59).
- Scelta mia: più lanci insieme (2 aiutanti per lancio), solo su temi NUOVI che danno misure o attrezzi per F3, niente doppioni coi primi 13. Se il limite di sessione ferma un lancio, lo riprendo dopo le 08:19 (`resumeFromRunId`, i pezzi finiti restano).
- Copioni salvati in `archivio/C6/copioni/` (`audit-kit-1.js` temi 01-13, `audit-kit-2.js` temi 14-22; il secondo vive in `/tmp/claude-0/s/232122482971/scratchpad/c6/audit-kit-2.js`).
- Seconda ondata (08:07), stesso schema pensatore Fable + controllore Opus:
  - F `wf_fe577a55-e85`: 14 banco di prova di Sforzo sui messaggi veri, 15 mutazioni sulle prove del kit
  - G `wf_3a2e92b7-063`: 16 aggiornamento del kit e fusibili, 17 le correzioni di Mario
  - H `wf_563c75d7-96e`: 18 dove va il contesto, 19 economia del contesto (soglia migliore)
  - I `wf_1035b7fd-3d4`: 20 mod Sessioni a freddo, 21 rispetto delle regole misurato
  - L `wf_b583d1f5-6ed`: 22 kit progettato da zero (effort max)
- Prossimo passo: come sopra (a ogni notifica: commit dei rapporti, tabella F2). Dopo F1: un «critico di completezza» sui rapporti, poi F3.

## 13/12 08:13-08:26 · il limite di sessione ha fermato tutto: ripresa a costo misurato
- Parole di Mario (intere): 08:16 «fai in modo che finisci questo lavoro im questi token di questa settimana non quelli dopo le 14 di oggi regolati tu» · 08:24 «non lasciare lavoro a metà dai un senso a questi token». Foto 08:09 (sessione 85%, settimana 56%, Fable 23%) e 08:16 (sessione 100%, settimana 58%, Fable 28%) in `archivio/C6/`.
- Fatto (misurato): verso le 08:12 il limite delle 5 ore è finito. Tutti i 22 aiutanti fermati, **zero rapporti scritti**. Il loro lavoro a metà è rimasto: script in `/tmp/claude-0/s/232122482971/scratchpad/c6/<tema>/` e registri in `…/subagents/workflows/wf_*/agent-*.jsonl`.
- Causa (misurata con `archivio/C6/metro/consumo.py`): nessuna stima del costo prima del lancio. Ogni passo di un aiutante rilegge ~144k token di contesto (41,6 milioni di token letti in 289 chiamate fra 08:04 e 08:09); tutti ragionavano al massimo (ereditato dalla chat); il rapporto si scriveva solo alla fine.
- Metro (stima, tarata su due foto di Mario): peso = uscita + ingresso/5 + scrittura memoria/4 + lettura memoria/50; **1 punto di sessione ≈ 32k di peso**. 20 aiutanti insieme ≈ 6 punti al minuto.
- Conti: la sessione nuova va dalle ~08:20 alle ~13:20 (100 punti), poi un'altra dalle ~13:20 (40 minuti prima delle 14). Due sessioni piene ≈ +29 punti di settimana: la settimana arriva a ~87%, non a 100 (stima): il collo di bottiglia è il limite delle 5 ore, non la settimana.
- Scelte mie: (1) si finisce il lavoro già iniziato, non si ricomincia: `metro/diario.py` estrae da ogni registro un diario corto (`<tema>/ripresa.txt`); (2) copione `archivio/C6/copioni/ripresa.js`: un aiutante per tema legge il diario, **scrive subito il rapporto**, massimo 18 chiamate, impegno alto (non massimo), Opus per i temi di sola misura; niente controllore: la verifica è la prova rossa prima del cambio (F3); (3) a scaglioni, misurando il costo dopo il primo; (4) riserva di punti per F3 e per i miei turni; lo sprint di verifica alle ~13:20 con la sessione nuova.
- Scaglione 1 (08:25): `wf_7e941f3a-5ae` 04 Sforzo + 01 messaggi hook · `wf_f2771dcb-c2e` 03 compattazione + 10 guardia · `wf_ff21e193-2a7` 14 banco di Sforzo + 13 memoria da zero.
- Dopo: scaglione 2 (02, 16, 18, 19, 12, 05), scaglione 3 (06, 09, 15, 17, 20, 21, 22). Mai partiti: 07, 08, 11, esperimento sui riassunti (si decide coi punti rimasti).
- **Prossimo passo**: alla notifica → `python3 -I archivio/C6/metro/consumo.py 07:20` (punti spesi = peso/32k), commit dei rapporti, tabella F2, lancio dello scaglione 2 se i punti bastano.
- 08:29 foto di Mario: sessione 15% (si azzera 13:19), settimana 60%, Fable 32%. Metro ritarato (stima): Opus pesa come Fable (non fa risparmiare punti di sessione), **1 punto ≈ 30k di peso**. Un tema ripreso costa ~3,3 punti (40% è il primo caricamento del contesto). I miei passi costano ~0,14 punti l'uno a 208k di contesto: turni corti.
- Conti (08:30): spesi ~16 punti su 100. Piano dei punti fino alle ~13:19: scaglione 1 ~25 in tutto → F2 ~4 → F3 (correzioni con prova rossa prima) ~35 → miei controlli ~12 → riserva ~12; verso le 12:30 i punti sopra la riserva vanno ai temi rimasti. Dalle ~13:19: temi rimasti + verifica di tutti i cambi + resoconto.

## F2 · tabella delle trovate (rapporti in `archivio/C6/rapporti/`; v = valore, c = costo, r = rischio, da 1 a 5)
| Trovata | Cosa | v/c/r | Decisione |
|---|---|---|---|
| 03-1 | Nel ponte una foto cancella le parole di Mario (base64 al posto di «[foto]») | 4/1/1 | F3 gruppo «ponte» |
| 03-4 | «ULTIMA RICHIESTA» del riassunto vecchia 3 volte su 4 → riga «ULTIMA RICHIESTA VERA» dal registro | 4/1/1 | F3 «ponte» |
| 03-2 | «ERRORI NUOVI» del ponte con voci doppie e superate | 4/2/2 | F3 «ponte» |
| 03-3 | Il ponte non vede i file scritti con Bash: avviso falso | 3/2/2 | F3 «ponte» |
| 03-5 | Il ponte chiede un quiz che non esiste | 3/1/1 | F3 «ponte» (subito: non chiederlo); il quiz vero dopo il tema 13 |
| 03-6 | «Causa provata» nasce prima del riassunto: difesa a monte | 3/1/1 | idea, da pesare (hook nuovo = token) |
| 10-1 | Guardia: 45 forme vietate su 65 passano (bash -c, xargs, \rm, git -C…) | 5/2/2 | F3 gruppo «guardia» |
| 10-2 | Rami cancellati o rinominati a mano: nessun controllo | 4/1/1 | F3 «guardia» |
| 10-6 | Il prototipo dà un falso allarme sui comandi veri | 3/1/1 | F3 «guardia» |
| 10-3 | Il testo dei file scritti con heredoc conta come comando (falsi allarmi) | 3/1/2 | allenta un controllo → domanda a Mario |
| 10-5 | GitHub non protegge nessun ramo dal push forzato | 5/1/1 | domanda a Mario (impostazione di GitHub) |
| 10-4 | Manca la seconda guardia dell'ambiente | 4/1/1 | chat degli ambienti (già detto a Mario) |
| 04-1 | Sforzo 0.8.0: il «per passo» non arriva mai al motore (0 cambi su 370 passi); riga e conto dicono numeri falsi. Regola nei tipi delle mod: un livello sui soli esiti dei comandi non viene mandato | 5/2/1 | F3 gruppo «sforzo» → 0.8.1 (`PER_PASSO = false`, riga e conto senza passi) |
| 04-2 | Un messaggio di Mario a metà turno fa scendere il livello di un gradino per 4-5 passi | 5/1/1 | F3 «sforzo» |
| 04-3 | Scatola nera: la mod scrive il livello VISTO dal motore a ogni passo (zero token) + conto «scarti» | 4/2/1 | F3 «sforzo» |
| 04-6 | Il conto guardi anche i passi per messaggio | 3/1/1 | F3 «sforzo» se resta semplice |
| 04-4 | Gli aiutanti ereditano Max: 720k token di uscita, più della chat | 4/3/3 | domanda a Mario (C1: aiutanti mai toccati) |
| 04-5 | Codice rimasto dalle teorie sbagliate di E10, strada Haiku mai usata | 2/2/2 | dopo (pulizia) |
| 01-1 | Il « ❓N» del titolo lo può mettere da solo `titolo-forma.py` (updatedInput) | 4/2/2 | F3 gruppo «titoli», dietro interruttore spento; prova dal vivo mia |
| 01-2 | Verde a inizio turno messo dall'hook (sessionTitle): 24 risposte in più su 34 vengono da `titolo-giallo.py` | 4/2/3 | F3 «titoli», dietro interruttore; prova dal vivo mia |
| 01-3 | RIAVVIO ripete il 73% delle frasi | 3/2/2 | F3 gruppo «avvisi» |
| 01-4 | C458 «MOTORE E IMPEGNO» contraddice la mod Sforzo | 2/1/1 | F3 «avvisi» |
| 01-5 | «Ora nel futuro»: falsi allarmi su orari programmati e citazioni | 2/1/2 | F3 «avvisi» |
| 01-6 | «File del kit» ripetuto a ogni modifica | 2/1/1 | F3 «avvisi» |
| 14-1 | Sforzo: «domanda breve» abbassa a Medio domande che chiedono un lavoro (2 sbagli su 53 messaggi veri) | 4/1/1 | F3 gruppo «sforzo-2» dopo la 0.8.1 |
| 14-2 | Insieme d'oro (53 messaggi veri etichettati alla cieca) come prova stabile della mod | 4/2/2 | F3 «sforzo-2» |
| 14-6 | «Genialità» e simili contano come correzione del messaggio prima (ipotesi) | 2/2/2 | F3 «sforzo-2»: prima la prova, cambio solo se rossa |
| 14-3, 14-5 | Le parole «verso l'alto» non fanno nulla con la chat a Extra; il testo non dice quanto lavoro seguirà | — | nessun codice: niente regole nuove in `scegli` |
| 14-4 | 4 turni a Medio non venuti da `scegli` (causa non provata) | 3/2/2 | lo dirà la scatola nera (04-3) |
| 13-3 | Ponte: parole di Mario intere solo 20 su 39 (costerebbero 750 token) | 4/2/1 | F3 gruppo «ponte-2» dopo «ponte» |
| 13-5 | «Provata/ipotesi» manca in 30 errori su 38 dei riassunti | 4/2/2 | F3 «ponte-2» |
| 13-4a | L'avviso dei 200k promette un «riassunto da fermo» mai partito (0 su 4 pause) | 5/1/1 | F3 «ponte-2»: via la frase non provata |
| 13-6 | Voto a macchina del riassunto (zero token) al posto del quiz col modello | 4/3/1 | F3 «ponte-2» |
| 13-4b | Riassunto a cache calda prima di una pausa lunga (mod) | 5/3/3 | NON oggi: il mio conto dà ~1 punto di sessione per pausa e riassunti più frequenti; da misurare |
| 13-1, 13-2 | Uguali a 03-1 e 03-5 (due pensatori indipendenti, stessa trovata) | — | già in «ponte» |
| idee mie | «Cancello unico di Stop» e «comando prima del finale» | — | BOCCIATE dalla misura (1 sola cascata in 15 turni) |

- 08:34 F3 gruppi «ponte» e «guardia» lanciati (`wf_54c46d30-a7d`, copione `…/workflows/scripts/c6-correzioni-wf_54c46d30-a7d.js`): lavorano in una COPIA del repo (gli hook veri sono accesi), prova rossa prima del cambio, esce `archivio/C6/correzioni/<gruppo>.patch` + note. Io: rileggo la patch, la applico, rilancio le prove, commit; poi copia in `docs/per-il-kit/`.
- **Prossimo passo**: alle notifiche (04+01, 14+13, correzioni) → righe nuove in tabella, patch da rivedere e applicare, poi le domande a Mario una alla volta (10-5 per prima).
- 08:37 F3 gruppi «sforzo» (`wf_42f05e52-113`), «titoli» e «avvisi» (`wf_d07ae93c-715`) lanciati, stesso copione delle correzioni. Punti spesi: ~26 su 100 alle 08:35 (stima).
- **E14**: alle 08:02 ho detto a Mario «per passo dal vivo: 3 passi su 3»: era il contatore della mod, non il motore. Da correggere con lui nel prossimo messaggio (fatto alle 08:38).
- 08:39 Domande a Mario: schede B6 (rami protetti su GitHub, trovata 10-5) e B7 (livello degli aiutanti, trovata 04-4) nella pagina «Da fare per Mario»; in chat una alla volta. La 10-3 (la guardia non legge il corpo dei file scritti) NON la chiedo e NON la faccio: allenta un controllo per togliere 2 falsi allarmi al giorno, non vale il rischio.

## 13/12 08:40 · PUNTO ESATTO prima del riassunto (appunto)
- Parole di Mario 08:39 (intere): «ocio a sessione corrente farà da collo di bottiglia» + foto: sessione 43% (si azzera 13:20), contesto 269,9k, settimana 64%, Fable 39% (`archivio/C6/mario-2026-12-13-0839-utilizzo.jpg`).
- Il metro sottostima: diceva ~32 punti, la foto 43. Da ora conto **1 punto ≈ 24k di peso** (stima) e tengo margine.
- DECISIONE: fino alle 13:20 NIENTE lanci nuovi di studio. Finiscono solo i 5 gruppi di correzioni già partiti. Poi solo lavoro mio a pochi passi: rileggere e applicare le patch, prove, commit. I 13 temi rimasti (02 05 06 09 12 15 16 17 18 19 20 21 22) ripartono alle 13:20 con la sessione nuova (copione `archivio/C6/copioni/ripresa.js`, diari già pronti in `/tmp/claude-0/s/232122482971/scratchpad/c6/<tema>/ripresa.txt`); mai partiti: 07, 08, 11, esperimento.
- IN SOTTOFONDO (arrivano come notifica; ognuno lascia `archivio/C6/correzioni/<gruppo>.patch` + `<gruppo>.md`, lavorano in copie in `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/<gruppo>/repo`):
  - `wf_54c46d30-a7d`: «ponte» (03-1, 03-2, 03-3, 03-4, 03-5) e «guardia» (10-1, 10-2, 10-6)
  - `wf_42f05e52-113`: «sforzo» → 0.8.1 (04-1, 04-2, 04-3, 04-6)
  - `wf_d07ae93c-715`: «titoli» (01-1, 01-2, dietro interruttore spento) e «avvisi» (01-3, 01-4, 01-5, 01-6)
- A OGNI PATCH, in quest'ordine: (1) `git apply --check`; (2) leggo il diff (solo le righe cambiate); (3) `git apply`; (4) le prove di quel gruppo nel repo vero (`python3 -I tools/test-<hook>.py`; per Sforzo `claude plugin test` + tsc in `sforzo/`); (5) commit e push; (6) copia della patch in `docs/per-il-kit/2026-12-13-<gruppo>.patch` (per Sforzo no: è di questo repo). La guardia per ultima e con più cura: è accesa, un errore blocca ogni comando (prima di applicarla: prova a mano che un comando normale passi con la copia nuova).
- VINCOLI D'ORDINE: «sforzo-2» (14-1, 14-2, 14-6) solo DOPO la patch «sforzo»; «ponte-2» (13-3, 13-5, 13-4a, 13-6) solo DOPO la patch «ponte». Tutti e due solo se restano punti (sennò alle 13:20).
- Sforzo 0.8.1: dopo le prove, copiarla nella mod viva `~/.claude/dev-mods/65300bd8-ec0a-5656-80c6-f50dc6138a2e/sforzo/` e controllare al turno dopo (riga 🧠 senza «N passi su M»; chiave `nera` nell'archivio della mod).
- «titoli»: gli interruttori restano SPENTI finché non provo dal vivo `updatedInput` e `sessionTitle` (una prova per volta, in questa chat).
- Domande aperte a Mario: B6 (rami protetti su GitHub) fatta in chat alle 08:41; B7 (livello degli aiutanti) solo in pagina, in chat dopo la risposta a B6. Schede: file in `/tmp/claude-0/s/232122482971/scratchpad/c6/schede/B6.json` e `B7.json`, `doc_id` `mod-claude--B6` e `mod-claude--B7`, collection `domande`, pagina https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy.
- Alle 13:20: (a) temi rimasti con `ripresa.js` a scaglioni; (b) un controllore indipendente su ogni patch applicata; (c) tutta la batteria `tools/test-*.py`; (d) messaggio alla chat del kit con le patch; (e) resoconto a Mario entro le 14:00.
- Sveglia di sicurezza: `trig_01DBotCqzFRLg427HQcegosi` alle 08:55.

## 13/12 dalle 08:42 (r8)
- 08:42 Mario su B6: «1 vai avanti da solo come tuo consiglio». Esito: la regola NON l'ho potuta creare io (API dei ruleset: 403 «Write access to this GitHub API path is not permitted through this proxy»; la protezione classica dei rami: azione negata dal controllo delle azioni, non riprovata). Passo a mano per Mario: scheda B8 (`mod-claude--B8`), guida in `docs/GUIDE-GIUSTE.md`. B6 chiusa con la sua risposta.
- 08:46 Mario, con la foto `archivio/C6/mario-2026-12-13-0846-utilizzo.jpg`: «aggiornamento per calcolare lavoro». Foto: contesto 129,8k di 395k; sessione 61% (si azzera 13:20); settimana 66%; Fable 44% (14:00). Conto: +18 punti di sessione in 7 minuti (08:39→08:46: 5 esecutori e un riassunto); +2 di settimana, cioè 1 punto di settimana ≈ 9 di sessione (stima grossolana). Restano 39 punti fino alle 13:20.
- 08:48-08:52 arrivate 3 patch su 5 in `archivio/C6/correzioni/`: `ponte` (96 e 94 prove verdi nella copia), `sforzo` 0.8.1 (47 verdi), `guardia` (265 verdi; forme vietate che passano: da 45 a 4 su 65; cancellazioni di rami negate 5 su 5). Ordine: ponte → sforzo → guardia (per ultima, provata a mano). Ancora in corso: `wf_d07ae93c-715` (titoli, avvisi).
- Piano fino alle 13:20: prima le patch (valore certo), poi temi ripresi dal diario a scaglioni di 2 coi punti rimasti; margine di 8 punti per rispondere a Mario.
- 08:55 Mario, a metà dei passi su GitHub, con la foto `archivio/C6/mario-2026-12-13-0855-github-regola.jpg`: «aiutami». Nella foto: «Active» messo, «Bypass list is empty», bersaglio «Default» già aggiunto; il pulsante si chiama «Add target»; le regole stanno sotto «Rules» › «Branch lifecycle». Gli mancano: il ramo di lavoro come secondo bersaglio, controllo delle due spunte, «Create». Guida corretta in `docs/GUIDE-GIUSTE.md`.
- PUNTO ESATTO 08:57: le 5 patch le ho rilette tutte (solo il codice, non le prove): ponte, guardia, titoli, avvisi vanno bene così; in `sforzo` il contatore «scarti» ha un nome ingannevole (conta ogni cambio chiesto dalla mod, non una disobbedienza del motore: sarebbe un altro E14) → toglierlo (riga del conto, campo, prova 04-3) prima di copiare la 0.8.1 nella mod viva. Nessuna patch è ancora applicata.
- PROSSIMO PASSO: per ogni gruppo, in un comando solo: applicare la patch e lanciare le sue prove (se rosse, togliere la patch nello stesso comando); poi salvataggio in un comando a parte; copia in `docs/per-il-kit/2026-12-13-<gruppo>.patch` (Sforzo no). Guardia per ultima. Poi un controllore indipendente per patch (workflow) e il messaggio alla chat del kit.
- 08:59 Mario, con 3 foto (`archivio/C6/mario-2026-12-13-0859-github-regola-{1-alto,2-meta,3-fondo}.jpg`): «ok?». Nelle foto: bersagli «Default» e «claude/laugh…» (nome tagliato dallo schermo), spuntate solo «Restrict deletions» e «Block force pushes», tutte le altre caselle vuote, pulsante «Create» in fondo. Risposta: sì, tocca «Create»; il nome intero del ramo lo controllo io leggendo la regola da GitHub.
- 09:01 Mario: «fatto salvato». PROVA letta da GitHub alle 09:01: regola «Rami protetti» (id 29403734), stato `active`, nessuna eccezione (`bypass` 0), bersagli `~DEFAULT_BRANCH` e `refs/heads/claude/laughing-dirac-w3iiea` (nome intero giusto), regole `deletion` e `non_fast_forward`; `rules/branches/main` e `rules/branches/claude/laughing-dirac-w3iiea` le riportano tutte e due, un ramo qualunque nessuna. Il push forzato NON è stato provato davvero (mai eseguire un comando vietato per provarlo). B8 chiusa, riga tolta da «0. Aspetta Mario».
- 09:04 Mario: «vai avanti»; 09:05 Mario su B7 (livello degli aiutanti): «1» = interruttore nella mod Sforzo, di serie «sotto» (un gradino sotto la chat, mai sotto «Alto»; «/sforzo aiutanti pieno» per il massimo). B7 chiusa. Da fare: trovata 04-4 nella mod Sforzo, dopo la patch `sforzo` (con la sua prova: `passo($,'max','agente-1',true,0)` → chiesto `xhigh`).
- 09:04 Mario, foto `archivio/C6/mario-2026-12-13-0904-utilizzo.jpg`: contesto 257k di 395k; sessione 73% (13:20); settimana 68%; Fable 47%. Conto: +12 punti di sessione in 18 minuti col solo lavoro mio (contesto grande: ogni chiamata rilegge 257k). Restano 27 punti: poche chiamate e grosse; il codice nuovo (interruttore degli aiutanti) a un aiutante col contesto piccolo.
- PUNTO ESATTO 09:07 (appunto prima del riassunto):
  - Applicate, verdi nel repo vero e salvate (commit `041b6bc`): `ponte` (copia in `docs/per-il-kit/2026-12-13-ponte.patch`), `titoli` (copia in `docs/per-il-kit/`), `sforzo` 0.8.1 SENZA il contatore «scarti» (tolto da me: 47 prove verdi, validate verde; la patch in `archivio/C6/correzioni/sforzo.patch` ha ancora gli scarti: vale il repo).
  - Sforzo 0.8.1 copiata nella mod accesa `~/.claude/dev-mods/65300bd8-ec0a-5656-80c6-f50dc6138a2e/sforzo/` alle 09:06. DA CONTROLLARE al turno dopo: riga «🧠 Sforzo» senza «N passi su M»; chiave `nera` nell'archivio della mod.
  - `avvisi`: patch applicata nel repo, le sue 4 prove verdi; NON ancora salvata: aspetta la fine di `tools/test-hook-vivi.py` (comando in sottofondo `br331mih2`). Verde → `git add` dei 4 hook e delle 4 prove + copia in `docs/per-il-kit/2026-12-13-avvisi.patch` + commit. Rossa → `git apply -R archivio/C6/correzioni/avvisi.patch`.
  - `guardia`: NON applicata. Per ultima: in un comando solo `git apply`, poi `tools/test-guardia.py`, `tools/test-hook-vivi.py`, `tools/test-pulisci-scorte.py`; se rosse `git apply -R` nello stesso comando. Poi commit a parte e copia in `docs/per-il-kit/`. Rilettura mia del codice: va bene (aggiunge blocchi, non ne toglie); falsi allarmi possibili solo su testo che cita comandi vietati dopo parole come «then», «do», «if».
  - Deciso da Mario (B7 = 1): interruttore `/sforzo aiutanti sotto|pieno`, di serie «sotto» (trovata 04-4, rimedio e prova in `archivio/C6/rapporti/04-sforzo.md` righe 53-56). Da fare DOPO la 0.8.1 viva controllata: versione 0.8.2. Farlo fare a un aiutante col contesto piccolo, in copia, con prova rossa prima.
  - Dopo: `sforzo-2` (14-1, 14-2, 14-6) e `ponte-2` (13-3, 13-5, 13-4a, 13-6); messaggio alla chat del kit con le patch di `docs/per-il-kit/` (anche: la regola GitHub «Rami protetti» per gli altri progetti; il quiz `tools/quiz-riassunto.py` che qui manca; i ruleset nei repo privati forse a pagamento, da cercare); un controllore indipendente per patch con la sessione nuova delle 13:20; temi rimasti; resoconto a Mario entro le 14:00.
  - Decisioni solo pensate: niente lanci di aiutanti prima del riassunto; restano 27 punti di sessione (foto 09:04), ogni mia chiamata ne costa circa 0,2 (stima): poche chiamate e grosse. Niente domande aperte a Mario: resta solo «collegare GitHub sull'altro account» (tocca a lui).
- 09:09 `avvisi` salvata (commit `ea4f636`, hook vivi 223 verdi). `guardia` applicata nel repo vero: 265 prove verdi, hook vivi 223, pulisci-scorte 25, kit-check 64; da questo comando in poi vale la guardia nuova (questo salvataggio è passato da lei). Tutte e 5 le patch del primo scaglione sono applicate. Prossimo: controllo dal vivo di Sforzo 0.8.1, poi 0.8.2 con l'interruttore degli aiutanti, poi messaggio alla chat del kit.
- 09:09 guardia nuova provata dal vivo senza volerlo: ha negato un mio heredoc in Bash che citava un vietato dopo la parola «command» (falso allarme previsto: i testi che parlano dei vietati si scrivono con Write o Edit). Scritto per la chat del kit: `docs/per-il-kit/LEGGIMI.md`, sezioni 6-10 (la chat del kit è su un altro account: legge da lì, niente messaggio diretto). Sforzo 0.8.1 ricaricata da sola alle 09:08; la chiave «nera» non c'era ancora (si scrive a fine turno): ricontrollare.
- 09:13 Sforzo 0.8.1 dal vivo: la scatola nera scrive (9 righe nell'archivio `~/.claude/plugins/store/sforzo_inline-30376a4400aa.json`, chiave «nera»; visto e chiesto «high») e la riga 🧠 non dice più «N passi su M» (letta in fondo alla mia risposta delle 09:09). Da capire dopo: il motore vede «high» mentre la chat era a «Max». Lanciato 1 aiutante (impegno alto, tetto 22 chiamate, in copia `scratchpad/c6/f4-aiutanti`) per Sforzo 0.8.2, interruttore «/sforzo aiutanti sotto|pieno»: lascia `archivio/C6/correzioni/aiutanti.patch` e `aiutanti.md`. Poi: rileggo il diff, prove nel repo vero, commit, copia nella mod accesa. Peso dalle 09:04: 189k (circa 7 punti, stima).
- 09:15 foto di Mario delle 09:14 (`archivio/C6/mario-2026-12-13-0914-utilizzo.jpg`): contesto 299,9k (prima del riassunto), sessione 82% (si azzera 13:19), settimana 69%, Fable 49%. La mia stima delle 09:13 era «circa 80%»: il metro regge (1 punto ≈ 26k di peso). Restano 18 punti di sessione ≈ 470k di peso (stima) fino alle 13:19: tengo 5 punti per i messaggi di Mario, il resto a 0.8.2, poi `sforzo-2` e `ponte-2` con aiutanti piccoli uno alla volta. Controllori indipendenti e temi rimasti: dalle 13:19 alle 14:00.
- 09:18 Sforzo 0.8.2 (interruttore «/sforzo aiutanti sotto|pieno», di serie «sotto»): patch dell'aiutante riletta da me, applicata, `claude plugin test` 52 verdi 0 rosse, validate esito 0. Copiata nella mod accesa. Da provare dal vivo: riga con `agente` nella scatola nera al prossimo aiutante; che il motore obbedisca al livello chiesto resta un'ipotesi.
- 09:19 Sforzo 0.8.3 (14-1, fatto da me): una domanda breve che chiede un lavoro («si può migliorare…?») non si abbassa più a Medio. Prova rossa prima (1 fail), verde dopo (52 verdi, 0 rosse). Copiata nella mod accesa. Lanciato 1 aiutante per «ponte-2» (13-3, 13-5, 13-4a, 13-6): lascia `archivio/C6/correzioni/ponte-2.patch` e `.md`. Restano di Sforzo: 14-2 (insieme d'oro, serve il sì di Mario sui testi), 14-6 (ipotesi).
- 09:21 foto di Mario delle 09:21 (`archivio/C6/mario-2026-12-13-0921-utilizzo.jpg`): contesto 140,2k, sessione 88% (13:19), settimana 70%, Fable 51%. 6 punti in 7 minuti (aiutante 0.8.2 + i miei turni). Restano 12 punti: aspetto «ponte-2», lo applico, poi FERMO fino alle 13:19 (niente aiutanti nuovi); alle 13:19 controllori e temi, resoconto entro le 14:00.
- 09:27 «ponte-2» applicata (riletta da me): parole di Mario del tratto tutte intere (tetto 4.500 caratteri), via la frase «da fermo» dai 200k, etichetta PROVATA/IPOTESI contata dal ponte, voto a macchina nel diario. Prove: ponte ERRORI 0, soglia 91/91, hook vivi 223, cerca-chat ERRORI 0. Ipotesi da guardare al primo riassunto vero: che il riassunto sia già nel registro quando gira `dopo`. Non fatti: `tools/voto-riassunto.py`, 13-4b. Copia per il kit: `docs/per-il-kit/2026-12-13-ponte-2.patch` (da descrivere in LEGGIMI alle 13:21). Ora FERMO fino alle 13:21.
- 09:35 Cambio di strada (Mario: «devi risolvere»): ricerca dei temi su Sonnet, da subito. Lanciati 17 e 21 alle 09:31. Tema 17 finito: `archivio/C6/rapporti/17-correzioni-mario.md` (7 trovate). Metro 09:31→09:34: aiutanti Sonnet peso 149k, io 23k. NON SO quanto vale il peso di Sonnet in punti di sessione (il metro è tarato su Fable): serve una foto di Mario prima di lanciarne altri. Errore E15.
- 09:36 foto di Mario 09:35 (`archivio/C6/mario-2026-12-13-0935-utilizzo.jpg`): sessione 94% (13:20), settimana 71%, Fable 52%, contesto 171,9k. Dalle 09:21: +6 punti con coda di ponte-2, i miei turni e 2 temi Sonnet (17 e 21, finiti, ~115k token e 3-4 minuti l'uno). Stima: un tema Sonnet ≈ 1-1,5 punti. FERMO fino alle 13:21 (restano 6 punti, solo per rispondere). PIANO 13:21: i 14 temi rimasti TUTTI INSIEME su Sonnet (02 05 06 07 08 09 11 12 15 16 18 19 20 22; stesso testo dei temi 17 e 21, voci in `temi2.js` e `archivio/C6/copioni/audit-kit-1.js`), stima 20 punti e 5 minuti; poi 1 controllore Fable sui rapporti, resoconto entro le 13:55.
- 09:39 Mario: «da Fable a Sonnet fa ridere». PIANO 13:21 CAMBIATO: i 12 temi rimasti (02 05 06 07 08 09 11 12 15 16 20 22) su FABLE a impegno «high» (non max), tutti insieme: stima 5 punti l'uno = 60 su 100 della sessione nuova, ~7 punti di settimana. Sonnet solo per i 4 fatti stamattina (17, 21, 18, 19), che Fable ricontrolla alle 13:21. Lanciati 18 e 19 su Sonnet alle 09:39.
- 13:23 RIPARTITO dopo il riavvio delle 13:21 (scorta della mia sessione unita). Lanciati alle 13:23 su Fable «high» i 12 temi (02 05 06 07 08 09 11 12 15 16 20 22; rapporti in `archivio/C6/rapporti/NN-*.md`) + 1 controllore sui 4 rapporti Sonnet (`controllo-17-18-19-21.md`) + batteria di tutte le prove in sottofondo (`scratchpad/c6/batteria.txt`). Scatola nera di Sforzo dal vivo: 17 righe con `agente` (visto high, chiesto high: l'interruttore annota; «un gradino sotto» non esercitato perché partono già ad Alto). PROSSIMO PASSO: a ogni notifica `git add archivio/C6/rapporti` + commit + push; a tutti finiti (o comunque entro le 13:45) scrivere `archivio/C6/RESOCONTO.md` (tabella dei 22 temi, trovate in ordine di valore, cosa è già corretto, cosa fare per primo) e il messaggio a Mario entro le 13:55.
- 13:30 Guardia: «rotta = nega» in `.claude/settings.json` (02-1/22-1/09-1), provata (finta rotta → deny; sana passa; 265/265; 223). Resoconto in `archivio/C6/RESOCONTO.md`. Arrivati 21 rapporti su 22 (mancano le chiusure di 15 e 16). Prossimo passo: messaggio finale a Mario col resoconto.
- 16:13 B9 risposta di Mario: «No No nessuna consegna la compattazione inoy secondo me è meglio…». Fatto: riga «Quando» della sezione 🔒 di REGOLE.md e testa della skill consegne = niente consegne di routine, consegne solo se l'hook le chiede (riassunto che non parte); nota 12 in `docs/per-il-kit/LEGGIMI.md`; prove verdi (64, 91/91, 223); scheda B9 chiusa. Rete di sicurezza «consegne» in `.claude/riassunto.json` LASCIATA (scelta mia: senza, un riassunto che non parte lascerebbe la chat bloccata). Mario non sa ancora quanto risparmia: da proporre la misura dal diario dei riassunti. PUNTO ESATTO: C6 chiuso (22 rapporti, RESOCONTO.md); nessun aiutante né comando aperto. Prossimo: sveglia C1 delle 19:00.
- 16:18 Fatto dal resoconto la voce 8 (11-1 scorta): falso avviso a ogni riavvio tolto, pulizia notturna sbloccata; prove verdi. Prossimo dal resoconto: voce 3 (avviso «promessa» a vuoto), poi 2 (fine turno respinti).
- 16:19 Fatto dal resoconto la voce 3 (08-3, avviso «promessa» su stime e ipotesi). Prossimo: voce 2 (fine turno respinti), da piano piccolo.
- 16:25 PIANO voce 2 (fine turno respinti). Base 13/12 fino alle 16:24 (`archivio/consumo/2026-12-13-…json` › blocchi): 35 = uncommitted/untracked 13 · promessa 10 (già corretta, voce 3) · titolo «finisce con una domanda» 6 · notifica non letta 4 · segno ❓N 2.
  A · accendo `titolo_auto` {segno, verde} in `.claude/progetto.json` (codice e prove già nel repo, `6b2ed73`): il ❓N lo corregge l'hook, il verde a inizio turno lo mette l'hook. Prove: test-titolo-forma, test-titolo-giallo; dal vivo al primo titolo giallo.
  B · aiutanti: rapporti e file nello scratchpad, li salva il capo in un colpo (02-2): testo in skill `chat-parallela` «Aiutanti» + nota per il kit. Toglie la classe più grande di oggi (13).
  C · dopo, se A e B non bastano: hook dopo la scrittura di una riga di oggi in «0. Aspetta Mario» che dice il titolo giallo pronto (07-2 senza comando a mano). D · mod a fine turno che mette il titolo (06-2): solo dopo la prova di `$.mcp.call` in cloud.
  Misura: blocchi del 14/12 e 15/12 contro questa base.
- 16:26 Fatti A (interruttori titolo accesi, `e403ee4`) e B (aiutanti nello scratchpad, skill chat-parallela + LEGGIMI 15-16). C e D aspettano la misura dei blocchi del 14-15/12. Prossimo dal resoconto: voce 14 (3 prove mancanti in handoff-check e ponte).
- 16:27 Voce 14, parte 1: prove 15-1 e 15-2 in test-handoff-check (94/94; i due guasti messi apposta ora vengono presi, 93/94). Prossimo: 15-3 (prove del ponte «DA SALVARE O ALLINEARE»).
- 16:29 Voce 14 finita: 15-3 nel test del ponte (ERRORI 0; i due guasti messi apposta ora presi). Le 3 prove mancanti ci sono tutte. Prossimo dal resoconto: voce 6 (pannello Sessioni, il controllo del kit guarda la fonte vecchia).
- 16:31 Voce 6 fatta (20-1): riquadro-sessioni legge la fonte giusta; prova 74; dal vivo copia 0.5.0 → 0.11.0. Manca 20-2 (avviso se la copia è vecchia). Prossimo: voce 7 (skill senza «quando usarla», prova di 10 minuti).
- 16:35 Voce 7 fatta (07-1): causa vera = skillOverrides «name-only» del kit sulle nostre 11 skill (non il tetto). Tolte, descrizioni corte e YAML sani, 12 skill di sistema solo-nome; prova nuova verde; elenco aggiornato dal vivo. 🤖 Al prossimo riassunto: nel registro l'elenco nuovo con le nostre descrizioni e le 12 di sistema senza. Prossimo: voce 5 (limiti dell'account letti dalla mod Sessioni) o 13 (pacchetto del kit a metà).
- 16:42 Voce 13, parte 1 (16-1): 15 comandi col paracadute, prova nuova verde, batteria 53/53. Resta 16-2 (pacchetto del kit a metà: scarica-kit e estrai-kit).
- 16:45 Voce 13 finita (16-1 e 16-2): scarico tutto o niente, estrazione ferma su parte vuota; prove rosse prima, verdi dopo; pacchetto vero invariato. Restano dal resoconto: 5 (limiti account, mod), 9 (pause lunghe), 11 (ordini di modo), 12 (chat ambienti).
- 14/12 07:5x Voce 9 (pause lunghe) chiusa da C8: battito provato nella notte (chat intera al ritorno) e riassunto da fermo del motore riconosciuto (Sforzo 0.10.1).
- 14/12 08:0x Voce 5 fatta (06-1), senza toccare la mod Sessioni: i limiti li salva già Sforzo (0.9.1, `costi.limiti`); l'hook `spreco-token.py inizio` li legge e avvisa a gradini (80, 90, 95 % della settimana, una volta per gradino e per sessione; da 90 % la skill cambio-account). Muto senza mod o con dato vecchio. Prova rossa, poi 112/112; nomi doppi: prova nuova in `test-kit-check.py` (169/169), errore E18. Patch `docs/per-il-kit/2026-12-14-limiti-settimana.patch`, nota 24. Restano 11 (ordini di modo: proposta a Mario) e 12 (chat degli ambienti).
- 14/12 08:1x Voce 11 (ordini di modo che si perdono) rivalutata: superata in gran parte. Le consegne di routine non ci sono più (B9) e il ponte del riassunto riporta intere le ultime parole di Mario e l'ultima richiesta vera. Resta solo il caso di una sessione nuova (rara): niente proposta a Mario finché non ricapita. Voce 12 della chat degli ambienti.
- 14/12 08:4x Rapporto 20 (pannello Sessioni), pezzi senza pubblicare: 20-4 e 20-7 fatte (`tools/test-pubblicata.py`: puntatore, commit nella storia, file e numeri al commit, `--valida`; vero verde, 7 guasti messi apposta tutti presi); 20-10 fatte (commento del codice, hook del kit con nota 19 per il kit, riga di CLAUDE.md a 973 token su 1000). Restano 20-2 (avviso copia vecchia), 20-3 (prove dell'aggiornamento), 20-5 e 20-6 (codice: vanno con la prossima versione pubblicata, col sì di Mario).
- 14/12 08:5x 20-2 fatta: `pannello_vecchio()` in `avvio-check.py` (segno al primo sguardo, avviso dopo un'ora se ancora vecchia; 8 controlli nuovi, prova intera verde; dal vivo muto, copia 0.11.0 allineata). Nota 27 per il kit. Restano 20-3, 20-5, 20-6.
- 14/12 08:5x 20-3 fatta: `sessioni/hooks/aggiorna.test.tsx` (7 prove, rete e disco finti, fonte giusta controllata); `claude plugin test sessioni` 7/7; due guasti messi apposta (fonte RVC, controllo del numero tolto) presi. Non è nell'elenco della pubblicazione.
- 14/12 08:5x 20-5 e 20-6 fatte sul ramo: pannello **0.11.1** (suPc non lancia più errori, timer dei 15 secondi con la rete di sicurezza, `action` obbligatoria in `posta`: tipi puliti con i tipi del motore, prima 1 errore). Prove 7/7, validate ok, `test-pubblicata.py` verde. NON pubblicata: `pubblicata.json` resta 0.11.0 (le copie non cambiano). Pubblicarla = col sì di Mario (domanda alla sveglia C1, insieme a Sforzo). Rapporto 20: restano solo 20-8 e 20-9 (con Mario, dopo).

## Diario
- 22/12 08:32 · MARIO 22/12 (risposta alla B387, parole intere): «b387 1» = pubblicare il pannello Sessioni 0.11.1. In corso: prove, poi PR verso main col solo pannello.
- 22/12 08:35 · Pannello 0.11.1 PUBBLICATO (B387 = 1): PR 2, unione normale 53101dc su main (due commit: codice c7f03f4, puntatore 21b2e09), scaricato da fuori; main unito nel ramo. Errore mio per strada: un «cd» fallito e il comando andato avanti (come E42, E52), commit col titolo sbagliato corretto prima dell'invio; da allora «set -e» in testa ai comandi che salvano.
