# C6 · correzioni · gruppo «ponte» (rapporto 03)

Esecutore, 13/12/2026. Lavoro in copia: `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/ponte/repo`. Nel repo vero solo queste note e `ponte.patch`. Niente commit, niente push.
Ordine: 03-1, 03-4, 03-2, 03-5, 03-3. La 03-6 non si fa.

## Stato
- FINITO: 5 trovate fatte (03-1, 03-4, 03-2, 03-5, 03-3), 03-6 saltata. Patch scritta e controllata.
- base prima dei cambi (copia): `test-ponte-riassunto.py` → `ERRORI: 0`; `test-cerca-chat.py` → `ERRORI: 0`.

## 03-1 · foto → «[foto]» · FATTA
- Prove: `tools/test-cerca-chat.py` (4 righe «03-1») e `tools/test-ponte-riassunto.py` (2 righe «03-1»).
- ROSSO: `ERR  03-1: foto + testo → «[foto] 5 risposte sforzo risolvi beneee» (6120 caratteri: '{"type": "image", "source": {"')` · nel ponte: `ERR  03-1: foto + testo nel ponte → … niente base64 (5974)` · `ERR  03-1: foto arrivata durante il riassunto → «[foto] …», niente base64 (4994)`.
- Cambio: `tools/cerca-chat.py` `testo_di`, ramo dict: blocco `image`/`document` con `source` → `[foto]`/`[file]`. In più (stesso difetto, strada vicina): `arrivati()` dell'hook usava `str(prompt)` → ora `cc.testo_di`.
- VERDE: `ok   03-1: foto + testo → «[foto] 5 risposte sforzo risolvi beneee» (39 caratteri: …)` · `ok   03-1: foto + testo nel ponte → … (1925)` · `ok   03-1: foto arrivata durante il riassunto → … (2938)`.
- Non toccato: nelle righe `user` (non in coda) `pezzi` salta i blocchi foto senza scrivere «[foto]»; le parole restano, quindi fuori da questa trovata.

## 03-4 · riga «ULTIMA RICHIESTA VERA» in testa alla parte A · FATTA
- ROSSO: `ERR  03-4: riga «ULTIMA RICHIESTA VERA» in testa alla parte A, con l'ora italiana e l'ultimo messaggio intero ('')` · `ERR  03-4: richiesta lunga → intera e una volta sola, in testa … (1 volte)` · `ERR  03-4: con messaggi arrivati dopo, la riga in testa rimanda alla sezione «ARRIVATO» ('')`.
- Cambio: `.claude/hooks/ponte-riassunto.py` `parte_a`: riga in coda alla testa `ULTIMA RICHIESTA VERA (dal registro, <gg/mm HH:MM> ora italiana): «…»: vale questa, non la riga «ULTIMA RICHIESTA» del riassunto.` (intera fino a 4.000 caratteri, poi il taglio dichiarato come prima). In «ULTIME PAROLE» l'ultima diventa un rimando alla testa (sennò 4.000 caratteri due volte e il tetto di 9.500 butta fuori altre parti). Se durante il riassunto è arrivato altro, la riga lo dice e rimanda alla sezione «ARRIVATO».
- VERDE: `ok   03-4: riga «ULTIMA RICHIESTA VERA» in testa alla parte A, con l'ora italiana e l'ultimo messaggio intero ('ULTIMA RICHIESTA VERA (dal registro, 08/12 11:03 ora italiana): «[foto')` · `ok   03-4: richiesta lunga → intera e una volta sola, in testa; le altre restano sotto (1 volte)` · `ok   03-4: con messaggi arrivati dopo, la riga in testa rimanda alla sezione «ARRIVATO»`.
- Prova vecchia stretta (non allentata): «tutto pieno» cercava `'ULTIMA' in t`, che col testo fisso nuovo sarebbe sempre vera → ora cerca `'«ULTIMA parola'`.

## 03-2 · «ERRORI NUOVI» dal file di adesso · FATTA
- ROSSO: `ERR  03-2: voce E12 riscritta in 2 commit dopo `da` → una riga sola, quella del file di adesso (2 righe E12)`.
- Cambio: `parte_b`: `rev = git rev-list -1 --before=<da> HEAD`; `vecchie` = righe di `git show rev:docs/ERRORI.md`; nuove = righe non vuote del file di adesso che non stanno in `vecchie` (non solo quelle con `- **`: così la prova vecchia «B3 caso 2» resta com'era).
- VERDE: `ok   03-2: voce E12 riscritta in 2 commit dopo `da` → una riga sola, quella del file di adesso (1 righe E12)`.
- Misura sui tratti veri col codice nuovo (come P4): riassunto 3 → 4 righe, 1.068 caratteri, doppie nessuna (E10 E11 E12 E13); riassunto 4 → 3 righe, 812 caratteri, doppie nessuna. Uguale ai numeri del rapporto.
- `--before` con i millisecondi (`…03.456Z`) dà lo stesso commit che senza: provato.

## 03-5 · niente quiz se `tools/quiz-riassunto.py` non c'è · FATTA
- ROSSO: `ERR  03-5: quiz «giorno» ma tools/quiz-riassunto.py non c'è → ponte A senza «QUIZ DI LUCIDITÀ»`.
- Cambio: prima riga di `quiz_previsto`: se manca `tools/quiz-riassunto.py` → `False`. Il quiz vero NON è stato scritto.
- VERDE: `ok   03-5: quiz «giorno» ma tools/quiz-riassunto.py non c'è → ponte A senza «QUIZ DI LUCIDITÀ»`.
- Prove vecchie F2 e B301: nel repo finto ora c'è un `tools/quiz-riassunto.py` finto (una riga), messo DOPO la prova nuova; le attese non sono cambiate (4 + 3 righe `ok`).

## 03-3 · file del lavoro scritti con Bash · FATTA
- ROSSO: `ERR  03-3: heredoc su un file del lavoro + «git add -A» → niente avviso «nessun file», e la coda del file c'è` più 5 righe `ERR  03-3: «…» → scritto` (heredoc, tee -a, sed -i, python write, `>file`).
- Cambio: `file_della_chat`: un percorso `docs/lavori-in-corso/<nome>.md` è «scritto» se è il BERSAGLIO di `>`, `>>` o `tee [-a]`, oppure se il comando ha `sed -i` o `write(`/`write_text(`. Più stretto del rapporto (che contava ogni percorso nominato in un comando con `>`): un file solo letto (`cat file > /tmp/x`, `grep … 2>&1`) NON conta, quindi l'avviso non si spegne a torto.
- VERDE: `ok   03-3: heredoc su un file del lavoro + «git add -A» → niente avviso «nessun file», e la coda del file c'è` · `ok   03-3: file del lavoro solo letto con Bash → l'avviso resta` · 7 righe `ok   03-3: «…»` (5 scritto, 2 non scritto).

## 03-6 · SALTATA (fuori dal compito).

## Prove finali (nella copia, tutte con `timeout 120 python3 -I`)
| Prova | Esito |
|---|---|
| `tools/test-ponte-riassunto.py` | `ERRORI: 0` (96 righe ok, 16 sono le nuove) |
| `tools/test-cerca-chat.py` | `ERRORI: 0` (94 righe ok, 4 sono le nuove) |
| `tools/test-hook-vivi.py` | `Hook vivi: 223 controlli riusciti, 0 falliti (57 comandi, 36 file)` |
| `prove_rosse.py` del pensatore, puntato sulla copia | P1 P2 P3 VERDI; P4 resta ROSSA perché lancia da sé il vecchio comando `git log -p`, non il codice dell'hook (il suo «col rimedio: 4 righe (1068 car)» / «3 righe (812 car)» è uguale alla mia misura sul codice nuovo) |
| `py_compile` dei 4 file | ok |
Nessuna prova era rossa prima dei cambi (base: `ERRORI: 0` tutte e due).

## Patch
`archivio/C6/correzioni/ponte.patch` (solo i 4 file permessi). `git apply --check` sul repo vero: pulita. NON applicata, niente commit, niente push.

## Dubbi per Mario
1. **Copia per il kit**: `cerca-chat.py` e `ponte-riassunto.py` sono file del kit. Senza la stessa patch in `docs/per-il-kit/` il prossimo aggiornamento del kit la cancella (fuori dai miei file permessi).
2. **03-5**: finché `tools/quiz-riassunto.py` non esiste il quiz «giorno» della sorveglianza B301 tace del tutto, senza una riga che lo dica. Era già così di fatto (3 chiamate a vuoto), ma ora è silenzioso: serve il sì di Mario se la sorveglianza deve restare visibile.
3. **03-4**: ho cambiato anche «ULTIME PAROLE»: l'ultimo messaggio non è più lì (c'è un rimando), sta intero solo in testa. Scelta mia per non scriverlo due volte (tetto 9.500).
4. **03-3**: resta un falso «scritto» raro (`> /tmp/docs/lavori-in-corso/x.md`, o un `>` dentro il testo di un heredoc); un file scritto tramite una variabile (`>> "$F"`) non si vede ancora.
5. **03-2**: se `git show` fallisce (tempo scaduto) tutto il file risulta «nuovo», tagliato a 900 caratteri; prima in quel caso la sezione mancava.
6. Non provato dal vivo su un riassunto vero: solo prove con chat e repo finti e la misura P4 sui due tratti veri.
