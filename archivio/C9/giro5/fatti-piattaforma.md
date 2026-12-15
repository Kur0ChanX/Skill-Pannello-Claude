# Fatti della piattaforma (Claude Code, sessioni cloud) · letti il 15/12/2026
Fonte: documentazione ufficiale aperta oggi da un aiutante (indirizzi accanto). «NON DOC.» = la pagina non lo dice. «VISTO QUI» = osservato in questa chat, con la data.

## Come arrivano regole, hook e skill in una sessione cloud
- Dal repo entrano: `CLAUDE.md`, `.claude/rules`, skill, agenti, comandi, hook, regole `deny`/`ask`, `.mcp.json`. NON entrano: regole `allow`, i negozi di plugin dichiarati in `.claude/settings.json` (`extraKnownMarketplaces`), tutto ciò che sta solo in `~/.claude` dell'utente. (code.claude.com/docs/en/cloud-environments.md, tabella «What carries over from your setup»)
- **Plugin dell'account**: un plugin acceso nel proprio account (claude.ai/customize/plugins) viene caricato all'avvio di ogni sessione cloud nuova. Vale per account, non per repo. (stessa pagina; code.claude.com/docs/en/plugins/install.md)
- **Skill dell'account**: le skill accese sull'account claude.ai vengono sincronizzate nella sessione. VISTO QUI: `~/.claude/skills/sessioni` presente e segnata «synced». (code.claude.com/docs/en/skills.md)
- **Script di setup dell'ambiente**: Bash come root prima della sessione; può fare `claude plugin marketplace add` e `claude plugin install --marketplace <fonte> --yes`, e scrivere in `~/.claude` (anche un `CLAUDE.md` personale). Va in cache solo se finisce in ~5 minuti; durante lo script le variabili d'ambiente non ci sono ancora. Negozio privato: NON DOC. che le credenziali bastino. VISTO QUI (15/12): da questo contenitore un plugin del negozio pubblico si installa in una configurazione separata.
- Un plugin porta skill, agenti, hook, server MCP e comandi.
- `.claude/rules` può avere `paths:`: la regola entra nel contesto solo quando si toccano quei file.
- Preferenze personali dell'account: arrivano in ogni chat (VISTO QUI).

## Memoria e contesto
- Nessuna memoria persistente per le sessioni cloud oltre al repo: la «auto memory» è locale alla macchina. (code.claude.com/docs/en/memory.md) Gli aiutanti possono avere `memory: project` (file nel repo).
- Finestra da 1M per i modelli di oggi. Soglia del riassunto automatico modificabile (`/autocompact <n>`, `CLAUDE_CODE_AUTO_COMPACT_WINDOW`, impostazione `autoCompactWindow`). Dopo un riassunto tornano: prompt di sistema, `CLAUDE.md` e regole senza `paths:`, descrizioni delle skill, fino a 5 file recenti, e i corpi delle skill già invocate (5.000 token l'una, 25.000 in tutto). Hook: `PreCompact`, `PostCompact`, `SessionStart` con origine `compact`. (context-window.md, skills.md, hooks-guide.md)
- VISTO QUI: riassunto automatico a ~300k; dopo, la base è ~100k di cui ~60k sono prompt di sistema e definizioni degli strumenti (`misura-base.md`).

## Lavoro autonomo
- **Compiti programmati** («routines», claude.ai/code/routines o `/schedule`): tre inneschi: orario (minimo 1 ora), **evento GitHub**, **chiamata API** (un indirizzo e un token per compito: da un allarme o da un programma). Ogni scatto apre una sessione NUOVA. Limiti: 100 scatti a orario l'ora per account. Contano sul limite dell'abbonamento. Sono del singolo account. (code.claude.com/docs/en/routines.md)
- VISTO QUI: `send_later` risveglia QUESTA sessione dopo N minuti; un aiutante in sottofondo che finisce a turno chiuso la risveglia da solo (15/12 09:20); i messaggi fra sessioni di account diversi falliscono (14/12).
- Sessione cloud: resta viva a browser chiuso; ferma da qualche minuto, la macchina va in pausa e riparte al messaggio dopo; durata massima NON DOC. Permessi nel cloud: Accept edits, Plan, Auto.
- **Auto-fix delle richieste di unione**: la sessione cloud risponde ai controlli falliti e ai commenti (menu ⋯ della scheda Changes o `/autofix-pr`; serve la GitHub App). (claude-code-on-the-web.md)
- `claude-code-action` nelle GitHub Actions: funziona anche con l'abbonamento (`CLAUDE_CODE_OAUTH_TOKEN`). (github-actions.md)

## Aiutanti
- Campi di un agente: `tools`, `disallowedTools`, `model` (sonnet, opus, haiku, fable), `effort`, `maxTurns`, `skills` (precaricate), `hooks`, `memory`, `background`, `omitClaudeMd`, `isolation` (worktree), `autoCompactWindow`. Gli hook di `settings.json` valgono anche per le chiamate degli aiutanti. Almeno 20 in parallelo. (sub-agents.md)
- Workflow: uno script che orchestra molti aiutanti (fino a 16 insieme); consuma di più, conviene sui lavori grandi. (workflows.md)
- VISTO QUI: un aiutante «cercatore» parte da ~15k token; la chat principale da ~60k di sola piattaforma.

## Prove del kit
- **`claude plugin eval`**: cartelle `evals/<caso>/` con `prompt.md` e giudici (regex, strumento usato, ordine, file creato, giudice-modello); gira ogni caso più volte e confronta CON e SENZA il plugin (differenza Δ); in CI con soglia. Ogni giro è una chiamata vera al modello (consuma). (code.claude.com/docs/en/plugin-evals.md)

## Consumo e account
- La riga di stato riceve `rate_limits.five_hour.used_percentage` e `seven_day.used_percentage` con l'ora dell'azzeramento (solo abbonati). Negli hook: NON verificato. (statusline.md) VISTO QUI: nel registro della chat ci sono solo gli avvisi (`rateLimitType`, `resetsAt`), nessuna percentuale; `isUsingOverage: false` (il consumo extra a pagamento è spento).
- Due account personali: niente di condivisibile documentato (artifact, ambienti, skill). Ponte sicuro: GitHub.
- Ambienti: personali (dell'utente) o condivisi (solo organizzazioni). Copia fra account: NON DOC.
- GitHub: regole dei rami (rulesets) sui repo privati solo coi piani a pagamento, sui pubblici anche col piano gratuito: DA VERIFICARE (la pagina dei piani non si è aperta).

## Da verificare con una prova
- Gli hook di un plugin dell'account scattano davvero in una sessione cloud? Come arrivano gli aggiornamenti?
- Uno script di setup può installare da un negozio privato?
- Un hook o una mod riceve le percentuali del limite?
