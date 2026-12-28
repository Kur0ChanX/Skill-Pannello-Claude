# Le volte in cui Mario ha dovuto ripetersi · 28/12/2026

## Conclusione
Guardati 633 messaggi (12-28/12): 194 (circa 3 su 10) sono messaggi in più. Raggruppati a mano, uno per gruppo: i numeri sono ±10 %.
**Il problema più grosso è nuovo e provato: 19 richieste aperte su 39 dormono sulla sola B506, che adesso chiede solo se nel portatile è sparita una colonna.**
Dei 5 motivi, nessuno è fermato davvero da un hook. «Riparti» è molto calato; gli aiutanti chiesti a mano crescono.

| Motivo | Quante | 12-18/12 (192 mess.) | 19-23/12 (254) | 24-28/12 (187) | Difesa di oggi |
|---|---|---|---|---|---|
| 1 · Chat ferma: «continua da solo», «a che punto sei?» | 75 | 37 | 28 | 10 | funziona in parte, con 2 buchi |
| 2 · «Aggiungi un aiutante» | 31 | 4 | 10 | 17 | nessuna; la causa una nostra regola |
| 3 · Cose a metà o dimenticate | 24 | 2 | 14 | 8 | c'è, ma si addormenta (B506) |
| 4 · «Non capisco», «cosa significa» | 25 | 3 | 14 | 8 | guarda la forma, non il senso |
| 5 · Dato per fatto, ma non va o ritorna | 30 | 8 | 12 | 10 | solo sulla carta per hook e skill |

Fuori dai 5: Mario che fa il postino o installa il kit (7); «domani» (2 qui, altri 3 nel gruppo 4), tutti fra il 22/12 22:00 e il 23/12 00:49, poi più nessuno.

## 3 · Cose a metà (prima, perché è la scoperta)
- **Quando:** 22/12 00:14 «non lo sapevo che ti mancavano», 23/12 16:20 e di nuovo 20:19 (stesso testo), 25/12 16:06, 26/12 15:38-16:11 «lasci le cose a metà … metti solo le pezze».
- **Causa di oggi, provata:** la riga B506 (`docs/DA-FARE.md:12`) è nata il 26/12 e ha cambiato testo 6 volte tenendo il numero (`git log -G'📮 B506'`). Dal 26/12 18:50 chiedeva anche il kit nuovo in RVC; quel pezzo è chiuso dal 28/12 12:36. È rimasto «guarda dal portatile se la colonna è sparita». Le richieste legate non si sono svegliate.
- **Quali:** 8 legate dirette, 11 in catena dietro a quelle. Solo 3 parlano davvero della colonna (26/12 13:02, 16:05, 19:15). Le altre aspettano altro: il kit unico aspetta Disneyland, B488 (`DA-FARE.md:31`), i rami le risposte di RVC Main (`:32`), il giro di notte il PC (`:44`). «Il kit deve soprattutto risparmiare token» dorme lì in catena. Altre 7 dormono sulla B463.
- **Difesa:** `tools/richieste.py`, funzione `sveglia`: guarda solo se il numero è ancora aperto, non cosa chiede. **Prova:** tolta la riga B506 in una copia, le «a metà» passano da 8 a 16.
- **Correzione più piccola:** nessun codice. Ricollegare a mano 5 righe di `docs/richieste/` al loro blocco vero. Poi una riga nella skill `domande`: se la cosa chiesta cambia, numero nuovo (`tools/domanda.py` lo fa già, la riga cambiata a mano lo salta).
- **Danno possibile:** svegliarle tutte insieme darebbe lavoro finto alla chat «da solo», fino a 30 ripartenze. Quindi mai togliere la B506 e basta: prima il blocco giusto per ognuna.

## 1 · Chat ferma
- **Quando:** 50 «continua» puri, 20 «hai finito?», 5 proteste («perché ti sei fermato.?» 27/12 18:52 sta fra i 20). Da 37 a 10 per periodo. Che il merito sia di `da-solo.py` è un'ipotesi: i giorni sono diversi.
- **La difesa ferma davvero:** con lavoro libero nel piano e senza sveglia, `da-solo.py stop` blocca il fine turno (8 messaggi veri su 8).
- **Buco A, provato:** per dichiarare «non c'è altro» bastano 30 lettere qualsiasi (`da-solo.py:862`, `segna_cercato`): 30 «x» accettate, poi lo Stop tace. Dal vero, 28/12: Mario 05:22 «Vai avanti tutto da solo, io vado a letto»; alle 06:48 `--cercato "31 aperte, tutte ferme"`; alle 06:49 la chat scrive nel diario un difetto «DA GUARDARE, causa non ancora cercata» (C34, riga 59) e chiude. Ferma 309 minuti. Mario dormiva: qui ha perso tempo, non è provato che abbia scritto un messaggio in più.
- **Buco B, provato:** «se c'è una domanda, **non continuare**» (messaggio vero, 21/12 20:07) è letto come «fermati» (`da-solo.py:94`). Un caso vero in 633. Persi anche «via» (3 volte) e «continuaaaa», senza danno: il piano riaccende da solo.
- **Correzione più piccola:** A · chi scrive «DA GUARDARE» lo mette anche nel piano (`richieste.py riga … coda`): è già regola, basta nominarlo nel messaggio di CERCA. B · «se …, non continuare» non spegne, come già per «fermati solo se».
- **Danno possibile:** A · un controllo automatico sui diari pescherebbe voci vecchie e la chat non si fermerebbe mai: quindi niente controllo nuovo. B · «se è rosso non continuare» non fermerebbe più: vale solo se la frase col «se» parla di domande.

## 2 · Aiutanti
- **Quando:** 24/12 nove volte in un giorno; 28/12 alle 17:16, 17:35, 17:37 e 17:49.
- **Causa, in parte provata:** `REGOLE.md` «Aiutanti: solo se li chiede Mario» (scelta sua, 25/12 03:54) e ogni aiutante muore a fine compito. Oggi: partito 17:16, finito 17:23, e alle 17:35 Mario: «toglilo solo quando te lo dico io». Il messaggio delle 17:30 diceva cosa aveva trovato, non che era finito. Che valga anche per il 24/12 è un'ipotesi (registro non presente).
- **Difesa:** nessuna. `aiutanti.py` guarda solo motore e pensiero. L'ordine fisso sta in un solo file (`C25`, riga 146). Il ponte del riassunto lo ricorda solo perché era nell'ultimo messaggio, non come ordine.
- **Correzione più piccola:** in `REGOLE.md`, alla riga «a fine turno: quanti e per cosa», aggiungere «e se è ancora acceso o ha finito». Più una frase: «se Mario dice di tenerlo, resta finché lo toglie».
- **Danno possibile:** farli restare sempre costerebbe caro: circa 180 mila token in 6 minuti (numero della chat, non rimisurato). E il 25/12 02:46 Mario voleva il contrario («finito il lavoro togli agente»). Quindi mai fisso senza le sue parole.

## 4 · Non capisco
- **Quando:** 21/12 21:20 «in che senso un mese di lavoro?», 21:44 «cosa significa chat a tempo?», 28/12 01:47 «non sto capendo», 28/12 16:57 «non capisco perché hai aggiunto un numero».
- **Prova:** ridati agli hook di oggi 8 messaggi veri letti da Mario subito prima (12/12-28/12). `domande-chiare.py` e `lingua-check.py`: 0 fermati su 8 (in 6 il dubbio di Mario era proprio su quel messaggio). Gli altri hook hanno chiesto solo titolo e sveglia.
- **Una nostra regola che peggiora:** la riga «📮 Domande aperte: 4 · quando mi fermo: B506, B488, B470, B463» è di soli codici. La scrive `domande-chiare.py:401`. Mario il 22/12 21:18: «i numeri io dove li trovo … se non mi ricordo». La riga «Domande aperte» era in circa 14 dei 31 messaggi finali di oggi.
- **Correzione più piccola:** togliere i codici da quella riga: «📮 Domande aperte: 4 · scrivi «aperte» per leggerle».
- **Danno possibile:** `fine-turno.py` e `nota-turno.py` riconoscono la riga dalle parole: «Domande aperte: N» deve restare scritto così. Due prove pretendono i codici e vanno cambiate insieme (`test-fine-turno.py:226`, `giro-momento-domande.py:312`). Mario perde il numero pronto per rispondere: lo ritrova con «aperte».
- **Un hook che giudica «chiaro o no»: lasciare così.** Non lo può fare un programma, e ogni fermata in più fa riscrivere il messaggio (Mario 21/12 20:07: «me lo scrivi 2 o 3 volte»).

## 5 · Dato per fatto, ma non va o ritorna
- **Quando:** Sforzo 16/12 07:30-09:26, link ed elenco 22/12 17:43-19:14, pannello Sessioni 25/12 04:37, 26/12 12:07 e 19:15 «È sempre qui», serbatoio e consegne il 21/12.
- **Errore già noto e tornato:** E108 (cosa tolta, ancora presente).
- **Prova:** cambio a un hook o a una skill e poi «adesso funziona, provato»: `cancello-fatto.py` lascia passare (`FUORI` contiene `.claude/`). Lo stesso su `tools/` viene fermato. Prima dell'uscita del kit restano le prove del giro.
- **Correzione: lasciare così.** Accenderlo su `.claude/` farebbe riscrivere messaggi a ogni ritocco, e le prove verdi non avrebbero visto lo stesso il pannello (E104). Serve la foto dal vero, già regola.

## Cosa non ho guardato
I messaggi lunghi li ho letti accorciati (260-330 lettere), salvo una dozzina. Il registro completo c'è solo per il 28/12: prima ho solo l'archivio, che riporta ciò che Mario aveva letto in 104 messaggi su 633. Video e foto no. Nessuna correzione è stata provata: ho provato i difetti. Gli 8 messaggi li ho passati agli hook in una chat finta, senza titolo né storia.
Copie lasciate: `kit` e `kit-esp` in questa cartella.
