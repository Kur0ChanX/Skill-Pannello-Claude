---
name: debug
description: "Usala per guasti difficili e lentezze («non funziona», un errore, una prova rossa, «perché fa così?»): prima una prova rossa sul guasto, poi le ipotesi. Da Northstar (MIT, Matt Pocock / Memnoc)."
---

# Debug

Un guasto segnalato è un'affermazione, non un fatto: prima lo riproduco coi passi di chi l'ha visto. Se non si riproduce, il risultato è questo: lo dico e chiedo cosa manca (foto con l'ora, passi).

## 1 · Una prova che va rossa (è il cuore)
Prima di leggere il codice per farmi un'idea, costruisco UN comando che:
- fa passare il guasto per il codice vero e controlla il sintomo ESATTO visto da Mario (non «non si rompe»);
- dà sempre lo stesso esito, dura secondi, lo lancio da solo.

Strade, in quest'ordine: prova automatica · curl verso il server · comando con un input fisso · Playwright (anche col telefono finto) · rigioco di un registro vero (log, chat, richieste) · banco minimo col resto finto · 1000 input a caso · `git bisect run` fra versione buona e cattiva · stesso input nella versione vecchia e nella nuova.

Guasto che a volte c'è e a volte no: alzo la frequenza (ripeto 100 volte, più carico) finché si può studiare.
Non riesco a costruirla: mi fermo, dico cosa ho provato, chiedo a Mario un accesso, un registro o una foto con l'ora. Niente ipotesi senza prova.

## 2 · Riprodurre e restringere
La prova è rossa sul guasto di Mario, non su uno vicino. Poi tolgo un pezzo alla volta (input, passi, impostazioni) finché ogni pezzo rimasto serve.

## 3 · Ipotesi: 3-5, in ordine
Ognuna con la sua previsione: «se la causa è X, cambiando Y il guasto sparisce». Senza previsione è un'impressione: la scarto. Le dico a Mario in una riga; non mi fermo ad aspettarlo.

## 4 · Misure
Una per ipotesi, una cosa alla volta. Righe di controllo con un segno unico (`[DEBUG-a4f2]`): a fine lavoro un `grep` le trova e le tolgo tutte. Lentezze: prima misuro, poi cambio.

## 5 · Correzione e prova fissa
**Prima di correggere: da dove nasce?** (Mario 22/12: «non mettere pezze») Metto in fila tutto ciò che scatta in quel momento: regole, skill, hook, robot, piattaforma. Due cose giuste da sole si scontrano? Una dà per vero un fatto che non lo è più? Poi confronto 2-3 soluzioni, in quest'ordine: togliere la causa · separare le due cose che si scontrano · un controllo in più, solo se la causa non si può togliere. Caso vero: 38 uscite del kit in 2 giorni; «salva dopo ogni pezzo» e «il robot pubblica a ogni salvataggio» erano giusti da soli.
La prova fissa la scrivo prima della correzione, dove il guasto succede davvero (stesso percorso, stesse chiamate). Un banco che non può riprodurlo dà falsa sicurezza: se il posto giusto non c'è, lo scrivo come scoperta. Rossa senza correzione → correzione → verde → rilancio la prova del punto 1 sul caso intero.

## 6 · Chiusura
Prova del punto 1 verde; prova fissa verde (o scritto perché manca); righe `[DEBUG-` tolte; la causa giusta nel commit e in `docs/ERRORI.md` (regola «Impara dagli errori»). Poi: cosa l'avrebbe evitato?

Caso vero (Mod Claude E9 ed E10, 12/12): una causa vista su un caso solo (un messaggio a metà turno) era stata chiamata «provata». Contare le righe in TUTTO il registro (punto 1) mostrava il guasto anche senza quel messaggio: la causa vera erano più copie della mod insieme.
