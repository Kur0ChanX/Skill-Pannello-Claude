# C24-f · Rilettura avversaria del ponte nuovo (analista Opus, 155 mila token) · 24/12 02:02

Brief: `28-brief-rilettura-ponte.md`. Oggetto: `f7-tetto/ponte-tutto-2.patch` su `555bf4d9`. «Ponte» = `.claude/hooks/ponte-riassunto.py` (numeri di riga del file DOPO la patch). I suoi banchi: `f9-rilettura/` qui accanto (`python3 -I <file> <cartella>`). NON ancora rifatto da me.

**In testa.** Un 🔴 dimostrato: il ponte può dare come «ULTIMA RICHIESTA VERA» un messaggio vecchio, senza dirlo. C'era già nel codice di prima e la correzione non lo chiude. Quattro 🟠, uno introdotto dalla correzione. Il caso per cui è nata regge: sul registro vero (223 MB, 77 confini) la lettura della coda costa 0,1 s.

## Difetti
1. 🔴 **Pronto vecchio preso per buono** · Ponte:666 (uguale a mano, :694).
   - Causa: `pronto_per` accetta il pronto se `da` è uguale e non guarda quanto è vecchio `a`. `chiudi` (:1552) sa che `prima` è stato tagliato, ma non toglie il pronto.
   - Come rifarlo: `prima` riesce, il riassunto non si conclude, la chat va avanti, il nuovo `prima` viene tagliato, poi `dopo`.
   - Comando: `e2.py`, caso E2b. Uscita: `tratto 09:10→09:12 … ULTIMA RICHIESTA VERA «richiesta B»: vale questa`. Dopo c'erano altre 27 richieste e l'ultima, NUOVA39, non è nominata. Nel diario: `"pronto": true`.
   - Nel banco `a` è retrodatato a mano e in fondo c'è una riga da 250 kB. Con una coda più leggera «ARRIVATO DURANTE» (ultimi 200 kB) dovrebbe recuperarne una parte (letto, non provato).
   - Rimedio possibile: in `chiudi` di `prima` togliere o marcare il pronto, oppure confrontare `a` con le righe nuove.
2. 🟠 **Numero del riassunto sbagliato in silenzio, nuovo** · Ponte:540, `BUCO = punto > 0 and …`.
   - Se la coda arriva all'inizio del registro (meno di 3 confini), il buco nel diario non viene visto.
   - Come rifarlo: registro ripartito, storia pesante, diario incompleto. `e2.py` E3: numero vero 13, il ponte scrive 3 (diario fermo al primo confine) o 2 (diario perso). `T_CODA` non avvisa sul numero, e da lì nasce il titolo «r».
   - Raro: di solito il costruttore lanciato all'avvio ripara prima.
3. 🟠 **Attesa senza limite dopo aver spento la sveglia** · Ponte:1476, 1528, 1555 → `nel_diario` :1573 → `flock` in `cerca-chat.py:aggiorna_diario`.
   - Con il lucchetto del diario preso da un altro processo per 40 s, `dopo` passa i 30 s (E16). Il testo viene stampato prima; se il motore lo tenga dopo il tetto non si sa.
   - Anche il costruttore aspetta lì senza scadenza, tenendo `.costruttore.lucchetto` (:474). Con un processo bloccato non ne parte più nessuno.
   - `cerca-chat.py --riassunti` legge tutto il registro tenendo quel lucchetto: secondi, non 30.
4. 🟠 **Un errore qualsiasi in `dopo` = nessun ponte in chat** · Ponte:660-677 e `main`, che cattura solo `Tagliato`. `prepara` ha un ripiego, `pronto_per` no. Tre casi:
   - Disco pieno (simulato con `ulimit -f 0`): `prima` non scrive il pronto e `dopo` muore su `aggiorna_diario`. Uscita vuota, e neanche `hook-guasti.log` si scrive. Uguale nel codice di prima.
   - Registro vivo vuoto con storia pesante: `ValueError: cannot mmap an empty file` (:524), nuovo.
   - Riga con `"timestamp": null`: `TypeError`, a ogni riassunto. C'era già.
5. 🟠 **Chat leggera tagliata: nessuno la ripara** · Ponte:470 e :552. Sotto 60 MB `chiudi` rilancia il costruttore, che esce subito: nessuno stato né pronto (provato, `e5.py`). Su una macchina sempre lenta si ripeterebbe a ogni giro. Un registro finto da 60 MB, denso di comandi Bash, ha chiesto 12,5 s a carico circa 5.
6. 🟡 **`Tagliato` fuori dal `try`** · Ponte:1517 (`chiusa_da`). Se `scorta.py` è lentissimo escono solo un errore e nessun testo (provato con un `sleep`). Letture locali: improbabile.
7. 🟡 **Righe che dicono il falso.** Con due riassunti vicini, o col costruttore che finisce dopo il confine nuovo, esce «`prima` non era partito» anche se era partito. Il contenuto è giusto. Se il secondo confine non è ancora scritto, il numero resta quello del riassunto prima (c'era già).
8. 🟡 **La coda non ha un tetto di byte** (:518). Con un confine solo legge tutto. Nel registro vero il tratto più grande è 9,3 MB: oggi è teorico.
9. 🟡 **Sospetti, non provati.** Storia che ruota mentre il costruttore legge: somme incomplete ma credute valide. `_salva_versioni` non scrive in un colpo solo: un taglio in quell'istante azzera il contatore «r».

## Prove: cosa non coprono
- Rotte tre difese insieme (via `start_new_session`, via la sveglia ripetuta, via `forza=True` in `chiudi`): `test-ponte-riassunto.py` dà ancora ERRORI: 0.
- Mancano: pronto vecchio dopo un taglio, `BUCO` con `punto=0`, lucchetto del diario occupato, disco pieno, registro vuoto, taglio durante git (la prova rallenta solo `leggi`).

## A posto
- Costruttore morto a metà o doppio: scrittura in un colpo solo e lucchetto che si apre alla morte del processo.
- Stato rotto, vecchio, di un'altra sessione o cartella: rifiutato e rifatto (undici casi nelle prove).
- Righe riscritte in fondo: 0 stati rifiutati su 76 confini del registro vero.
- `rfind` su 300 MB: 0,13 s. Costruttore: finisce sempre se nessun lucchetto lo ferma. Somme del registro vero senza storia: 3,5 s, 458 MB.
- Due chat dello stesso progetto: cartelle e lucchetti separati (letto). Chat «chiusa»: nessuna riga nel diario, come prima.
- `avvio-check.py`: lancio staccato, 0,05-0,06 s se la chat è leggera. `cerca-chat.py`: nessun altro strumento attivo legge il diario.

## Confronto col rapporto 27 (letto dopo)
- «Se il diario non si attacca, numero «?»»: falso con `punto=0` (difetto 2).
- «Le tre righe ci sono sempre»: vero nei suoi giri, non col lucchetto occupato (difetto 3).
- «Fino a 60 MB costo limitato»: sì, ma senza riparazione dopo un taglio (difetto 5).
- Non provato da nessuno che il processo staccato sopravviva allo stop dell'hook.
- Combaciano i tempi della coda e la memoria (484 MB lui, 458 senza storia l'analista).

## Non controllato
Hook in un riassunto vero; stop dell'hook da parte del motore; ripartenza in un altro account; disco davvero pieno; `test-avvio-check.py` e `test-cerca-chat.py` non rilanciate dall'analista; giro completo. Nella sua cartella restano circa 200 MB di file suoi.
