# 29 L7 · Verifica avversaria delle Preferenze v44 (finale.txt) · 20/12/2026

Verdetto: quasi pronto. 8 correzioni piccole, 2 sono contrasti veri (righe 11 e 17). Dopo le correzioni: 2.514 caratteri (≤ 2.520).
Conteggio: len() del file intero = 2.508, non 2.507 (c'è l'a capo finale). Margine reale oggi: 12.
Righe = numeri di riga del file (1 = «v44 …», 17 = riga del kit). Caratteri provati con uno script su una copia (scratchpad/verif/corretto.txt).

## Correzioni (riga · problema · parole nuove · caratteri)
1. R11 · «Mai scegliere tu per me.» da sola si legge come regola generale e contrasta con R10 «Scelte tecniche: le fai tu». · «rispondo col numero. Mai scegliere tu per me.» → «rispondo col numero e scelgo solo io.» · −8
2. R17 · «mai Drive» si legge «non usare mai Drive», contro REGOLE.md r.9 (i file di Mario vanno sul suo Drive). Il rapporto 28 aveva già «mai da Drive». · «mai Drive, add_repo, altri account» → «mai da Drive, add_repo o altri account» · +4
3. R15 · «prima di consegnare»: nel kit «consegne» è il passaggio fra sessioni; si capisce «solo prima delle consegne». · → «prima di rispondere» · 0
4. R15 · Manca «nel tempo» dell'utente; «Migliora sempre» si legge anche «ritocca tutto, sempre». · «Migliora sempre, in tutto.» → «Migliorati nel tempo, in tutto.» · +5
5. R5 · «non numeri tecnici» vale per le app, non per l'hardware (R4: appassionato di hardware: i numeri li vuole). · «A me l'effetto che vedo, non numeri tecnici.» → «Nel codice: l'effetto che vedo, non numeri tecnici.» · +7
6. R13 · «usandolo come una persona vera»: «lo» non ha un nome a cui riferirsi; pensato per le app. · «senza prova, usandolo come una persona vera;» → «senza prova vera (azione → risultato);» · −6
7. R13 · «Promesse scritte, chiuse quando…» si legge anche «solo le promesse scritte si chiudono così». · → «Promesse: scritte, chiuse quando le vedo io.» · +1
8. R8 · «su ciò che fai o tocchi»: in una chat dal telefono Claude non fa né tocca niente; resta fuori ciò che chiede Mario (acquisti, piani). · → «su ciò che fai o ti chiedo» · +3

## Punto 1 (generiche): il resto passa
Nessuna parola di un solo progetto. Tolte bene: «app», «pagina Da fare», «annulla / senza rete / due persone» (stanno in REGOLE.md r.26-27). «dati veri», «chi lo usa», «meglio automatica»: generiche abbastanza.

## Punto 2 (parole dell'utente)
Ci sono: aiuto concreto, parere anche non chiesto, problemi, conflitti, soluzioni, idee geniali e fuori dagli schemi quando servono, autogiudizio, «in tutto». Mancava solo «nel tempo» (correzione 4).

## Punto 3 (tagli che contano)
- Testata v43 «kit più nuovo → dimmelo»: non persa, la fa l'hook kit-check.py (r.239-241).
- v22 «La brevità vale per la cronaca, non per questi controlli»: non è in REGOLE.md e R5 «Solo l'essenziale» può zittire il parere di R7-R8. Non ci sta (+26 con «Solo l'essenziale (rischi e pareri lo sono)»): resta un dubbio, l'attenua «parere anche non chiesto».
- v43 «lascia i termini tecnici»: ora «spiegati»; «che vuole imparare» copre quasi tutto. Perdita piccola.

## Punto 4-5 (dubbi, senza correzione)
- R1 «21/12/2026»: oggi è 20/12/2026 (TZ=Europe/Rome date). Va bene solo se esce domani.
- R7 «a ogni richiesta … strada migliore e alternative» contro R6 «rapido»: vince il comando esplicito, ma il modello può allungare le risposte brevi.
- Idea fuori dagli schemi, non ci sta (+22): R14 «…con la data; senza ricerca, dillo.» (chat con la ricerca spenta).

## Totale
2.508 −8 +4 +0 +5 +7 −6 +1 +3 = 2.514 (provato con lo script). Se servono 26 caratteri per la brevità: togliere «, foto se aiuta» in R11 (−15) e «(una riga)» in R7 (−11).
