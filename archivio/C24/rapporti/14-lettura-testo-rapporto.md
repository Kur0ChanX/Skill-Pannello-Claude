# C24 F3 · Lettura del testo «alla lettera»: rapporto dell'esecutore (Opus, 23/12 sera, base `0a4f308`)

Brief: `10-brief-lettura-testo.md`. Patch salvate in `archivio/C24/rapporti/f3-patch/` (copie di `scratchpad/f3-testo/`): `tutto.patch`, `scorta-nome.patch`, `per-file/<nome>.patch` (15, un commit per file, ognuna si applica da sola su `0a4f308`). NON ancora rilette né rifatte da me.

## 1. Il dubbio della scorta: SÌ, il file era SALTATO (buco di sicurezza, c'è anche nel Kit 124)
- Prova dal vivo (`dubbio.py`, repo e GitHub finti, `scorta.py stop`): prima, un file `not\xe8.md` con una chiave finta arriva nel ramo scorta; dopo resta fuori e `scorta-fuori` dice «not?.md (contiene una chiave)».
- Causa: `run()` legge i nomi con «�», `isfile` è falso, scatta `continue` (`scorta.py:377`).
- Stesso buco per un'altra via, chiuso insieme: un nome con lo SPAZIO davanti, primo dell'elenco, perdeva lo spazio per lo `.strip()` di `run()` e passava (`spazio.py`). I nomi ora passano da un aiuto nuovo, `git_nomi`, che non taglia.
- `test-scorta-chiavi`: prima 3 FALLITE, dopo 65 controlli verdi. Patch: `scorta-nome.patch`.
- 🔴 **BUCO ANCORA APERTO, NON CORRETTO**: se `git diff --cached` fallisce, l'elenco è vuoto e la scorta parte SENZA controllo (provato con un git finto che esce 128: chiavi sul GitHub finto, codice vecchio e nuovo). Col tempo scaduto (30 s) lo stesso vuoto: letto, non provato. Sua proposta: diff fallito = niente scorta, e si dice.
- Il commento di `scorta.py:~312` «la stessa lista ferma il commit (guardia.py)» non è più vero (B448).

## 2. Le chiamate (53 col conto `ast`; 17 corrette nei per-file più 1 in scarica-kit; 35 lasciate)
- Aiuti comuni corretti: `archivio-messaggi:37` (replace per il testo, surrogateescape per i rami), `pulisci-scorte:55`, `pulizia-kit:20`, `numero-scheda:103`, `richieste:68`, `fine-turno:49` (surrogateescape), `registro:76` (replace). Lasciati: `giri-fermi:48` (cade con errore visibile, provato), `ponte-riassunto:74`, `aperte:50` (classe A).
- Singole corrette: `pulisci-scorte:223` (ora legge a byte: prima `text=True` cambiava anche CRLF in LF, non era «byte per byte»), `kit-check:123`, `avvio-check:803, 873, 1169` (la 873 cadeva con un'eccezione non presa; la 1169 senza prova sua), `giri-fermi:186`, `riproponi:234`, `prevolo:107`, `nota-turno:36`, `domande-chiare:251`, `scarica-kit:67` (dava la colpa alla rete).
- Lasciate, classe A o C con errore visibile: `installa-kit:175, 180, 98, 188`, `conta-minuti:42, 54`, `scegli-giro:41, 53, 174`, `guardia:86, 100, 112, 124, 133` (non toccata), `controlla-js:61, 77`, `spreco-token:810`, e i programmi nostri con uscita pulita (sonda con 10 nomi strani).
- Fatto contro il rapporto 04: `git commit` raddrizza da solo un messaggio con `\xe8`; il byte strano arriva solo da commit scritti da altri programmi. Rischio più basso di quanto scritto.

## 3. Prove
Ogni correzione rossa sul codice di prima e verde dopo (`rv.sh <nome>`). Giro finale: 67 verdi su 67 fra le prove che nominano un file toccato. `test-copia-pubblico` rossa uguale prima e dopo.

## 4. `del_kit()`
Tre copie identiche (confronto `ast`), salvo commento e nome della radice. Nessun modulo comune delle prove: servirebbe un file nuovo con la riga in `casa/elenco.txt`.

## 5. Rischi
- `fine-turno`, `richieste`, `riproponi`, `nota-turno`, `domande-chiare` li cambia anche la proposta «fine turno»: le patch valgono su `0a4f308`, insieme non provate.
- Non toccate: le `open(..., encoding='utf-8')` senza `errors=`.
- La guardia ha fermato 2 volte l'esecutore per un falso allarme (testo di una prova col segno «salta i giri» accanto alla parola commit).
