# 23 · Dove Mario perde tempo o pazienza (12-14/12/2026)

Fonte: registro della chat 65300bd8 (una passata), docs/DA-FARE.md (sezione 0), archivio/messaggi-mario/2026-12.md. Ora italiana (UTC+1). Script: /tmp/claude-0/s/232122482971/scratchpad/c9/attriti/misura.py (+ extra.py, extra2.py, extra3.py); dati in R.json e messaggi.tsv nella stessa cartella.
Controllo: 109 messaggi di Mario in questa chat (12/12: 29, 13/12: 54, 14/12: 26); l'archivio ne ha 124 per le tre date, di cui 109 con la sigla di questa chat. Torna.
Metodo: user a testo + `queued_command` (28 arrivati mentre Claude lavorava), senza doppioni. Le classi sono regole automatiche, ritoccate a mano dove scritto «stima».

## a) Messaggi di Mario

| Classe (automatica) | 12/12 | 13/12 | 14/12 | Tot |
|---|---|---|---|---|
| richiesta nuova | 22 | 40 | 18 | 80 |
| «vai avanti» | 2 | 8 | 5 | 15 |
| risposta a una domanda | 2 | 2 | 1 | 5 |
| correzione / lamentela | 3 | 3 | 1 | 7 |
| domanda di stato | 0 | 1 | 1 | 2 |
| comando (ferma, rapido) | 0 | 0 | 0 | 0 |
| **totale** | 29 | 54 | 26 | 109 |
| di cui arrivati mentre Claude lavorava | 4 | 15 | 9 | 28 |

Correzione a mano (stima, letti tutti i 109): risposte a una domanda ~16 (11 sono solo un numero: «1», «2», «3»); lamentele/correzioni ~10; domande di stato ~5 («hai altro da finire?» 12/12 14:07, «hai finito tutto?» 13/12 16:05, «hai altro da fare?» 13/12 17:33, «e quindi?» 13/12 09:30, «Hai finito tutto tutto non si può migliorare nient'altro?» 14/12 18:16). Nessun «ferma» o «rapido». 18 messaggi hanno una foto (14 il 13/12), 6 sono solo foto.
Lamentele, parole sue: 12/12 09:47 «chat nuove senza motivo?!?!?!»; 12/12 13:51 «vedo che stai già lavorando a cavoli tuoi il messaggio non arriva già più»; 13/12 01:33 «leggi la sonda e correggi le righe doppie»; 13/12 01:39 «cambia metodo»; 13/12 09:31 «non va ler niente bene mi sono raccomandato dall inizio ti ho mandato tutte le foto dei token»; 13/12 09:35 «ho paura che ho buttato un mucchio di token e ora ho un lavoro a metà»; 13/12 09:39 «da Fable a sonnet fa' ridere»; 13/12 09:41 «con un senso a questo spreco di oggi mi raccomando rimedia»; 13/12 16:12 «No No nessuna consegna».

## b) Attese

Da ogni messaggio (turni che non sono in coda, n=80) all'ultimo testo di Claude del turno:

| Misura | Minuti |
|---|---|
| mediana | 1,9 |
| 90° percentile | 18,4 |
| media | 6,3 |
| turni oltre 10 min | 17 su 80 (8 il 13/12, 8 il 14/12, 1 il 12/12) |
| turni oltre 30 min | 3 |
| minuti totali di attesa (somma) | 504 (12/12: 60 · 13/12: 205 · 14/12: 239) |
| di cui nei turni oltre 10 min | 379 (75%) |
| primo testo di Claude: mediana / 90° | 0,7 / 2,1 |

5 casi peggiori:

| Ora | Messaggio | Min | Cosa faceva Claude |
|---|---|---|---|
| 14/12 15:05 | «in generale se metti aiutanti priorità a migliorare il lavoro…» | 60 | 57 Bash, 6 Agent, 18 testi; risposta finale 115 caratteri |
| 14/12 14:16 | «Fanne un altro super accurato che dura ore…» | 35 | 34 Bash, 6 Agent |
| 13/12 16:15 | «vai avanti» | 30 | 106 Bash (legge la scorta e le prove), 33 testi; finale 1.918 caratteri |
| 14/12 09:03 | «Vai una ricerca lunga accurata per migliorare tutto…» | 26 | 27 Bash, 6 Agent |
| 13/12 08:17 | «[foto] fai in modo che finisci questo lavoro im questi token…» | 24 | 24 Bash, 6 Workflow |

Messaggi in coda (n=28), da quando Mario li ha mandati a quando Claude li ha letti (accoppiamento con la riga «remove» della coda): mediana 0,1 min, 90° 4,7, 25 su 28 entro 5 min. Tre sopra 5 min, ma sono foto senza testo (13/12 01:45 «381» min, 13/12 08:05 «59», 13/12 07:59 «10,6»): l'accoppiamento di una foto senza testo è incerto, i 381 sono quasi certamente uno sbaglio di misura. Conclusione solida: la coda non è un problema.

Domande di Claude (blocchi ❓/👉 all'inizio di riga, n=29), minuti al messaggio seguente di Mario (anche se non è la risposta): mediana 3,2; 90° 27,6; 2 oltre 120 min: 12/12 10:49 (143 min, passo a mano sull'altro account) e 12/12 15:11 (137 min, «progetto privato»); 2 tra 25 e 30 min (13/12 19:03, 12/12 14:41).

«Aspetta Mario» (docs/DA-FARE.md, sezione 0, lette il 14/12): 2 righe.
- 12/12 · B12 · 👉 C4: collegare GitHub con l'altro account. Età: ~2 giorni (dal 12/12 ~10:49 per il primo 👉 dello stesso tema: 56 ore alle 19:13 del 14/12).
- 14/12 · B11 · 🔎 conto vero dei token (`/sforzo conto`). Età: <1 giorno (la notifica è del 13/12 19:56: ~23 ore).

## c) Cose dette due volte o più (entro 24 ore)

Con la stima di somiglianza (parole in comune) e lettura a mano:

| Tema | Volte | Citazioni (ora) |
|---|---|---|
| «continua / vai avanti da solo» | 18 messaggi con «da solo» (13/12: 10, 14/12: 8) | 13/12 20:34 «ok vai avanti da solo» · 20:52 «ok continua a migliorare… da solo» · 22:35 «Vai Continua da solo e migliora al meglio tutto il kit…» (identico al 20:08, somiglianza 0,92) · 14/12 07:49 «ok continua da solo» · 08:41 «ok continua da solo per un bel po'» · 17:06 «continua da solo» · 18:58 «Vai avanti da solo». Claude ha chiesto lui stesso (notifica 14/12 16:08, B14): «quando dici continua da solo, riparto senza aspettare i tuoi vai avanti?» |
| risparmia token, ma senza perdere lucidità | 27 messaggi con «token» (13/12: 18) | 12/12 13:17 «risparmiando Token mantenendo la luccidità» · 13:18 «ma mantenendo la luccidità e lavoro ottimale» · 14:11 «riparmia token mantenendo la luccidità e pensiero ottimale» · 13/12 00:26 «solo se migliorano senza consumare troppi token» · 01:31 «prendi solo se migliorano senza consumare troppi token» · 19:29 «per farmi risparmiare token senza perdere pensiero o ragionamento o luccidità» |
| aiutanti: per migliorare, non per velocizzare | 3 (+ 1 il 13/12 «metti più aiutanti») | 14/12 15:03 «aggiungi aiutanti… per migliorare il lavoro non per velocizzare» · 15:05 «priorità a migliorare il lavoro non solo a velocità» · 18:35 «usa aiutanti per potenziare e migliorare non per velocizzare» |
| non lasciare lavoro a metà / finire con i token | 6 in 100 min | 13/12 07:59 «sfrutta al massimo i token fino al riavvio delle 14» · 08:05 «alle 14 voglio che hai finito i token di questa settimana» · 08:17 «fai in modo che finisci questo lavoro» · 08:24 «non lasciare lavoro a metà» · 09:35 «ho un lavoro a metà» · 09:41 «chiudere tutto dalle 13:20 alle 14» |
| righe doppie | 2 in 3 min | 13/12 01:33 «leggi la sonda e correggi le righe doppie» · 01:36 «leggi la sonda e togli le righe doppie» · 01:39 «cambia metodo» |
| «non solo token, anche il modo di lavorare» | 2 in 11 min | 14/12 18:58 «soluzioni… che migliorano di molto il mio modo di lavorare» · 19:09 «non solo token ma anche modo di lavorare in generale in Claude code io lo uso in cloude» |
| foto dell'uso dei limiti | 18 messaggi con foto | 13/12 09:31 «ti ho mandato tutte le foto dei token per stare attento»; 13/12 09:35 DA FARE TU «Apri Utilizzo… mandami la foto» |

Il passo a mano 12/12 sull'altro account è stato riscritto da Claude 5 volte (vedi e).

## d) Cosa legge Mario

| Misura | Valore |
|---|---|
| Ultimo testo di ogni turno (n=80), caratteri | mediana 992 · 90° 1.969 · max 2.500 · oltre 1.500: 24 (30%) |
| Tutti i testi di Claude (n=408) | mediana 145 · 90° 1.756 · oltre 1.500: 57 |
| Turni finiti con due testi quasi uguali (somiglianza >0,8) | 0 |
| Con soglia più larga (>0,6, fra gli ultimi 4 testi) | 1 (13/12 09:03, 0,64) |

Doppioni non trovati: il problema del doppione dopo un blocco non c'è in questa chat nei tre giorni.

## e) Passi a mano (👉 «DA FARE TU»)

| Quando | Cosa | Stato |
|---|---|---|
| 12/12 10:49, 13:22, 13:49, 23:45, 23:48 | portare le correzioni alla chat del kit sull'altro account; poi collegare GitHub (claude.ai/connect-github) | 5 versioni dello stesso passo; ancora aperto il 14/12 (riga B12 in «Aspetta Mario», ~56 ore) |
| 13/12 08:50, 08:57, 09:00 | regola GitHub «Rami protetti» | fatto: Mario 09:01 «fatto salvato», Claude 09:02 «La regola c'è e funziona» (~12 min, 3 versioni, con foto a ogni passo) |
| 13/12 09:35 | foto di «Utilizzo» per tarare il metro su Sonnet | non trovata una foto di risposta con quel fine; Mario risponde 09:38 «fai un altro po' riesci» (non risolto: stima) |
Altri 👉 «Consiglio: 2» (13/12 19:03, domanda su Sforzo) ha avuto risposta 19:29 («2 devi migliorarla parecchio…»).

## f) Orari e telefono

Messaggi per ora (italiana): 00h:1 · 01h:10 · 07h:9 · 08h:11 · 09h:18 · 10h:2 · 13h:7 · 14h:13 · 15h:3 · 16h:9 · 17h:4 · 18h:8 · 19h:3 · 20h:6 · 22h:1 · 23h:4.
Sedute (pausa >60 min = nuova seduta): 13 in tre giorni; le lunghe sono 12/12 13:12-15:09 (117 min, 19 msg), 12/12 23:44-01:47 (123 min, 15 msg), 13/12 07:52-09:42 (110 min, 29 msg), 13/12 19:29-20:52 (83), 14/12 07:42-09:03 (81). 5 sedute sono di 1-2 messaggi. Scrive anche di notte (11 messaggi tra le 23 e le 02).
Indizi del telefono (stima): mediana 54 caratteri; 41 su 109 sotto 40 caratteri, 73 sotto 100; 93 su 109 iniziano in minuscolo; 85 su 109 senza punto finale; 11 sono un numero solo; 18 con foto (screenshot); refusi: «luccidità», «miglilrarti», «mangenendo», «gemiali», «lotenza», «cloude», «ler niente», «sedsione». Mario scrive «la riga Sforzo si vede sul telefono» (12/12 14:21) e Claude gli indica «dal telefono nel browser» (13/12 08:50).

## g) Sapere cosa succede

- Stretti senza testo per Mario oltre 10 minuti dentro un turno: 7, in tutto 83 minuti; i primi sei sono il 14/12 (15 min a 15:32, 13 min a 18:39, 11 a 15:53, 14:37, 08:01 e 15:08).
- Notifiche `PushNotification`: 8 (12/12: 5, 13/12: 2, 14/12: 1). Sono tutte domande o attese, nessuna a fine lavoro lungo; nessuna dentro i turni lunghi del 14/12 (l'unica del 14/12 è 16:08, la domanda B14).
- Domande di stato di Mario: 2 con la regola automatica, ~5 a mano (vedi a): 12/12 14:07, 13/12 09:30, 13/12 16:05, 13/12 17:33, 14/12 18:16.

## I 10 attriti più grossi per Mario

| # | Attrito | Misura | Prova |
|---|---|---|---|
| 1 | Turni lunghi senza un testo di mezzo e senza notifica | 17 turni oltre 10 min = 379 min (75% dell'attesa totale 504 min); 7 silenzi di 10-15 min | 14/12 15:05: 60 min (57 comandi, 6 aiutanti) poi finale di 115 caratteri; 13/12 16:15 «vai avanti»: 30 min |
| 2 | «Vai avanti da solo» ripetuto perché Claude si ferma | 18 messaggi «da solo», 16 «vai avanti/continua» | 13/12 22:35 uguale al 20:08 (0,92); 14/12 16:08 Claude chiede se può ripartire senza i «vai avanti» |
| 3 | Dire sempre «risparmia token senza perdere lucidità» | 27 messaggi con «token» | 12/12 13:17 e 13:18 a 1 minuto; 14:11; 13/12 00:26 e 01:31 |
| 4 | Lo stesso passo a mano sull'altro account riscritto e rimasto aperto | 5 volte il 12/12, aperto ~56 ore | 12/12 10:49 → 23:48; 14/12 DA-FARE riga B12 |
| 5 | Panico dei token e lavoro a metà (13/12 mattina) | 20+ messaggi in 100 min, 4 lamentele in 11 min | 09:31 «non va ler niente bene mi sono raccomandato dall inizio»; 09:35 «ho paura che ho buttato un mucchio di token»; 09:42 «hai 4% forse riesci a chiudere quelcosa di utile» |
| 6 | Foto dei limiti da mandare a mano | 18 messaggi con foto, 6 solo foto | 13/12 09:31 «ti ho mandato tutte le foto dei token per stare attento»; passo 👉 13/12 09:35 «Apri Utilizzo… mandami la foto» |
| 7 | Risposte lunghe da leggere dal telefono | 24 finali su 80 oltre 1.500 caratteri; 90° 1.969 | 13/12 16:15: 1.918 caratteri dopo 30 min |
| 8 | Domande che aspettano ore (Mario non vede subito) | 2 domande oltre 120 min, mediana 3,2 | 12/12 10:49 (143 min), 12/12 15:11 (137 min); 5 notifiche tutte il 12/12 |
| 9 | Cose fatte «a modo di Claude» invece che come chiede (chat nuove, messaggio non arriva, righe doppie) | 4 lamentele secche | 12/12 09:47 «chat nuove senza motivo?!?!?!»; 12/12 13:51 «lavorando a cavoli tuoi il messaggio non arriva già più»; 13/12 01:33/01:36 «righe doppie» ×2; 13/12 01:39 «cambia metodo» |
| 10 | Chiedere a Claude se ha finito | ~5 domande di stato | 14/12 18:16 «Hai finito tutto tutto non si può migliorare nient'altro?»; 13/12 16:05 «hai finito tutto?»; 12/12 14:07 «hai altro da finire?» |

## Limiti

- Una sola chat (65300bd8): niente delle altre chat dell'archivio (15 messaggi in più sul 12-14/12 in altre chat).
- Fine turno = ultimo testo prima del messaggio seguente o prima di una pausa di 20 min; i turni con testi molto lontani possono accorciarsi.
- Le notifiche sono contate solo come chiamate `PushNotification` (non so se Mario le ha viste).
- Foto: contenuto non letto.

## Come rifare
`cd /tmp; python3 -I /tmp/claude-0/s/232122482971/scratchpad/c9/attriti/misura.py` (scrive R.json e messaggi.tsv nella cartella attriti); poi `extra.py`, `extra2.py`, `extra3.py` allo stesso modo. Ritoccare a mano le classi con messaggi.tsv.
