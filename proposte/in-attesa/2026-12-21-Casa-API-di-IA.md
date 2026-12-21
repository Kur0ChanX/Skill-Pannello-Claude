# Proposta dalla chat «leggi-video» (session_01WTjqUwTK9Kfkh6eEZynp9g, stesso repo, ramo claude/eager-fermi-ej46ed)

Stato: ROSSA (skill e forse `REGOLE.md`). Arrivata il 21/12 alle 15:43. Il sì va chiesto in questa chat.
Parole di Mario in quella chat (21/12, circa 15:45, riportate intere da lei): «Metti nel kit che quando devi mettere
un API ad esempio Gemini, ChatGPT, tante altre, mettile in modo generico, deve verificare se è cambiato qualcosa
attualmente e se vedi che un progetto ha senza consumare troppi token però nel funzionamento, ecco, non mentre fai la
regola. Se noti che è un progetto che stiamo lavorando ha una chiave Gemini eccetera, devi verificare se è ancora
funzionante e aggiornarla con le nuove dritte, ecco, Google o intelligenza artificiale in modo generico che sia.»

## Cosa è successo (21/12, in quella chat)
La skill leggi-video chiamava Gemini a memoria: 3 errori di fila. Un campo diventato obbligatorio («mime_type must be
set when media_processing is specified», 400); un canale nuovo (Interactions API) non conosciuto; un 503 dato al
sovraccarico di Google senza prova (poi provato a piccoli passi: anche il solo testo dava 503 in 1 s).

## La proposta (di quella chat)
1. `REGOLE.md` riga 84, in coda: «API di intelligenza artificiale (Gemini, ChatGPT, Claude e simili): prima di metterle
   o toccarle le novità di oggi; nei progetti con una chiave, il controllo che funzioni ancora (→ skill
   `ricerca-aggiornata` «API di IA»).»
2. Skill `ricerca-aggiornata`, sezione nuova «API di IA»:
   - metto o tocco un'API di IA: prima UNA ricerca (novità ufficiali del mese, pagina dei modelli, guida di
     migrazione, prezzi e limiti gratuiti); nomi dei modelli, indirizzi e campi dalla documentazione di oggi;
   - controllo di salute durante il lavoro (mai mentre scrivo regole, mai a ogni messaggio), se il progetto usa una
     chiave di IA, al primo lavoro che tocca quella parte e al massimo una volta ogni 7 giorni: (1) la chiave risponde?
     una chiamata gratuita che non genera niente, l'elenco dei modelli (Gemini: GET
     generativelanguage.googleapis.com/v1beta/models, provato il 21/12; Claude: GET /v1/models); (2) i modelli
     scritti nel codice sono ancora nell'elenco, non spenti né reindirizzati? (3) solo se 1 o 2 trova qualcosa:
     novità ufficiali e aggiornamento (correzione ovvia e sicura, come un modello spento → il successore indicato dal
     servizio: la faccio e la dico; il resto a Mario col perché); data dell'ultimo controllo in una riga del progetto;
     costo se va tutto bene: 1-2 richieste gratuite, nessuna ricerca;
   - errore che si ripete: mai la colpa al servizio a occhio; prove piccole una alla volta col tempo di risposta
     (solo testo → richiesta piccola → richiesta grande; canale vecchio e nuovo); fallisce anche il solo testo → è il
     servizio: forum ufficiali con la data di oggi, detto con le prove.
3. `ERRORI.md`: «Colpa data a Google (503) senza prova; campo nuovo obbligatorio non visto perché l'API era scritta a
   memoria. Difesa: skill `ricerca-aggiornata` «API di IA».»
- Gradino dopo, solo idea: avviso di `avvio-check.py` con una chiave di IA e l'ultimo controllo oltre 7 giorni.

## Cosa ne penso (Casa del Kit, 21/12)
- Niente riga nuova in `REGOLE.md`: la riga 84 manda già a `ricerca-aggiornata` per «servizi che cambiano», e le API
  di IA lo sono. `REGOLE.md` è vicino al tetto e Mario vuole un kit leggero (13:44, sulle versioni). Basta la sezione
  nella skill e, nella sua descrizione (sempre caricata), le parole «API di IA», così parte quando serve.
- La sezione è buona e costa poco: 1-2 richieste gratuite a settimana per progetto, con la chiave del progetto
  stesso (regola «Ogni progetto i suoi limiti»).
- `ERRORI.md` della casa ha 32 byte liberi: la riga entra solo spostando in `ERRORI-STORIA.md` una riga vecchia.
- ⚠️ Conflitto da decidere a parte con Mario: la chiave Gemini sta nella variabile d'ambiente `KeyGemini`, contro la
  regola «chiavi mai nelle variabili d'ambiente» (hook `chiave-ambiente.py`). Motivo: il modulo sicuro non si apre
  nell'app del telefono e il modulo delle impostazioni ha rifiutato l'intestazione `x-goog-api-key`. Da provare: il
  modulo sicuro aperto dal computer. Va deciso insieme a dove sta la skill leggi-video (domanda aperta in quella chat).
- Il ramo `claude/eager-fermi-ej46ed` NON si unisce finché Mario non sceglie dove sta leggi-video (lo chiede lei).

## Domanda per Mario (in fila)
- API-IA: 1 · sì, solo la sezione nella skill `ricerca-aggiornata` più la lezione negli errori (consiglio) ·
  2 · come la propone la chat leggi-video, anche con la riga in `REGOLE.md` · 3 · lascia com'è.

## Aggiunta (21/12 15:48, dalla stessa chat)
Parole di Mario, intere (~15:50, in quella chat): «Mi raccomando, non utilizzare mai la versione super leggera, quella
light, quella di quando finisci i token, perché fa veramente schifo. Serve solo per dare delle risposte brevi, non per
leggere foto, non per tradurre, perché si dimentica tantissime cose. Quindi meglio nessun lavoro che un lavoro fatto
male.»
Riga proposta per la stessa sezione: «Solo il modello migliore disponibile per il lavoro vero (leggere foto e video,
tradurre, studiare): mai un modello più debole come ripiego (Lite, Flash, Haiku, versioni vecchie, il modello di quando
la quota finisce), nemmeno se il migliore è finito o sovraccarico. Meglio fermarsi e dirlo che un lavoro fatto male.
Un modello leggero va bene solo per risposte brevi.»
Nota mia: con `ERRORI.md` riga 37 («il motore più leggero che basta») non c'è contrasto se la riga dice chiaro che per
foto, traduzioni e studio «basta» solo il migliore; da scrivere nella stessa riga 37 quando si applica. Fatto là:
leggi-video senza ripiego su gemini-3.8-flash (commit 996a6e7 del loro ramo).

## Seconda aggiunta (21/12 15:51, dalla stessa chat)
Fatto con fonte (forum ufficiale discuss.ai.google.dev, filo «Free tier… AI Studio Usage shows No data available»,
26/11/2026): sul piano gratuito di Gemini anche le richieste fallite (400, 503) contano nel limite del giorno; il limite
di gemini-helium è circa 20 al giorno (stima di due siti del 19/12; Google rimanda ad AI Studio). Lo script ripeteva ogni
503 quattro volte e ha bruciato ~15 richieste su 20 (corretto là, commit 089c56f).
Riga proposta: «Errori e limiti gratuiti: prima di riprovare guardo se le richieste fallite contano nel limite del
giorno (su Gemini sì). Se contano: un solo nuovo tentativo, e diagnosi con poche richieste.»

## Correzione di Mario (21/12 ~15:55, in questa chat) · SOSTITUISCE la «Riga proposta» della prima aggiunta
Parole intere: «No, perché non mettere quella frase ehm, meglio nessun lavoro che un lavoro fatto male con i modelli
leggeri perché può essere interpretato diversamente. Metti che non è con Gemini la versione light, quella quando finisci
i token, di non utilizzarla per lavori importanti, quindi lettura delle foto, trascrizioni audio e quant'altro, perché
lavora male. Solo però il motore è quello quando finisci i token, la versione light, prima si chiamava light, adesso non
lo so.»
Riga nuova: «Gemini: il modello leggero che il servizio usa quando la quota del modello migliore è finita (prima si
chiamava «Lite»; il nome di oggi dalla documentazione) mai per lavori importanti: lettura di foto, trascrizioni audio,
traduzioni e simili. Per quei lavori, quota finita = ci si ferma e lo si dice.» Niente frase generale sui modelli leggeri.
Da fare quando si applica: il nome di oggi del modello leggero di Gemini, con fonte e data (skill ricerca-aggiornata).

## Terza aggiunta (21/12 15:54, dalla stessa chat, girata su richiesta di Mario) · SOSTITUISCE la «Riga nuova» della correzione
Parole intere di Mario (~16:05, in quella chat): «Ecco, io non vorrei utilizzare il Pro perché finisce subito le
richieste, il vecchio Pro. Vorrei utilizzare il vecchio Flash, quindi l'equivalente, e non voglio utilizzare la versione
Lite, perché se utilizziamo la versione equivalente al Pro facciamo due ricerche, due o tre letture di foto, 2
trascrizioni e finisce tutto, perché pensa più del dovuto. Il Flash va bene, il Lite no, non ce la fa.»
Fonte citata da quella chat (21/12): guida ufficiale di migrazione di Google (repo google-gemini/gemini-skills,
references/migration.md, tabella «Deprecated Models»): sostituti di 2.5/3.5/3.7-flash → gemini-helium; di 2.5-pro →
gemini-4-neon o gemini-4-carbon (limite 0 sul piano gratuito).
Riga proposta: «Gemini nei progetti: solo il livello Flash (oggi Elio, gemini-helium; riserva 3.8 Flash), col pensiero
basso. Mai il livello Pro (oggi Neon e Carbon): pensa più del dovuto e finisce subito le richieste. Mai il Lite (il
modello leggero di quando la quota finisce): lavora male su foto, trascrizioni audio e traduzioni. I nomi cambiano: il
livello giusto si legge ogni volta nella guida di migrazione e nella pagina dei modelli.»
Fatto là: commit 074128a (torna la riserva 3.8 Flash, esclusi i nomi con «lite») e 443053e (esclusi anche pro, neon, carbon).
