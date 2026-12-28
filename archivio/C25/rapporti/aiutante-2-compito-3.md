# Compito 3 dell'aiutante 1 · chiudere la patch e leggere due skill come una chat nuova · 28/12/2026

La patch è stata letta riga per riga. Tiene. Avevi ragione sul punto 7.

## A · Chiudere la patch (ramo `kit-145`)
1. In ogni copia e progetto finto metti SUBITO `origin` su una cartella locale: nessun comando di prova deve bussare a GitHub.
2. Porta il ramo su quello di adesso: `git pull /home/user/Skill-Pannello-Claude claude/kit-ramo-definitivo` (unione normale).
3. **Togli il punto 6** con un `git revert`: un'opzione da ricordare è una cosa in più che si dimentica, e il caso è raro. Lasciare così.
4. **Aggiungi il punto 11:** `da-solo.py:109` e `:111`, la domanda al singolare, come l'hai proposta. Prova rossa in `tools/test-da-solo.py`, poi verde tutta. Provala a rompere: una riproposta («🔁»), una domanda citata a metà messaggio, «❓ DOMANDA» dentro un riquadro di codice.
5. Patch nuova: `scratchpad/aiutante-2/kit-145.patch` = `git diff <commit del ramo vero>..kit-145`.

## B · Due skill lette come una chat nuova
`.claude/skills/domande/SKILL.md` e `.claude/skills/compattazione/SKILL.md`. Fai finta di non sapere niente e di doverle seguire alla lettera in un progetto qualsiasi. Cerca solo:
- due frasi (nella stessa skill, nell'altra o in `docs/kit-progetto/REGOLE.md`) che ordinano cose diverse nello stesso momento;
- frasi vecchie: citano un file, un'opzione, uno strumento o una pagina che non c'è più (provalo: `test -e`, `--help`, `grep`);
- la stessa regola scritta due volte: quale delle due resta e perché;
- frasi che un programma già impone da solo: si possono accorciare.
Per ognuna: `file:riga`, la prova, il testo più corto che la sostituisce, come potrebbe fare danno toglierla. Non applicarle: solo proposte. Mai toccare le parti con 🔒.

## Limiti e consegna
Al massimo 70 chiamate, `timeout 300` per `test-ponte-riassunto.py` e `test-classe-cambio.py`, 120 per il resto; mai `tools/tutte-le-prove.py` né `tools/test-giro-*.py`. Niente cambi in `/home/user/Skill-Pannello-Claude`, niente invii, niente messaggi ad altre chat.
Rapporto: `scratchpad/aiutante-2/rapporto-skill.md`, al massimo 50 righe, dalle frasi che fanno più danno. In testa: quante parole si toglierebbero in tutto. A me 5 righe. Il lavoro dopo sarà provare a rompere la patch dell'altro aiutante.
