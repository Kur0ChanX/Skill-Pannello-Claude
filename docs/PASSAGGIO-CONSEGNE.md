# Passaggio di consegne

**Già deciso da Mario (non richiedere)**: nome «Mod Claude 🧩»; riga di Sforzo DENTRO la risposta (scelta 1); pubblicare Sforzo su `main` dopo un giorno di uso vero (scelta 2, sveglia 13/12 19:00).
**Da non rifare**: prove con «grazie» mandato mentre lavoro o con una foto (E2); testo dopo il pezzo «engine» di chiusura (si perde); Sonnet per un messaggio solo (costa ~12× Opus con la cache).
**Cosa preme a Mario adesso**: la risposta alla domanda «migliorie Sforzo» (1 Haiku chat corte · 2 parole tue + impara · 3 conto · 4 tutte · 5 niente).

Sessione attuale: #2 (dopo la #1 `session_01Rwcxc3w2Hsr9vrpEBTWedH`, chiusa alla soglia 12/12 09:36; la apre la #1 con `create_session` (catena 1 di 8)).

## Stato (12/12 09:36 ora italiana)
- Ramo comune = origin (verifica: `git rev-parse HEAD` = `origin/claude/laughing-dirac-w3iiea`). Nessun giro in corso. Nessuna PR aperta. Scorte NON unite: scorta-principale-20261212-01Rwcxc3w2Hs/claude/laughing-dirac-w3iiea.

## Riferimenti
- Lavoro intero, parole di Mario, conti dei prezzi (verificati 12/12): `docs/lavori-in-corso/C1-sforzo-e-kit.md`. Mod viva: `~/.claude/dev-mods/2421403c-138f-5dde-9126-8887b041d2ae/sforzo/` (= `sforzo/` del repo, v0.4.2). Foto: `archivio/C1/`.

## Sessione appena chiusa
- Kit 76 installato; mod Sforzo v0.3.0→v0.4.2: riga «🧠 Sforzo» dentro la risposta (vista sul telefono, foto 09:15), protezioni col kit, regola a Claude via `prompt.compose`. 17 prove su 17, validate e tsc puliti. Errori E1-E4 in `docs/ERRORI.md`.

## Strade provate e scartate (perché; così la prossima non le rifà)
- Riga sopra la casella (AbovePrompt): dal telefono non si vede. Nota sotto la risposta (turn.complete): il telefono non la mostra. Pezzo di testo dopo la chiusura del blocco: perso.

## Prossimi passi
1. Rifai la sveglia (`send_later`) 13/12 19:00 Europe/Rome «Sforzo: pubblicare su main» (testo nel file del lavoro) e cancella la vecchia `trig_01FfdV76BFWFR4reCxiKxpeY`.
2. Alla risposta di Mario sulle migliorie: piano corto nel file del lavoro, poi codice + prove (`claude plugin test`, `tsc -p`, `validate`) nella mod viva e nel repo.
3. E4 bis: una riga «🧠 Sforzo» falsa l'ho scritta io (09:19) anche con la regola: verifica che la sezione `sforzo:riga` di `prompt.compose` arrivi davvero; se no, difesa più forte (filtro delle righe scritte dal modello).

## Ultimo messaggio di Mario
> Mi torna utile se mi cambia il motore solo però verso il basso, ad esempio in Sonnet, oppure se rispondo, cosa ne so, grazie, ok, mi va in Haiku se mi fa domande molto semplici, perché a volte non per forza richiede sempre la rilettura di tutta la chat. E poi il programma lo sponsorizzano questo come che cambia anche il motore, quindi se l'hanno fatto cambiare anche il motore ci sarà un beneficio. Non penso che l'abbiano fatto contando che rilegge tutto ed c'è un esubero di token, se no non avrebbe senso la nascita di questa skill.

Risposta data: tabella dei costi (Haiku conviene solo sotto ~80k, Sonnet mai per un messaggio solo) e domanda «migliorie» 1-5.

Controllo Da fare: 0 voci aggiunte (tutte le richieste hanno esito in C1 o nella domanda aperta).

## Motore e impegno

## Numeri liberi
Prossimo E libero: E10.

## Motore e forza di pensiero
Motore: **claude-opus-5-5** (Opus 5.5) · impegno **Extra** (`xhigh`, dal registro della sessione): la sessione nuova nasce con questi (C474, `create_session` con `model` ed `effort`), mai chiesti a Mario (E277).

## Messaggi di Mario di questa sessione
Scritti dallo script (C469): dopo «→» cosa ne è stato (C…, file, commit o «risposta alla domanda N»).
- 2026-12-12 08:36 · Mod Claude 🧩 → nome del progetto nel kit (fatto, CLAUDE.md)
- 2026-12-12 08:48 · grazie → prova riga: arrivato in coda (E2)
- 2026-12-12 08:52 · riga sotto la risposta guarda che i modelli e pensiero sono questi → v0.3.0 riga sotto + nomi del selettore (fatto)
- 2026-12-12 08:54 · c'è alche ultracod e → risposta: la mod non tocca Ultracode
- 2026-12-12 08:55 · grazie → prova in coda (E2)
- 2026-12-12 09:01 · grazie → prova: nota non visibile sul telefono → domanda
- 2026-12-12 09:05 · 1 dentro la risposta → v0.4.0/0.4.1 riga dentro la risposta (fatto)
- 2026-12-12 09:10 · grazie → prova v0.4.0: riga persa → diagnosi
- 2026-12-12 09:12 · grazie → diagnosi: causa trovata → v0.4.1
- 2026-12-12 09:14 · grazie → con foto: niente riga (giusto)
- 2026-12-12 09:15 · Ecco la foto della riga → riga vista sul telefono (C1 fatta)
- 2026-12-12 09:16 · Spiegami come si comporta lui può solo scendere come potenza e poi il modore non… → spiegato; E4 corretto (v0.4.2)
- 2026-12-12 09:19 · 2 dopo un giorno di uso vero → C1 + sveglia 13/12 19:00
- 2026-12-12 09:33 · si può migliorare questa skill? → domanda migliorie (aperta)
- 2026-12-12 09:34 · Mi torna utile se mi cambia il motore solo però verso il basso, ad esempio in So… → conti dei prezzi + domanda migliorie 1-5 (aperta)

Ultimo, intero:
> Mi torna utile se mi cambia il motore solo però verso il basso, ad esempio in Sonnet, oppure se rispondo, cosa ne so, grazie, ok, mi va in Haiku se mi fa domande molto semplici, perché a volte non per forza richiede sempre la rilettura di tutta la chat. E poi il programma lo sponsorizzano questo come che cambia anche il motore, quindi se l'hanno fatto cambiare anche il motore ci sarà un beneficio. Non penso che l'abbiano fatto contando che rilegge tutto ed c'è un esubero di token, se no non avrebbe senso la nascita di questa skill.

