# Le domande di prima portano ancora alla chat vecchia, chiusa (C34)

## Cosa è successo
Riaperta «Casa del Kit» in una chat nuova (28/12), il blocco «⚠️ Aspettano te» dava per B463, B488, B470 e B506 il link della chat vecchia, chiusa. Succede a ogni chat riaperta.

## Causa (provata)
`link_chat` in `.claude/hooks/avvio-check.py` cerca la chat che aveva la versione scritta nella riga («r94»). Giusto finché la chat è la stessa; se una chat nuova ha ereditato le domande, quella vecchia non risponde più. Il contatore delle versioni lo sa già (`erede`), ma `link_chat` non lo guardava.

## Correzione proposta
Se dopo quella chat ce n'è una che ha ereditato, il link va all'ultima erede; se è la chat aperta, niente link («è in questa chat»). Le catene senza eredi restano come oggi.

## Prova
`tools/test-avvio-check.py`: 3 casi nuovi, 2 rossi sul codice di oggi, verdi con la correzione (ERRORI: 0). Dal vero: in questa chat le quattro righe dicono «è in questa chat».

Rossa (codice del kit): aspetta il sì di Mario, B520. Pronta, non applicata: `archivio/C34/6-link-chat-nuova.patch`.

Giro intero in una copia con le patch 1, 3, 4, 5 e 6 insieme: 119 verdi su 119 (28/12 13:15).
