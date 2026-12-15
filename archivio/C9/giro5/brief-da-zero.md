# Brief «da zero» · 15/12/2026
Compito: disegnare DA ZERO il modo migliore di lavorare con Claude Code per la persona descritta sotto. Esiste già una soluzione fatta in casa (un «kit»: regole sempre caricate, ~40 hook, skill, una pagina delle domande): NON è la base. Non leggere altri file di questo repo oltre ai 3 indicati sotto (né `.claude/`, né `docs/`): la tua strada deve nascere dagli obiettivi e dai fatti, non da ciò che c'è.

## La persona e il lavoro
- Una persona sola: appassionata di hardware, principiante di codice che vuole imparare; quasi sempre al telefono; italiano. Decide cosa fanno le app e come appaiono, non come sono scritte.
- 7 progetti su GitHub: app web vere, usate da colleghi e clienti, più un progetto di strumenti per Claude. Solo sessioni cloud di Claude Code. 2 account Claude personali (per avere più limite settimanale). Nessun server sempre acceso (un PC a casa, a volte spento).
- Il lavoro: funzioni nuove, correzioni, grafica, e migliorare il modo di lavorare stesso.

## Obiettivi (in ordine)
1. Codice che funziona, zero regressioni, mai «fatto» senza prova.
2. Poca attenzione chiesta alla persona: niente «vai avanti»; solo le domande che contano (aspetto, soldi, cose irreversibili, cose che può fare solo lei); mai richiedere il già deciso; attese corte.
3. Niente si perde: parole, decisioni, lavori a metà. Continuità fra sessioni, fra progetti e fra i 2 account.
4. Sicurezza: segreti, dati veri, niente azioni distruttive.
5. Pochi token (limite settimanale) senza perdere lucidità.
6. Semplice da mantenere: chi mantiene il sistema è Claude stesso, ogni pezzo in più costa.
7. La persona impara: termini spiegati, vede cosa succede.

## Fatti da leggere (tutti e 3, prima di pensare)
- `archivio/C9/giro5/fatti-piattaforma.md`: cosa offre oggi la piattaforma, con le fonti.
- `archivio/C9/giro5/numeri.md`: cifre misurate sul modo di lavorare di oggi.
- `archivio/C9/giro5/misura-base.md`: dove va la spesa.

## Scenari: di' cosa succede, passo per passo, in ognuno
- S1 · un messaggio dettato lungo con 5 richieste diverse, mentre un lavoro è in corso.
- S2 · il limite settimanale dell'account A finisce a metà lavoro.
- S3 · una modifica all'aspetto aspetta il suo sì, e lei dorme.
- S4 · un errore in produzione, di notte.
- S5 · una regola nuova deve valere in tutti i 7 progetti e nei 2 account.
- S6 · una regola si scopre sbagliata o costosa.
- S7 · Claude dice «fatto» ma l'app è rotta.
- S8 · una domanda a cui ha già risposto 2 settimane fa, in un altro progetto.
- S9 · esce un modello nuovo.
- S10 · la chat è piena (riassunto automatico) a metà di un lavoro delicato.

## Cosa consegni
Un file `archivio/C9/giro5/strada-<nome della tua lente>.md`, massimo 120 righe, italiano semplice:
1. L'idea in 5 righe.
2. Architettura: dove vive lo stato; chi fa cosa (codice, funzioni di serie, aiutanti, chat); come le regole arrivano a tutti i progetti e ai 2 account; come la persona interagisce dal telefono.
3. Tabella dei 10 scenari.
4. Costi e risparmi con numeri ricavati dai fatti (scrivi «stima» e il conto).
5. Cosa la farebbe fallire, e la prova più piccola (entro 1 ora, in un contenitore cloud) che la conferma o la smentisce.
6. Tre idee fuori dagli schemi che nessuno ha chiesto.

Regole: un fatto nuovo sulla piattaforma lo verifichi sul sito ufficiale e citi la pagina, niente a memoria (nelle ricerche solo termini generici, nessun nome). Non creare o cambiare altri file. Niente commit.
Risposta a chi ti ha chiamato: massimo 200 parole: l'idea, le 3 trovate più originali, il rischio più grande.
