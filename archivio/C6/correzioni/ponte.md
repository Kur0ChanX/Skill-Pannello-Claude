# C6 · correzioni · gruppo «ponte» (rapporto 03)

Esecutore, 13/12/2026. Lavoro in copia: `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/ponte/repo`. Nel repo vero solo queste note e `ponte.patch`. Niente commit, niente push.
Ordine: 03-1, 03-4, 03-2, 03-5, 03-3. La 03-6 non si fa.

## Stato
- iniziato: copia fatta, lettura del codice in corso.
- base prima dei cambi (copia): `test-ponte-riassunto.py` → `ERRORI: 0`; `test-cerca-chat.py` → `ERRORI: 0`.

## 03-1 · foto → «[foto]» · FATTA
- Prove: `tools/test-cerca-chat.py` (4 righe «03-1») e `tools/test-ponte-riassunto.py` (2 righe «03-1»).
- ROSSO: `ERR  03-1: foto + testo → «[foto] 5 risposte sforzo risolvi beneee» (6120 caratteri: '{"type": "image", "source": {"')` · nel ponte: `ERR  03-1: foto + testo nel ponte → … niente base64 (5974)` · `ERR  03-1: foto arrivata durante il riassunto → «[foto] …», niente base64 (4994)`.
- Cambio: `tools/cerca-chat.py` `testo_di`, ramo dict: blocco `image`/`document` con `source` → `[foto]`/`[file]`. In più (stesso difetto, strada vicina): `arrivati()` dell'hook usava `str(prompt)` → ora `cc.testo_di`.
- VERDE: `ok   03-1: foto + testo → «[foto] 5 risposte sforzo risolvi beneee» (39 caratteri: …)` · `ok   03-1: foto + testo nel ponte → … (1925)` · `ok   03-1: foto arrivata durante il riassunto → … (2938)`.
- Non toccato: nelle righe `user` (non in coda) `pezzi` salta i blocchi foto senza scrivere «[foto]»; le parole restano, quindi fuori da questa trovata.

## 03-4 · riga «ULTIMA RICHIESTA VERA» in testa alla parte A
- ROSSO: `ERR  03-4: riga «ULTIMA RICHIESTA VERA» in testa alla parte A, con l'ora italiana e l'ultimo messaggio intero ('')` · `ERR  03-4: richiesta lunga → intera e una volta sola, in testa … (1 volte)` · `ERR  03-4: con messaggi arrivati dopo, la riga in testa rimanda alla sezione «ARRIVATO» ('')`.
- Cambio: `.claude/hooks/ponte-riassunto.py` `parte_a`: riga in coda alla testa `ULTIMA RICHIESTA VERA (dal registro, <gg/mm HH:MM> ora italiana): «…»: vale questa, non la riga «ULTIMA RICHIESTA» del riassunto.` (intera fino a 4.000 caratteri, poi il taglio dichiarato come prima). In «ULTIME PAROLE» l'ultima diventa un rimando alla testa (sennò 4.000 caratteri due volte e il tetto di 9.500 butta fuori altre parti). Se durante il riassunto è arrivato altro, la riga lo dice e rimanda alla sezione «ARRIVATO».
- VERDE: `ok   03-4: riga «ULTIMA RICHIESTA VERA» in testa alla parte A, con l'ora italiana e l'ultimo messaggio intero ('ULTIMA RICHIESTA VERA (dal registro, 08/12 11:03 ora italiana): «[foto')` · `ok   03-4: richiesta lunga → intera e una volta sola, in testa; le altre restano sotto (1 volte)` · `ok   03-4: con messaggi arrivati dopo, la riga in testa rimanda alla sezione «ARRIVATO»`.
- Prova vecchia stretta (non allentata): «tutto pieno» cercava `'ULTIMA' in t`, che col testo fisso nuovo sarebbe sempre vera → ora cerca `'«ULTIMA parola'`.

## 03-2 · «ERRORI NUOVI» dal file di adesso
- ROSSO: `ERR  03-2: voce E12 riscritta in 2 commit dopo `da` → una riga sola, quella del file di adesso (2 righe E12)`.
- Cambio: `parte_b`: `rev = git rev-list -1 --before=<da> HEAD`; `vecchie` = righe di `git show rev:docs/ERRORI.md`; nuove = righe non vuote del file di adesso che non stanno in `vecchie` (non solo quelle con `- **`: così la prova vecchia «B3 caso 2» resta com'era).
- VERDE: `ok   03-2: voce E12 riscritta in 2 commit dopo `da` → una riga sola, quella del file di adesso (1 righe E12)`.
- Misura sui tratti veri col codice nuovo (come P4): riassunto 3 → 4 righe, 1.068 caratteri, doppie nessuna (E10 E11 E12 E13); riassunto 4 → 3 righe, 812 caratteri, doppie nessuna. Uguale ai numeri del rapporto.
- `--before` con i millisecondi (`…03.456Z`) dà lo stesso commit che senza: provato.

## 03-5 · niente quiz se `tools/quiz-riassunto.py` non c'è
- ROSSO: `ERR  03-5: quiz «giorno» ma tools/quiz-riassunto.py non c'è → ponte A senza «QUIZ DI LUCIDITÀ»`.
