# Lettura a freddo del piano di Sforzo (C13), 20/12/2026
Aiutante `Plan` con Opus, senza la chat (127 mila token). Ha letto solo il piano, il rapporto dei fatti, `register.tsx`, `sforzo.test.tsx` e i tipi della piattaforma (`~/.claude/dev-mods/<sessione>/sforzo/.claude-plugin/types/claude-code/index.d.ts`, qui «d.ts»). Testo del rapporto, accorciato solo nella forma.

VERDETTO: eseguibile dopo aver chiuso i dubbi 1, 2, 5, 6, 7, 9, 10, 13, 15, 16 (gli altri si chiudono con una riga ciascuno).

## Dubbi (dove · dubbio · prova · cosa farei io)
1. Punto 10 e Dritte · Leggendo la nota dal campo `answer` di `turn.complete` non si trova mai: il filtro la toglie già dal flusso e `answer` è il testo dopo i filtri (d.ts:22133 «What leaves the outermost hook is what is shown and recorded»). Alla lettera: niente nota in sospeso, la mod non abbassa mai; le prove non se ne accorgono perché la chat finta passa un `answer` scritto a mano (test:285, 330). · Fonte unica: la nota presa dal filtro del flusso, oppure `r.answer` di `flusso.result` (register.tsx:1255), testo grezzo.
2. Punti 22, 23 e S2 · Lo «store della chat» non esiste: `$.store` è uno per la mod e le sessioni lo condividono (d.ts:4892). Una chat nuova o parallela leggerebbe nota e diario dell'altra; `set` di un array intero perde righe. · Chiavi per sessione con `$.session.id()` (d.ts:3919) e un campo «chat» in ogni riga del diario (manca nel punto 17).
3. Punto 1 contro 13 · Il 1 dice «il pensiero si sceglie a ogni turno», il 13 «anche il livello cambia a tratti». · Correggere il punto 1.
4. Punto 2 contro 11.2 · Il 2: con «pensaci bene» sopra il tetto per un turno; l'11.2: «tetto». B9 col tetto `xhigh` non distingue. · Sceglierne una; un caso col tetto `high` più «pensaci bene».
5. 11.2 e 11.3 · Le 6 parole di correzione stanno anche in A_FONDO: la 11.2 vince sempre, la 11.3 mai; nel diario «riga vinta» sempre 11.2. · 11.2 = A_FONDO meno le 6 parole della 11.3.
6. Punto 11 contro Regola di fondo 2 e punto 3 · Senza riga: RAPIDO, CONSEGNE, parole «giu» di Mario, messaggi IMPARATI, freno RISPOSTA (≤40 caratteri dopo una domanda, register.tsx:1078). Con nota `difficile` «rapido» è ignorato; con nota `leggero` «consegne» abbassa. Se il freno RISPOSTA resta, B2 e B3 escono «tetto». · Una riga per ciascuno, o «restano»/«spariscono» scritto.
7. 11.6 contro 11.7 · Un messaggio AUTOMATICO oltre 300 caratteri, o con «fai»/«puoi» (notifica di un aiutante), cade nella 11.6: la nota decade e il motore risale, con una riscrittura. · AUTOMATICI prima della 11.6.
8. 11.7 «domanda corta» · Manca la misura: ≤60 caratteri come oggi (register.tsx:150) o ≤300? · Scrivere il numero.
9. Punto 10 contro 14 · Nota assente, turno interrotto (`isAborted`, d.ts:22000), turno finito solo con strumenti: per il 10 vale il tetto, ma il 14 non mette «nota assente» fra le cause per risalire. Una riga dimenticata costa 3,2 $ a 200k. · In un tratto, nota assente o turno interrotto = vale l'ultima nota.
10. Punti 13 e 14 · `rialza` (consegne, zona, PASSI_LUNGO, controllo che blocca) e la quota 1 su 4 (register.tsx:1089) toccano anche il motore? Se sì, ogni quarto turno un'andata e ritorno, circa 4,8 $ a 200k. Nessun tetto ai cambi di motore al giorno; una nota che oscilla fra `normale` e `difficile` fa riscrivere la chat a ogni turno. · Quota e `rialza` solo sul livello; un massimo di cambi di motore al giorno.
11. Punto 13 contro 18 · Il 13: «controllo di fine turno che blocca … e voto»; il 18: «2 o più blocchi». · Allineare il 13 al 18.
12. Punto 19 contro 6 e 12 · «Sale di uno, al massimo il tetto» esce dalla fascia (`leggero` da `medium` a `high`). · Dire se la salita esce dalla fascia o si ferma al bordo.
13. Punto 19 contro 13 · Due «1 su 4» (prova a scendere e QUOTA_CONFRONTO): lo stesso turno può essere pieno e più basso insieme; non è detto quale dei 4 fa la prova. · Due contatori separati e una precedenza scritta.
14. Punto 8 contro 19 · L'allenamento gira «alla prima chat del giorno» o «a ogni `session.start`»? · Uno solo.
15. Punto 19 contro 22 · Senza `.claude/sforzo.json` (fino a S11) lo store tiene 400 turni, circa 9 giorni (131 turni in 3 giorni): mancano i «30 giorni» e la «prima settimana d'uso»; `/sforzo impara annulla` non ha dove stare se «nessun file di soglie». · Salvare nello store la base della prima settimana e il segno «annullato».
16. Punto 14 e S1 (`MOTORI`) · Non dice cosa scrivere in `model` (alias `opus` o id intero, d.ts:22177-22183) né come riconoscere `e.model`. · Due colonne in più: `alias` e `riconosci`.
17. Punto 15 · Da dove si legge «calda»: `promptCache.isWarm`/`expiresAt` (d.ts:18052-18079) o `fermo.letta`? Lo 0,41 è costante o si calcola dai prezzi di `MOTORI`? · Scrivere le due fonti.
18. Punto 16 · `resetsAt` è facoltativo (d.ts:18115), `rateLimits` è vuoto fuori abbonamento; non è detto quale voce usare per il ritmo (`seven_day`?); il «modo stretto» a 1,0 sta sotto la fascia 1,2-2,0 del punto 19. · Scrivere le tre cose.
19. Punto 22 e S6 · Mancano formato e nome del file del diario; `$.fs.write` riscrive il file intero, non aggiunge righe (d.ts:4716-4751). · Scrivere formato e nome.
20. S2 «fatto quando» · Chiede la copia viva prima di S10 (il passo della copia viva); la sezione nuova `sforzo:nota` cambia il prompt di sistema: in una chat aperta, una riscrittura intera alla prima richiesta. · Dire come e quando si aggiorna la copia viva in S2, e a che prezzo.
21. Punto 23 (`proteggi`) contro Regola di fondo 3 · Il primo messaggio dopo un riassunto è il momento più economico per cambiare motore (la chat si riscrive comunque); il piano lo blocca e al secondo messaggio la riscrittura si paga. · Almeno scriverlo come scelta consapevole.
22. Buchi senza riga · due messaggi di Mario di fila (oggi la strada «a metà turno», register.tsx:1051, può solo alzare: e la nota?); nota scritta a metà turno prima di uno strumento; nota a inizio riga dentro un blocco di codice (questo repo documenta proprio la nota: verrebbe tolta e presa per buona); lavoro nuovo corto senza parole CHIEDE_LAVORO («ora passa a C14») finisce in 11.7 con la nota del lavoro vecchio; la nota scritta male (B13) si toglie dal testo mostrato o no?
23. Kit prima di S11 · La tappa 1 va dal vivo (S10) prima di S11: se gli hook di fine risposta, o `chiedeva` (register.tsx:1421, `\?$`), vedono la riga `<!-- -->`, si bloccano o sbagliano. · In S2 controllare cosa vedono gli hook.
24. Banco di prova · Manca la protesta lunga (P2 la chiedeva); B2 non prova la soglia (passerebbe anche con 3 turni). · Un caso: «1», `normale · codice · 2`, 50k calda → 1,72 < 1,80 → Fable.
25. Rischio non nominato · Claude giudica il proprio lavoro e così sceglie il proprio motore: un errore sistematico verso il basso il voto lo vede solo dopo il turno.

## Conti (un turno fa risparmiare 10 × 0,21 × 0,41 = 0,861 $)
- B2: 9 × 0,861 = 7,75 $; costo calda a 50k = 1,20 $, soglia 1,80 $ → Opus, `high`. Torna.
- B3: 2 × 0,861 = 1,72 $; costo calda a 200k = 4,80 $, soglia 7,20 $ → Fable, `high`. Torna.
- B6: 4 × 0,861 = 3,44 $; costo fredda a 200k = 1,60 $, soglia 2,40 $ → Opus, `high`. Torna, ma solo se la sveglia non supera 300 caratteri (dubbio 7) e se dopo la pausa il riassunto preparato (register.tsx:1040) non mette «dopo un riassunto».
- I quattro esempi del punto 15 tornano: 9, 3, 3 e 1 turni.

## Meglio a Fable (non eseguibili alla lettera)
- S2: fonte della nota sbagliata, «store della chat» che non esiste (dubbi 1, 2, 20, 23).
- S3: righe del punto 11 mancanti o sovrapposte (5-8, 22).
- S4: motore, quota, `rialza` e nota assente insieme; `model` in `MOTORI` (9, 10, 16, 17).
- S9: fasce, i due «1 su 4», memoria corta (12-15).
- S1, S6, S8 solo dopo i dubbi 4-8 e 16-19. S5, S7, S10 eseguibili così.
