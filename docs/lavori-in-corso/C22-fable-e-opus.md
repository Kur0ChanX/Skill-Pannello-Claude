# C22 · Con Fable: prima ciò che Opus non sa fare, poi il resto a Opus

## Parole di Mario (23/12 10:21, intere)
«metti in coda delle cose da fare se è ottimizzato al massimo la regola che quando metto Fable in qualsiasi tipo di impegno lui ragiona, fa tutto il piano che Opus non può fare, tipo ragionamento, correzioni che Opus non può fare. Cioè inizialmente si studia quello che può fare solo lui con la sua potenza, lavora al meglio tutto ciò che Opus non può fare o magari fa male, non riesce, e poi la cosa importante è che dà il compito a Opus di fare le cose più semplici, quello che non ha bisogno di Fable. Quindi si ferma Fable e dice magari passa a Opus, oppure passa direttamente a Opus se puoi farlo. Scegli tu. Perché voglio fare questo? Perché non voglio far fare a Fable dei compiti semplici che può fare un altro motore consumando menu token. Ecco, controlla se si potrebbero creare dei problemi, dei conflitti, insomma, se può andare bene come regola. È una regola molto molto importante.»

## Cosa c'è già (letto il 23/12)
Skill `fable-opus` (piano, segni 🧠 🔧 💎, sigillo, collaudo), `nuova-funzione` «Motore giusto», `compattazione` «Motore e impegno», `piano.py`, `fermo-fable.py`, `aiutanti.py`, pagella di `spreco-token.py`. Funziona per UN lavoro col suo piano.

## Misura (registro di questa chat, 18-23/12; stima: ogni risposta di Fable classificata dal comando che lancia)
1096 risposte di Fable, 241 milioni di token riletti. Letture e ricerche 24%, salvataggi e git 20%, prove 13%, titoli e sveglie 9%: circa 66% in lavoro da manovale. Modifiche 5%, pensiero o testo 9%, misto 9%.

## Buchi e conflitti
1. **Pochi passi semplici restano a Fable**: `fable-opus` «Resta a Fable» dice che sotto i 3 passi per Opus li fa lui, perché cambiare motore costa. Contrario a ciò che vuole Mario; un aiutante Opus li fa senza cambiare motore.
2. **Solo un lavoro per volta**: niente dice a Fable di guardare prima TUTTA la coda. Oggi i passi 💎 aperti sono 11 in 2 piani (C10, C17). In «da solo», `richieste.py prossima` non sa del motore: gli dà la prima voce, anche semplice.
3. **Tre definizioni di «quando serve Fable»**: `compattazione` riga 27 dice «non serve per correzioni»; `nuova-funzione` lo vuole se Opus ha fallito 2 volte; Mario lo vuole per le correzioni che Opus non sa fare. Ne deve restare una (in `fable-opus`), le altre rimandano.
4. **Mario via**: a «piano pronto» si aspetta lui, anche in «da solo»; la parte semplice potrebbe andare avanti con un aiutante Opus.
5. **Dentro un passo 💎** Fable fa anche prove, salvataggi e ricerche una per una.
Va bene così: il motore della chat lo cambia solo Mario (già studiato, non riproporre); una domanda o una cosa piccola con Fable accesa si risponde e basta, cambiare motore costerebbe di più.

## Scelta (Mario: «Scegli tu»)
- Pochi passi semplici, o Mario via: li passa SUBITO a un aiutante Opus, poi controlla il risultato.
- Tanti passi: si ferma, «piano pronto», e dice a Mario di mettere Opus.


- Decisioni solo pensate (23/12 10:31): `diamanti` in `piano.py` = legge `blocco()` e `lista_passi()` di ogni `docs/lavori-in-corso/*.md`, stampa i 💎 non fatti; lo chiama `inizio` solo la prima volta che il motore passa a Fable (non a ogni messaggio). Nessun cambio a `richieste.py`: in «da solo» con Fable vince quell'elenco. L'aiutante Opus: `Agent` con `model: opus`, legge solo il piano, mai i 💎, mai gli stessi file di Fable. ORDINE: prima il Kit 124 fuori (B441), poi questa proposta insieme a B439 e C21-cancello-muto nel kit dopo. Aiutanti e comandi in sottofondo: nessuno.

- FATTA la proposta: `proposte/in-attesa/2026-12-23-C22-fable-poi-opus` (.md e .patch), 390 prove dei piani verdi e altre 12, si applica.

PUNTO ESATTO (23/12, dopo la proposta): PROSSIMO PASSO: appena Mario scrive, UNA domanda sola per il kit dopo il 124: «metto queste due correzioni?» = C22-fable-poi-opus + C21-cancello-muto (tools/domanda.py, --lavoro C22). Intanto C21: momenti avvio, arriva un messaggio, domande, da solo, titoli (docs/lavori-in-corso/C21-giro-di-notte.md). ASPETTO: B441 (sì alla riga della prova → Kit 124), B439, B440, B432. Una settimana dopo l'uscita: rifare la misura (script nel diario di C22: risposte di Fable per tipo di comando; prima 66% da manovale).
