# C9 · 08 · Il gemello dei token (14/12/2026)

Aiutante (Opus 5.5). Niente commit: i due file sono pronti in `tools/`, il commit lo fa la chat principale.
- Programma: `tools/gemello-token.py` (python3 -I, solo libreria standard, niente rete).
- Prove: `tools/test-gemello-token.py`. Esito: **VERDE**, e i 4 guasti messi apposta vengono presi tutti.
- Script di lavoro e uscite grezze: `/tmp/claude-0/s/232122482971/scratchpad/c9/gemello/` (`x1…x11.py`, `d1-d2.py`, `out-*.txt`).
- Dati: registro `65300bd8…jsonl` più 79 file di aiutanti, dal 12/12 08:36 al 14/12 ~13:25 UTC (2,21 giorni).
- Prezzi: solo dal rapporto 05 riga 51 (tabella in testa al programma, con fonte e data).

## In breve
1. **La taratura torna**: il gemello dà **329,76 $**, `get_session` dava **329,66 $** (+0,03 %).
   - Le sole chiamate scritte nel registro fanno 309,47 $ (−6,1 %).
   - Il 6 % che manca sono chiamate che il registro **non scrive**. Il gemello le stima, con una prova fuori campione (sotto).
2. **I 3 scenari migliori** (risparmio al giorno, valore centrale e intervallo):
   - **S4** aiutanti mai su Fable o «max» ereditati: **31 $/giorno** (28,6-33,4).
   - **S6** lavoro meccanico dato a un aiutante Sonnet sopra 150k: **12,8 $/giorno** (9,2-16,4). È un tetto.
   - **S2** riassunto all'arrivo di Mario sopra 200k: **7,2 $/giorno** (4,0-11,7).
3. **Scoperta nuova: la cache scaduta dopo le pause costa 16,5 $** in 2,2 giorni.
   - Sono 10 ricostruzioni con motivo `previous_message_not_found`: si riscrive tutto il contesto, fino a 300k token.
   - È il motivo vero per cui S2 rende più di S1: il riassunto cade proprio dove la cache era già persa.
4. **Due proposte rendono poco**:
   - S8, il ponte più corto: 0,5 $/giorno;
   - S7, il taglio delle skill: 3,3 $/giorno, meno della stima del rapporto 03.
5. **Abbassare la soglia a 150k fa perdere soldi**: −6,5 $/giorno, con 23 minuti in più di attesa.

## 1. Taratura (PROVA)
Comando: `python3 -I tools/gemello-token.py --fino 2026-12-14T13:17:59` (uscita in `out-taratura.txt`).

| voce | `get_session` 14:17 | gemello | scarto |
|-|-|-|-|
| costo | 329,66 $ | 329,76 $ (chiamate scritte 309,47 + nascoste 20,28) | +0,03 % |
| lettura | 422,1M | 402,5M scritti + 19,2M nascosti = 421,7M | −0,1 % |
| scrittura | 14,3M | 12,95M + 1,39M = 14,34M | +0,3 % |
| uscita | 3,72M | 3,65M + 0,05M = 3,70M | −0,5 % |
| entrata | 0,19M | 0,01M + 0,07M = 0,08M | −0,11M |

- **Perché manca l'entrata**: le chiamate Haiku di servizio (titoli e simili) non sono nel registro. Il conto del programma le ha (Haiku 108k di entrata il 13/12). Valgono pochi centesimi.
- **Chiamate nascoste** (il registro non le scrive, le righe `cost-state` sì):
  - un «giro» di servizio a fine turno, che rilegge circa **0,65 volte** il contesto del momento;
  - ogni riassunto: legge tutto il contesto, 5,1k token di uscita, 8k di entrata, e in media **154k scritti** in cache da 1 ora.
  - Misurate dallo scarto fra le righe `cost-state` e le risposte scritte, sulle 17 finestre dal 12/12 08:40 al 13/12 12:31 (`x6.py`, `x7.py`).
- **Prova fuori campione**:
  - dopo il 13/12 12:31 il registro non ha più righe `cost-state`;
  - da lì alle 13:17 del 14/12 lo scarto vero è 5,10 $, il gemello stima 5,05 $.
- **Rigioco a vuoto**: senza nessun cambio, il gemello ridà la chat al centesimo (133,73 $). Lo controlla anche la prova.
- **Prezzi**: la riga `cost-state` vera (Opus, 13/12 08:42, 53,81 $) torna uguale col listino del 05. Anche questa è una prova.
- **Margine del metodo per S1 e S2**:
  - col rigioco alla soglia vera (301k) escono 11 riassunti invece di 12, con uno scarto di −9,2 $;
  - spostando la soglia di ±3k il costo cambia al massimo di 2,5 $.
  - Per questo S1 e S2 si confrontano col rigioco alla soglia vera, non col passato, e l'intervallo è allargato di ±2,5 $.

## 2. Cosa ricostruisce (comando senza opzioni)
Per ogni chiamata il gemello ricostruisce:
- la grandezza del contesto e quanto è nuovo (scritto) o riletto;
- il costo e l'attesa (dai tempi del registro);
- il motore e il livello.

Inoltre segna:
- i riassunti: grandezza prima e dopo, durata, caratteri del ponte e delle skill rimesse;
- i messaggi di Mario: 79;
- i fine turno respinti: 56 blocchi, 109 chiamate in più, 8,56 $;
  - per hook: n.8 «domanda/titolo» 20, n.16 «commit e push» 15, n.10 «promessa 👁» 14, n.5 4, n.7 3;
- gli aiutanti, con tipo, motore, livello e motore nominato o no:
  - 874 risposte su Fable senza motore nominato, 145 $;
  - 521 risposte a «max»;
- le cache rotte, per motivo, con i $ in più:
  - `previous_message_not_found` 10 volte, 16,51 $;
  - `system_changed` 4 volte, 3,36 $;
  - `messages_changed` 28 volte, 1,98 $;
- il ragionamento tolto dall'API: 74 risposte.

Il doppione nel registro: lo stesso id su più righe dello stesso file (una riga per pezzo della risposta). L'uscita vale quella più alta. Fra file diversi, oggi **0 doppioni** (contati e tolti se ci sono).

## 3. Scenari, ordinati per $ risparmiati al giorno
Comando: `python3 -I tools/gemello-token.py --tutti` (uscita in `out-tutti.txt`; ipotesi complete in `out-scenari.txt`).
- Base di tutto il passato: 340 $ in 2,21 giorni (chat, aiutanti e chiamate nascoste).
- Secondi = attesa di Mario risparmiata in tutto il periodo; negativo = aspetta di più.

| # | scenario | $ risparmiati | $/giorno | $/giorno min..max | secondi |
|-|-|-|-|-|-|
| 1 | S4 aiutanti mai su Fable o «max» ereditati (Opus, high) | 68,35 | **30,97** | 28,55..33,39 | 0 (aiutanti: 0..4.946 s in meno) |
| 2 | S6 lavoro meccanico ad aiutante Sonnet sopra 150k (tetto) | 28,33 | **12,84** | 9,24..16,43 | non stimati |
| 3 | S2 riassunto al messaggio di Mario sopra 200k | 15,80 | **7,16** | 3,98..11,68 | −223 (+445 se a fine turno) |
| 4 | S2 riassunto al messaggio di Mario sopra 250k | 14,36 | 6,51 | 5,03..8,20 | −45 (+312 se a fine turno) |
| 5 | S1 soglia 200k | 11,05 | 5,01 | −0,90..14,05 | −490 |
| 6 | S3 nessun fine turno respinto | 9,49 | 4,30 | 2,71..5,90 | +245 (194..292) |
| 7 | S1 soglia 250k | 8,46 | 3,83 | 0,66..8,35 | −178 |
| 8 | S5 un livello più basso sui passi di routine | 8,26 | 3,74 | 1,66..5,82 | +2.159 (796..3.527) |
| 9 | S7 skill vecchie tolte davvero (mod Sforzo) | 7,33 | 3,32 | 1,39..3,69 | 0 |
| 10 | S2 riassunto al messaggio di Mario sopra 150k | 3,94 | 1,79 | −4,80..11,95 | −534 |
| 11 | S8 ponte più corto (~4.000 caratteri) | 1,06 | 0,48 | −0,33..0,53 | 0 |
| 12 | S1 soglia 300k (controllo: è la soglia di oggi) | −2,41 | −1,09 | −2,22..0,04 | 0 |
| 13 | S1 soglia 150k | −14,36 | −6,50 | −20,94..16,66 | −1.380 |

### Cosa suppone ogni scenario (in breve)
- **S4**:
  - stessi token, prezzo Opus al posto di Fable;
  - per tipo: Workflow −44,34 $, aiutanti generici −18,67 $ (questi già chiusi dal 14/12, rapporto 04);
  - «max» → «high»: uscita da ×0,26 a ×1,00, una **stima debole** dai passi della chat (vale altri 0-10,7 $);
  - qualità uguale: **ipotesi**.
- **S6**:
  - «meccanico» = almeno 5 passi di fila con soli Bash, Read, Edit, Write, Grep, Glob, NotebookEdit, senza messaggi di Mario, con la chat sopra 150k;
  - nei dati: 33 corse (499 passi), di cui 21 da almeno 10 passi (425);
  - avvio di un aiutante misurato dal primo passo dei 7 aiutanti Sonnet veri: 42,5k token, 0,11 $;
  - estremo basso: solo le corse da 10+ passi, con l'aiutante che spende il doppio;
  - la chat paga il brief (1k) e il rapporto (2k);
  - **è un tetto**: quante corse siano davvero delegabili il registro non lo sa.
- **S2**:
  - «cambio di lavoro» = ogni messaggio nuovo di Mario: il registro non sa dire se il lavoro cambia;
  - la rete resta, alla soglia di 301k;
  - memoria: da 0 a 1,5 passi riletti in più per ogni riassunto in più (rapporto 03);
  - variante «a fine turno»: stesso costo, Mario non aspetta.
- **S1**:
  - base dopo il riassunto 95k (48k restano in cache), crescita a passo vera;
  - riassunto nascosto misurato, attesa 45 s a riassunto;
  - sopra la soglia di oggi (301k) non si può provare: il registro non ha il contesto oltre il riassunto.
- **S3**:
  - minimo: si toglie solo la prima chiamata dopo il blocco (commit e push servivano comunque);
  - massimo: si tolgono tutte le chiamate fino al fine turno dopo, con il contesto che portavano.
- **S5**:
  - un livello in meno sui passi strumento → strumento senza testo a Mario: 773 passi;
  - l'**elasticità** (quanto cala l'uscita a un livello più basso) è una **STIMA** dal rapporto fra le uscite dei passi veri:
    - Opus xhigh → high: da ×0,55 a ×0,94;
    - Opus high → medium: da ×0,58 a ×1,00;
    - Fable max → xhigh: da ×0,76 a ×1,00;
  - compiti diversi ai vari livelli, quindi il dato è debole;
  - oggi il motore non applica un livello per passo (rapporto 04).
- **S7**:
  - token tolti = caratteri veri di `invoked_skills` (45.531 in 8 tratti, 17.774 in uno) divisi da 3,5 a 2,8;
  - centrale con i riassunti fermi, intervallo anche con i riassunti spostati.
- **S8**:
  - ponti veri da 5.156 a 14.105 caratteri, nuovo ponte 4.000;
  - stesso metodo di S7.

## 4. Cosa ne ricavo (parere, non misura)
- **S4 resta la leva più grande.** La parte Workflow vale da sola 44 $, tutti spesi il 13/12 (~20 $/giorno di media sui 2,2 giorni). Conferma il rapporto 04 (C9-4-2), con un numero misurato.
- **S2 batte S1.** Il guadagno non viene dalla soglia, ma dal **momento** del riassunto:
  - fatto all'arrivo di Mario, cade spesso dopo una pausa, quando la cache è già scaduta;
  - lì il riassunto costa poco, e ricostruire 280k costerebbe ~2,2 $.
  - Fatto a fine turno (idea C9-3-2), Mario non aspetta: +445 s.
- **S6 va provato in piccolo prima di crederci.** Il numero è un tetto. Il rischio vero è la qualità: l'aiutante non sa quello che sa la chat.
- **S3 vale 4 $/giorno e 4 minuti di attesa.** Il blocco che pesa di più è il n.8 (domanda/titolo, 20 volte). Correggere la causa costa meno che pagare il giro in più.
- **S7 e S8**: piccoli. S7 resta giusto perché è un difetto, ma vale ~3 $/giorno, non 2-5. S8 da solo non vale il lavoro.
- **Pause**: 16,5 $ di ricostruzioni dopo `previous_message_not_found`. Uno scenario nuovo da aggiungere: «riassunto o chiusura prima di una pausa lunga». Il gemello ha già i pezzi; serve sapere quando Mario va via.

## 5. Cosa il gemello NON sa misurare
- **Qualità**: se un riassunto in più, un livello più basso, Fable → Opus o un aiutante Sonnet fanno sbagliare di più. Le prove di memoria del rapporto 03 sono l'unico appoggio.
- **Comportamento diverso**: il rigioco tiene fissi i passi veri (stesse letture e stesse uscite). Un modello diverso farebbe un altro numero di passi: lo coprono solo gli intervalli (S6 ×2, S4 «max» ×1).
- **Soglie sopra 301k**: il contesto oltre il riassunto non esiste nel registro.
- **Il «cambio di lavoro» vero** (S2) e il lavoro «delegabile» vero (S6): il registro non ha il significato, solo gli strumenti usati.
- **Le chiamate nascoste una per una**: sono stimate in blocco dalle righe `cost-state`, che il registro scrive solo fino al 13/12 12:31; oltre si usa il fattore misurato.
  - Senza righe `cost-state` (altri progetti) il programma usa i valori di riserva del 14/12 e lo scrive.
- **L'elasticità dell'uscita al livello**: passi diversi a livelli diversi, nessun esperimento a parità di compito.
- **L'attesa di Mario negli aiutanti** (S4, S6): dipende se la chat li aspetta.
- **Effetto del contesto più piccolo dopo S5** (uscita più corta): non contato, quindi il risparmio è un po' sottostimato.
- **Rumore**: S1 e S2 hanno ±2,5 $ di rumore del metodo. Differenze sotto ~1 $/giorno non sono distinguibili.

## 6. Prove (`python3 -I tools/test-gemello-token.py`)
- **Registro finto** costruito dalla prova: 6 risposte nella chat, una delle quali su due righe; un blocco; un riassunto con skill e ponte; un aiutante Fable ereditato con un doppione di un'altra risposta; una riga rotta.
- **Costi calcolati a mano** e controllati uno per uno. Controllati anche:
  - i doppioni (1) e le righe rotte (1);
  - i fine turno;
  - il rigioco a vuoto, uguale al passato;
  - **S1** a 10k: senza riassunto, il conto a mano torna al miliardesimo di $;
  - **S3**: costo di m4 più i 100 token che il riassunto non legge più;
  - **S4**;
  - tutti gli scenari girano, con intervallo e ipotesi.
- **Prezzi**: la riga `cost-state` vera (53,81 $). Un motore senza prezzo deve fermare il programma, non valere 0.
- **Guasti messi apposta**: il programma viene modificato in una copia in memoria (il file su disco non si tocca) e le stesse prove devono diventare rosse. Esito: tutti e 4 presi.
  1. doppioni non tolti;
  2. prezzo di lettura di Opus sbagliato;
  3. blocchi non visti;
  4. riassunto vero perso nel rigioco.
- Ultimo esito: `esito: VERDE` (14/12, ~13:40 UTC).

## 7. Dubbi aperti
- I 154k scritti a riassunto sono una media su 6 riassunti. Tre riassunti hanno scritto 215-233k e tre quasi nulla. In una finestra ci sono stati 219k scritti senza nessun riassunto. **Ipotesi**: riassunti preparati in anticipo, o un giro di servizio dopo una cache scaduta.
- Il «giro» di servizio a fine turno (0,65 × contesto) è un **fattore medio**, non un evento visto uno per uno. Quale funzione del motore lo faccia non è provato: ipotesi riassunto di fine turno o suggerimenti.
- I 3 riassunti «pronti» (durata < 1 s; 247k, 278k e 280k token prima) sono stati fatti in anticipo dal motore. Il gemello non ne paga la chiamata di nuovo. Se in realtà costano di nuovo, i riassunti nascosti valgono un po' di più.
