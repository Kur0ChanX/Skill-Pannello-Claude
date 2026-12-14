# C9 · tema 2 · Gli hook del kit visti a fondo, e il kit ripensato da zero

Aiutante della chat principale, 14/12/2026. Solo studio: nessun file del progetto toccato. Le prove a vuoto le ho fatte in una
copia nello scratchpad (`c9/t2/banco/`, con HOME, origin e TMPDIR finti). Non ho fatto commit.
Fonte dei conti: una copia ferma del registro della chat (33,3 MB, 11.810 righe, dal 12/12 08:36 al 14/12 08:05 UTC, circa
47,5 ore). Script: `c9/t2/script/misura.py` (registro) e `c9/t2/script/banco.py` (tempi). Uscite: `c9/t2/misura-*.txt` e `c9/t2/banco-*.json`.

## In una riga
Gli hook sono **veloci**: 0,1 s a strumento e 0,3 s a fine turno, misurati a muro. Il loro costo vero sono due cose:
- i **testi che versano nella chat**: circa 52k token in 47 ore, metà dal solo «ponte» del riassunto;
- i **blocchi di fine turno**: 40 su 150 in tutto, scesi all'11,5% dopo il 13/12.

I difetti nuovi sono tutti piccoli e da correggere con passi piccoli:
- stato condiviso fra chat e aiutanti, scritto senza protezione;
- reti con un tetto di tempo più lungo dell'hook che le contiene;
- un pezzo di handoff-check che in pratica non gira mai;
- quattro definizioni diverse di «inizio turno»;
- un blocco falso di titolo-giallo.

Da zero non rifarei il kit con un processo unico che smista. Farei:
- un solo testo d'avvio a livelli;
- avvisi con un tetto per sessione;
- un modulo comune piccolo, adottato un hook alla volta.

## 1. La tabella degli hook

Giri al giorno = giornata del 13/12 (UTC):
- 754 strumenti della chat e 1171 degli aiutanti, su cui partono anche gli hook PreToolUse e PostToolUse (1925 in tutto);
- circa 80 messaggi di Mario;
- 98 fine turno;
- circa 9 avvii.

Tempo:
- «muro» = tutti gli hook dell'evento lanciati insieme, come fa Claude Code. Banco con il registro da 33 MB, 5 giri, mediana;
- Stop = mediane vere lette dal registro (`stop_hook_summary.hookInfos.durationMs`).

Token al giorno = caratteri di `additionalContext` nel registro ÷ 2 giorni ÷ ~3,3 caratteri per token (**stima**).

| Evento (hook) | Giri/giorno | Tempo | Token/giorno (stima) | Blocchi in 47 h |
|---|---|---|---|---|
| PreToolUse Bash (guardia + altri) | ~1470 (607 chat + 865 aiutanti) | 103 ms a muro (somma da soli 288) | ~0 | guardia 3 (tutti falsi), titolo lungo 3, file nuovo in docs 2, list_sessions 1, aiutante senza motore 1 |
| PostToolUse Bash | ~1470 | 113 ms a muro (somma 300) | ~3.000 (20.190 car. in 92 aggiunte) | — |
| PostToolUse Read | ~115 | 46 ms | ~0 | — |
| PostToolUse Edit/Write | ~120 | 118 ms (somma 336) | compreso sopra | — |
| UserPromptSubmit (6 hook) | ~80 | 145 ms a muro (scorta msg 112 da sola) | ~2.000 (13.269 car. in 66) | — |
| Stop (15 del kit + 1 dell'ambiente) | 98 | mediana 3014 ms sommati in sequenza nel registro; 324 ms a muro al banco | quasi 0 (i blocchi sì: vedi sotto) | 40 su 150: titolo-giallo 19, git-check dell'ambiente 14, promesse 13, notifiche 4, domande-chiare 3 |
| SessionStart startup/resume | ~9 | 484 ms a muro (kit-check 453, avvio-check 340) | ~6.600 (avvio-check 33.027 car. in 18 giri, kit-check 10.844) | — |
| SessionStart compact (ponte dopo + dopo2) | ~5 | non misurato al banco | **~14.000** (93.809 car. in 11 giri) | — |
| Dentro gli aiutanti (tutti gli eventi) | 1397 strumenti in 47 h | come sopra | ~180 (1226 car., 7 avvisi «USCITA ENORME») | — |

**Mediane per hook allo Stop (13/12)**, in ms:

| scorta | foto-chieste | spreco | giri-fermi | domande-chiare | notifiche | nastro | riquadro |
|---|---|---|---|---|---|---|---|
| 288 | 250 | 243 | 225 | 216 | 192 | 187 | 185 |

| consegne-push | ambiente | titolo-giallo | handoff | turno-breve | promesse | cancello | lingua |
|---|---|---|---|---|---|---|---|
| 174 | 176 | 168 | 156 | 151 | 142 | 124 | 103 |

**Quanto pesa il registro più grosso.** Da 3 a 33 MB:
- foto-chieste: +103 ms;
- notifiche-lette: +79;
- nastro-check: +75;
- domande-chiare: +71.

Fa 2,4-3,4 ms per MB a hook. Lo Stop a muro passa da 286 a 324 ms. Questo conferma il rapporto 02: **il tempo non è il problema**.

**I blocchi dopo le correzioni del 13/12 15:27 UTC**: 26 fine turno, 3 blocchi.
- 18:56 titolo-giallo: **a ragione**, c'era un 🔎 per Mario.
- 20:41 promesse: **a ragione**, era una promessa vera con la sveglia.
- 14/12 07:01 titolo-giallo: **falso**, vedi C9-2-6.

**I testi che costano di più** (47 ore, numero di volte e caratteri):

| Testo | Volte | Caratteri |
|---|---|---|
| ponte dopo + dopo2 | 11 riassunti × 2 | 93.809 |
| avvio-check | 18 | 33.027 |
| «Secondo sguardo C333» | 38 | 3.838 |
| «Ora nel futuro» | 13 | 3.859 |
| «MOTORE E IMPEGNO C458» | 14 | 2.668 |
| «File snelli» su ERRORI.md | 10 | 2.428 |
| «File snelli» su DA-FARE.md | 9 | 2.187 |

## 2. Trovate

Il voto va da 1 a 5: V = valore, C = costo, R = rischio. Ognuna dice se è PROVATA o se è un'IPOTESI.

### C9-2-1 · Lo stato di spreco-token è condiviso fra chat e aiutanti e si scrive senza protezione (gara)
- **Tipo**: stato condiviso in un file, gara.
- **PROVA**:
  - `spreco-token.py:93` `file_stato(dati)` dà `.git/spreco-<sessione>.json`. Gli aiutanti hanno lo stesso `session_id` della chat madre e in più `agent_id`: l'ho visto nel mio stdin e nel registro.
  - `tool()` (riga 713) legge, cambia e riscrive il file a ogni strumento. La chiave dell'avviso usa `agent_id` (riga 717), ma il file è uno solo.
  - Il tetto `grandi_detti < 2` (righe 735-736) è quindi **uno solo per chat più aiutanti**.
  - Il 13/12 gli aiutanti hanno fatto 1171 strumenti, spesso in 3-6 insieme.
  - Nel registro 7 avvisi «USCITA ENORME» sono finiti dentro gli aiutanti: ognuno consuma il tetto della chat madre.
- **IPOTESI**: con due scritture quasi insieme se ne perde una, perché c'è `open('w')` e manca `os.replace`. Non l'ho riprodotta.
- **Rimedio**, in `spreco-token.py`:
  1. `tool()`: con `agent_id` si usa un file a parte (`spreco-<sessione>-<agent_id>.json`), oppure solo l'avviso senza stato;
  2. una funzione `salva(st)` che scrive con file temporaneo più `os.replace`, come fa già `ponte-riassunto.py`.
- **Voto**: V 3, C 1, R 1.

### C9-2-2 · In tutti gli hook lo stato si scrive senza protezione: 19 scritture `open(...,'w')`, 2 file su ~35 usano `os.replace`
- **Tipo**: robustezza.
- **PROVA**:
  - `grep -n "open(.*'w')" .claude/hooks/*.py` dà 19 righe;
  - `os.replace` c'è solo in `ponte-riassunto.py` e `riquadro-sessioni.py`;
  - `handoff-check.py:322-323` scrive `state_file` con `open('w')`. Gira insieme ad altri 10 hook PostToolUse, anche negli aiutanti allo UserPromptSubmit (riga 171 li fa uscire solo fuori da lì).
- **Effetto possibile (IPOTESI)**: un hook fermato dal timeout a metà scrittura lascia un JSON tronco. Al giro dopo `json.load` fallisce, l'`except` lo inghiotte e lo stato riparte da zero. Esempio: un avviso «una volta sola» torna a uscire.
- **Rimedio**: una funzione comune `scrivi_json(percorso, dati)` (tmp, `os.replace`, `flock` solo dove scrivono in due). Il modello esiste già in `tools/cerca-chat.py` (aggiorna_diario, `flock`). Va adottata un hook alla volta, partendo da spreco e handoff.
- **Voto**: V 2, C 2, R 1.

### C9-2-3 · Scorta: reti con un tetto di tempo più lungo dell'hook che le contiene, e nessun segnale se la scorta non salva
- **Tipo**: rete senza tetto adatto, errore inghiottito.
- **PROVA**:
  - `scorta.py:190` `scorte_vive(timeout=30)` fa `ls-remote`. La chiama `nome_scorta` (206-221) alla prima scorta di una sessione, anche dall'hook `msg`, che in settings ha timeout 10 s.
  - `scorta.py:239` fa `fetch --deepen=200` con `tempo(120)`, dentro hook da 10 o 60 s.
  - `scorta.py:921` fa un fetch da 30 s.
  - `main` alle righe 963, 977 e 994 ha `except Exception: pass`.
  - In settings tutti i comandi della scorta finiscono con `2>/dev/null || true`.
- **IPOTESI**: in un contenitore nuovo con la rete lenta, l'hook viene fermato a 10 s prima di salvare la data. A ogni messaggio riparte da capo e non arriva mai al push. Nessuno lo vede, perché l'errore è inghiottito e stderr è buttato.
- **Rimedio**:
  1. dove c'è un tetto, che sia `min(tetto, tempo che resta all'hook − 2 s)`; `tempo()` esiste già, basta passargli la scadenza dell'hook;
  2. un file `.git/scorta-ultimo-ok` con l'ora dell'ultimo push riuscito: se è più vecchio di 30 minuti mentre il lavoro cambia, l'avvio (o spreco-token, che è già muto finché va tutto bene) scrive una riga.

  Le scorte sono la rete del lavoro: una rete che si rompe senza dirlo è il difetto peggiore di questa lista, anche se è raro.
- **Voto**: V 4, C 2, R 1.

### C9-2-4 · handoff-check: con il metodo «riassunto» metà del file non gira mai
- **Tipo**: codice morto in pratica.
- **PROVA**:
  - `.claude/riassunto.json` dà il metodo «riassunto», quindi SENZA=True e la soglia RETE è 355k.
  - `handoff-check.py:316-330`: con `SENZA and not RETE` lo script esce subito con `sys.exit(0)`.
  - Quindi il controllo della sveglia (C528, righe 358-370 circa), lo Stop «attesa» (378-388) e il preavviso (389) girano solo con il contesto ≥355k. Nel registro di 47 ore: **0 scatti**.
  - Intanto l'hook parte lo stesso: 150 Stop, ~1470 PostToolUse al giorno, ogni send_later. A ogni messaggio legge 2 MB di coda e fa `json.loads` di ogni riga (righe 232 e 260).
  - Lo stato vero ora è `{"n": 160, "p1": 1}`.
  - Il fusibile `st["attesa"]` esiste: niente giro infinito allo Stop. Questo **chiude il dubbio 22-5**.
- **Rimedio**, due strade:
  - (a) dichiararlo nella testa del file: «con metodo riassunto da qui in giù è solo la rete a 355k»; e, in settings, togliere i comandi `sveglia` e `stop` se Mario conferma che la rete «consegne» basta senza questi pezzi;
  - (b) tenerli e misurarli una volta al mese con una prova che finge 360k.

  Consiglio (a) solo per la testa del file. Il resto resta com'è: costa ~150 ms a giro, ma è una rete.
- **Voto**: V 2, C 1, R 2 (togliere una rete).

### C9-2-5 · Quattro definizioni diverse di «inizio turno»
- **Tipo**: logica che zoppica, doppione di concetto.
- **PROVA**:
  - `inizio_turno` in `nastro-check.py:27`, `titolo-giallo.py:107` e `spreco-token.py:119` conta come inizio turno **anche** il messaggio di sistema «Stop hook feedback». Quel messaggio è `type:user`, `isMeta`, testo stringa (`spreco-token.py:378-379` lo riconosce come tale).
  - `domande-chiare.py:204` invece lo esclude (`not d.get('isMeta')`) e chiede che il primo blocco sia `text`.
- **Effetto (IPOTESI ragionata, non riprodotta)**: dopo un blocco, al secondo giro dello Stop, nastro-check, titolo-giallo e spreco guardano solo la coda dopo il feedback. domande-chiare guarda tutto il turno di Mario.
  - Per titolo-giallo è voluto (commento C469 in `handoff-check.py:172`).
  - Per spreco «turno lungo» il turno si spezza a ogni blocco, quindi lo spreco di un turno con blocchi viene **contato meno**.
- **Rimedio**: una sola `inizio_turno(voce, meta=False)` nel modulo comune, con il parametro esplicito, e in ogni hook la scelta scritta col perché.
- **Voto**: V 2, C 1, R 2 (cambia quando scattano 3 hook: serve la prova sui registri veri).

### C9-2-6 · Un blocco falso di titolo-giallo su «🔎 DA PROVARE: non serve niente da te»
- **Tipo**: blocco falso.
- **PROVA**:
  - registro del 14/12 07:01 UTC: il finale aveva il blocco `🔎 DA PROVARE` con la frase «Non serve niente da te»;
  - titolo-giallo ha bloccato e il modello ha poi rimesso il titolo verde.

  È 1 blocco su 3 dopo le correzioni del 13/12. Ogni blocco rilegge tutto il contesto (~480k token secondo il rapporto 19).
- **Causa**: il controllo guarda se c'è l'intestazione del blocco, non cosa contiene.
- **Rimedio**:
  - in titolo-giallo, saltare un blocco 🔎 che dice «niente da te / non serve»;
  - meglio ancora, regola nella skill `domande`: un 🔎 senza azione per Mario non si scrive. Togliere il testo vale più che insegnare all'hook a ignorarlo.
- **Voto**: V 3 (un blocco evitato vale circa 480k token riletti), C 1, R 1.

### C9-2-7 · Il ponte del riassunto è il testo più caro del kit
- **Tipo**: token.
- **PROVA**:
  - SessionStart compact: `dopo` e `dopo2` hanno messo **93.809 caratteri in 11 giri**, circa 8.500 caratteri (~2.600 token) a riassunto, in due testi;
  - avvio-check ha messo 33.027 caratteri in 18 giri, circa 1.800 a giro.

  Il rapporto 18/19 ha già detto che il contesto dopo il riassunto pesa. Il fatto nuovo è la misura per pezzo: **il ponte da solo è il 55% di tutto ciò che gli hook versano nella chat**.
- **Rimedio**:
  1. guardare quali righe di `dopo2` ripetono il riassunto di Claude Code (parole di Mario, file toccati: il riassunto li conserva già per le «Compact instructions» del CLAUDE.md);
  2. tenere solo ciò che il riassunto **non** può sapere (stato git, domande aperte da DA-FARE, sveglie);
  3. tetto fisso per esempio 4.000 caratteri per i due testi insieme.

  Risparmio, stima: circa 4.500 caratteri a riassunto, ~1.400 token × 5,5 riassunti al giorno = **~7.500 token al giorno** messi in contesto. Si pagano più volte, perché si rileggono a ogni messaggio fino al riassunto dopo.
- **Rischio**: perdere un pezzo che serviva. Va provato con 2-3 riassunti veri, guardando se la chat riparte senza chiedere.
- **Voto**: V 4, C 2, R 2.

### C9-2-8 · Avvisi ripetuti senza tetto per sessione
- **Tipo**: token, rumore.
- **PROVA** (47 ore):
  - «Secondo sguardo C333»: 38 volte;
  - «File snelli» su ERRORI.md 10 volte e su DA-FARE.md 9;
  - «MOTORE E IMPEGNO C458»: 14 volte. Esce ancora: `spreco-token.py:659`;
  - «Ora nel futuro»: 13 volte.

  Ogni avviso è corto, ma lo stesso testo sullo stesso file torna a ogni modifica.
- **Rimedio**: una regola comune «stesso avviso, stesso file, stessa sessione: una volta sola, poi solo se la cosa peggiora». Va in `file-snelli` e `file-nuovi`, con una chiave nello stato di sessione (che deve essere sicuro, C9-2-2).
- **Risparmio**: circa 10.000 caratteri ogni 47 ore, cioè ~1.500 token al giorno (**stima**). Poco, ma toglie rumore che il modello impara a ignorare.
- **Voto**: V 2, C 1, R 1.

### C9-2-9 · Gara possibile fra avvio-check e kit-check (attesa 25 s contro un avvio che può durare 80 s)
- **Tipo**: gara fra hook dello stesso evento.
- **PROVA**:
  - `kit-check.py:291` dorme 0,3 s, poi `aspetta_avvio` (274-285): attende **al massimo 25 s** il segno `.git/avvio-in-corso`. Se il segno non c'è ancora, si arrende subito;
  - avvio-check crea il segno alla riga 1124, cioè dopo l'avvio di Python e l'import di scorta. Il suo allarme è a 80 s (TEMPO_DURO 75) e in settings ha timeout 90;
  - kit-check in settings ha timeout 30.
- **IPOTESI**:
  - con un fetch lento (oltre 25 s) kit-check legge REGOLE e VERSIONE **di prima del merge** e può dire «kit vecchio» quando non lo è più, o al contrario;
  - su un contenitore freddo il segno può arrivare dopo 0,3 s.

  Al banco avvio-check intero dura 340 ms, quindi lì non succede. Non ho dati sugli avvii lenti veri: il registro non ha i tempi di SessionStart.
- **Rimedio**:
  - kit-check scrive in testa «letto prima del merge» quando l'attesa scade;
  - oppure avvio-check, finito il merge, chiama lui il controllo del kit. È una dipendenza in fila, non una gara.

  Prima va misurata: un log di una riga con i tempi dei due hook per una settimana.
- **Voto**: V 2, C 2, R 1.

### C9-2-10 · Cinque hook dello Stop leggono tutto il registro, ognuno per conto suo
- **Tipo**: lavoro doppio.
- **PROVA**:
  - `nastro-check.py:43` e `domande-chiare.py:194` fanno `readlines()` del file intero (33 MB in memoria);
  - notifiche-lette e foto-chieste scorrono tutto con un filtro di testo;
  - titolo-giallo (126) e spreco (134) invece hanno un tetto di coda (2 e 4 MB).
  - Crescita misurata: 2,4-3,4 ms per MB a hook.
- **Valore basso oggi** (324 ms a muro). Diventa visibile oltre ~100 MB di registro (stima: +250 ms a hook).
- **Rimedio**: le stesse 3 righe che usa già titolo-giallo (`seek` agli ultimi 2 MB e salto della prima riga tronca), nei 4 hook senza tetto.
- **Voto**: V 1, C 1, R 1.

### C9-2-11 · Guardia: la testa del file dice il contrario del vero
- **Tipo**: documentazione falsa.
- **PROVA**:
  - `guardia.py:23`: «Se qualcosa va storto la guardia lascia passare (|| true nelle impostazioni)»;
  - in settings, dal 13/12 (c8747e6), il comando è invece `… 2>/dev/null || echo '{…deny…"Guardia rotta…"}'`, cioè rotta = nega;
  - `main` (352-356) lascia ancora passare un ingresso illeggibile, ma a quel punto lo script non è «rotto», quindi la rete del settings non scatta;
  - la guardia gira senza `-I`.
- **Rimedio**:
  - riga 23 riscritta;
  - in `main`, un ingresso illeggibile **su Bash** nega invece di lasciar passare: con i dati veri non succede mai, quindi il rischio è basso;
  - `python3 -I` in settings, come chiede l'ambiente per gli script.
- **Blocchi della guardia in 47 ore**: 3, tutti falsi.
  - 2 «stamperebbe tutte le variabili» su script di analisi: già noto, 08-4;
  - 1 «rm ricorsivo» dentro un heredoc.
  - Il mio `rm -rf` di oggi è stato bloccato **a ragione**.
- **Voto**: V 1, C 1, R 1.

### C9-2-12 · I doppioni: il problema vero non è il copia-incolla
- **Tipo**: funzioni copiate (aggiorna 22-8 con numeri nuovi).
- **PROVA** (analisi AST di tutti gli hook):
  - stesso nome in più file: `git` 8, `oggi` 5, `leggi` 5, `file_stato` 4, `inizio` 4, `ora_italiana` 4, `inizio_turno` 3, `file_memoria` 3, `ramo_di_lavoro` 3;
  - **corpi identici: solo 36 righe in tutto**;
  - in più, avvio-check importa da scorta via `sys.path` e tiene copie di riserva (righe 14-52).
- **Conclusione**: gli hook non copiano codice, **reimplementano lo stesso concetto in modi diversi** (C9-2-5 ne è la prova). Un modulo comune serve per avere *una* definizione, non per risparmiare righe.
- **Rimedio**: `.claude/hooks/comune.py` con 5 funzioni: `git(..., scadenza)`, `scrivi_json`, `leggi_json`, `coda_registro(MB)`, `inizio_turno(meta)`. Ogni hook lo adotta in un commit a sé, con la prova di prima e di dopo.
- **Rischio**: se `comune.py` si rompe, cadono tutti gli hook che lo usano. Quindi `try: import comune / except: copia locale minima`, come fa già avvio-check.
- **Voto**: V 3, C 3, R 2.

## 3. Da zero: il kit se lo rifacessi oggi

Le misure dicono dove sta il costo:

| Cosa | Quanto | Fonte |
|---|---|---|
| tempo degli hook | < 0,5 s per evento a muro | banco |
| testo versato | ~26k token al giorno | registro |
| blocchi di fine turno | prima ~27%, ora ~11% | registro |

Il rapporto 19 dice ~480k token riletti a blocco. 3 blocchi su 26 turni, su 98 turni al giorno, fanno circa 11 blocchi al giorno, cioè **~5M token riletti al giorno (stima)**. È di gran lunga la voce più grossa. Quindi il kit nuovo ottimizza nell'ordine: blocchi, poi testo, poi (non serve) velocità.

**Forma che proporrei.**

1. **Niente processo unico che smista.** Il rapporto 02 lo ha bocciato con misure e la mia lo conferma: 15 hook dello Stop insieme fanno 324 ms a muro, in fila sarebbero 1171. Il parallelismo di Claude Code è già il «centralino gratis».

2. **Un solo testo d'avvio, a livelli.** Oggi all'avvio o al riassunto parlano avvio-check, kit-check, fermo-fable, spreco, riquadro e ponte (dopo + dopo2): fino a 7 testi. Da zero: un solo hook «sintesi» che legge i file di stato scritti dagli altri e manda **un** testo con tetto di 4.000 caratteri:
   - livello 1, sempre: ATTENZIONE, Prossimi passi, domande aperte;
   - livello 2: solo le cose cambiate;
   - livello 3: un rimando al file intero.

   Conto: 134.349 caratteri di SessionStart in 47 ore → tetto 4.000 × 29 avvii e riassunti = 116.000 come massimo, nei fatti molto meno perché il livello 1 è corto. **Stima: −40/−60% dei ~20k token al giorno d'avvio.**
   - Rischio: perdere un avviso raro.
   - Difesa: gli ATTENZIONE non hanno tetto.

3. **Blocchi dello Stop come dati, con una prova per ciascuno.** Tutti i blocchi sono «se nel finale c'è X e manca Y, blocca». Da zero li metterei in una tabella (`.claude/controlli-fine.json`: nome, condizione, testo, esempi veri e falsi presi dal registro), e un test che li fa girare sui finali veri delle ultime 2 settimane.
   - Un controllo nuovo entra solo se il suo tasso di falsi sui finali veri è 0.
   - C9-2-6 sarebbe stato preso prima.

   Non serve un processo unico: lo stesso file lo leggono gli hook di oggi.

4. **Avvisi con tetto per sessione, di serie** (C9-2-8): ogni avviso ha una chiave e un «massimo N volte».

5. **Stato atomico comune e reti con la scadenza dell'hook** (C9-2-2, C9-2-3): `comune.py` piccolo, adottato a pezzi.

6. **Ogni rete dice quando non lavora**: scorta, ponte, guardia. Oggi tutte inghiottono gli errori. Un file «ultimo ok» per ciascuna e una riga sola quando è vecchio.

**Cosa NON cambierei**:
- la guardia in PreToolUse con «rotta = nega»;
- il fusibile dello Stop;
- le correzioni del 13/12, che hanno portato i blocchi dal 27% all'11%;
- la scelta «muto finché va bene» di spreco-token.

## 4. Ordine consigliato (passi piccoli, ognuno un commit con prova)

| # | Passo | Perché prima | Prova |
|---|---|---|---|
| 1 | C9-2-6: il 🔎 vuoto non blocca, più la riga nella skill `domande` | il blocco è la voce più cara | finale del 14/12 07:01 rigiocato: niente blocco |
| 2 | C9-2-3: scadenza dell'hook nelle reti della scorta, più «ultimo ok» | rete del lavoro muta | banco con origin lento (`GIT_TRACE` o un remote che dorme) |
| 3 | C9-2-1 + C9-2-2: stato atomico in spreco e handoff | aiutanti in parallelo ogni giorno | 6 processi `tool` insieme sulla copia: conti giusti |
| 4 | C9-2-7: ponte sotto i 4.000 caratteri | il 55% del testo degli hook | 2-3 riassunti veri, la chat riparte senza chiedere |
| 5 | C9-2-8: tetto per sessione agli avvisi | poco costo | conteggio nel registro una settimana dopo |
| 6 | C9-2-5 + C9-2-12: `comune.py` con `inizio_turno(meta)` | una definizione sola | rigioco dei finali veri, stessi esiti salvo i voluti |
| 7 | C9-2-9: log dei tempi d'avvio, poi la scelta | serve il dato prima | una settimana di log |
| 8 | C9-2-4, C9-2-10, C9-2-11: teste dei file, tetto di coda, `-I` | pulizia | test-guardia verde, banco |

Da zero, i punti 2 e 3 della sezione 3 vengono dopo questi passi e solo se Mario li vuole: sono lavori da Fable (piano a pezzi).

## 5. Cosa NON ho verificato

- **Le perdite vere per le gare** (C9-2-1, C9-2-2): le ho dedotte dal codice e dal parallelismo, non riprodotte.
- **I tempi d'avvio veri lenti** (C9-2-9): il registro non ha le durate di SessionStart. Al banco l'avvio dura 0,5 s.
- **La scorta con la rete lenta** (C9-2-3): non ho simulato un origin lento. L'ipotesi viene solo dai tetti scritti nel codice.
- **Il conto caratteri→token** (÷3,3) è una stima: non ho contato con il tokenizer.
- **Il costo dei blocchi** (~480k token l'uno) viene dal rapporto 19, non l'ho rimisurato.
- **Che i testi del ponte ripetano il riassunto** (C9-2-7) è un'ipotesi: non ho confrontato riga per riga un riassunto con il suo ponte.
- **piano.py e ponte-riassunto.py** li ho letti nelle parti principali (testa, funzioni di aiuto, main), non riga per riga in ogni ramo.
- **Le regole di Claude Code** (hook in parallelo, timeout, tetto di `additionalContext`) le ho prese da quanto osservato nel registro e dai rapporti C6. Context7 ha risposto «quota mensile finita» (14/12), quindi la documentazione aggiornata non l'ho ricontrollata.
