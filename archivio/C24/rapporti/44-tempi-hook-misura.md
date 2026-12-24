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

## Causa del salto di `avvio-check.py`: NON confermata (24/12)
Provato:
- I 3 avvii lenti sono del 23/12 (01:22 22,3 s · 02:53 26,6 s · 08:30 32,9 s); gli ultimi veloci del 22/12 (21:00 3,9 s · 23:35 5,9 s). Fra le 23:35 e le 01:22 `avvio-check.py` non è cambiato (ultimo commit 22/12 17:20): non è un cambio dentro l'hook.
- In una copia con origine finta e col registro vero della chat (220 MB, sola lettura), facendogli dire i passi (`TEMPO_MAX = 0` solo nella copia): 1,0 s in tutto, ogni passo 0 s, due volte su due. Nessun passo locale è lento coi file di oggi.
- Pezzi che leggono soltanto, sul repo vero: `richieste.py piano` 0,34 s · `promesse.py --aperte --breve` 0,03 s · `git ls-remote --heads origin` 0,34 s (11 rami). `tools/difetti-dei-giri.py` qui non c'è.
- `kit-check.py` aspetta TUTTO `avvio-check.py` (il segno `.git/avvio-in-corso` si toglie alla fine) fino a 25 s: 23,4 · 26,0 · 26,9 s su 30.
- L'hook dice quale passo è lento solo sopra i 45 s (`TEMPO_MAX`): i tre avvii lenti sono rimasti sotto, quindi non c'è traccia.

Ipotesi che resta, per esclusione: la rete al riavvio del contenitore. `ripara()` riprova il fetch dopo 3, 6 e 10 s («la rete può non essere pronta»): 19 s di sole attese se i primi tre falliscono. Non l'ho vista succedere.

Correzione pensata, NON fatta (va con la spia dei limiti, C25 P2): soglia dell'«Avvio lento» da 45 a 15 s, così il prossimo avvio lento dice il passo; margine di `kit-check.py` (30 s di limite con 25 di attesa: limite a 45 s, gli hook d'avvio girano insieme e l'avvio non si allunga).

