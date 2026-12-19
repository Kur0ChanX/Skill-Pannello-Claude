# O13 · I 18 file «N → D?»: patch «kit dell'11/12 → Kit 82» dall'Officina r3

Ricevuto il 19/12 fra le 01:00 e le 01:21 in 7 messaggi (m1, m2, m3 troncato, RINVIO 1-4), estratti dal registro della chat con `copioni/estrai-o13c.py` (mai ricopiati a mano). Scritto il 19/12 01:29.

- `pezzi/`: un pezzo di patch per file (`git diff`, nome con `__` al posto di `/`). Qui stanno SOLO i pezzi con byte e sha256 uguali a quelli scritti dall'Officina nel marcatore: 16 su 18.
- `elenco-O2a-base-11-12.txt`: l'elenco O2-a rifatto con la base giusta (158 righe): per ogni file la classe, l'impronta del file nel kit dell'11/12 e la sha256 nel Kit 82.
- `messaggi/`: i testi senza blocchi (m1 = causa del buco e sha256 dei 18 file nel Kit 82; le note di stato).
- Patch intera attesa: 144.286 byte, sha256 `3084961ab306d60846026efa2e1e7e741befeab7802c06cbe8dcde3255308fd6` (pezzi uniti in ordine di nome): si controlla quando ci sono tutti e 18.

## Mancano (richiesti di nuovo all'Officina il 19/12 01:29)
- `.claude/hooks/avvio-check.py`
- `tools/test-scorta.py`

Perché: `.claude/hooks/avvio-check.py` (m2) si decomprime a 28.273 byte ma la sha256 è diversa (righe 165-166 del base64 da 75 e 77 caratteri: errore di copia; la correzione di un carattere non basta, `copioni/o13-ripara.py`). `tools/test-scorta.py` (RINVIO 2) ha dentro, dalla seconda riga, il testo di un altro blocco. I messaggi li ha ricopiati a mano un aiutante dell'altra chat: la sha256 per pezzo ha scoperto tutti e due gli errori.

## Pezzi verificati
| File | Byte | sha256 del pezzo (inizio) |
|---|---|---|
| `.claude/agents/analista.md` | 2272 | `be18af80e2f29dfe` |
| `.claude/agents/cercatore.md` | 1539 | `10178222d3d08200` |
| `.claude/hooks/ponte-riassunto.py` | 21843 | `f2c429b0c7835369` |
| `.claude/hooks/promesse.py` | 2066 | `985d22fd2ceda411` |
| `.claude/hooks/scorta.py` | 8150 | `4c4945c779bb90ba` |
| `.claude/skills/nuova-funzione/SKILL.md` | 7330 | `c1e92fbd97d87052` |
| `.claude/skills/pr/SKILL.md` | 2393 | `dbf87beee31485a1` |
| `tools/archivio-messaggi.py` | 1413 | `b0c66fd05b1dba97` |
| `tools/test-aiutanti.py` | 5761 | `f5ea84a0ca1379e4` |
| `tools/test-archivio-messaggi.py` | 2546 | `161e337e98595705` |
| `tools/test-avvio-check.py` | 16851 | `6b1d7069b43f28f6` |
| `tools/test-numero-scheda.py` | 1305 | `291ff2f960545f8d` |
| `tools/test-ponte-riassunto.py` | 27919 | `3277abbc6dd2ad42` |
| `tools/test-promesse.py` | 2488 | `065d05576757e69a` |
| `tools/test-pulisci-scorte.py` | 1166 | `9392be94e24518bf` |
| `tools/test-skill-intestazioni.py` | 4281 | `b66140a43f396a44` |

## Unione meccanica a tre vie (19/12 01:33, `copioni/o13-unisci.py`, in una cartella a parte: niente nel repo)
- BASE: trovata per tutti nella storia git con l'impronta dell'elenco (commit `3ef5fae8`); per 4 file «manca» (nel kit dell'11/12 non c'erano: base vuota).
- LORO = base + pezzo: per tutti e 16 la sha256 è uguale alla colonna «Kit 82» dell'elenco. Pezzi e base sono quindi giusti (doppia prova).
- Unione pulita, 7 file: `.claude/hooks/promesse.py`, `.claude/skills/nuova-funzione/SKILL.md`, `.claude/skills/pr/SKILL.md`, `tools/archivio-messaggi.py` e `tools/test-archivio-messaggi.py` (questi due da noi mai cambiati: si prende il Kit 82), `tools/test-ponte-riassunto.py`, `tools/test-promesse.py`.
- Con conflitti, 9 file (12 punti): `.claude/hooks/scorta.py` 4; uno ciascuno `.claude/hooks/ponte-riassunto.py`, `tools/test-avvio-check.py`, `tools/test-numero-scheda.py`, `tools/test-pulisci-scorte.py`; e i 4 a base vuota, dove tutto il file è un conflitto solo (da confrontare a due): `.claude/agents/analista.md`, `.claude/agents/cercatore.md`, `tools/test-aiutanti.py`, `tools/test-skill-intestazioni.py`.
- Da fare: il giudizio sui 9 (un aiutante Fable, ricetta di K4), i 2 pezzi mancanti, le prove su una copia del repo. Niente è ancora al suo posto nel repo.

## Aggiornamento 19/12 01:55 · 18 pezzi su 18
Arrivati i RINVII 5 e 6 dell'Officina: `.claude/hooks/avvio-check.py` (3 parti da 58 righe, ognuna con la sua impronta: giuste) e `tools/test-scorta.py`. Tutti e due i pezzi hanno byte e sha256 giusti (28.273 e 6.690 byte). Copione: `copioni/estrai-rinvio56.py` (legge solo le uscite degli strumenti nel registro, non stampa i dati). Dove sopra c'è scritto «16 su 18» ora vale 18 su 18.
Resta da fare: controllo della patch intera (144.286 byte), unione meccanica dei 2 file nuovi (`copioni/o13-unisci.py`), giudizio sui conflitti (`../17-O13-unioni/INCARICO.md`), «O13 chiusa» all'Officina.

## Aggiornamento 19/12 02:15 · unione meccanica su tutti e 18, e controprova con la chiave
Fatto da un `cercatore`; rapporto: `rapporto-18.md`; copioni: `copioni/o13-unisci-2file.py`, `copioni/o13-fonte.py`.
- Patch intera: i 18 pezzi uniti in ordine di nome danno 144.286 byte e la sha256 attesa (3084961a…): GIUSTA.
- Tutti e 18: base + pezzo ha la sha256 della colonna «Kit 82» dell'elenco.
- I 2 file nuovi (scratchpad `o13/unione-3/`, base `3ef5fae8`): `.claude/hooks/avvio-check.py` 3 conflitti · `tools/test-scorta.py` unione pulita.
- Totale: 8 unioni pulite, 10 file con conflitti, 15 punti (i 9 file e 12 punti di prima, più `avvio-check.py`).
- Controprova con `tools/scarica-kit.py --leggi` (il file VIVO del ramo di RVC): 14 file uguali a base + pezzo, 4 diversi: `.claude/agents/analista.md` e `.claude/agents/cercatore.md` (una riga in più nella fonte: «Registro delle chat: usa `python3 -I tools/registro.py`…»), `tools/test-aiutanti.py` (riga 64: `tools/registro.py` al posto di `tools/cerca-chat.py`), `.claude/skills/nuova-funzione/SKILL.md` (6 righe: nella fonte è il testo di RVC, per esempio «origin: scritta per RVC nella #222»).
- Decisione (Fable): il riferimento dell'unione resta la colonna «Kit 82» dell'elenco (= base + pezzo, provata dai pezzi e dalla patch intera). Le 4 differenze non entrano da sole: si chiedono all'Officina (ipotesi, non provate: per 3 file RVC è andato avanti dopo l'elenco; per la skill il file vivo di RVC è la versione del progetto, non quella del kit).
