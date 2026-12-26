---
name: youtube
description: "Studia a fondo un video YouTube (parlato + slide, codice, demo) e salva la scheda. Usala per un link YouTube o frasi come «guarda/leggi/studia questo video su YouTube», o un video già letto."
---

# Leggi video

Un video si legge a fondo **una volta sola**: parlato e immagini finiscono in una scheda salvata.
Poi ogni richiesta (domande, il meglio, studio, lezione, idee per il kit) parte da lì, senza riguardarlo.
Così le risposte citano il minuto giusto, costano pochi token e restano uguali tra una chat e l'altra.

`<skill>` qui sotto è la cartella di questa skill. I comandi si lanciano dalla radice del progetto.

## 1. La lettura c'è già?

Prendi l'ID del video (11 caratteri dopo `v=`, `youtu.be/` o `shorts/`). Cerca `studi-video/<id>/scheda.md`;
se la persona nomina il video a parole, cercalo in `studi-video/INDICE.md`.

- C'è → vai al passo 6. Non rileggere il video.
- Rileggi solo se la persona lo chiede, se `fonte.json` ha `"completo": false` (il comando di lettura
  riprende da dove si era fermato), o se ha `"immagini": false` e la domanda riguarda ciò che si vede:
  allora proponi la lettura con Gemini.

## 2. Gemini è pronto?

Gemini (Google) è l'unico strumento che guarda il video vero: Google lo prende da YouTube dalla sua parte,
quindi funziona anche dove YouTube blocca il download.

```bash
python3 <skill>/scripts/leggi_video.py --controlla
```

- Uscita 0 → passo 3.
- Uscita 2 (chiave mancante) → la chiave non passa mai dalla chat né dai file.
  In una sessione cloud si salva col modulo sicuro (`request_credential`: host
  `generativelanguage.googleapis.com`, intestazione `x-goog-api-key`, nessun prefisso).
  L'app del telefono può non riuscire a mostrare il modulo («Non è possibile consentire questa richiesta qui»):
  allora non riproporlo. Nelle impostazioni dell'ambiente l'app può rifiutare l'intestazione `x-goog-api-key`,
  e con un'altra intestazione Google non legge la chiave: in quel caso, senza far riprovare, si usa una
  variabile dell'ambiente `KeyGemini` (o `GEMINI_API_KEY`), che lo script legge, e si permette il sito
  `generativelanguage.googleapis.com`. Dillo: la variabile è scritta in chiaro nelle impostazioni.
  Sul computer la persona imposta da sé `GEMINI_API_KEY`. Se la chiave non c'è ancora o la persona
  non vuole, dillo in una riga (senza Gemini si perdono slide e codice) e vai al passo 4.

## 3. Lettura con Gemini (strada principale)

```bash
python3 <skill>/scripts/leggi_video.py "LINK" --durata MM:SS
```

Lo script legge il video a pezzi da 30 minuti (audio + un'immagine al secondo), scrive
`trascrizione.md` (parlato in lingua originale, minuto per minuto, più righe `[SCHERMO]` con slide e
codice copiati alla lettera) e poi `scheda.md` in italiano, col formato di `references/formato-scheda.md`.

- **Durata**: passala sempre con `--durata` (si vede nella pagina del video, nei risultati di
  ricerca, o la dice la persona). Senza, lo script la cerca su YouTube, ma dai server cloud YouTube
  spesso risponde 429 (prova del 21/12). Con la durata non chiede mai pezzi oltre la fine, e un
  errore 400 non viene scambiato per «video finito». Senza, capisce la fine da `[FINE VIDEO]` o da
  un 400, e lo scrive nelle note. Le note (riserva, fine incerta, pezzi tagliati) finiscono anche
  nella scheda e si stampano alla fine.
- **Tetto**: al massimo 14 richieste e 8 pezzi (4 ore di video) per avvio. Sulla quota al minuto
  aspetta; sulla quota del giorno o se Google resta sovraccarico (errore 5xx) passa al modello di
  riserva (gemini-3.8-flash, con un suo limite del giorno) e poi si ferma. Salva dopo ogni pezzo:
  rilanciare lo stesso comando riprende (il tetto dei pezzi vale per ogni avvio). I pezzi letti con
  la riserva sono segnati nelle note.
- **Cambio di strada sullo stesso video**: Gemini sopra una lettura dalla trascrizione pubblica la
  sposta in `trascrizione-pubblica.md` e `scheda-pubblica.md` e rilegge da capo. Una trascrizione
  pubblica sopra una lettura Gemini (anche a metà) non la tocca: va in `trascrizione-pubblica.md`;
  la scheda allora la scrivi tu dalle due insieme. La scheda vecchia resta se Google risponde vuoto.
- **Limite del giorno**: sul piano gratuito circa 20 richieste al giorno per modello (stima di siti
  esterni del 19/12: il numero vero è nella pagina dei limiti di AI Studio), azzerate alle 9 italiane.
  Contano anche le richieste fallite (400, 503): per questo un 503 si riprova una volta sola, e prima
  di rilanciare dopo un errore conta quante ne restano. Un video di 30 minuti costa 2 richieste
  (lettura + scheda), uno di un'ora 3.
- **Solo livello Flash** (la persona, 21/12): oggi Elio (gemini-helium, che Google indica come
  successore dei vecchi Flash) col pensiero basso, e 3.8 Flash di riserva. Mai il livello Pro (oggi
  Neon e Carbon): pensa troppo e finisce subito le richieste. Mai un Lite (il modello leggero di
  quando la quota finisce): lavora male su immagini, trascrizioni audio e traduzioni. Lo script li
  esclude da solo; quota finita su tutti e due = ci si ferma e lo si dice.
- Uscite: 0 fatto · 1 comando sbagliato (leggi il messaggio, correggi, rilancia) · 2 chiave · 3 tetto o quota finiti: di' alla persona fin dove è arrivato e che si
  riprende domani dopo le 9 · 4 errore: leggi il messaggio. Se dice «sovraccarico», rilancia una volta dopo 5 minuti (riprende
  da dove si è fermato). Se lo stesso errore torna, non dare la colpa a Google a occhio: lancia
  `--diagnosi --da <punto dove si è fermato> --durata MM:SS` (4 richieste piccole, mai oltre la fine, che contano nel limite del giorno) e decidi dai risultati.
  Solo il testo semplice fallisce anche lui → è davvero Google. Il pezzo piccolo va e il grande no →
  pezzi più corti (`--minuti-pezzo 10`). Il motore nuovo va e il classico no → dillo: va cambiato lo
  script. Dopo 2 tentativi falliti passa al passo 4 e dillo.
- Un video lungo richiede minuti: lancialo in background e intanto rispondi.
- Se Google cambia i nomi dei modelli (errore «non disponibile»), cerca i successori dello stesso
  livello Flash (pagina dei modelli e note di rilascio di oggi), mai Pro né Lite, e passali con
  `--modelli nome1,nome2`.
- Sul piano gratuito Google usa ciò che riceve per migliorare i suoi prodotti: qui riceve solo il link
  di un video pubblico e le istruzioni, niente dati della persona.

## 4. Senza Gemini: trascrizione pubblica (solo parlato)

Non scaricare da YouTube dal contenitore: YouTube lo blocca come robot, e i programmi che lo aggirano
vengono rifiutati dai controlli dei permessi. Invece:

1. Ricerca web con il titolo (lo dà `https://www.youtube.com/oembed?format=json&url=LINK`) più
   «transcript»: diversi siti pubblicano le trascrizioni dei video famosi. Leggi la pagina e salva il testo
   in un file nello scratchpad.
2. `python3 <skill>/scripts/leggi_video.py "LINK" --da-trascrizione FILE --fonte "indirizzo della pagina"`
   (aggiungi `--nota "..."` per ciò che va ricordato, per esempio «i minuti dopo 24:17 sono approssimativi»).
3. Scrivi tu `scheda.md` col formato di `references/formato-scheda.md`. Mentre scrivi, controlla ogni numero
   e ogni passo pratico nella trascrizione: qui il controllo del passo 5 lo fai già scrivendo.

Di' chiaramente alla persona che hai letto solo il parlato: slide, codice e demo non sono stati visti.
Se non trovi nessuna trascrizione, dillo e proponi Gemini.

## 5. Controlla la scheda (sempre, dopo una lettura nuova)

La scheda di Gemini la scrive un altro modello, ma ciò che dici alla persona è responsabilità tua.
Leggi `scheda.md` intera, poi verifica con grep in `trascrizione.md` tre punti: un numero, un passo pratico,
un'idea chiave. Correggi ciò che è sbagliato. Guarda le `note` di `fonte.json` (pezzi chiusi male, lettura
tagliata, parlato tradotto perché Google blocca la copia alla lettera) e riportale se contano.

Poi fai in modo che la lettura resti: in una sessione cloud il contenitore si cancella, quindi fai commit
sul ramo di lavoro e manda su GitHub. Prima guarda se il repository è pubblico
(`gh api repos/PROPRIETARIO/NOME --jq .private`; se non riesci a saperlo, trattalo come pubblico):
- privato → `studi-video/<id>/` intero e `studi-video/INDICE.md`;
- pubblico → solo `scheda.md`, `fonte.json` e `INDICE.md`. La trascrizione e gli approfondimenti sono
  testo e immagini di altri: pubblicarli interi non va bene. Mettili in `.gitignore` e di' alla persona
  che nelle chat future resterà la scheda, e i dettagli si recuperano con lo zoom (`--chiedi`).

## 6. Rispondi a ciò che la persona vuole

Leggi `references/usi.md` e segui la parte giusta: domande, «prendi il meglio», studio, lezione,
idee per il kit, riassunto o traduzione. Cita sempre il minuto come link (`https://youtu.be/ID?t=SECONDI`).

Se arriva solo il link senza richiesta: dai «In breve» e l'elenco dei capitoli, poi chiedi cosa vuole
farne (domande, il meglio, una lezione, idee per il kit).

Se ti serve vedere un momento preciso che la lettura non descrive bene, fai lo zoom su pochi minuti:
`python3 <skill>/scripts/leggi_video.py "LINK" --chiedi "domanda" --da 12:00 --a 13:30`.
