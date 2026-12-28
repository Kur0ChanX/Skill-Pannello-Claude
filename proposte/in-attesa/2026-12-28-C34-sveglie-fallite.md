# Una sveglia che fallisce quando suona non lo dice a nessuno (C34)

Mario 28/12: «quella di RVC Main (create_trigger, 07:13) è fallita con ACCESS_DENIED il 27/12 e il 28/12, e nessuno me l'ha detto. […] Aggiungi il controllo delle sveglie che falliscono quando suonano, con avviso a me e prova rossa/verde.»

## Causa (provata)
`get_trigger` di «Sveglia dei giri 07:13» (28/12): `last_run` FAILED, ACCESS_DENIED, 28/12 07:13:43; ultima riuscita il 26/12. Il servizio tiene solo l'ultimo giro: quello del 27/12 da qui non si vede. `da-solo.py` guarda solo la risposta di quando la sveglia viene messa; nessun file del kit legge `last_run`.

## Correzione proposta (`.claude/hooks/notifiche-lette.py`)
A fine turno, e prima ancora in `tools/fine-turno.py` che lancia lo stesso controllo:
1. guarda nel registro le sveglie messe da questa chat (anche ripetute) con l'ora passata da 10 minuti e mai arrivate;
2. fa leggere alla chat quella sola sveglia con `get_trigger` (non `list_triggers`: porta i testi di tutte);
3. se è fallita, o non è mai partita, vuole la riga «⚠️ ATTENZIONE» a Mario: quale sveglia, perché, cosa non è stato fatto, il rimedio.
Si ferma dopo 4 volte per la stessa sveglia; tace se è arrivata, spenta, tolta, già detta a Mario, o se c'è una notifica ancora da leggere.
Scartati: un hook che chiede da solo al servizio (gli hook non possono); la lettura di tutte le sveglie a ogni avvio (lunga e cara).

## Cosa non copre
Una chat che nessuno apre non se ne accorge. Quelle le può guardare il Postino delle 08:38, che è di «Stato Avanzamento Progetti»: proposto a quella chat il 28/12. In RVC il controllo arriva solo col kit nuovo (oggi ha il 129).

## Prova
`tools/test-notifiche-lette.py`: 17 casi nuovi, con le risposte vere del servizio. Rossa sul codice di oggi («sveglia passata e mai arrivata → la fa controllare»), verde con la correzione (31 controlli). Sul registro vero di questa chat: 4 sveglie messe e arrivate, nessun falso allarme, 0,05 s.

Rossa (codice del kit): aspetta il sì di Mario, B520. Pronta, non applicata: `archivio/C34/5-sveglie-fallite.patch`.

Giro intero in una copia con le patch 1, 3, 4, 5 e 6 insieme: 119 verdi su 119 (28/12 13:15).
