---
name: ricerca-aggiornata
description: "Usala all'inizio di ogni lavoro nuovo su Claude stesso (hook, skill, regole, pagine, plugin: novità e guide di oggi) e prima di parlare a memoria di cose che cambiano: prodotti, prezzi, versioni, API di IA."
---

# Ricerca aggiornata

Mai a memoria su cose che cambiano: la memoria di Claude ha una data, i servizi no.

## Lavori su Claude
Quando: all'inizio di un lavoro nuovo che tocca Claude stesso (regole, hook, skill, impostazioni, plugin, pagine, connettori, API, modo di lavorare delle chat), o quando una sua funzione non fa ciò che mi aspetto. Una volta per lavoro; mai per una correzione piccola.
**Una cerca per tutte** (Mario 27/12): Claude cambia ogni settimana; ogni lunedì la Casa del Kit legge tutto ciò che è uscito e dà un voto a ciò che ci riguarda. Le altre chat partono da quella lista.
1. `python3 -I tools/novita-claude.py <2-4 parole in inglese>` (es. `stop hook timeout`; parole generiche, mai nomi del progetto): i voti già dati, ciò che è uscito dopo l'ultimo giro, i pezzi giusti delle guide di oggi. Tema mai valutato: guarda da solo gli ultimi 45 giorni. Poco o niente: altre parole, `--tutto`, `--giorni 120`.
2. Apro la sezione ufficiale che parla del lavoro e la leggo intera (l'indirizzo con `.md` prima del `#` dà il solo testo): mai fermarsi al titolo.
3. Mi chiedo: Claude adesso lo fa già da solo? Allora tolgo il nostro pezzo invece di aggiungerne uno. C'è una strada nuova più semplice? La guida dice il contrario di una nostra regola?
4. Nel file del lavoro: cosa ho letto, con data e versione. A Mario, nel parere, una riga: cosa c'è di nuovo e se conviene. Una funzione nuova che cambia il suo modo di lavorare la propongo, non la accendo.
5. Appena uscita: prima si prova nella Casa del Kit o in una chat di prova, poi nei progetti (una funzione dei controlli è uscita il 18/12/2026 ed è stata tolta il 21/12). Un progetto ne trova una utile che nella lista manca: la manda alla Casa del Kit (skill `chat-parallela` «Proposta per il kit»).
- Le frasi pronte delle pagine «Prompting Claude …» valgono per chi usa l'API (lo dicono loro): nel kit non si copiano, servono a capire come si comporta il modello di oggi.

### Il giro del lunedì (solo Casa del Kit)
Lo ricorda l'avvio, con la pagella. `python3 -I tools/novita-claude.py --giro`: novità, versioni, sezioni cambiate delle guide, articoli sui metodi, tutto dall'ultimo giro. Apro ciò che ci riguarda e guardo nel kit i punti che tocca; una riga col voto e il perché in `docs/novita-claude.md`; poi `--segna`, commit e push: la lista vale subito in tutti i progetti. A Mario una riga: quante, e la più utile. Le «da provare» gliele propongo una alla volta.

## Quale strumento
1. **Manuali di librerie, framework, SDK, CLI** → Context7 (MCP `context7`): prima `resolve-library-id`, poi `query-docs`. Risponde «Monthly quota exceeded» (senza chiave la quota del mese finisce: 14/12): niente secondo tentativo, Parallel Search sul sito ufficiale della documentazione, e lo dico.
2. **Tutto il resto** (hardware, prodotti, prezzi, limiti, servizi, notizie, confronti) → Parallel Search: il connettore dell'account («Parallel_Search», strumenti `mcp__<codice>__web_search` e `…__web_fetch`, da caricare con ToolSearch «parallel web_search»). Se manca: WebSearch e una riga a Mario («aggiungi il connettore Parallel: `docs/kit-progetto/CAMBIO-ACCOUNT.md` passo 2»).
   - `web_search`: un `objective` preciso e 2-3 `search_queries` corte nella stessa chiamata; più obiettivi indipendenti = più chiamate insieme. Gli estratti di solito bastano.
   - `web_fetch`: solo per parole esatte o una pagina intera; più indirizzi con lo stesso obiettivo in una chiamata; `full_content` solo se serve davvero (costa molti token).
   - Lo stesso `session_id` (un codice a caso, es. un UUID) per tutte le chiamate della conversazione: serve ai limiti gratuiti.
3. **Parallel non risponde o limite raggiunto** → raggruppo le domande e riprovo una volta; poi WebSearch (`mode` «standard»; «extended» solo se il risultato è scarso o vecchio).
4. **Ricerca lunga con un aiutante** (Mario 20/12): `analista` col `model` e l'`effort` della chat (di norma Opus o Fable al massimo), oppure `fork`; mai `cercatore` né Sonnet o Haiku: lo ferma l'hook `aiutanti.py`.

## Fonti
- Prima le fonti ufficiali (documentazione, blog o pagina prezzi del servizio), con la data della pagina. Due fonti in disaccordo: lo dico.
- Nella ricerca il mese e l'anno di oggi (es. «limiti gratuiti Firestore novembre 2026») e le uscite recenti (modelli nuovi, ultime versioni): un risultato vecchio non basta.
- A Mario: il link da aprire intero e cliccabile (mai in un riquadro di codice; un link da copiare sì, in un riquadro), la data dei dati e cosa dice in una riga. Quello che è stima lo chiamo stima.

## API di IA (Gemini, ChatGPT, Claude e simili)
- Metto o tocco un'API di IA: prima UNA ricerca (novità ufficiali del mese, pagina dei modelli, guida di migrazione, prezzi e limiti gratuiti). Nomi dei modelli, indirizzi e campi dalla documentazione di oggi, mai a memoria.
- Controllo di salute, se il progetto usa una chiave di IA: al primo lavoro che tocca quella parte e al massimo una volta ogni 7 giorni, mai mentre scrivo regole né a ogni messaggio. (1) La chiave risponde? Una chiamata gratuita che non genera niente: l'elenco dei modelli (Gemini: `GET generativelanguage.googleapis.com/v1beta/models`; Claude: `GET /v1/models`). (2) I modelli scritti nel codice sono ancora nell'elenco, non spenti né reindirizzati? (3) Solo se 1 o 2 trova qualcosa: novità ufficiali e aggiornamento; la correzione ovvia e sicura (modello spento → il successore indicato dal servizio) la faccio e la dico, il resto a Mario col perché. La data dell'ultimo controllo in una riga del progetto. Se va tutto bene costa 1-2 richieste gratuite, nessuna ricerca.
- Errore che si ripete: mai la colpa al servizio a occhio. Prove piccole, una alla volta, col tempo di risposta: solo testo → richiesta piccola → richiesta grande; canale vecchio e nuovo. Fallisce anche il solo testo → è il servizio: forum ufficiali con la data di oggi, detto con le prove.
- Gemini nei progetti (Mario 21/12): solo il livello di mezzo (si chiamava Flash; a dicembre 2026 è Gemini Helium), col pensiero basso scritto nella chiamata: di serie oggi è alto. Mai il livello alto (si chiamava Pro; oggi Carbon e Neon: pensa più del dovuto e finisce subito le richieste) né il Lite (il modello leggero di quando la quota finisce: lavora male su foto, trascrizioni audio e traduzioni; per quei lavori, quota finita = mi fermo e lo dico). I nomi cambiano: il nome di oggi di ogni livello lo leggo ogni volta nella guida di migrazione e nella pagina dei modelli, e nel progetto lo scrivo con fonte e data. Un nome ritirato può passare al Lite senza nessun errore (`gemini-2.5-flash`, dal 01/12/2026): nel controllo di salute confronto il nome scritto nell'app con la pagina «Deprecations».

## Privacy
- Le domande escono verso un servizio esterno: mai nomi di ospiti, colleghi o clienti, chiavi, password, indirizzi interni o dati veri del progetto. Domande generiche («limiti gratuiti Firestore 2026»), mai dati.

## Costo e rischio
- Context7: gratis con una quota al mese; finita, risponde «Monthly quota exceeded» fino al mese dopo (una chiave gratuita alza la quota: si salva solo col modulo sicuro, mai nel repo). Parallel Search senza chiave: gratis, con limiti di uso più bassi; una chiave (account Parallel) serve solo per limiti alti e non va mai nel repo.
