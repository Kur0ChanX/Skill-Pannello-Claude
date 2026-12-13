# 19 · Economia del contesto: quanto costa un passo, quando riassumere

Stesura finale · 13/12. Solo studio: nessun file del repo toccato, tranne questo. Già corretti oggi e non riproposti: ponte del riassunto, guardia, avvisi degli hook ripetuti, Sforzo 0.8.1-0.8.3.

**Come rifare le misure.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/19-economia-contesto; cd $S; R=registro-4421.jsonl` (copia ferma del registro di questa chat: 4421 righe, 12/12 08:36 - 13/12 07:07, 441 chiamate al modello). Poi `python3 -I a03_passi.py $R` (scrive `passi.tsv`), `a05_prezzi_impliciti.py $R`, `a06_rotture.py $R`. Il modello dei costi (sotto, §2) è nel calcolo fatto in linea con i numeri di `passi.tsv`: ipotesi dichiarate in ogni riga.

**In una riga.** Il costo non si decide con la soglia (200k, 250k e 300k stanno entro il 4%): si decide con le **rotture della memoria dopo una pausa lunga**, che valgono circa metà di tutta la spesa di scrittura, e che la difesa «da fermo» (`da_fermo: true`) non ha evitato nemmeno una volta.

## 1. Misure (tutte dal registro, prezzi 1 ora)

| Cosa | Numero | Comando |
|---|---|---|
| Prezzi usati ($ per milione) | Opus 5.5: ingresso 4, uscita 20, scrittura 1 ora 8, lettura 0,20. Fable 5.2: 8, 40, 16, 0,20 | `a05_prezzi_impliciti.py` |
| Il conto torna | 14 su 14 righe `cost-state` di Opus: differenza 0,0000 dollari, ultima 50,91 $. Righe di Fable non guardate | `a05_prezzi_impliciti.py` |
| Tipo di memoria scritta | 100% «1 ora» (cw1h 2.268.728; cw5m 0) in 441 chiamate | `a03_passi.py` |
| Spesa della chat (prezzi sopra) | lettura 16,4 $ (82,2M token) · scrittura 21,6 $ (2,27M) · uscita 12,7 $ (0,56M): totale circa 50,7 $ | `a03_passi.py` + conto a mano |
| Crescita del contesto | media 2.159, mediana 1.598 token per passo (431 passi) | `passi.tsv` |
| Uscita media | 1.264 token per passo | `passi.tsv` |
| Rotture (scritto grande, letto 0) | 9: avvio 29k; 4 dopo un riassunto (81k-89k); 4 dopo pausa lunga | `a06_rotture.py` |
| Pausa e memoria | sotto 5 min: 2 rotte su 427 passi · da 5 a 60 min: 0 su 10 · oltre 2 ore: 4 su 4 | passi raggruppati per pausa |
| Le 4 rotture per pausa | 293.194 + 278.302 + 286.328 + 214.005 = 1.071.829 token; 2,35 + 2,26 + 2,32 + 3,51 = 10,4 $ (48% della scrittura) | `a06_rotture.py` |
| Cambi di impegno nella stessa chat | 14 (xhigh/medium/max): 13 senza rottura (letto 102k-299k), 1 con rottura ma c'era anche la pausa di 143 min | `passi.tsv` |
| Riassunti | 4, tutti «auto» a 300.700-302.013, 38-47 s; dopo 71k-89k di carico fisso | `a03_passi.py` |

## 2. Modello: costo di un lavoro lungo con soglia S

Ipotesi (da dichiarare): carico dopo il riassunto 85.000 token (misura: 77k-89k); crescita 2.159 per passo; uscita 1.264; scrittura 1 ora a 8 $; riassunto = rilettura di S + 4.000 token di uscita + riscrittura di 85k; niente pause; Opus.

| Soglia S | Passi per ciclo | Costo per passo | Per 100 passi |
|---|---|---|---|
| 100k | 7 | 0,173 $ | 17,33 $ |
| 150k | 30 | 0,092 $ | 9,23 $ |
| 200k | 53 | 0,086 $ | 8,61 $ |
| 250k | 76 | 0,087 $ | 8,67 $ |
| 300k | 100 | 0,089 $ | 8,93 $ |
| 350k | 123 | 0,093 $ | 9,28 $ |

Il minimo è tra 200k e 250k; 300k costa il 3,7% in più, 350k il 7,8%. Sulle 441 chiamate di oggi il guadagno di scendere a 200k sarebbe circa 1,4 $ su 50,7: dentro il rumore. Ogni riassunto in più perde cose (vedi tema 13: 24 parole intere su 38 nel riassunto più il ponte). **Non toccare 300k/350k.** Non misurato: il costo vero di una consegna a chat nuova (nel registro di oggi non ce n'è nessuna); stima grezza 30 passi a ~300k più la nuova chat da 50k: ipotesi, serve una misura su una catena a consegne.

## 3. Trovate

**19-1 · difetto · Le pause lunghe riscrivono tutto e la difesa «da fermo» non scatta.**
- PROVA: `a06_rotture.py $R`: pause di 142,9 / 136,9 / 374,5 / 346,7 min con contesto 286.893 / 276.486 / 284.636 / 211.546; ogni volta letto 0 e scritto quasi tutto (2,3-3,5 $ l'una, 10,4 $ in 22 ore). `.claude/riassunto.json` dice `"da_fermo": true` e `handoff-check.py:120-122` dice che dopo circa un'ora ferma il riassunto parte da solo sopra i 200k; ma i 4 riassunti del registro sono tutti a 300.700-302.013 (`a03_passi.py`): nessuno nato da una pausa.
- CAUSA: ipotesi (non provata): il riassunto da fermo non parte quando la sessione è ferma in attesa di Mario (contenitore addormentato) oppure la chiave non vale per questo motore. La regola vecchia «sopra 180k aspettando Mario, prima le consegne» (skill `consegne` riga 32) vale per il metodo consegne, non per il riassunto.
- RIMEDIO piccolo: (a) misura: scrivere nel diario ogni riassunto con `trigger` e `precomputed` (già nel registro) e contare per una settimana quanti sono «da fermo»; (b) se restano zero, a ogni titolo giallo con contesto sopra 200k far scattare il riassunto a mano prima di fermarsi (costo circa 1,1 $: lettura 0,06 + riscrittura 85k a 0,68 + uscita 0,08; si risparmia 1,2-2,4 $ se la pausa supera l'ora, si perde se Mario risponde entro l'ora: dai dati 4 pause su 14 oltre l'ora, ipotesi sulla quota).
- valore 4 · costo 2 · rischio 2

**19-2 · idea · Il conto del limite non è il conto in dollari (ipotesi da misurare).**
- PROVA: una fonte esterna (iRonin, 28/11/2026, misura su un loro piano Team, nessun dato Anthropic) pesa una scrittura circa 48 volte una lettura e un token di uscita circa 185. Se vale anche qui: 2,27M scritti = 109M «letture», 82M letti = 82M, 0,56M uscita = 104M; le 4 rotture = 51M su 295M (17%). Prezzi e pesi non verificati su Anthropic, la formula è cambiata già a settembre (stessa fonte). Non guardato: `ricerca-aggiornata` completa (Context7 non ha dato nulla di utile sui limiti; non risulta scritto da Anthropic).
- RIMEDIO: nessuno ora; la misura che serve è la barra del limite settimanale prima e dopo una sessione con 0 pause e una con 2 pause lunghe.
- valore 2 · costo 3 · rischio 1

**19-3 · idea · Cambio di impegno: non costa. Non temerlo, ma non estendere alla cieca.**
- PROVA: 14 cambi nella stessa chat (`passi.tsv`, colonna effort): letto sempre sopra 100k, scritto da 51 a 14.428 token, tranne il cambio 97 (aveva già la pausa). La guida (`code.claude.com/docs/en/prompt-caching`, letta 13/12 dal lavoro interrotto) dice che sulla maggior parte dei modelli ogni livello ha la sua memoria: nei dati di Opus 5.5 non si vede.
- CAUSA: ipotesi: Opus 5.5 è fra i modelli esclusi, oppure la guida è più larga del vero. Fable: due passaggi xhigh/max (426, 430) hanno scritto 14k e 12k: costo piccolo ma non zero (0,23 e 0,19 $).
- RIMEDIO: nota nel lavoro Sforzo: il cambio di livello dentro Opus è libero (misurato); su Fable no (2 casi, 0,4 $).
- valore 2 · costo 1 · rischio 1

**19-4 · difetto · Il cambio di modello nella stessa chat a 211k riscrive a prezzo doppio.**
- PROVA: riga 417: Opus a Fable dopo 347 min di pausa, 214.005 token scritti = 3,42 $ (Fable 16 $/M); a Opus sarebbero stati 1,71 $. Quanto è dovuto al cambio e quanto alla pausa non si separa: ipotesi che metà sia del cambio.
- RIMEDIO piccolo: la regola «Fable pensa, Opus esegue» già usa piani salvati: far partire Fable in una chat nuova o dopo un riassunto (carico 85k = 1,4 $), mai in una chat da oltre 200k. Risparmio stimato 1,7-2 $ per cambio.
- valore 2 · costo 1 · rischio 1

**19-5 · difetto · Due riassunti su quattro non trovano la memoria del carico fisso.**
- PROVA: `a06_rotture.py`: dopo i riassunti alle righe 252 e 434 letto 0 e scritto 81.468 e 89.401 (0,65 e 1,43 $); dopo gli altri due letto 42.745 e 49.151. Già visto nel tema 13 come «ipotesi non spiegata»; qui il costo: 170.869 token, 2,1 $ in 22 ore.
- CAUSA: ipotesi: il carico fisso cambia (set di strumenti scoperti, `preCompactDiscoveredTools` passa da 2 a 3 voci alle righe 2373-4123) e invalida il primo strato. Riga 921 (primo riassunto) ha solo 2 strumenti e ha letto 42.745.
- RIMEDIO piccolo: provare a caricare gli strumenti (`WebSearch`, `ArtifactData`, `PushNotification`) sempre dall'avvio, così l'elenco non cambia dopo il riassunto; verifica: 2 riassunti consecutivi con letto sopra 40k.
- valore 2 · costo 2 · rischio 2

**19-6 · idea · Sveglie e attese: la regola dei 60 minuti è giusta, il segnale no.**
- PROVA: da 5 a 60 minuti nessuna rottura (10 passi, dati scarsi); oltre 2 ore 4 su 4. `handoff-check.py:333-360` ferma già le sveglie da 60 minuti o più sopra 250k. Una lettura a 290k costa 0,058 $, una riscrittura 2,32 $ (rapporto 40).
- RIMEDIO piccolo (ipotesi, da provare): sveglia leggera ogni 50 minuti solo mentre aspetta Mario con più di 200k; costo di una lettura vuota circa 0,06 $ + 100 token di uscita. Sei notti di pausa: 7 sveglie 0,5 $ contro 2,3 $; ma 4 «bip» che riempiono la chat vanno contro «turni brevi» e il tema 18. Non convengono se Mario scrive entro l'ora.
- valore 2 · costo 3 · rischio 3

**19-7 · idea · Aiutanti: costo non misurato.**
- PROVA: nessuna. Il registro di questa chat ha solo righe della chat principale (`modelUsage` per modello, nessuno per aiutante): non c'è modo di dire quanto costa un aiutante. Dalla guida (non riletta per intero): ogni aiutante ha la sua memoria piccola, quindi per un lavoro da 10 chiamate con 20k di contesto spende circa 0,3 $ contro 0,9 $ in chat a 300k: stima da formula, ipotesi.
- RIMEDIO: misura: registro di un aiutante vero con `a03_passi.py` e un confronto con le stesse chiamate in chat.
- valore 3 · costo 2 · rischio 1

## 4. Ordine consigliato

1. 19-1 misura (a): contare i riassunti «da fermo» per una settimana (zero costo); poi (b) se restano zero.
2. 19-5 caricare gli strumenti dall'avvio e provare 2 riassunti.
3. 19-4 regola in una riga: Fable solo in chat sotto 100k o nuova.
4. 19-3 nota nel lavoro Sforzo.
5. 19-7 misura sugli aiutanti, poi 19-6 e 19-2.

Soglie 300k/350k: lasciare (§2). Non guardato: il costo di una consegna a chat nuova, gli aiutanti, i limiti reali dell'abbonamento, la durata della memoria su Fable, le righe `cost-state` di Fable.
