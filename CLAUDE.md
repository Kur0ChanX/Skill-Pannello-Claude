# Progetto Finto 🧪 · regole del progetto
@docs/kit-progetto/REGOLE.md
Se `docs/kit-progetto/REGOLE.md` manca (chat dei Projects o con più progetti): `python3 -I .claude/kit/guscio.py SessionStart </dev/null` dalla cartella di questo progetto, poi leggila.

Sopra il kit (uguale in tutti i progetti, versione in `docs/kit-progetto/VERSIONE`); qui solo il progetto, che nei dettagli vince. Tetto: ~1.000 token (lo controlla l'hook `kit-check.py`).
- Repo `finto-owner/finto-repo`, ramo unico **`claude/ramo-finto`** (`.claude/ramo-di-lavoro.txt`). Titoli `🧪 <colore> <Nome> r<N> · <cosa fa>` (es. «🧪 🟢 Main r12 · scegli fornitore», con la sigla del progetto davanti a «Main»; catene in `docs/CHI-FA-COSA.md`; REGOLE.md «Titoli»). Altri progetti di Mario: Altro Finto 🧱 (progetto indipendente: «nessuno», e non nominarli mai).
- Il resto quando serve: skill del kit (`compattazione` 🔒, `chat-parallela`, `cambio-account` 🔒, `pr`, `nuova-regola`, `ricerca-aggiornata`); regole per zona in `.claude/rules/` (con `paths:`): se lavoro in una zona solo con Bash, prima le leggo. Servizi esterni: prima le guide giuste in `docs/` (`GUIDA-*.md` o `GUIDE-GIUSTE.md`).

## App con prove (togli la sezione se il progetto non ha codice con prove automatiche)
- Anteprima: anteprima.finta.example. Dispositivi delle prove: quelli di `playwright.config.js`. Regole dell'app (offline, «salvato» solo con la conferma del server, scatola nera degli errori) in `.claude/rules/progetto.md`.

## Compact instructions
Se il contesto viene compresso, conserva: l'ultimo messaggio di Mario parola per parola; le domande aperte; i file toccati con i percorsi; le decisioni con il motivo; il punto esatto del lavoro e il prossimo passo.

---
# Progetto Finto
Cosa fa il progetto, dove sono codice, decisioni e stato (le scrive la sessione del progetto con Mario; le regole del prodotto in `.claude/rules/progetto.md`).

## Chat di prova
Questo è un progetto finto: al primo messaggio di Mario leggi `PROVA.md` e fai solo quello.
