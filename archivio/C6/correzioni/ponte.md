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
