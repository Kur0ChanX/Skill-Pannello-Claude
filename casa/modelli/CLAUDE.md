# <PROGETTO> <ICONA> · regole del progetto
@docs/kit-progetto/REGOLE.md

Sopra il kit (uguale in tutti i progetti, versione in `docs/kit-progetto/VERSIONE`); qui solo il progetto, che nei dettagli vince. Tetto: ~1.000 token (lo controllano `tools/fai-kit.py` e l'hook `kit-check.py`).
- Repo `<REPO>`, ramo unico **`<RAMO>`** (`.claude/ramo-di-lavoro.txt`). Titoli `<segno> <ICONA> <Nome> <numero> · <cosa fa>` (es. «🟢 <ICONA> Principale 12 · scegli fornitore»; catene in `docs/CHI-FA-COSA.md`; REGOLE.md «Titoli»). Altri progetti di Mario: <ALTRI> (progetto indipendente: «nessuno», e non nominarli mai).
- Il resto quando serve: skill del kit (`consegne` 🔒, `chat-parallela`, `cambio-account` 🔒, `pr`, `nuova-regola`, `ricerca-aggiornata`); regole per zona in `.claude/rules/` (con `paths:`): se lavoro in una zona solo con Bash, prima le leggo. Servizi esterni: prima le guide giuste in `docs/` (`GUIDA-*.md` o `GUIDE-GIUSTE.md`).

## App con prove (togli la sezione se il progetto non ha codice con prove automatiche)
- Anteprima: <INDIRIZZO-ANTEPRIMA>. Dispositivi delle prove: quelli di `playwright.config.js`. Regole dell'app (offline, «salvato» solo con la conferma del server, scatola nera degli errori) in `.claude/rules/progetto.md`.

## Compact instructions
Se il contesto viene compresso, conserva: l'ultimo messaggio di Mario parola per parola; le domande aperte; i file toccati con i percorsi; le decisioni con il motivo; il punto esatto del lavoro e il prossimo passo.

---
# <PROGETTO>
Cosa fa il progetto, dove sono codice, decisioni e stato (le scrive la sessione del progetto con Mario; le regole del prodotto in `.claude/rules/progetto.md`).
