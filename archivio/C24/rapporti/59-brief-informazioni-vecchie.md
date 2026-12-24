# C24-v · Informazioni vecchie nel kit (📋 Mario 24/12 10:53 «chissà quante informazioni vecchie non più valide ha ancora il kit»): brief per l'analista

Obiettivo: trovare nel kit che arriva ai progetti ogni frase che OGGI non è più vera, prima che esca il prossimo numero. Una frase vecchia in una regola fa lavorare male tutte le chat di tutti i progetti.

## Dove
- La copia da leggere: `/tmp/claude-0/s/221577547265/scratchpad/pac-tre` (il pacchetto del prossimo kit). SOLO LETTURA: niente scritture lì né in `/home/user/Skill-Pannello-Claude`, niente comandi git che scrivono.
- I file che viaggiano: `casa/elenco.txt`. Di quelli guarda: i 32 file di testo (`.md`, `.txt`), poi le frasi che gli hook e gli strumenti STAMPANO alla chat o a Mario, e i commenti in testa ai programmi solo se dicono come si usano. Le prove (`tools/test-*`) no.

## Cosa vuol dire «vecchia»
1. Dice come funziona un programma, e il programma oggi fa altro (nome di opzione, file, numero, ora, soglia, ordine). Prova: la riga del testo accanto alla riga del codice.
2. Nomina un file, una skill, un hook, un indirizzo o un comando che non c'è più, o che ha cambiato nome.
3. Dà per vero un modo di lavorare superato: kit preso da RVC, chiave per leggerlo, passaggi di consegne, chat nuove per continuare, giro mensile diventato notturno, «chiedi a Mario» su cose decise dopo.
4. Due file del kit dicono due cose diverse sulla stessa cosa: scrivi quale vale oggi e da dove lo sai (`docs/STORIA-REGOLE.md`, `git log`, il codice).
5. Fatti fuori dal kit che cambiano (modelli, prezzi, limiti, passi su un sito): NON verificarli sul web; elencali a parte con la data scritta accanto, se c'è.

NON è vecchia: una data nella storia, una citazione di Mario, un vecchio nome che il codice cerca apposta per ripulirlo. Per ogni trovata chiediti se è uno di questi casi: un falso costa più di una mancata.

## Consegna
`/tmp/claude-0/s/221577547265/scratchpad/w-vecchie/RAPPORTO.md`, scritto man mano. Tabella, dalla più dannosa: file e riga · frase (corta) · perché è vecchia, con la prova (file:riga del codice o commit) · correzione proposta, parola per parola · danno (alto: fa fare una cosa sbagliata; medio: confonde; basso: stona). Poi: file guardati, file NON guardati, dubbi. Nella risposta finale: quante per danno, le 10 peggiori, cosa non hai guardato.

## Vincoli
Tetto rigido 45 chiamate; alla 38 consegni. Nessuna prova lanciata (la macchina fa un giro completo). Niente rete, niente aiutanti, niente messaggi. Repo pubblico: niente nomi di persone, indirizzi, chiavi nel rapporto. Un comando negato non si rifà in altro modo. Uscite corte: `grep -n` prima, poi solo le righe utili.
