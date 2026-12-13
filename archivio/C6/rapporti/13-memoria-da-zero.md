# 13 · Memoria della chat progettata da zero (seconda opinione sulla Compattazione Ynoy)

**Stato: PRIMA STESURA** (solo ciò che era già misurato dal primo aiutante; il confronto con `ponte-riassunto.py` e le prove «dato → atteso» arrivano nella stesura finale, più sotto non ci sono ancora).

Cartella delle misure: `/tmp/claude-0/s/232122482971/scratchpad/c6/13-memoria-da-zero/` (script `m01`…`m11`, copia ferma del registro `registro-foto.jsonl`, 4335 righe, 12,86 MB). Negli esempi `R` = quella copia.

## 1. Misure già fatte

| Cosa | Numero | Comando |
|---|---|---|
| Riassunti automatici in questa chat | 4 (righe 922, ~2380, 3354, ~4160) | `python3 -I m05_contesto.py R` |
| Primo riassunto | da 301.494 a 12.561 token, 38,7 secondi | `python3 -I m05_contesto.py R` |
| Contesto vero subito dopo un riassunto | 77.366 · 81.470 · 88.858 · 89.403 token | `python3 -I m08_cache.py R` |
| Parole di Mario nel primo tratto (300k token) | 575 caratteri, circa 164 token = 0,1% | `python3 -I m07_epoche.py R` |
| Messaggi veri di Mario | 36 nei record «user» + 14 arrivati come allegato «queued_command» | `python3 -I m03_mario.py R` · `python3 -I m04_code.py R` |
| Tempo per leggere tutto il registro in Python | 0,08 secondi | `python3 -I m06_tempo.py R` |
| Dopo il riassunto 2 e il 4 la cache è ripartita da zero | 81.468 e 89.401 token riscritti a prezzo pieno (8 $ per milione) | `python3 -I m08_cache.py R` |
| Spesa della chat fino alla riga 3791 | 51,00 $ | `python3 -I m10_costo_riassunto.py R` |

## 2. Il mio progetto (scritto PRIMA di leggere `ponte-riassunto.py`)

Idea guida: **il riassunto scritto dal modello è la memoria più debole**. Tutto ciò che una macchina può copiare esatto non deve passare dal modello.

| Pezzo di memoria | Dove vive | Chi lo scrive | Costo in token |
|---|---|---|---|
| Parole esatte di Mario | registro su disco → «scheda» → rimesse nel contesto dopo il riassunto; copia durevole in `docs/lavori-in-corso/<C>.md` | hook (copia a macchina) | circa 164 token ogni 300k (misurato) |
| File toccati | scheda (da Edit/Write del registro + `git status`) | hook | circa 200 token (stima) |
| Domande aperte | scheda (ultimo blocco «❓ DOMANDE» senza risposta) + `docs/DA-FARE.md` | hook | circa 100 token (stima) |
| Punto esatto e prossimo passo | ultimo testo di Claude, copiato intero nella scheda | hook | circa 300 token (stima) |
| Decisioni col motivo, provato / ipotesi | riassunto del modello, guidato da istruzioni corte; durevole in `docs/lavori-in-corso/<C>.md` | modello | dentro i 12.561 del riassunto |

Momento del riassunto:
1. **Prima** (hook PreCompact): leggo il registro (0,08 s), estraggo la «verità» (parole di Mario, file, domande, ultimo testo) in un file. Zero token.
2. **Dopo** (hook PostCompact o SessionStart con origine «compact»): confronto a macchina il riassunto con la verità. Ogni parola di Mario o file che manca viene rimesso nel contesto dall'hook. Il quiz non lo fa il modello: lo fa lo script sul testo del riassunto.
3. **Controllo**: un contatore per riassunto (quante parole di Mario intere, quanti file nominati). Se scende, avviso.

Le trovate, il confronto col sistema di oggi e le prove «dato → atteso» sono nella stesura finale.
