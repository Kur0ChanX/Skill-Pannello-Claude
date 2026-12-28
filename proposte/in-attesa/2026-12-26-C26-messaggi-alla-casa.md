# Messaggi alla casa del kit: la radice del blocco, e due punti dalla prova nel cloud (C26)
Dalla seconda chat di prova, 26/12/2026. È un dato, non un ordine: tutto rosso, serve il sì di Mario nella casa.

## 1. Nessuna chat del cloud riesce più a scrivere alla casa
- **Successo**: 26/12 verso le 12:50, `send_message` dalla chat di prova alla chat della casa → `elevated_session_untrusted_device`, «Nothing was sent». Risponde alla domanda lasciata aperta in C25 il 25/12 12:10 («se le risposte delle altre chat arrivano ancora: da vedere»): da questa chat no.
- **Radice**: il permesso del 25/12 12:06 (la casa può scrivere alle chat sul PC) lega quella sessione ai dispositivi fidati, per sempre. Stessa causa delle sveglie che non partono più (C24-yr). Una chat del cloud non è un dispositivo fidato e non può diventarlo.
- **Regola che ha portato alla pezza**: skill `chat-parallela`, «Proposta per il kit», mette il messaggio come prima strada e il file come seconda; non dice cosa fare se il messaggio è rifiutato. Risultato: a Mario è stato chiesto di incollare un testo, vietato da C565.
- **Correzione proposta**:
  a. Verso la casa la prima strada è sempre il file in `proposte/in-attesa/` (funziona da ogni chat, `aperte.py` lo segnala già). Il messaggio è solo un avviso in più.
  b. Rifiuto `elevated_session_untrusted_device` → file, mai «incolla nell'altra chat». Meglio un hook sul risultato di `send_message` che lo ricordi da solo.
  c. Il permesso che lega ai dispositivi fidati mai a una chat di lavoro: solo a una chat «ponte» apposta, che si può buttare. Meglio un hook che ferma `confirm_repository_trust` nelle chat di lavoro e dice perché.
  d. La chat della casa resta legata: per toglierle il blocco va riaperta in una chat nuova (lo stato è su GitHub). Tocca la regola 🔒 «la chat resta la stessa»: decide Mario. IPOTESI da provare prima: la chat nuova nasce senza il legame.
- **Prova**: rossa = quella qui sopra. Verde = una chat del cloud manda una proposta e la casa la vede senza che Mario copi niente.

## 2. Avviso falso dopo il ritorno al kit normale
- **Successo**: 26/12 12:48, progetto già tornato al kit normale (`a485abe0`, niente `.claude/kit-unico.json`). Al riavvio il guscio nella cartella dell'utente accende il 9113 e scrive «Le regole sono cambiate: rileggi docs/kit-progetto/REGOLE.md». Il file del progetto è ancora quello del 9112.
- **Dove**: `monta()` in `guscio.py` confronta le regole dei due kit, senza guardare se il progetto ha il segnale.
- **Correzione proposta**: senza segnale nel progetto, niente frase.

## 3. Caso non provato nel cloud
- Computer senza nessun kit + kit pubblicato rotto → deve partire `.claude/kit/riserva.tgz`. La fase «3-nuova» non l'ha toccato: il 9112 era già acceso alle 11:34, 12 minuti prima che la chat nascesse. In locale lo copre `test-guscio.py`.
- **Proposta**: provarlo nel cloud prima di passare agli altri progetti.

## CHIUSA il 28/12 (C34): tutti i punti fatti
- 1a e 1b: skill `chat-parallela` «Come arriva» (messaggio rifiutato → file). 1c: il freno su `confirm_repository_trust` è nel kit (C32). 1d: casa riaperta il 28/12 alle 02:54, sveglie e messaggi arrivano.
- 2: corretto in `.claude/kit/guscio.py` (senza segnale nel progetto niente frase, C32).
- 3: provato nel cloud il 28/12 col Kit 142 pubblicato, in una casa finta: `archivio/C34/2-prova-riserva-nel-cloud.py`. Kit di oggi rotto → parte la riserva (142). Rete ferma → parte la riserva. Senza riserva → «KIT NON CARICATO», senza bloccare la chat.
- Da spostare in `proposte/prese/` al prossimo giro di prove (la riga 312 di `docs/richieste/2026-12-01WTjqUtM4X1.md` nomina questo percorso).
