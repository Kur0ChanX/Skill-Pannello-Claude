# C24-i · Tempi degli hook: misura rifatta · 24/12

Fonte: registro vero della chat, sola lettura. Script e uscite: `f16-tempi/` (`tempi.py`, `misura.txt`, `avvio.txt`). Giorni italiani. Ogni casella: mediana/massimo in secondi.

| Hook (limite) | 20/12 | 21/12 | 22/12 | 23/12 | 24/12 | Giudizio |
|---|---|---|---|---|---|---|
| `da-solo.py`, fine turno (10 s) | 0,2/0,3 | 0,1/1,4 | 2,0/3,9 | 3,3/6,0 | 3,1/6,0 | fermo dal 23/12: massimo al 60 % |
| `avvio-check.py`, avvio (90 s) | 1,7/2,9 | 2,4/5,6 | 4,4/5,9 | 26,6/32,9 | nessun avvio | salto di 6 volte il 23/12 (3 avvii su 3): causa da trovare |
| `kit-check.py`, avvio (30 s) | 2,0/3,5 | 3,0/6,0 | 4,7/6,5 | 26,0/26,9 | nessun avvio | margine 3-4 s: aspetta `avvio-check.py` fino a 25 s (`aspetta_avvio`) |
| ponte `dopo` (30 s) | 3,6/6,4 | 5,8/7,1 | 8,7/10,3 | 9,9/30,0 | 10,2/30,0 | è C24-f (ponte nuovo, proposta pronta) |
| ponte `dopo2` (30 s) | 1,0/1,3 | 1,6/2,3 | 2,9/4,8 | 4,1/30,0 | 4,0/30,0 | idem |

- Gli altri hook di fine turno: dal 22/12 tutti sotto il 35 % del loro limite; nessuno scaduto.
- Limiti della misura: i numeri d'ordine degli hook di fine turno valgono dal 22/12 (l'elenco è cambiato il 21/12 21:05); gli hook muti prima e dopo gli strumenti non lasciano traccia; il 23/12 gli avvii sono solo 3.

## Cosa ne segue
- `da-solo.py` non cresce più: nessuna azione.
- Il rischio vero è `avvio-check.py` lento: oltre i 25 s `kit-check.py` parte coi file di prima del merge e gli restano 3-5 s prima di essere fermato in silenzio (E224). Prossimo passo: la causa del salto del 23/12 (profilo in una copia), poi la correzione dalla radice. La difesa generale resta la spia dei limiti (C25 P2).
