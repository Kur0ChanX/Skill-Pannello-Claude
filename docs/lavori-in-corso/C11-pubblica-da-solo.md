# C11 · «Pubblica da solo» = la chat sceglie il meglio e pubblica, senza domande (in coda)

MARIO 15/12 12:06 (parola per parola): «se dico publica da solo deve fare le scelte migliori in assoluto in autonomia e publicare da solo mi capita che dico publica da solo e mi fa' domande»
MARIO 15/12 12:06: «mettilo in coda questa correzione»

Stato: APERTO il 22/12, B422 risposta il 22/12 20:01 (a parole sue). Vale per tutti i progetti: è una regola del kit (quando si fa: skill `nuova-regola`).

## Cosa ho capito
- Con «pubblica da solo» Mario dà insieme il sì a pubblicare e la delega su ogni scelta. La chat non fa domande: sceglie il meglio, pubblica, poi racconta.
- Il difetto di oggi, con le sue parole: lo dice e la chat gli fa domande lo stesso. In quali progetti e con quali domande: non risulta da qui, va contato (vedi «Quando»).

## Occhio critico (prima del testo e del codice)
- Regole scritte che oggi possono far nascere quelle domande (IPOTESI, da provare sui registri): «foto approvate» prima del giro completo («Rami e PR» 🔒); le domande decisive 🛑 e «mai scegli tu per me» (preferenze dell'account e skill `domande`); l'hook `da-solo.py`.
- Cosa non è una domanda e resta: il giro completo verde prima di pubblicare (è un cancello, a Mario non chiede niente) e i divieti della guardia.
- Il caso difficile: una scelta che non si annulla sui dati veri, o che costa soldi. Proposta mia, da far confermare a Mario quando il lavoro si apre: fra due strade scelgo quella che si può annullare; se non esiste, pubblico tutto il resto e quella sola parte aspetta, detta in una riga a fine lavoro. Mai una domanda a metà.
- Dopo la pubblicazione: resoconto corto (cosa ho scelto e perché, foto del risultato come controllo 🔎, come si annulla).
- Stesso hook e stessa regola di B27 (modo «da solo»): si pensano insieme. Le parole di Mario vanno nella direzione della scelta 2 di B27; la scelta resta sua.

## Quando
- Dopo la risposta a B27; al più tardi nel tempo 1 della tappa 3 di C10. Lavoro di Fable: è il testo di una regola 🔒, serve il sì di Mario sul testo. Stima: 30-45 minuti.
- Prima del testo: contare nei registri quante volte, dopo un ordine «pubblica … da solo», è nata una domanda, e da quale regola (soli numeri e nomi delle regole).

MARIO 22/12 20:01 (parola per parola, risposta alla B422): «Se io dico continua da solo, lui continua da solo e si ferma solo in caso di domande importanti che deve fare a me. Nel caso possiamo fare che lui lavora tutto quello diciamo che lavora tutto quello che può fare lui in autonomia, e quando ha finito tutte le cose che può fare in autonomia, quando c'è una domanda importante si ferma e aspetta la mia risposta. Però prima fa tutto quello che non c'è bisogno che rispondo io. Quando c'è una domanda importante lui si ferma, mi lascia la domanda alla fine del testo e aspetta la mia risposta. Una volta che rispondo, lui continua a rifare tutto il lavoro che può fare lui da solo in autonomia, e poi se c'è di nuovo, ripeto, una domanda delicata o una scelta che veramente cambia il modo di funzionare il programma o l'applicazione che sia, e lui mi fa la domanda. Per scelte piccole non rischiose, lui pensa al meglio, si fa anche degli autoesami per vedere veramente se sta effettuando la scelta migliore. Non prende delle scelte così alla leggera, ecco, li esamina a fondo e poi va avanti, ecco. Quindi non so se hai capito bene.»

## Cosa vuole (lettura mia, 22/12 20:04)
1. Prima TUTTO il lavoro che non ha bisogno di lui; la domanda importante (anche 🛑) solo quando il resto è finito, in fondo al messaggio; poi fermo fino alla risposta; poi si riparte uguale.
2. Domanda importante = delicata, o che cambia davvero come funziona il programma o l'app. Il resto lo decide la chat.
3. Scelte piccole non rischiose: le decide la chat, ma con un autoesame vero, mai alla leggera.
Vicina alla scelta 1 della B422: la parte che non si annulla aspetta; in più la domanda arriva davvero, per ultima. Vale per «continua da solo»; per «pubblica da solo» lo stesso (IPOTESI mia, da dirgli).

## Cosa c'è già e cosa manca (controllato il 22/12)
- Punto 1 già scritto (skill `domande` righe «Da solo» e «Va avanti da solo»), ma non rispettato. CAUSA PROVATA nel codice: `da-solo.py`, funzione `decidi`, variabile `libera`: con una domanda nel messaggio l'hook lascia fermare la chat anche se `voce` (la prossima del piano) c'è. Successo a me alle 19:51 con la B422.
- Punto 3: manca l'autoesame. C'è solo «Fermati e pensa» per i lavori difficili.
- Nell'archivio di dicembre: 39 ordini «da solo» su 385 messaggi (conteggio a parole).
- Correzione: una riga nell'hook (cambio rosso: sì di Mario), testo della skill dalle sue parole.

- 22/12 20:04 · Correzione PRONTA, non nel kit: `proposte/in-attesa/2026-12-22-C11-domanda-per-ultima.patch` (+ .md). test-da-solo.py: rossa senza, verde con. Trappola trovata: dopo il blocco `in_attesa` restava acceso e al pezzo dopo la sveglia non veniva più chiesta (corretto e provato). Il testo l'ho scritto io dalle parole di Mario (non Fable): dirglielo.
- 22/12 20:08 · Giro intero nella copia con la correzione: 89 verdi su 90; la rossa era una mia nota del pannello col nome di un progetto (register.tsx), tolta e rifatta verde.
- 22/12 20:12 · Piano ripassato: nessuna voce libera per Opus (le altre aspettano Mario, Fable o l'arrivo del kit nei progetti). Fatta la domanda B423, per ultima.
- 22/12 20:40 · MARIO 22/12 20:36: «423 1» → B423 = 1. Correzione nel kit (f1644fe), 90 prove verdi su 90; robot in corso per il Kit 119.
- 22/12 20:43 · Kit 119 pubblicato e verde (22/12 20:43), confrontato da fuori. Copie w-c11 e w-c14 tolte.

PUNTO ESATTO (22/12 20:43): Niente: C11 finito. Fra una settimana guardare se le chat «da solo» lasciano la domanda per ultima.
