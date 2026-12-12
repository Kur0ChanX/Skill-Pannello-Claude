# Mod Claude 🧩 · regole del progetto
@docs/kit-progetto/REGOLE.md

Sopra il kit (uguale in tutti i progetti, versione in `docs/kit-progetto/VERSIONE`); qui solo il progetto, che nei dettagli vince. Tetto: ~1.000 token (lo controllano `tools/fai-kit.py` e l'hook `kit-check.py`).
- Repo `Kur0ChanX/Skill-Pannello-Claude`, ramo unico **`claude/laughing-dirac-w3iiea`** (`.claude/ramo-di-lavoro.txt`). Titoli `<segno> 🧩 <Nome> <numero> · <cosa fa>` (es. «🟢 🧩 Principale 12 · scegli fornitore»; catene in `docs/CHI-FA-COSA.md`; REGOLE.md «Titoli»). Altri progetti di Mario: RVC 🛎️, Jona Ordini 👨🏻‍🍳, SPA Sensorial 🫒, EdilCannas 🏗️, Guida Disneyland 🏰, Pronti in Tavola 🍝.
- Il resto quando serve: skill del kit (`consegne` 🔒, `chat-parallela`, `cambio-account` 🔒, `pr`, `nuova-regola`, `ricerca-aggiornata`); regole per zona in `.claude/rules/` (con `paths:`): se lavoro in una zona solo con Bash, prima le leggo. Servizi esterni: prima le guide giuste in `docs/` (`GUIDA-*.md` o `GUIDE-GIUSTE.md`).

## Compact instructions
Se il contesto viene compresso, conserva: l'ultimo messaggio di Mario parola per parola; le domande aperte; i file toccati con i percorsi; le decisioni con il motivo; il punto esatto del lavoro e il prossimo passo.

---
# Mod Claude
Le mod di Mario per Claude Code (aggiunte all'app: pannelli, righe sopra la casella, comandi), in un negozio di plugin «ynoy».
- Negozio = ramo `main` (`.claude-plugin/marketplace.json`): pubblicare una mod = unirla su `main`, solo col sì di Mario. Il lavoro si fa sul ramo unico.
- `sessioni/`: pannello Sessioni (chat divise per progetto; zero token). Si aggiorna da solo da `main` con `sessioni/pubblicata.json`.
- `sforzo/`: mod Sforzo, in prova: a ogni messaggio sceglie quanto far ragionare Claude. Col kit non abbassa mai vicino al riassunto, dopo il riassunto, nelle consegne, nelle correzioni chieste dai controlli.
- `ambiente/avvio.sh`: righe che lo script d'avvio degli ambienti lancia prima della chat.
- Prove di una mod: `claude plugin validate <cartella>` e `claude plugin test <cartella>`. In prova nella chat: copia in `~/.claude/dev-mods/<sessione>/<mod>/` (si ricarica da sola).
