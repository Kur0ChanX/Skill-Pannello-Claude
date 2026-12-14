# Mod Claude 🧩 · regole del progetto
@docs/kit-progetto/REGOLE.md

Sopra il kit (uguale in tutti i progetti, versione in `docs/kit-progetto/VERSIONE`); qui solo il progetto, che nei dettagli vince. Tetto: ~1.000 token (lo controlla l'hook `kit-check.py`).
- Repo `Kur0ChanX/Skill-Pannello-Claude`, ramo unico **`claude/laughing-dirac-w3iiea`** (`.claude/ramo-di-lavoro.txt`). Titoli `<segno> 🧩 <Nome> <numero> · <cosa fa>` (es. «🟢 🧩 Principale 12 · scegli fornitore»; catene in `docs/CHI-FA-COSA.md`; REGOLE.md «Titoli»). Altri progetti di Mario: RVC 🛎️, Jona Ordini 👨🏻‍🍳, SPA Sensorial 🫒, EdilCannas 🏗️, Guida Disneyland 🏰, Pronti in Tavola 🍝.
- Il resto quando serve: skill del kit (`consegne` 🔒, `chat-parallela`, `cambio-account` 🔒, `pr`, `nuova-regola`, `ricerca-aggiornata`). Servizi esterni: prima le guide giuste in `docs/` (`GUIDA-*.md` o `GUIDE-GIUSTE.md`).

## Compact instructions
Se il contesto viene compresso, conserva: l'ultimo messaggio di Mario parola per parola; le domande aperte; i file toccati con i percorsi; le decisioni con il motivo; il punto esatto del lavoro e il prossimo passo.

---
# Mod Claude
Le mod di Mario per Claude Code, nel negozio di plugin «ynoy».
- Negozio = ramo `main` (`.claude-plugin/marketplace.json`): pubblicare una mod = unirla su `main`, solo col sì di Mario. Il lavoro si fa sul ramo unico.
- Qui nessun workflow su `main` (GitHub fa girare i calendari solo da lì): «Pulisci le scorte» notturna e archivio dei messaggi non partono mai (0 giri, 14/12).
- `sessioni/`: pannello Sessioni (chat divise per progetto; zero token). Si aggiorna da `main` (copia in `~/.claude/skills`: `sessioni/pubblicata.json`; prima di unire `tools/test-pubblicata.py`).
- `sforzo/`: mod Sforzo, in prova: sceglie quanto far ragionare Claude a ogni messaggio (col kit: `docs/lavori-in-corso/C1-sforzo-e-kit.md`).
- `ambiente/avvio.sh`: righe che lo script d'avvio degli ambienti lancia prima della chat.
- Prove di una mod: `claude plugin validate <cartella>`, `claude plugin test <cartella>`; dal vivo da `~/.claude/dev-mods/<sessione>/<mod>/`.
