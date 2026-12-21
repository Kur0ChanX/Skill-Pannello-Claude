# Proposta: «Dati veri» e «Destinazione giusta» (C12, le 2 difese che restano)

Stato: bozza, ROSSA (2 righe in 2 skill che ci sono). Aspetta 2 domande, una alla volta, e il sì di Mario.
Da dove viene: `docs/lavori-in-corso/C12-preferenze.md` riga 43 (21/12 11:39: delle 4 difese dello studio esterno
2 sono già coperte, restano (a) e (b)). Scritta il 21/12/2026 alle 18:55 (ora di Roma, dal comando `date`).
Nessuna skill è cambiata: qui c'è solo il testo da aggiungere.

## (a) Dati di prova prima dei dati veri
Dove: `.claude/skills/nuova-funzione/SKILL.md`, tabella «1. Prima del codice». Riga nuova 30: dopo la riga 29
«Si è perso qualcosa?» (anche lei conta i dati) e prima di «Soluzione smart».

```markdown
| **Dati veri** (migrazioni, script che riscrivono o cancellano dati salvati) | Prima su emulatore o su una copia dei dati, mai prima sui veri. Copia dei dati fatta e PROVATA a rimettere (non provata = non c'è). Conti prima e dopo (quanti documenti, quanti campi pieni) scritti nel file del lavoro: diversi senza un perché → torno alla copia. Il passo sui veri: conferma come dice la skill `domande`. |
```

Perché «copia dei dati» e non «copia di sicurezza»: nel kit «copia di sicurezza» è già la scorta del lavoro su git
(hook `scorta.py`, `archivio/C19/T4/S4-S3/RAPPORTO.md:20`). Due cose diverse, due nomi diversi.

## (b) Account e progetto giusti prima di pubblicare
Dove: `.claude/skills/pr/SKILL.md`, sezione «## Quando si pubblica» (riga 31). Punto nuovo dopo la riga 35
(«Via di mezzo»), prima di «## Corsia urgenze».

```markdown
- **Destinazione giusta** (prima pubblicazione di un progetto; cambio di workflow, `.firebaserc`, `wrangler.toml` o segreti; ogni pubblicazione a mano): account e progetto li leggo nei file (`.firebaserc`, `wrangler.toml`, nomi dei segreti nel workflow), mai a memoria né da un'altra chat; devono essere quelli del cliente (`REGOLE.md` «Ogni progetto i suoi limiti»). Diversi o in dubbio → mi fermo e lo dico.
```

Da dire a Mario: dietro (b) non c'è nessun errore vero successo. È prevenzione.

## Doppioni e conflitti trovati (grep del 21/12 su `docs/kit-progetto`, `.claude/skills`, `docs/`, `.claude/hooks`, `tools`)
Parole cercate: emulatore, copia di sicurezza, backup, firebaserc, wrangler, progetto giusto, account giusto
(più: dati veri, migrazione, deploy, segreti, copie di riserva).
- Nessun risultato per «firebaserc», «wrangler», «backup», «progetto giusto», «account giusto» nelle regole e
  nelle skill. «emulatore» c'è solo nel file della coda C12 (riga 43). Il buco c'è davvero.
- Il principio di (b) c'è già, senza il come: `docs/kit-progetto/REGOLE.md:29` «Ogni progetto i suoi limiti» e
  `docs/PREFERENZE-CLAUDE.md:47` «Ogni progetto usa solo i suoi account…». La riga (b) li cita, non li ripete.
- La conferma prima di toccare i dati veri c'è già: `REGOLE.md:35`, `.claude/skills/domande/SKILL.md:31`
  («Conferma solo per cose rischiose o irreversibili (dati veri…)») e `:38` (🛑 decisiva), `PREFERENZE-CLAUDE.md:25`
  e `:33`. Per questo la riga (a) rimanda a `domande` e non riscrive la conferma.
- Vicino ad (a), senza doppione: `nuova-funzione/SKILL.md:20` «Fermati e pensa» (dati veri → piano scritto prima del
  codice, ma niente copia né conti) e `:19` «Motore giusto» (Fable se un errore guasta dati veri).
- L'emulatore nei progetti c'è già, ma solo per le prove: `.claude/hooks/guardia.py:51-52` riconosce
  `firebase emulators:exec` e `tools/test-regole-prove.py:56` usa `--project demo-rvc`. La riga (a) lo usa anche
  per le migrazioni; nessun conflitto.
- Vicino a (b), senza doppione: `pr/SKILL.md:29` (punto 9, «guardo il sito vero» DOPO l'unione) e
  `.claude/skills/unione-pr/SKILL.md:24` (controlla che la pubblicazione sia partita, non dove va).
- In `guardia.py` nessun controllo su `firebase deploy` o sulla destinazione (grep: solo le righe 51-52).

## Domande per Mario (una alla volta, prima (a))

**Domanda (a): dati di prova prima dei dati veri**
📌 Di cosa parliamo: quando cambio il modo in cui un'app salva i dati (es. sposto un campo in tutte le schede
già salvate), oggi nessuna regola mi obbliga a provarlo prima su una copia. Un errore lì guasta i dati di tutti.
1 · Riga nuova «Dati veri» nei controlli di ogni funzione: prima su una copia, copia dei dati provata a rimettere,
conti prima e dopo. 👍 Pro: un errore resta sulla copia; i conti dicono subito se manca qualcosa. 👎 Contro: ogni
cambio dei dati salvati costa più tempo (stima: qualche minuto a lavoro).
2 · Poche parole in più nella riga che c'è già «Fermati e pensa». 👍 Pro: kit più corto. 👎 Contro: la riga
diventa lunga e i tre passi si perdono.
3 · Niente: basta la conferma che ti chiedo già prima di toccare i dati veri. 👍 Pro: niente da leggere in più.
👎 Contro: il tuo sì non prova che la copia si rimette.
Consiglio: 1, perché è l'unico errore che una versione nuova non ripara: i dati persi non tornano.

**Domanda (b): account e progetto giusti prima di pubblicare**
📌 Di cosa parliamo: prima di pubblicare, controllo nei file del progetto su quale account va (Firebase,
Cloudflare, GitHub), invece di fidarmi della memoria. Oggi c'è solo il principio; un errore vero non c'è mai stato.
1 · Un punto nella skill delle pubblicazioni, solo in 3 momenti: prima pubblicazione, cambio dei file di
destinazione, pubblicazione a mano. 👍 Pro: costa la lettura di 2 file; ferma lo sbaglio più caro (l'app di un
cliente sul conto di un altro). 👎 Contro: una riga in più per un errore mai successo.
2 · Niente ora: lo aggiungo al primo errore vero. 👍 Pro: kit più leggero. 👎 Contro: quel primo errore può
pubblicare nel progetto sbagliato o consumare i limiti di un cliente.
Consiglio: 1, perché si legge solo quando si pubblica (non pesa sulle altre chat) e scatta solo in quei 3 momenti.
