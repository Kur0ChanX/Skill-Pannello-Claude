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
