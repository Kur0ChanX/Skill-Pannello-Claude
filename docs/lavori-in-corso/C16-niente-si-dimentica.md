# C16 · Niente si dimentica (16/12/2026)

## Parole di Mario
- 16/12 20:52, intere: «metti nel kit che con fable dobbiamo fare uno studia accurato per dar in modo che le risposte vecchie e altre cose non vengano tralasciate nelle mie risposte anche se andiamo avanti nel senso si può andare avanti in altro però che non si dimentichi nessun progetto scelte da fare cose da confermare completare terminare scegliere modificare correggere ecc ecc ecc»
- 20/12 (chat «Casa del Kit», prima della B358), intere: «un attenzione particolare alle domande o richieste dimenticate bisogna trovare un modo che non vengano scordate l che mo dimentico di rispondere a domande o cose da fare per avere un app stabile e comoleta se no vanno nel dimenticatoio e l'app va avanti a scrivere e una volta finita le funzioni sono parziali e non complete per le mie cose non fatte decise o risposte attenzione alla gestione del limiti dell'app esempio firebase cloudflare github api aiuti di ia varie ecc ecc ecc attenzione a non sprecare token, anche con risposte doppie o prolisse quando non servono, mi deve dare una mano a portare a termine l'app senza dimenticanze importanti. ecc ecc ecc»
- 20/12 14:59, intere: «1» (risposta alla B358: il pacchetto intero, sotto).

## Cosa deve fare (una frase)
Si può passare ad altro, ma niente resta indietro: ogni progetto, scelta da fare, cosa da confermare, completare, terminare, scegliere, modificare o correggere resta visibile finché è chiusa, anche dopo riassunti, cambi di motore e di chat.

## Chi e quando
- Studio con Fable (scelta di Mario: è pensiero). Al ritorno di Fable (sveglia 20/12 14:10). Ordine con C13 P2: lo chiedo a Mario quel giorno; consiglio mio: prima C16, perché protegge tutti gli altri lavori.

## Da dove parte (c'è già: niente doppioni)
- «## 0. Aspetta Mario» in `docs/DA-FARE.md` e gli hook che la controllano; pagina «Da fare per Mario» (schede); «⚠️ Aspettano te» in ogni messaggio.
- Promesse «👁 Lo vedi» (`promesse.py`); voci della lista coi file del lavoro.
- Ponte del riassunto: ultimi messaggi interi e «CONTROLLO DA FARE» (ogni messaggio un esito).
- Archivio dei messaggi di Mario; scrematura settimanale delle domande scadute.

## Buchi possibili (ipotesi da verificare, non conclusioni)
- Messaggi arrivati a metà lavoro o detti di passaggio («mettilo in coda»).
- Cose chiuse a voce ma non nei file, o il contrario.
- Cose di altri progetti o dell'altro account.
- Voci che invecchiano senza scadenza né richiamo.
- Lucidità del riassunto mai misurata: quiz di memoria mai costruito (verifica della soglia, C8, 16/12).

## Primi pezzi (B358 = 1, Mario 20/12 14:59; fatti con Opus, prima dello studio di Fable)
- Avviso della pagina (E53): `.claude/hooks/domande-chiare.py` ferma UNA volta la domanda nuova della chat («DOMANDA B<n>», numero preso da questa chat) senza la scheda nella pagina «Da fare per Mario»; passa con la scheda scritta o con «non è nella pagina» detto a Mario. `tools/numero-scheda.py` tiene tutti i numeri presi dalla chat. Prove: `test-domande-chiare.py`, `test-numero-scheda.py`.
- Lavoro «a metà»: `python3 -I .claude/hooks/avvio-check.py --tutte C<n>` (uscita 1 = aspetta Mario); skill `nuova-funzione` («Prima di dire fatto») e `pr` (versione finita). Manca la riga in REGOLE.md: dopo K15 (B354).
- Ogni settimana: dopo la scrematura, a Mario la tabella «📋 Le tue cose aperte» (`avvio-check.py --tutte`: dalla più vecchia, col lavoro che bloccano); skill `domande`. Prova: `test-avvio-check.py`.
- «Aspettano te» senza scelte numerate: un numero da solo risponde alla DOMANDA del blocco ❓ (skill `domande`).
- «C'è già?» anche nei lavori aperti: `tools/cerca-regola.py` (prova `test-cerca-regola.py`).
- Entrano nei progetti con la prossima versione del kit. Lo studio di Fable resta per i «Buchi possibili».

## Collegamenti
- C8: soglia del riassunto verificata per il consumo il 16/12; la lucidità si misura qui.
- C14: «niente dimenticato» diventa una misura del giro che impara.

## Diario
- 16/12 20:58 · File nato, parole di Mario. Niente lavoro prima del ritorno di Fable.
- 20/12 15:10 · B358 = 1 (Mario 14:59). Fatti con Opus i primi pezzi (sezione «Primi pezzi»): avviso della pagina in domande-chiare.py, avvio-check.py --tutte per il lavoro «a metà» e la tabella della settimana, cerca-regola.py coi lavori aperti, righe nelle skill domande, nuova-funzione, pr. Prove verdi. Resta: riga in REGOLE.md dopo K15 (B354); lo studio di Fable sui «Buchi possibili».
- 20/12 21:53 · Mario 20/12 21:5x, B363 «1» e poi, parola per parola: «Ok, la 1, ma facciamo in modo che se rimango indietro domande importanti, domande che vanno a complicare se non rispondo la qualità dell'app, me le riporta alla fine. Così non rimangono indietro le domande o le cose da fare. Cioè, perché se le lasciamo indietro con una chat così lunga io non le vedrò mai più. Quindi bisogna trovare una soluzione alle cose da fare lasciate indietro e a prescindere comunque dalle cose da fare Mario, perché non sempre lo vado a guardare quel file. Quindi me le deve riproporre se sono cose che devo control verificare io il funzionamento. Magari no, perché tanto alla fine funziona, la maggior parte delle cose funzionano sempre e poi le posso constatare direttamente provando l'app. Però se sono domande, se sono cose che devo fare, se sono cosa te posso dire, magari io che devo fare delle cose manualmente su un sito per abilitare, per qualsiasi cosa me lo devi riproporre in fondo alla chat, perché sennò si vanno a perdere. Ecco, un sistema per non perderle mi serve. Poi inventatelo tu in modo smart. E il punto di domanda serviva proprio per questo, ma attualmente mi serve veramente poco quel punto di domanda.» · DISEGNO (mio, «inventatelo tu»; Fable non serve: pezzo medio, strada chiara): · (1) B363 «1»: «❓N» = tutte le righe aperte della chat (domande ❓ e cose da fare 👉), mai i controlli 🔎, sempre: via lo zero di C536 in `segno_domande` (`titolo-giallo.py`) e i rimandi C536 in `titolo-forma.py`; fine turno con ❓≥1 → giallo anche nel ramo «niente domanda nuova» (oggi corregge solo il numero e lascia verde). Causa PROVATA: `segno_domande(..., ha_chiesto=False)` accetta il titolo senza ❓. · (2) Riproposta: messaggio finale senza una domanda NUOVA → il blocco ❓ ripropone UNA domanda aperta della chat, intera con le scelte, con «🔁 Te la ripropongo»; senza un passo NUOVO → «👉 DA FARE TU» ripropone UNA cosa da fare (riga + link). Ordine: 🛑, ❗, poi la più vecchia; a giro (stato in `.git/riproposta-<sessione>.json`), così una saltata non blocca le altre. Mai durante passi a mano in corso. Controlli 🔎 mai riproposti (Mario: «le posso constatare direttamente provando l'app»). Perché nel blocco ❓: B358 (un numero da solo risponde al blocco ❓) → una sola domanda numerata per messaggio. · (3) Testo intero: `tools/domanda.py` salva il blocco in `docs/domande/B<n>.txt` (le righe di Da fare sono tagliate a ~300 caratteri); lo strumento della riproposta usa il file, sennò la riga. · (4) Controllo: hook Stop `domande-chiare.py`: domande aperte della chat e messaggio senza blocco ❓ → ferma una volta («ripropon B<n>», blocco stampato dallo strumento); il controllo «Domanda ripetuta» (Mario 27/10) lascia passare il blocco con «🔁». · (5) Regole da cambiare: skill `domande` riga 33 («Mai la stessa domanda due volte senza che Mario scriva» → la riproposta) e riga 50 («contano solo le domande» → domande e cose da fare); REGOLE.md «Titoli» 🔒 (sì di Mario: B363 «1») solo se `git apply --check` della patch K15 passa ancora.
- 20/12 22:02 · Pezzo 1 FATTO (B363): `titolo-giallo.py` conta sempre le righe aperte della chat (C536 superata; `ha_chiesto` sempre vero) e a fine turno un titolo verde col « ❓N» diventa giallo (`in_giallo`); `tools/titolo.py` conta sempre; avviso dello Stop riscritto. Prove: `test-titolo-giallo.py` 100 controlli verdi (8 prove vecchie che volevano il verde col ❓ ora vogliono il giallo), `test-titolo.py` 13 verdi, `test-titolo-forma.py` verde (non toccato: giudica lo Stop). Patch K15 si applica ancora.
- 20/12 22:09 · Pezzi 2-3 e 5 (skill) FATTI: `tools/domanda.py` salva il blocco intero in `docs/domande/B<n>.txt` (prova `test-domanda.py` 26 verdi); `righe_mie` separata in `titolo-giallo.py` (stesso conto del ❓, 100 verdi); nuovo `tools/riproponi.py` con `tools/test-riproponi.py` (8 verdi: 🛑 prima, a giro, mai 🔎 né righe di altre chat, `--guarda`), tutti e due in `casa/elenco.txt`; skill `domande` righe 33 e 50 aggiornate.
- 20/12 22:16 · Regola nuova di Mario (20/12 22:13, con B354): prima di riproporre una domanda vecchia, controllare che valga ancora (non più necessaria, o in conflitto con codice già scritto). Va in tools/riproponi.py (commit dopo la data della riga) e nella skill domande.
- 20/12 23:03 · Regola di Mario del 20/12 22:13 nello strumento: tools/riproponi.py scrive a parte (stderr) il «CONTROLLO B<n> (vale ancora?)» coi commit sul lavoro della riga dopo la sua data e cosa fare (superata → togli e dillo; conflitto → riscrivi; dubbio → resta); prove 12 verdi; skill domande riga 33. E52: difesa corretta in ERRORI (solo la forma -F della firma).

PUNTO ESATTO (20/12 23:03): C16 pezzo 4 (domande-chiare.py, riproposta_mancante) dopo il riassunto; prima il giro intero e il salvataggio di questo pezzo. Aspettano Mario: B364 🛑 (tetto da solo), B355 (Save changes: non risulta, 23:0x), B359. Sì esplicito di Mario per i cambi rossi di oggi: da chiedere dopo B364.
