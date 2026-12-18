# C17 · Lettura a freddo, giro 2 (18/12, aiutante Opus senza la chat, sola lettura)

Rapporto intero dell'aiutante, salvato dalla chat Casa del Kit r2. Da rispondere nel piano (giro di Fable), poi il sigillo.

## 1. Risposte solo sulla carta

**G2-1 · LF-c1 e LF-s2 («D1 elenca TUTTI i cambi rossi»).**
- K11 cambia l'hook `kit-check.py`, quindi è rossa R12. Non ha una lettera in D1. Fra le sue dipendenze manca K0 (riga 200).
- K27 scrive `casa/host-permessi.txt` e `casa/pulito-eccezioni.txt`, quindi è rossa R11. Non ha lettera e non è nella lista 🛑 di D1 (riga 284).
- K4 unisce file D, guardia compresa. Questo non è «il kit di RVC com'è» (lettera h).

**G2-2 · LF-r2 e GD 13 (il sì controllato sull'archivio).**
- Il formato della riga del sì sta solo in K8 (riga 184: «Sì di Mario gg/mm/aaaa hh:mm: «…»»).
- K17 (riga 150) e K0 (riga 151) vengono prima, sono 🔧 e non lo citano.
- Opus scrive il file del sì a modo suo. Poi `stato` non lo legge.

**G2-3 · N-3 (errori che si ripetono → L5).**
- Il rapporto 04, riga 19, passa alla casa un errore nuovo: `numero-scheda.py` ridà lo stesso numero.
- L5 (riga 251) prende solo i tre errori di qui. Nessun passo prende questo.
- Eppure K0 e D1 usano proprio quello strumento (riga 283).

**G2-4 · LF-d4 (cosa resta solo qui).**
- I passi K6, K7, K8, K10, K12 e K13 creano programmi nuovi. Nessuno di questi passi ha `casa/elenco.txt` o `casa/fuori-dal-kit.txt` fra i suoi file.
- K5, nel «fatto quando», vuole nell'elenco `installa-kit.py` «da K12» e `LEGGIMI-ROBOT.md` «da K13». Ma il caso 3 di K5 dà uscita 2 per un file che ancora non c'è.
- Non è scritto chi li aggiunge, né quando. Se nessuno lo fa, `stato` dice «ferma: manifesto» (riga 183) e il robot non pubblica.

**G2-5 · OF-3 e OF-4.**
- Le righe 48 e 50 dicono ancora «coi puntini … chiesta in O9».
- Le frasi intere sono arrivate (05, O9). Non sono state messe nel piano.

## 2. Dubbi nuovi

**G2-6 · K7 e le prove (righe 177 e 127).**
- `tutte-le-prove.py` lancia ogni `tools/test-*.py` senza argomenti (riga 36 del programma, verificato).
- `test-kit-pulito.py` senza argomenti fa il giro vero ed esce 1 se trova dati. K7 stesso dice che qui ne trova.
- Quindi da K7 a K27 tutte le prove sono rosse:
  - i passi K8-K16 non hanno mai un verde;
  - K9 non chiude («giro a casa chiusa verde»), perché anche il lavoro «prove» lancia `test-kit-pulito`;
  - K27 viene dopo, in tappa 5.

**G2-7 · K0 e K8.**
- Il file del sì di K0 si scrive una volta sola (riga 130) e deve nominare i file.
- I file R e M di K3 si sanno solo dopo K2.
- I file di K23 («ogni skill che nomina la chiave») si sanno solo quando si fa K23.
- Dopo K16 il cancello nega il push di K23. Dopo K18 il robot si ferma su K23.
- Non è scritto se Opus riscrive il file del sì o ne fa un secondo con la stessa frase.

**G2-8 · K16 e l'archivio.**
- `archivio/messaggi-mario/` lo scrive la scorta a fine turno (commit «Scorta automatica», per esempio `9ec58af`).
- Se una chat ha il sì e fa push nello stesso turno, `stato` dà «ferma: sì non trovato».
- K16 nega il push e consiglia di annullare il commit. Qui il consiglio è sbagliato.

**G2-9 · K8, riga 184: «la frase fra «» deve stare» nell'archivio.**
- Non è detto se deve essere uguale al messaggio intero o solo contenuta.
- Con la risposta «1» alla D1, «contenuta» passa con quasi ogni messaggio di quell'ora.

**G2-10 · K6 (riga 171) e K8 (caso 9): «se il commit è del robot».**
- Non è scritto come si riconosce: autore, email o testo del messaggio.
- Oggi tutti i commit hanno autore «Claude» (`git log`).
- K8 e K9 devono usare la stessa firma, e la firma non c'è.

**G2-11 · K13 (riga 217): «il file vivo di qui».**
- Può voler dire `pulisci-scorte.yml` di qui oppure `LEGGIMI-ROBOT.md`: due letture.
- Se è lo yml: il suo commento (riga 49 dello yml) chiede la copia su `main`. Ma «Non toccare» (riga 99) dice che `main` si tocca in un solo passo (K22).

**G2-12 · K26 (riga 241).**
- «Entro il 31/12» è una scadenza. «Dipende da: … o la data» è una partenza.
- Non si capisce se si comincia il 31/12 o se si finisce entro il 31/12.

**G2-13 · L4 (riga 250).**
- Il metodo dell'Officina usa `tools/quiz-riassunto.py` (05, O11). Qui non c'è (verificato).
- È un passo 🔧: Opus non sa se scrivere il programma o fare a mano.
- Il quiz va fatto «prima di ogni altra azione» dopo il riassunto, ma niente lo ricorda alla chat. Dopo le risposte dell'Officina (O11) c'è già stato un riassunto (commit `c3c16ad`), senza quiz.

**G2-14 · K5 e la risposta O4 (05).**
- L'Officina ha mandato la lista `SOLO_SE_MANCA` (9 file).
- Ha mandato anche una regola che i tre tipi non sanno dire: in un `ERRORI.md` che c'è già si cambia solo «Lezioni ereditate».
- Ha detto cosa sono `installa.py` (serve a un progetto nuovo) e `LEGGIMI.md` (serve solo alla fonte).
- K5 non dice dove vanno questi file. Opus deciderebbe a occhio.

## 3. Cose false o vecchie

**G2-15 · «Oggi Kit 80, il prossimo è l'81».** Si trova in GD 6 (riga 71), GD 17 (riga 84), O2 (riga 313) e nella nota di K11 (riga 200).
- Falso: in RVC c'è già il Kit 81, unito in `414f3b710b`, impronta `253a1f75` (04, righe 12 e 17).

**G2-16 · GD 7 (riga 72): «risposta attesa» per O2 e O6.**
- La risposta c'è. Mario ha scelto 1 (04, riga 20).
- L'Officina resta ferma solo per O2 e O6. Al «pronti» dà l'ultimo numero e il C594, poi chiude.

**G2-17 · L5 (riga 251): «In RVC gli stessi li segue l'Officina (Kit 82)». O6 (riga 317): «anche … l'82».**
- L'Officina è ferma: non farà il Kit 82.
- Gli errori di RVC (04, riga 7) restano senza nessuno che li segua.

**G2-18 · H17 (riga 124), L4 (riga 250), O11 (riga 321): «8 quiz, voto 9-10, 0 inventate».**
- Falso: i quiz sono 10. A memoria i voti vanno da 8 a 10. Nel quiz del 18/12 c'è 1 risposta inventata (05, O11 e la sua correzione).

**G2-19 · GD 11 (riga 80): «da confermare in O4».**
- È confermato (05, O4).
- Nella stessa risposta: il `pulisci-scorte.yml` del kit di RVC non ha un ramo scritto, legge `.claude/ramo-di-lavoro.txt`. Il `|| echo …` c'è solo qui.
- Quindi in K2 quel file esce di classe N, non S. In `archivio/C17/elenco-kit-79.txt`, riga 2, non è fra i file con segnaposto.
- La scelta «modello con `<RAMO>`» (K5, LF-f7) va rifatta su questo fatto.

**G2-20 · D2 (riga 303): «lo chiedo all'Officina in O7».**
- La risposta è arrivata (05, O7). Da RVC risulta solo il dato di C10:13. Per numeri, chiavi e giri: «non risulta».

**G2-21 · Le domande all'Officina (righe 311-321).**
- Le risposte da O3 a O11 sono arrivate. Anche O2 è partita (05, riga 3).
- Il piano non le segna chiuse.

## 4. Contraddizioni

**G2-22 · K21 contro 04 e 05.**
- K21 (riga 233) dice: «per RVC l'Officina installa … poi chiude».
- Secondo 04 e 05 l'Officina chiude già al «pronti» di K18.
- GD 7 dice che il lavoro passa alla chat di RVC indicata dall'Officina o da Mario. Ma nessun passo lo chiede prima del «pronti».

**G2-23 · D1 (riga 284).**
- D1 ferma «K3, K5-K16», ma K11 non dipende da K0.
- K27 è rossa e non è in lista. (Vedi anche G2-1.)

**G2-24 · L0 e L1.**
- L0 (riga 246) si chiude se sabato 19/12 passa senza risposta.
- L1 (riga 247) va fatto «entro sabato 19/12», ma dipende da L0.

**G2-25 · I file con segnaposto.**
- `tools/test-guardia.py` e `CLAUDE.md` sono file con segnaposto (`elenco-kit-79.txt`, riga 2).
- K6, caso 2: un cambio a `test-guardia.py` è verde.
- K12 però non tocca mai un `modello` e scrive `VERSIONE` solo con zero «DA UNIRE».
- Risultato: un cambio verde a un modello lascia tutti i progetti «a metà» finché una chat lo unisce. Questo va contro GD 2 e la promessa di K24 («si aggiorna di notte»).

## 5. Meglio a Fable

**G2-26 · K5, da 🧠 a 💎.** Va classificato per tipo ogni file, circa 160; ci sono la regola di `ERRORI.md` e la sorte di `installa.py`; è il «confine» di GD 27, e decidere il confine è giudizio.

**G2-27 · K23, da 🧠 a 💎, oppure diviso in due.** Togliere i passi della chiave da ogni skill vuol dire cambiare testo di regole (R13). K15, che fa lo stesso, è 💎.

**G2-28 · K16 resta 🧠.** Ma prima Fable deve scrivere la regola per G2-8 e G2-9: è un blocco nuovo.

**G2-29 · K21 🔧.** Dopo G2-22 la parte in RVC non ha chi la fa. Serve un testo di Fable.

## 6. Cosa farei io

1. Un giro corto di Fable su G2-2, 4, 6, 7, 8, 10 e 22: poche righe ciascuno.
2. Aggiornare nel piano i fatti di 03-05 (G2-15…21) e mettere le frasi intere di O9.
3. Fare il giro vero di `test-kit-pulito` solo a richiesta, oppure spostare K27 subito dopo K7.
4. Nel messaggio «pronti» (O6) chiedere chi fa la parte di K21 in RVC.
5. Dare K5 e K23 a Fable.

Verdetto: non pronto: 7 punti bloccanti (G2-2, G2-4, G2-6, G2-7, G2-8, G2-10, G2-22).
