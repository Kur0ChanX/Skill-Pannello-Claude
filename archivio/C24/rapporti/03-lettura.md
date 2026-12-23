# C24 · 03 · Rilettura indipendente del codice del Kit 125
In una riga: 9 difetti provati in 5 file (5 li porta il 125, più l’avviso sbagliato di D2), nessuno ferma un turno senza motivo; i due più gravi stanno in `scorta.py`: una chiave finisce ancora su GitHub, e la scorta rifiutata resta rifiutata per sempre.

Confronto `b664e09` → `d05b022`, 23/12/2026, fino alle 19:06. Copie fatte con `git archive` in `/tmp/claude-0/s/221577547265/scratchpad/c24-lettura/` (sotto: `L/`): `L/nuovo`, `L/vecchio`, progetti finti in `L/finti` con un GitHub finto (cartella locale). Il repo vero solo letto. I comandi si lanciano da `L/`.

## 1. File per file
| File | Esito |
|---|---|
| `scorta.py` | DIFETTO PROVATO: 387 (D1), 982-984 con 1114 (D2), 361+371 (D5), 1084 (D9) |
| `ponte-riassunto.py` | DIFETTO PROVATO: 985-997 (D3), 609 (D6). `coda_lavoro`, `contatori`, `file_della_chat`: GIUSTO |
| `foto-check.py` (e la copia in `kit/hooks/`, uguale) | DIFETTO PROVATO: 227-229 (D4). WebP, JPG, voce «grafica»: GIUSTO |
| `kit-aggiorna.py` | DIFETTO PROVATO: 282 (D7) |
| `promesse.py` | DIFETTO PROVATO: 144 (D8). DUBBIO: 141 (sotto) |
| `fermo-fable.py` | DUBBIO: 87-93 (sotto) |
| `da-solo.py` | GIUSTO. Memoria rifatta sul registro vero (207 MB): 0,65 s, hook intero 0,5 s |
| `piano.py` | GIUSTO. Regge cartelle e file non UTF-8 dentro `docs/lavori-in-corso/` |
| `nota-turno.py`, `soglia-riassunto.py`, `titolo-forma.py`, `kit-check.py` | GIUSTO (riletti, prove loro verdi, niente prove mie) |
| `avvio-check.py` | GIUSTO (riletto, prova sua verde) |
| `tools/numero-scheda.py` | GIUSTO. Due chat, la prima non ancora nel ramo: B1 e B2; senza rete lo dice |
| `tools/richieste.py` | GIUSTO (`storia`, `mancano`, `scrivi`); foto a cavallo di Capodanno: allegata |
| `tools/allineamenti.mjs` | GIUSTO (riletto, prova sua verde) |
| `titolo-giallo.py` | GIUSTO nel suo codice; riceve il guaio di D6 |
| `tools/fine-turno.py` | Non è cambiato fra i due commit |

Prove del kit rilanciate in `L/nuovo`, tutte verdi: scorta-chiavi, da-solo, ponte-riassunto, promesse, fermo-fable, piano, foto-check, numero-scheda, titolo-forma, nota-turno, soglia-riassunto, allineamenti, kit-aggiorna, richieste, titolo-giallo, avvio-check. Quindi nessuno dei nove difetti ha un caso nella sua prova.

## 2. I difetti
**D1 · Una chiave va su GitHub se il file è stato rinominato · PROVATO**
- Effetto: `mv .env.example .env`, ci scrivo la chiave, e la scorta la manda. Nessun avviso.
- Causa: `scorta.py:387`, `git diff --diff-filter=AMT` senza `--no-renames`: git lo chiama «rinominato» (R) e il filtro lo salta.
- `bash scorta_segreti.sh nuovo` → `scorta-principale-…/lavoro: .env` · `1` (una riga con la chiave). Controprova con `cp` (`bash s2.sh nuovo`): `.env (è un file di chiavi)`, fuori dalla scorta.
- Nel 124: usciva lo stesso (nessun controllo). Il 125 promette di fermarla.
- Visto passando, stesso filtro in `guardia.py` › `file_in_partenza`: dopo `git mv` e `git add`, `git commit -m prova` passa (`bash gmv.sh` → nessun testo). Con `git add .env && git commit` invece ferma.

**D2 · Scorta rifiutata da GitHub: tolto il file, resta rifiutata per sempre · PROVATO**
- Effetto: la chat fa ciò che dice l'avviso («togli la causa»), anche commit e push riusciti, e «SCORTA NON ARRIVA SU GITHUB» torna a ogni messaggio. Da lì in poi la scorta non salva più niente: resta solo ciò che la chat manda col suo push.
- Causa: `scorta.py:982-984`, la scorta nuova ha per genitore quella di prima (`-p prima`), che contiene ancora il file: GitHub rifiuta tutta la catena.
- Quando capita: una chiave che `CHIAVI_DENTRO` non conosce, o quelle di D1 e D5.
- `bash catena.sh nuovo` → file tolto al messaggio 3; ai messaggi 4, 5 e 6 ancora `GH013 … in acda1e54…`, sempre lo stesso commit vecchio; su GitHub solo `refs/heads/lavoro`.
- Nel 124: la catena c'era già, ma in silenzio. Nel 125 è nuovo l'avviso, e il rimedio che dà non basta.

**D3 · Dal mese nuovo `erede` dice «forse mai guardato» di messaggi vecchi già guardati · PROVATO**
- Effetto: dal primo messaggio di gennaio, chi riprende una catena vede fino a 8 messaggi di novembre come «⚠️ SOLO NELLA SCORTA». Rischia di rifare lavoro già fatto. Capita a ogni cambio di mese.
- Causa: `ponte-riassunto.py:997` legge gli ultimi 2 mesi di OGNI ramo: il ramo ha dicembre e gennaio, una scorta di dicembre ha novembre e dicembre. La differenza (988) è tutto novembre.
- Comandi: progetto `L/finti/erede`, `python3 -I .claude/hooks/ponte-riassunto.py erede Main` → 4 messaggi «di novembre, già guardato» segnati così, con la scorta già tutta nel ramo (`merge-base --is-ancestor` vero).
- Nel 124: no, la riga è nuova.

**D4 · PNG piccola: l'avviso dà un rimedio che non funziona · PROVATO**
- Effetto: foto PNG di un prodotto sotto i 700 px. L'avviso dice: «nonapp» nel nome del file. Rinominata, è bloccata con lo stesso testo. La chat gira a vuoto.
- Causa: `foto-check.py:227` esclude i PNG dall'eccezione, ma il testo di 229 la offre a tutti. Il blocco dei PNG è voluto (`test-foto-check.py:99`), il testo no.
- `tazza-nonapp.png` 400×400 → `FOTO BLOCCATA … «nonapp» nel nome del file`, esce 2; `tazza-nonapp.jpg` → esce 0.
- Nel 124: bloccata uguale, senza il consiglio sbagliato.

**D5 · Tanti file nuovi insieme: dopo 3 secondi le chiavi non si cercano più, in silenzio · PROVATO (caso costruito)**
- Effetto: con molti file nuovi non salvati, una chiave in uno degli ultimi va su GitHub e nessuno lo dice.
- Causa: `scorta.py:361` e `371`, tempo finito = il file passa. Il controllo sul nome (`.env`, `.pem`) resta.
- `python3 -I finti/grande/t.py $PWD/finti/grande/p` → 6001 file, 128 MB: `fuori: {} 3.04 s`; lo stesso file da solo: `contiene una chiave`.
- Nel 124: nessun controllo.

**D6 · Un riassunto saltato: la domanda di un'altra chat torna «mia» · PROVATO**
- Effetto: chat vecchia ferma a r5, l'erede ha preso r6. Se il ponte salta un riassunto e la vecchia passa a r7, conta come sue le righe r6: numero «❓» sbagliato nel titolo e domande altrui riproposte.
- Causa: `ponte-riassunto.py:609` segna in «salti» solo i numeri da `r` in su, non quelli fra la mia ultima versione e `r`.
- `python3 -I gi.py` → `riassunto 2: r7, righe credute mie: []` · `riassunto 3: r7, righe credute mie: ["- Main r6 … dell'altra chat"]`.
- Nel 124: succedeva sempre; il 125 cura il caso normale, resta questo. Il ponte può saltare: rapporto 01, 28-30 s su 30.

**D7 · Prova rossa dopo l'aggiornamento: la «riga rossa» detta spesso non dice niente · PROVATO**
- Effetto: nel progetto arriva «Riga rossa: test-foto-check.py: «6 ROSSE (foto-check)»», senza cosa non va. Il resto sta in `rosse.txt`.
- Causa: `kit-aggiorna.py:282` conosce `ERR`, `FALLIT`, `ROSS`, `KO`, `…Error`; altre prove scrivono `NO  …` (5 file), `ERRORE: …` (5 file), `✗` (`test-guardia.py`). Conto fatto cercando nel testo delle prove: è una stima.
- `python3 -I ../rr2.py` da `L/rotto` (soglia rotta apposta) → la riga qui sopra; quella utile era `NO  bassa risoluzione (390 px): bloccata → exit 0`.
- Nel 124: nessuna riga; meglio di prima, ma non fa il suo lavoro.

**D8 · `promesse.py --controlla` tace se il commit di prima ha un carattere non UTF-8 · PROVATO (raro)**
- Effetto: nessun difetto detto e uscita 0, come se fosse tutto a posto.
- Causa: `promesse.py:144`, `text=True` senza `errors='replace'`: l'eccezione non è fra quelle prese.
- `bash lat.sh` → nuovo: niente, esce 0; vecchio: `C2: con 👁 servono «Lo vedi…»`, esce 1. **Regressione** del 125.

**D9 · Rete giù presa per rifiuto di GitHub se il nome del repo contiene «secret» · PROVATO (raro)**
- Effetto: avviso subito, con la colpa a un file, invece di aspettare 15 minuti.
- Causa: `scorta.py:1084`, `\bsecrets?\b` cercato in tutto il testo, indirizzo compreso. `DEFINITIVO.search("… github.com/tizio/secret-santa/': Could not resolve host…")` → vero.
- Nel 124: nessun avviso.

## 3. Dubbi
- `fermo-fable.py:87-93`: motore cambiato a metà risposta, poi oltre 300 KB o un avviso di sistema, ancora col motore vecchio → dice il motore vecchio (`python3 -I motore.py nuovo`, casi B, C, D; il 124 diceva quello scelto). Ma nei fatti veri non succede: 13 cambi, 48 messaggi dopo, 0 sbagliati (`vero_motore.py`); il motore nuovo risponde entro pochi secondi. Costruito, basso rischio.
- `promesse.py:141`: guarda solo l'ultimo commit. Promessa tolta e salvata: rosso; un commit dopo: «in ordine» (`bash prom.sh nuovo`). Se fra i due nessuno lancia `--controlla`, si perde. Non so se è una scelta.
- `foto-check.py`, voce «grafica» scritta come testo e non come elenco (`"web"`): ignorata senza dirlo (`bash fg.sh`).

## 4. Ordine di rischio
1. D1 chiave su GitHub · 2. D2 scorta bloccata per sempre · 3. D3 messaggi vecchi (scatta a gennaio) · 4. D5 · 5. D6 · 6. D4 · 7. D7 · 8. D8 · 9. D9.
Portati dal 125: D3, D4 (il testo), D7, D8, D9 e l'avviso di D2. Già nel 124: la perdita di D1 e D5, la catena di D2, D6.

## 5. Cosa NON ho potuto guardare
- GitHub vero: il rifiuto di D2 è imitato con un `pre-receive` locale che guarda ogni commit nuovo, come dice di fare la push protection. Dal vero non provato.
- Disco freddo (contenitore appena nato): i tempi sono a macchina quieta e file già in memoria.
- `kit-aggiorna.py` dal vivo nei progetti, Windows, un progetto che sta in una sottocartella del repo.
- Le due chat insieme nello stesso clone (`scorta-ko` è uno solo per tutte): solo letto, non provato.
- Non rifatti: `domande-chiare`, `aperte`, `cancello-fatto`, `allegato`, `quanti`, `controlla_chiavi`.
- La punta del repo è andata avanti mentre leggevo (`1b8880a`): in `.claude/hooks` e `tools` non è cambiato niente.
