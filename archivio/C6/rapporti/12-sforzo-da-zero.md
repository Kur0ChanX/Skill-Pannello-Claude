# 12 · Sforzo progettato da zero (seconda opinione sulla mod Sforzo)

Stesura 13/12. Solo studio: nessun file del repo toccato, tranne questo. Non ripete 04 e 14: li cita.

**Come rifare le misure.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/12-sforzo-da-zero; python3 -I $S/20-rigioco.py $S/passi.json` (tutti i numeri di 12-1…12-5); `python3 -I $S/13-dove-vanno.py $S/passi.json` (dove va il pensiero); `14-contesto.py` (pensiero nel contesto). `passi.json` = le prime 4.200 righe del registro della chat (436 passi, 60 turni, 12/12 08:36 → 13/12 07:01, quindi PRIMA delle 0.8.1–0.8.3); si rifà con `10-costruisci.py <registro> passi.json 4200`. La cartella è di lavoro: può sparire.

**Unità.** 1 unità = 1 token d'ingresso normale. Pesi d'elenco presi dalla skill `claude-api` (lettura della memoria veloce 0,1 · scrittura a 1 ora 2 · uscita 5). I prezzi veri di Opus 5.5 non li ho guardati alla fonte; quanto pesa una lettura sui limiti dell'abbonamento non è noto: le percentuali «del costo» sono **stime**.

**In una riga.** Il mio progetto da zero arriva dove è arrivata la mod oggi (livello scelto per messaggio, per passo spento), ma per un motivo in più: anche se il motore obbedisse, lo sforzo sposta al massimo il 4% del costo. I soldi veri stanno in «passi × contesto». Lo Sforzo per messaggio è al suo tetto: il prossimo lavoro utile è misurare meglio, non regolare di più.

## 1. Misure

| Cosa | Numero |
|---|---|
| Token scritti (di cui pensiero) · letti dalla memoria veloce · scritti in memoria | 539.603 (283.204, 52%) · 81.695.830 · 2.230.410 |
| Costo in unità: lettura · scrittura memoria · uscita (pensiero) | 53% · 29% · 18% (9%) |
| Un passo medio: lettura · uscita | 187.376 token = 18.738 unità · 1.238 token = 6.188 unità |
| Pensiero: primo passo · in mezzo · risposta finale a Mario | 18% (media 912) · 79% (media 700) · 2,7% (media 136; 64% senza pensiero) |
| Pensiero dopo un esito <200 caratteri · 1k-4k · 4k-15k | media 336 · 737 · 1.391 |
| Pensiero dopo un esito con errore | 9 passi, media 304 (meno della media 650) |
| Concentrazione | il 10% dei passi tiene il 51% del pensiero; 42 passi «duri» sopra 2.000 token |
| Turni | mediana 4 passi, p90 22, massimo 52; 10 turni oltre 15 passi = 242 passi su 436 |
| Il pensiero resta nel contesto | coefficiente 1,065 su 427 coppie di passi (R² 0,837); 34,2% della crescita del contesto |
| Cambio di livello a inizio turno e memoria veloce | medio→extra: letti 299.203, riscritti 52; extra→medio: letti 181.780, riscritti 128. Non la rompe |
| Medio contro Extra (Opus, passi in mezzo) | pensiero medio 375 (14 passi) contro 652 (291); errori degli strumenti 0 su 30 contro 8 su 412 |
| Turni partiti a Medio | 10, media 3,0 passi; uno è arrivato a 13 passi (è il caso di 14-4) |
| Messaggi di Mario sotto 200 caratteri | 29 su 33; 15 di questi hanno aperto un lavoro oltre 5 passi (conferma 14-5) |

**Rigioco delle politiche** (f = quota di pensiero che resta al livello basso; 0,43 è il rapporto misurato Medio/Extra, **di parte** perché i passi a Medio erano già i facili; 0,70 è la stima prudente).

| Politica | Passi abbassati | Passi «duri» toccati (su 42) | Risparmio sugli scritti (f 0,43 · 0,70) | Sul costo |
|---|---|---|---|---|
| A · due velocità: primo passo pieno, il resto giù | 376 | 37 | 24,5% · 12,9% | 4,3% · 2,3% |
| B · tetto di 5.000 token di pensiero a turno | 201 | 21 | 14,0% · 7,4% | 2,5% · 1,3% |
| C · sorpresa: giù solo dopo esito riuscito sotto 1.000 caratteri | 228 | 15 | 10,2% · 5,3% | 1,8% · 0,9% |
| C2 · giù solo dopo esito riuscito sotto 200 caratteri | 76 | 2 | 2,2% · 1,1% | 0,4% · 0,2% |
| D · per messaggio con indovino perfetto (turni fino a 5 passi) | 100 | 4 | 4,1% · 2,1% | 0,7% · 0,4% |

A, B, C chiedono il cambio per passo, che oggi non arriva al motore (0 su 370, fatto misurato): restano sulla carta. D è l'unica leva viva, ed è il tetto: nessuna regola sul testo farà meglio di un indovino perfetto.

## 2. Trovate

### 12-1 · idea · La mod misura i token scritti, ma il costo è «passi × contesto» (valore 5 · costo 2 · rischio 1)
- **Prova**: tabella 1. L'uscita è il 18% del costo, il pensiero il 9%. La leva viva (D) vale al massimo lo 0,7%.
- **Causa**: a 187k token di contesto ogni passo rilegge 18.738 unità e ne scrive 6.188. Un livello più basso non tocca la parte grossa.
- **Rimedio**: nel conto della mod la cifra guida diventi «unità per messaggio» (letti × 0,1 + scritti in memoria × 2 + uscita × 5), non i token scritti. 04-6 ha messo i passi: questo aggiunge il peso. I consumi sono già in `r.usage` (register.tsx riga 932).

### 12-2 · idea · Il pensiero si paga due volte (valore 3 · costo 1 · rischio 1)
- **Prova**: coefficiente 1,065: ogni token pensato entra nel contesto del passo dopo e viene riletto fino al riassunto. Riletture: 14,5 milioni di token (18% di tutta la lettura) = 1.452.247 unità, contro 1.416.020 per scriverlo. **Causa**: il pensiero resta nella conversazione; in più riempie un terzo della crescita, quindi avvicina il riassunto.
- **Rimedio**: nella stima del risparmio contare il pensiero evitato ×2 (o usare le unità di 12-1, che lo contano da sole). Vale anche al contrario: un Max non necessario costa il doppio di quanto dice il conto di oggi.

### 12-3 · idea · Linea rossa per ogni prova: un passo in più annulla 13 passi alleggeriti (valore 4 · costo 1 · rischio 1)
- **Prova**: un passo in più costa 24.926 unità; abbassare un passo ne salva 1.851 (f 0,43). Pareggio: 1 passo in più ogni 13,5 abbassati (circa 1 ogni 7 contando 12-2). **Causa**: il passo costa per il contesto riletto, non per il pensiero.
- **Rimedio**: nel conto, accanto alla prova di confronto, la riga «passi per messaggio: alleggeriti X, pieni Y»; se X supera Y di oltre il 7% la mod scrive «non conviene» invece della cifra del risparmio.

### 12-4 · idea (verdetto) · Lo sforzo per passo non va riaperto, nemmeno se il motore lo accetterà (valore 4 · costo 1 · rischio 1)
- **Prova**: il pensiero è concentrato (10% dei passi = 51%). Le politiche che risparmiano (A, B, C) toccano 15-37 dei 42 passi duri: proprio dove serve lucidità. Quella che ne tocca 2 (C2) salva lo 0,4%. Dopo un errore il pensiero è già basso (media 304): «salire alla sorpresa» non ha niente da salvare.
- **Causa**: nessun segnale a costo zero (esito piccolo: 7% di passi duri; altri: 15%) separa bene i passi facili dai duri.
- **Rimedio**: una riga di commento sopra `PER_PASSO = false` (riga 391) con questi numeri, e togliere il codice per passo quando si fa 04-5. La misura di C1 («68% dell'uscita dopo un esito di routine») è vera ma contava i token, non i passi duri.

### 12-5 · spreco · I passi riaperti da un hook di Stop costano 3 volte la leva dello Sforzo (valore 3 · costo 2 · rischio 2)
- **Prova**: 16 passi con ingresso «hook_stop»: 3.338.760 token riletti (contesto medio 208.672) per scrivere 5.281 token. Circa 334.000 unità = 2,2% del costo, contro lo 0,7% di D.
- **Causa**: **ipotesi**: un hook di Stop che blocca fa ripartire il motore con tutto il contesto. Nei settings ce ne sono 15. Quale blocca più spesso non l'ho visto (il testo era vuoto nel mio estratto).
- **Rimedio**: contare dal registro quale hook ha riaperto (record `attachment` vicini a quei 16 passi). Per quelli che chiedono solo una correzione di forma (ipotesi: lingua, titolo, nastro) passare l'avviso al messaggio dopo invece di bloccare. Gli altri rapporti non ne parlano (cercato «hook di Stop», «riapr»); 22-6 guarda i tempi degli stessi hook, non le riaperture.

### 12-6 · idea · La scatola nera scriva anche i consumi (valore 4 · costo 1 · rischio 1)
- **Prova**: la riga di oggi (register.tsx 851) ha ora, turno, passo, visto, chiesto, messaggi: nessun token. Dice se il motore obbedisce, non quanto è costato.
- **Rimedio**: aggiungere a fine passo uscita, letti e scritti in memoria (da `r.usage`). Così 12-1 e 12-3 si calcolano dalla scatola nera, a zero token, senza il registro. Serve anche a provare la 0.8.2: un aiutante «un gradino sotto» deve mostrare meno uscita, non solo un livello diverso.

### 12-7 · idea · Prova di confronto: gruppi pari e niente cifra con pochi casi (valore 3 · costo 1 · rischio 1)
- **Prova**: `QUOTA_CONFRONTO = 4` (1 pieno su 4), `MIN_CONFRONTO = 5`. In 22 ore solo 10 turni sono partiti a Medio. Il costo di un turno balla molto: media 255.474 unità, mediana 127.202, scarto 298.945 (1,17 volte la media). **Stima** (formula solita, su tutti i turni, non solo i semplici): per vedere una differenza del 20% servono circa 550 turni per gruppo, del 50% circa 90. Con 5 la cifra è rumore.
- **Causa**: pochi casi e molto rumore; in più gruppi 3 a 1 chiedono circa un terzo di messaggi in più dei gruppi pari, e la cifra confronta token scritti (12-1).
- **Rimedio**: quota 2 (uno sì, uno no); sotto 90 casi per gruppo la mod mostra i due numeri e «ancora presto», senza percentuale. A decidere non sia la cifra ma i segnali di lucidità a costo zero, già nei dati: passi per messaggio (12-3), messaggi abbassati finiti oltre 5 passi (oggi 1 su 10), correzione di Mario nel messaggio dopo (la mod la impara già).

### 12-8 · ipotesi · I prezzi dentro la mod: lettura 0,2 e uscita 20, rapporto 1 a 100 (valore 2 · costo 1 · rischio 1)
- **Prova**: `PREZZI` a riga 203. Con i pesi d'elenco il rapporto lettura/uscita sarebbe 1 a 50. Non ho guardato i prezzi veri di Opus 5.5: può essere giusta la mod. **Rimedio**: una ricerca con la skill `ricerca-aggiornata`, poi correggere la riga o scriverci accanto la fonte e la data. Tocca solo la stima «risparmio di Haiku».

## 3. Confronto: il mio progetto e la mod di oggi

| Pezzo | Mod di oggi (0.8.3) | Progetto da zero | Meglio |
|---|---|---|---|
| Dove si sceglie il livello | per messaggio; per passo spento | per messaggio; per passo bocciato coi numeri (12-4) | pari |
| Non abbassare i lavori | regole sul testo, «impara» dalle correzioni, rialzo al passo 10 | uguale: il testo non predice (29 messaggi corti, 15 lavori lunghi) | oggi (già fatto, 14-1) |
| Cosa si misura | token scritti e centesimi | unità per messaggio e passi per messaggio | mio (12-1, 12-3) |
| Scatola nera | livello visto e chiesto | più i consumi | mio (12-6) |
| Prova dal vivo | 1 su 4, cifra da 5 casi | 1 su 2, niente percentuale sotto 90 casi, linea rossa sui passi | mio (12-7) |
| Aiutanti | un gradino sotto, mai sotto Alto | uguale | oggi (da provare dal vivo) |
| Memoria fredda dopo una pausa | non la guarda | 1.317.022 token riscritti in 8 passi = circa 17% del costo: è la voce più grossa | già in 13 (13-4): non rifarla qui |

Idee bocciate: regolatore con tetto a turno (B: tocca 21 passi duri per l'1-2%); cambiare motore a metà turno (non misurato; per la guida `claude-api` rompe la memoria veloce: rischio alto); abbassare la risposta finale a Mario (è già al 2,7% del pensiero).

## 4. Ordine consigliato

1. 12-6 consumi nella scatola nera (poche righe; apre tutte le altre misure e la prova della 0.8.2).
2. 12-1 con 12-3: il conto in unità e la linea rossa sui passi.
3. 12-7 quota 2 e niente percentuale con pochi casi.
4. 12-4 commento e pulizia, insieme a 04-5; 12-5 contare gli hook di Stop che riaprono; 12-8 e 12-2 quando si tocca la stima.

**Non provato.** Niente dal vivo. Una sola chat, 22 ore, prima delle 0.8.1–0.8.3. I passi degli aiutanti non sono in questo registro. Il fattore f a Medio viene da 34 passi scelti come facili. Prezzi e peso sui limiti dell'abbonamento non verificati. Quale hook di Stop riapre i turni.
