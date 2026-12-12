# C1 · Mod Sforzo + kit Ynoy (12/12/2026)

## Già deciso
- Mod «Sforzo» v0.4.0 in `sforzo/` (copia viva in `~/.claude/dev-mods/<sessione>/sforzo/`): regole a parole, zero token; abbassa solo con segnali chiari, alza per lavori difficili, nessun segnale = livello della chat; mai «massimo» da sola; sotto-agenti mai toccati.
- Col kit (provato dal vivo in `scratchpad/prova-kit`): gli hook vedono sempre il livello della chat; il riassunto (Compattazione Ynoy) non passa dalla mod; dopo un Stop bloccato la correzione va a livello pieno. Difese: zona dal 2° preavviso di `.claude/riassunto.json` (270k), primo messaggio dopo il riassunto, consegne (parole, skill, `consegne.py`, `create_session`), Stop bloccato. 14 test verdi (`claude plugin test sforzo`).
- Errore mio corretto: «massima cura … genialità» non alzava; ora parole in più e test fisso.
- Kit 76 installato col sì di Mario; nome **Mod Claude 🧩**; ramo unico `claude/laughing-dirac-w3iiea`; negozio = `main` (il pannello Sessioni si aggiorna da `main`).
- v0.3.0 (Mario 12/12 08:48 «grazie» + foto: dal telefono la riga sopra la casella non si vede, E1): scelta 1 di Mario = **riga sotto la risposta** (`rigaSotto()` in turn.complete), solo quando la mod cambia o protegge il livello. Nomi come nel selettore «Impegno» dell'app (Mario 08:52 «guarda che i modelli e pensiero sono questi»): Basso, Medio, Alto, Extra, Max. 15 prove su 15 verdi, `claude plugin validate` passa.
- Ultracode (Mario 08:54 «c'è alche ultracod e»): la mod non lo tocca e non abbassa gli aiutanti. Nessun lavoro.
- 12/12 ~08:56 riassunto automatico (Compattazione Ynoy): la chat continua come «Principale r2», niente consegne.
- 08:58 foto di Mario (`archivio/C1/mario-2026-12-12-0858-telefono-riga-*.jpg`): nessuna riga. Causa provata dal registro: il «grazie» era in coda dentro il mio turno, la mod non l'ha visto come messaggio nuovo (E2). Ancora da sapere: se la riga sotto la risposta arriva al telefono.
- 09:01 prova valida (foto `archivio/C1/mario-2026-12-12-0901-telefono-riga-prova2.jpg`): la mod HA scritto la riga (registro 08:01:37 UTC, record `system`/`informational`: «🧠 Sforzo: Basso invece di Extra · solo un saluto o un grazie · poi Extra: correzione chiesta da un controllo»), ma il telefono non mostra quel tipo di riga. Strada possibile (dai tipi delle mod: «What leaves the outermost hook is what is shown and recorded»): la mod aggiunge un pezzo di testo in fondo alla mia risposta in `turn.step`, così fa parte del messaggio. Domanda a Mario: 1 dentro la risposta · 2 solo PC · 3 niente.
- Mario 12/12 ~09:05 «1 dentro la risposta»: v0.4.0, la mod aggiunge «_🧠 Sforzo: …_» in fondo all'ultima risposta del turno (pezzo di testo in `turn.step`, prima del pezzo `stop` con `end_turn`, una volta per turno); se il turno finisce senza testo resta la nota sotto. 16 prove su 16, validate e tsc puliti. Copia di prima: `scratchpad/register-0.3.0.tsx`.
- 09:09 primo «grazie» con v0.4.0: nessuna riga nel testo salvato. Messa una DIAGNOSI temporanea nella copia viva (`register.tsx`, righe «DIAGNOSI», scrive `scratchpad/sforzo-diagnosi.jsonl`; NON nel repo). 09:11 la diagnosi funziona: il flusso è engine, thinking…, text<n>, stop:<motivo>, engine (dopo lo stop c'è ancora un pezzo engine).
- 09:12 causa PROVATA dal registro: la mod mandava la riga (scritta=true) ma dopo il pezzo «engine» che chiude il blocco di testo, e il motore la perdeva. v0.4.1: i pezzi «engine» dopo il testo si tengono da parte e la riga entra prima di loro. Le prove non possono fingere i pezzi «engine» (il banco di prova li rifiuta): la conferma è solo dal vivo.

## Punto esatto e prossimo passo
1. Kit fatto (51 prove verdi, pushato).
2. Mario: «grazie» → v0.4.1 dal vivo: guardare il testo salvato della risposta (registro della chat) e la foto di Mario. Poi togliere la DIAGNOSI dalla copia viva (il repo è già senza).
3. Poi chiedere «1 · Unisci tutto su main · 2 · Aspetto» (su `main` andrebbero kit + Sforzo in prova + README).
