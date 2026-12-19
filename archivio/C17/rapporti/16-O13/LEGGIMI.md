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
