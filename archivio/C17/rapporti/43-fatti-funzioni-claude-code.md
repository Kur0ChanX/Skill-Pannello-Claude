# 43 · Fatti sulle funzioni di Claude Code (guida ufficiale, letta il 21/12/2026 da un aiutante)

Fonti: code.claude.com/docs/en/ (plugin-evals, plugins/measure, claude-ship, plugins/mods/overview|reference|events, hooks, routines, artifacts, statusline).

1. `claude plugin eval`: prova un PLUGIN (skill, hook, aiutanti). Ogni caso = `evals/<caso>/prompt.md` + `graders/*.md` (regex sulla risposta, strumento usato, file creato, giudice LLM). Ogni caso gira in una sessione fresca CON e SENZA il plugin: il rapporto dà la differenza (report.html + JSON). Il CLAUDE.md del progetto NON si carica: le regole del kit si provano solo se il kit è impacchettato come plugin. Costa chiamate vere al modello (uso del piano); `--max-cost-usd` mette il tetto; `--ablation none` dimezza.
2. `/skill-doctor`: rapporto su uso e peso delle skill (costo dell'elenco, token e usi negli ultimi 7 giorni, skill mai usate): serve a potare.
3. Claude Ship (revisione automatica delle PR): solo piani Team ed Enterprise, a consumo. Col piano personale di Mario NO. Restano i comandi locali `/ship` e `/steward`.
4. Mod: i posti dove una mod DISEGNA sono solo terminale, Desktop e VS Code: il TELEFONO NON C'È (ecco perché la riga del Serbatoio non si vedeva). Nel cloud gli hook della mod girano. `turn.complete` può solo AGGIUNGERE una riga di testo sotto la risposta, non riscriverla. `prompt.section` aggiunge una sezione alle istruzioni di sistema. `$.mcp` può chiamare uno strumento MCP (quindi anche il titolo della chat); `$.tool.register` aggiunge strumenti.
5. Hook classici: NESSUN evento riscrive o allunga il messaggio finale; `Stop` che blocca = turno nuovo (messaggio in più). Il TITOLO si può mettere da hook: `hookSpecificOutput.sessionTitle` su `SessionStart` e `UserPromptSubmit` (non allo Stop).
6. Attività pianificate: minimo ogni ora, consumano l'abbonamento, partono senza poter chiedere conferme; anteprima di ricerca. Notifica al telefono: non documentata.
7. Pagine (artifact): pulsanti e controlli sì; la base dati `db_*` c'è solo nelle istruzioni del server, non nella guida.
8. Limiti dell'account senza mod: lo script della barra di stato riceve `rate_limits.five_hour` e `seven_day` (percentuale e ripartenza); nel cloud non è documentato se gira.
