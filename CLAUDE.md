# Skill Pannello 🧩 · regole del progetto
@docs/kit-progetto/REGOLE.md

Sopra il kit (uguale in tutti i progetti, versione in `docs/kit-progetto/VERSIONE`); qui solo il progetto, che nei dettagli vince. Tetto: ~1.000 token (lo controllano `tools/fai-kit.py` e l'hook `kit-check.py`).
- Repo `Kur0ChanX/Skill-Pannello-Claude`, ramo unico **`claude/eager-fermi-ej46ed`** (`.claude/ramo-di-lavoro.txt`). Titoli `🧩 <libro> <Nome> r<N> · <cosa fa>` (📗 lavora · 📒 aspetta Mario · 📕 chiusa; es. «🧩 📗 Skill r12 · scegli voce»; catene in `docs/CHI-FA-COSA.md`; REGOLE.md «Titoli»). Altri progetti di Mario: nessuno (progetto indipendente: «nessuno», e non nominarli mai).
- Il resto quando serve: skill del kit (`compattazione` 🔒, `chat-parallela`, `cambio-account` 🔒, `pr`, `nuova-regola`, `ricerca-aggiornata`); regole per zona in `.claude/rules/` (con `paths:`): se lavoro in una zona solo con Bash, prima le leggo. Servizi esterni: prima le guide giuste in `docs/` (`GUIDA-*.md` o `GUIDE-GIUSTE.md`).

## Compact instructions
Se il contesto viene compresso, conserva: l'ultimo messaggio di Mario parola per parola; le domande aperte; i file toccati con i percorsi; le decisioni con il motivo; il punto esatto del lavoro e il prossimo passo.

---
# Skill Pannello
Skill per Claude: `skill/leggi-video/` legge a fondo i video YouTube con Gemini (audio + immagini) e salva trascrizione e scheda; le schede in `studi-video/`.
