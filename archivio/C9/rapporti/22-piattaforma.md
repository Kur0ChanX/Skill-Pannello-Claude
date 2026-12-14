# 22 - Piattaforma (letto il 14/12/2026; Claude Code 2.1.346)
Guida = https://code.claude.com/docs/en/<pagina>.md (scaricata il 14/12/2026). Registro = changelog.md di quella guida.

## 1. sessionTitle da hook
| Cosa | Risposta | Fonte | Cosa comporta |
|---|---|---|---|
| Un hook cambia il titolo? | SI | hooks.md:1390, 1617 | Stesso effetto di /rename |
| Eventi | SessionStart (solo source startup/resume/fork) e UserPromptSubmit (`hookSpecificOutput.sessionTitle`) | hooks.md:1262, 1390, 1617 | Non vale su /clear né dopo compact |
| Plugin | Un plugin installato dopo l'avvio e ignorato per titolo e initialUserMessage | hooks.md:1408 | Il plugin va installato prima della sessione |
| Titolo già messo | Il campo `session_title` in ingresso dice se c'e gia un titolo | hooks.md:1352 | Controllarlo per non sovrascrivere |
| Cloud | SI per i hook: «Hooks run in ... cloud sessions»; non legge ~/.claude/settings.json (solo quelli nel repo); `CLAUDE_CODE_REMOTE=true` | hooks.md (sez. su cloud) | Hook in `.claude/settings.json` del repo. Titolo in cloud: non provato qui |
| Stringa nel pacchetto | «Hook sessionTitle applied», `sessionTitleChanged` | binario /opt/claude-code/bin/claude | Conferma che la versione installata lo applica |

## 2. Aiutanti (.claude/agents/*.md)
| Cosa | Risposta | Fonte |
|---|---|---|
| Campi validi | name, description (obbligatori); tools, disallowedTools, model, permissionMode, maxTurns, autoCompactWindow (>=100000), skills, mcpServers, hooks, memory (user/project/local), background, omitClaudeMd, effort (low/medium/high/xhigh/max), isolation (worktree), color, initialPrompt, experimental (es. cacheTtl). Campi sconosciuti ignorati in silenzio | sub-agents.md, tabella «Frontmatter fields» |
| tools omesso | Eredita tutti gli strumenti disponibili agli aiutanti | idem |
| initialPrompt | Primo turno automatico SOLO quando l'agente gira come agente della sessione principale | idem |
| A maxTurns | La chat madre riceve l'uscita «marcata come parziale»; si puo riprendere (resume) | sub-agents.md, sez. maxTurns |
| Rilettura | SI: file in `.claude/agents/` riletti entro pochi secondi, il lancio dopo usa la nuova definizione. Serve riavvio per cartelle `--add-dir` e per `--disable-slash-commands` | sub-agents.md, sez. reloading |
| omitClaudeMd | Con `--agent` i CLAUDE.md si caricano comunque | sub-agents.md |

## 3. Strumenti differiti
| Cosa | Risposta | Fonte |
|---|---|---|
| ENABLE_TOOL_SEARCH | non impostata/`true`: strumenti MCP differiti (non su modelli prima di Opus 4/Sonnet 4, Foundry su Azure); `auto`: differisce solo da 10% della finestra in su; `auto:N`: soglia N%; `false`: tutto subito | mcp.md:2161-2169; env-vars.md:508 |
| Riguarda strumenti di serie? | NO: la guida parla solo di strumenti MCP | idem |
| Un server MCP preciso | SI: `"alwaysLoad": false` nella voce del server (differisce tutti i suoi strumenti) oppure `true` (esenta). Per strumento: `_meta "anthropic/alwaysLoad"` (lo scrive l'autore del server) | mcp.md:2127-2232 |
| Spegnere ricerca | `permissions.deny: ["ToolSearch"]` -> strumenti MCP subito | mcp.md:2181 |
| Strumento di serie (Artifact...) | NON trovato nella guida ne in impostazioni/variabili. Si puo solo con mod/plugin | - |
| Mod locale | Evento `tool.describe`: se il nome e in `DIFFERITI` ('Artifact','Workflow','ReportFindings', request_credential, update_trigger, confirm_repository_trust) risponde `{...r, isDeferred:true}`; spegnibile con store `strumenti-spento`; vale da chat nuova o /clear | sforzo/hooks/register.tsx:614-621, 1284-1294. In `sessioni/` solo parole «differenza», nessun «defer» |
| Cache | Con ricerca attiva le definizioni non cambiano e la cache resta | prompt-caching.md:175 |

## 4. Elenco skill
| Cosa | Risposta | Fonte | Comporta |
|---|---|---|---|
| Nascondere una skill | SI: `skillOverrides` in settings: "on" / "name-only" / "user-invocable-only" (nascosta a Claude, resta nel menu /) / "off" (nascosta ovunque, invocarla da errore) | skills.md:966-979; settings-reference.md:238 | Va per nome |
| Skill dell'account (docx, pdf, pptx) | Sono «synced», nome pieno `anthropic-skills:docx`. `Skill(anthropic-skills:docx)` in deny le blocca; in skillOverrides NON trovato se vale per questo nome | skills.md:944; skills.md:996 dice che i plugin non sono toccati da skillOverrides | Con deny si vietano; dall'elenco: da provare |
| Divieti `Skill(nome)` | SI, deny per nome esatto o prefisso `Skill(nome *)` | skills.md:925-945 | Blocca, non detto che tolga dall'elenco |
| Budget elenco | `SLASH_COMMAND_TOOL_CHAR_BUDGET` = caratteri di metadati skill; di norma 1% della finestra, minimo 8000. Impostazioni `skillListingBudgetFraction`, `skillListingMaxDescChars` | env-vars.md:547; settings-reference.md:236-237 | Riduce il peso, non nasconde |
| Cloud | Le skill dell'account arrivano nelle sessioni cloud | skills.md:177 | Per nasconderle in cloud serve il repo |

## 5. Riassunto (compaction)
| Cosa | Risposta | Fonte |
|---|---|---|
| Soglia/finestra | impostazione `autoCompactWindow` (token >=100000 o "auto"), var `CLAUDE_CODE_AUTO_COMPACT_WINDOW` (>=100000, anche `200k` da 2.1.304), `/autocompact`; `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` (1-100%); `autoCompactEnabled`; `DISABLE_AUTO_COMPACT` | env-vars.md; settings-reference.md:51, 694 |
| Da fermo (idle) | `idleCompaction` default true. Condizioni: sessione interattiva terminale/VS Code/Desktop in locale o SSH; autoCompact attivo; cache da 1 ora; contesto >=200.000 token (cambiabile); circa un'ora senza richieste e computer acceso | settings-reference.md:2637-2651 |
| Cloud | Le condizioni NON elencano le sessioni cloud: idle compaction non risulta attiva li. Il VM si mette in pausa dopo pochi minuti | idem; cloud-environments.md |
| Hook/comando fa partire riassunto a fine turno? | NON trovato. Un hook non puo avviarlo; PreCompact puo solo bloccarlo | hooks.md:1100 |
| PreCompact ingresso | `trigger` (manual/auto), `custom_instructions` (null se auto). Uscita: stdout (<10.000 caratteri) = istruzioni per il riassunto; exit 2 o `decision:block` blocca; `systemMessage`/`continue` scartati | hooks.md:3586-3620 |
| PostCompact ingresso | `trigger`, `compact_summary`. Nessun controllo; exit 2 solo stderr all'utente; systemMessage scartato | hooks.md:3622-3648 |
| SessionStart (matcher `compact`) | Esiste il matcher `compact`; uscita `additionalContext`. `sessionTitle` NON vale con compact | hooks.md:325, 1262, 1390 |
| Costo | Un riassunto rompe la cache della conversazione | prompt-caching.md:181 |
| Kit | Gia usa `autoCompactWindow:395000` e `idleCompaction:false` (test) | tools/test-handoff-check.py:193 |

## 6. Hook Stop e testo aggiunto
| Cosa | Risposta | Fonte |
|---|---|---|
| Stop mostra testo senza bloccare (`systemMessage`) | SI secondo la guida: campo universale «Warning message shown to the user»; Stop non e tra gli eventi che lo scartano (quelli scartati: PreCompact, PostCompact, Setup, StopFailure, Interrupt...). Prova in esecuzione: non fatta | hooks.md:1144-1153, 1086, 3601 |
| Stop che blocca | `decision:block` + reason, tetto 8 continuazioni di fila (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`); `stop_hook_active`, `last_assistant_message` in ingresso | hooks.md:2980-2982 |
| Altro | `terminalSequence` funziona anche dove systemMessage e scartato; testi chiusi a 10.000 caratteri | hooks.md:1136, 1178 |
| Come la mod aggiunge «🧠 Sforzo» | NON con hook Stop: la mod ha un filtro sul flusso del testo (`turn.step`, riga 1115): toglie le righe `_🧠 Sforzo:` scritte dal modello (marca riga 258) e poi accoda la sua (`INIZIO_RIGA='\n\n_🧠 Sforzo: '`, riga 252). Altri punti: `turn.complete` 1399, `classic.Stop` 1371. Dice anche al modello di non scriverla (riga 341) | sforzo/hooks/register.tsx:252-341, 1115, 1371, 1399 |
| Comporta | Aggiungere testo a un messaggio e possibile solo con la mod (API interne), non con hook normali |

## 7. `agent` / `--agent`
| Cosa | Risposta | Fonte |
|---|---|---|
| Cosa sostituisce | Il prompt di sistema (come `--system-prompt`, salvo prompt vuoto), le restrizioni agli strumenti e il modello. CLAUDE.md e memoria si caricano lo stesso | sub-agents.md; settings-reference.md:4822-4830 |
| Precedenza | `--agent` batte la chiave `agent` | idem |
| `initialPrompt` | Primo turno automatico quando e l'agente della sessione | sub-agents.md |
| Cloud | NON trovato scritto per le sessioni cloud. La chiave sta in settings (`Any file`), quindi nel repo `.claude/settings.json` e plausibile ma non provato | - |

## 8. Piu hook sullo stesso evento
| Cosa | Risposta | Fonte |
|---|---|---|
| Insieme o in fila | IN PARALLELO. Oltre 12 hook prompt/agent: 12 alla volta, gli altri partono man mano | hooks.md:435 |
| Tempi massimi | command/http/mcp_tool 600 s; prompt 30 s; agent 60 s; UserPromptSubmit, Interrupt, PreModelSwitch, PostModelSwitch 30 s; MessageDisplay 10 s; SessionEnd 1,5 s in tutto | pagina hooks (campi comuni) |
| Cloud | SessionStart command: 600 s, non applicato se `async:true` | cloud-environments.md, Time limits |
| Comporta | I 6 hook sullo stesso file di stato corrono insieme: la gara e prevista dalla guida; serve blocco (lock) o un solo hook per file |

## 9. Memoria veloce (prompt cache)
| Cosa | Risposta | Fonte |
|---|---|---|
| Durata | Decide Claude Code per richiesta: 1 ora solo con abbonamento Claude dentro l'uso del piano (conversazione principale); altrimenti 5 minuti. Aiutanti, flussi di lavoro, riassunto, titoli: 5 minuti (salvo aiuti scelti dal server: 1 ora). Oltre il limite del piano (crediti), chiave API, cloud provider: 5 minuti | prompt-caching.md:269-285 |
| Scelta | `CLAUDE_CODE_PROMPT_CACHE_TTL` / `promptCacheTtl` (5m, 1h); `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` / `subagentPromptCacheTtl`; `ENABLE_PROMPT_CACHING_1H`; `FORCE_PROMPT_CACHING_5M` batte tutti; `DISABLE_PROMPT_CACHING*` | env-vars.md:393, 436, 495-511 |
| Cosa la rompe | Cambio di motore (/model, opusplan, fallback automatico, skill con `model` diverso); cambio di sforzo (su Fable 5.1+, Opus 5.5, Sonnet 5.5, Haiku 5.5 con abbonamento o API NON la rompe); cambio dell'insieme di strumenti se la ricerca strumenti e spenta; cambio del prompt di sistema; riassunto (compaction) | prompt-caching.md:44, 71-181 |
| Non la rompe | Plugin, skill, comandi, agenti, hook (si accodano); cambio di modo permessi (salvo opusplan); /advisor | prompt-caching.md:122-144, 237 |
| Cloud | In cloud la TTL dipende dal tipo di fatturazione; NON trovata una riga specifica sul cloud | - |
| Misura | Il pannello costi mostra «% da cache, warm (1h TTL)» | costs.md:53 |

## 10. Funzioni cloud utili da telefono
| Funzione | Cosa fa e limiti | Fonte | Kit |
|---|---|---|---|
| Compiti programmati cloud (scheduled tasks / routine) | Ricorrenti o una volta; cron; minimo 1 ora; partenza all'ora puo ritardare di minuti; 100 esecuzioni/ora per account, 30/ora per «Run now»/API; salta fino a 72 h se GitHub scollegato; in anteprima ricerca; le skill solo da repo/account, non da ~/.claude | routines.md:183-210, 473-482; skills.md:241 | Parziale: usa `send_later`/trigger (PASSAGGIO-CONSEGNE.md:22) |
| Sveglie nella sessione (`send_later`, /loop, Cron*) | Dentro la sessione; /loop minimo 1 min; scadono (expiry) | scheduled-tasks.md | SI (send_later) |
| Script d'avvio dell'ambiente | Gira alla prima sessione; se finisce in ~5 min si salva uno snapshot dei file (non dei processi); cache scade dopo circa 2 giorni o se cambi script/rete | cloud-environments.md:452-500 | SI: ambiente/avvio.sh |
| Segreti e rete | Variabili visibili a chi usa l'ambiente; «network secrets» fuori dalla VM, messi dal proxy sugli host scelti (Pro/Max/Team/Enterprise); rete Limited (lista consentita) / piena / nessuna | cloud-environments.md:94-140 | NON trovato nel repo |
| Limiti sessione | Comando in primo piano 2 min (max 10, alzabile con BASH_*_TIMEOUT_MS); VM in pausa dopo pochi minuti inattiva, il messaggio dopo la ripristina; puo essere ripresa; ambiente «expired» | cloud-environments.md Time limits | - |
| Seguire una PR e correggerla (auto-fix) | Interruttore Auto-fix sulla PR, `/autofix-pr`, o a voce dal telefono; serve la app GitHub Claude; non con PR Steward | claude-code-on-the-web.md:396-414 | NON usata (`subscribe_pr_activity` solo in idee archivio/C9/17) |
| Notifiche sul telefono | `PushNotification`: push al telefono con Remote Control o in sessione cloud | tools-reference.md:55; remote-control.md:68 | Citata solo in test/archivio |
| Remote Control e computer collegati | Il telefono comanda una sessione sul tuo computer; il processo locale deve restare acceso; `--capacity` default 32 sessioni in server mode; solo HTTPS in uscita | remote-control.md:17-26, 75, 376-379 | NON trovato |
| Artifact | Strumento `Artifact`: pagina privata HTML/Markdown su claude.ai, condivisibile con link o con l'organizzazione | tools-reference.md:32 | SI (la mod lo differisce) |
| `SendUserFile` | Manda file dalla sessione al dispositivo | tools-reference.md:66 | NON trovato |
| Condividere una sessione | Pulsante Share: Team o Public (secondo piano); i destinatari devono avere accesso ai repo privati se attivato | share-sessions.md; claude-code-on-the-web.md:374 | NON trovato |
| GitHub Actions | `claude-code-action`, `@claude` in PR/issue, `/install-github-app` solo github.com; ne il repo ha solo `pulisci-scorte.yml` (pulizia rami, non Claude) | github-actions.md:15-30; .github/workflows/pulisci-scorte.yml | NO |
| Sessioni figlie / messaggi | `create_session`, `send_message` | strumenti della sessione | SI (REGOLE.md:62) |

### Novita ultimi 30 giorni (dal 14/11/2026; registro, ultima 2.1.346 dell'11/12)
- 2.1.346 (11/12): in cloud, se la rete blocca un sito Claude usa una fonte ufficiale permessa o chiede di sbloccarlo; stop non ripete piu un vecchio messaggio in cloud (changelog.md:21-60).
- 2.1.345 e 2.1.340: casella messaggi nel pannello di un aiutante in esecuzione (cloud e Remote Control); `/autocompact` salvato anche per le sessioni cloud dello stesso modello; ripartenza automatica degli aiutanti dopo riavvio cloud; ritentativi per compiti programmati one-off/Run now che falliscono all'avvio; correzione di compiti programmati che giravano in piu sessioni; Fast mode nel menu modello su claude.ai/code; «Compare against» nel pannello Changes.
- Sandbox e permessi: comandi in sandbox non leggono piu login SSH/cloud salvati di default (`sandbox.credentials.preset`); auto mode controlla gli script degli hook (2.1.346).
- `claude -p` esce con 1 se una skill non costruisce il prompt (2.1.346).
- Tool MCP in background >50.000 caratteri salvati su file (2.1.346).

## Non trovato / da provare
- Titolo da hook in cloud (provato solo che gli hook girano in cloud); skillOverrides per skill `anthropic-skills:*`; `agent` in cloud; idle compaction in cloud (non elencato); differire strumenti di serie senza mod.
