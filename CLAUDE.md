# Mod Claude 🧩 · regole del progetto
@docs/kit-progetto/REGOLE.md

Sopra il kit (uguale in tutti i progetti, versione in `docs/kit-progetto/VERSIONE`); qui solo il progetto, che nei dettagli vince. Tetto: ~1.000 token (lo controlla l'hook `kit-check.py`).
- Repo `Kur0ChanX/Skill-Pannello-Claude`, ramo unico **`claude/kit-ramo-definitivo`** dal 18/12 (`.claude/ramo-di-lavoro.txt`; il vecchio `claude/laughing-dirac-w3iiea` resta, 🔒). Icona dei titoli 🧩 (forma: REGOLE.md «Titoli»; catene in `docs/CHI-FA-COSA.md`). Altri progetti di Mario: RVC 🛎️, Jona Ordini 👨🏻‍🍳, SPA Sensorial 🫒, EdilCannas 🏗️, Guida Disneyland 🏰, Pronti in Tavola 🍝.
- Servizi esterni: prima le guide giuste in `docs/` (`GUIDA-*.md` o `GUIDE-GIUSTE.md`).

## Compact instructions
Se il contesto viene compresso, conserva: l'ultimo messaggio di Mario parola per parola; le domande aperte; i file toccati con i percorsi; le decisioni con il motivo; il punto esatto del lavoro e il prossimo passo.

---
# Mod Claude
La casa del Kit Ynoy e delle mod di Mario per Claude Code.
- `main`: solo `pulisci-scorte.yml`, `ambiente/avvio.sh` e `README.md` (il negozio di plugin è stato tolto il 25/12, PR #9); cambia solo col sì di Mario. Il lavoro si fa sul ramo unico.
- Su `main` il workflow `pulisci-scorte.yml` (notte: scorte e archivio dei messaggi, B15): cambiato nel ramo → copia su `main`.
- Il pannello «Sessioni» non c'è più (B474, Mario 25/12): codice in `archivio/C20/pannello-sessioni/`; dove resta una copia la toglie `avvio-check.py`.
- `ambiente/avvio.sh`: righe che lo script d'avvio degli ambienti lancia prima della chat.
- Brief modello degli aiutanti: `archivio/C10/rapporti/00-brief-plugin.md`.
- Prove di una mod: `claude plugin validate <cartella>`, `claude plugin test <cartella>`; dal vivo da `~/.claude/dev-mods/<sessione>/<mod>/`.
