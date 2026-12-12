# C1 · Mod Sforzo + kit Ynoy (12/12/2026)

## Già deciso
- Mod «Sforzo» v0.3.0 in `sforzo/` (copia viva in `~/.claude/dev-mods/<sessione>/sforzo/`): regole a parole, zero token; abbassa solo con segnali chiari, alza per lavori difficili, nessun segnale = livello della chat; mai «massimo» da sola; sotto-agenti mai toccati.
- Col kit (provato dal vivo in `scratchpad/prova-kit`): gli hook vedono sempre il livello della chat; il riassunto (Compattazione Ynoy) non passa dalla mod; dopo un Stop bloccato la correzione va a livello pieno. Difese: zona dal 2° preavviso di `.claude/riassunto.json` (270k), primo messaggio dopo il riassunto, consegne (parole, skill, `consegne.py`, `create_session`), Stop bloccato. 14 test verdi (`claude plugin test sforzo`).
- Errore mio corretto: «massima cura … genialità» non alzava; ora parole in più e test fisso.
- Kit 76 installato col sì di Mario; nome **Mod Claude 🧩**; ramo unico `claude/laughing-dirac-w3iiea`; negozio = `main` (il pannello Sessioni si aggiorna da `main`).
- v0.3.0 (Mario 12/12 08:48 «grazie» + foto: dal telefono la riga sopra la casella non si vede, E1): scelta 1 di Mario = **riga sotto la risposta** (`rigaSotto()` in turn.complete), solo quando la mod cambia o protegge il livello. Nomi come nel selettore «Impegno» dell'app (Mario 08:52 «guarda che i modelli e pensiero sono questi»): Basso, Medio, Alto, Extra, Max. 15 prove su 15 verdi, `claude plugin validate` passa.
- Ultracode (Mario 08:54 «c'è alche ultracod e»): la mod non lo tocca e non abbassa gli aiutanti. Nessun lavoro.
- 12/12 ~08:56 riassunto automatico (Compattazione Ynoy): la chat continua come «Principale r2», niente consegne.
- 08:58 foto di Mario (`archivio/C1/mario-2026-12-12-0858-telefono-riga-*.jpg`): nessuna riga. Causa provata dal registro: il «grazie» era in coda dentro il mio turno, la mod non l'ha visto come messaggio nuovo (E2). Ancora da sapere: se la riga sotto la risposta arriva al telefono.
- 09:01 prova valida (foto `archivio/C1/mario-2026-12-12-0901-telefono-riga-prova2.jpg`): la mod HA scritto la riga (registro 08:01:37 UTC, record `system`/`informational`: «🧠 Sforzo: Basso invece di Extra · solo un saluto o un grazie · poi Extra: correzione chiesta da un controllo»), ma il telefono non mostra quel tipo di riga. Strada possibile (dai tipi delle mod: «What leaves the outermost hook is what is shown and recorded»): la mod aggiunge un pezzo di testo in fondo alla mia risposta in `turn.step`, così fa parte del messaggio. Domanda a Mario: 1 dentro la risposta · 2 solo PC · 3 niente.

## Punto esatto e prossimo passo
1. Kit fatto (51 prove verdi, pushato).
2. Mario sceglie dove va la riga (1 dentro la risposta · 2 solo PC · 3 niente).
3. Poi chiedere «1 · Unisci tutto su main · 2 · Aspetto» (su `main` andrebbero kit + Sforzo in prova + README).
