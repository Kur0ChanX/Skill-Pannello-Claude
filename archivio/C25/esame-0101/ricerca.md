# Ricerca: come si prova bene un kit di regole e controlli (letta il 01/01/2027)
Fonti lette oggi; «studio» = articolo di ricerca, una prova sola, da prendere come indizio.

| Cosa dice | Fonte | Per noi |
|---|---|---|
| Una regola serve se arriva PRIMA dell'azione: 40 giri su 40; se arriva con l'azione o dopo, da 2 a 7 su 40. Il posto (file, skill, controllo) non conta | [studio, 15/11/2026](https://zenodo.org/records/24248575/files/where-should-a-rule-live-paper.pdf) | i promemoria che scattano DOPO un comando valgono poco: contarli |
| I controlli che bloccano fermano le violazioni, le stesse regole scritte ne lasciano passare 14-50 su 100 | [studio, 14/11/2026](https://arxiv.org/html/2611.19549) | giusto tenere la guardia e i divieti |
| Ogni controllo che blocca deve avere un conto delle fermate a vuoto, preso dai turni veri | [misure vere, 09/11/2026](https://uiverify.ai/blog/claude-code-hooks) | prova E3: turni veri rigiocati |
| Le lezioni restano più a lungo dell'errore che le ha fatte nascere: ogni tanto si riprova senza | [studio, 10/2026](https://arxiv.org/html/2610.32578) | la «prova del senza» è la strada giusta |
| Un controllo passa le prove ma può essere rotto lo stesso: si mettono guasti finti nel controllo e si guarda se le prove se ne accorgono | [guida, 26/11/2026](https://aicassindra.com/blogs/agents/agent_guard_mutation_testing.html) | prova E2 (fatta a mano il 13/12 su 3 controlli; ora su tutti) |
| Regole tue contro istruzioni della piattaforma: la piattaforma le riscrive a ogni versione, le tue non lo sanno | [strumento, 08/2026](https://github.com/jackawatts/detect-claude-code-conflicts) | prova E6: già 3 scontri veri in una settimana |
| Un controllo di fine turno che legge il registro può non vedere l'ultimo messaggio: va usato il campo apposta | [guida ufficiale](https://code.claude.com/docs/en/hooks.md) · [misure, 20/10/2026](https://isaac-correa.github.io/what-changes-a-coding-agents-behaviour-isaac-correa.pdf) | da controllare: `foto-chieste.py` non usa il campo |
| Un documento vecchio vince sul codice 9 volte su 10; una frase sola («se documenti e codice non vanno d'accordo, vale il codice») porta a 9 su 10 il contrario | [studio, 22/10/2026](https://arxiv.org/html/2610.30571) | nel kit quella frase non c'è: proposta |
| `claude plugin eval` prova un plugin con e senza, 3 giri a caso, coi voti | [guida ufficiale](https://code.claude.com/docs/en/plugin-evals.md) | conta sul piano di Mario: da usare solo per una domanda precisa |
| `onFailure: block` ferma l'azione se il controllo si rompe | [guida ufficiale](https://code.claude.com/docs/en/hooks.md) | già messo sulla guardia |
| Tolto l'80 % delle istruzioni di Claude Code per i modelli nuovi, senza perdite misurabili | [Anthropic, 24/07/2026](https://claude.com/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models) | togliere, non aggiungere |
