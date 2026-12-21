# Usare la lettura di un video

Parti sempre da `scheda.md`. Se non basta, cerca con grep in `trascrizione.md` le parole della domanda
e leggi solo quelle righe con un po' di contesto: la trascrizione intera costa molti token e di solito non serve.
Riguardare il video costa una richiesta Gemini: fallo solo con lo zoom (`--chiedi`), su pochi minuti.

Ogni volta che citi il video, metti il minuto come link: `[12:30](https://youtu.be/ID?t=750)`.
Tieni separati «il video dice» e «il mio parere». Prezzi, versioni, limiti e stato «beta» cambiano:
prima di usarli per una decisione, verificali con una ricerca web e scrivi data e fonte. Vale la fonte
ufficiale (listino o documentazione di chi vende il prodotto); blog e articoli solo se quella non c'è, e dillo.

## Domande sul video
- Risposta corta, in italiano semplice, col minuto.
- Se la lettura non ha la risposta, dillo. Se la risposta si vede ma non si sente (codice piccolo,
  uno schema, una demo), fai lo zoom su quel momento:
  `python3 <skill>/scripts/leggi_video.py LINK --chiedi "domanda" --da 12:00 --a 13:30`.
  La risposta resta in `approfondimenti.md`, così la prossima volta c'è già.
- Lettura senza immagini (trascrizione pubblica)? Se la domanda riguarda ciò che si vede, dillo e
  proponi la lettura con Gemini.

## «Prendi il meglio» / «cosa mi serve»
- Da 3 a 7 punti che servono davvero alla persona e ai suoi progetti. Per ognuno: cosa, perché le serve,
  come usarlo subito (un passo pratico), minuto.
- Adatta il passo pratico a come lavora la persona (per esempio dal telefono: cosa si può fare lì e dove si tocca).
  Se il video non lo dice, cercalo nella documentazione ufficiale e scrivi che viene da lì, non dal video.
- Lascia fuori pubblicità, cose già note e cose che non userà. Dì cosa hai lasciato fuori in una riga.

## «Studialo» / «spiegamelo»
- A strati: il senso in 5 righe, poi capitolo per capitolo, poi i dettagli se li chiede.
- Termini tecnici spiegati la prima volta, con un esempio semplice.
- Alla fine proponi il ripasso con le «Domande per ripassare» della scheda, una alla volta.

## Lezione (solo se la chiede)
- È un lavoro separato dalla scheda: pagina con capitoli, parole difficili, quiz e fonti, più l'audio letto.
- Prima di registrare un audio lungo manda 2-3 campioni da 30 secondi con voci diverse e fai scegliere
  la persona: Claude non può ascoltare l'audio, quindi non sa se una voce suona bene.
- Salva i file in `studi-video/<id>/lezione/`.

## Idee per il kit (regole, skill, controlli automatici)
- Leggi le regole attuali: `docs/kit-progetto/REGOLE.md` e i nomi in `.claude/skills/` e `.claude/hooks/`
  del progetto. Se il kit non è installato, leggile con lo script ufficiale del kit (`scarica-kit.py --leggi`).
- Per ogni idea chiave del video cerca se il kit ce l'ha già. Poi una tabella stretta:
  | Idea dal video (minuto) | Nel kit oggi | Proposta |
- Solo proposte: il kit non si cambia da qui. Mostrale alla persona; con il suo sì segui il canale
  scritto nel kit stesso (`docs/kit-progetto/PROPOSTE.md`).
- Per ogni proposta: quanto costa (token, complessità) e cosa rischia. Distingui ciò che vale per tutti
  i progetti da ciò che vale solo per questo.

## Riassunto, traduzione, confronto
- Riassunto: dalla scheda. Traduzione completa: dalla trascrizione, a pezzi, senza saltare righe.
- Più video: confronta le schede in una tabella (punti comuni, differenze, chi dice cosa).
