# Cosa porta davvero un plugin di Claude Code · fatti dalle guide ufficiali
Data e ora: 15/12/2026 10:48 (Europe/Rome). Tutte le pagine lette il 15/12/2026 da code.claude.com/docs/en (versione che la guida mostra: Claude Code 2.1.3xx). Le pagine sono state scaricate in `/tmp/claude-0/s/232122482971/scratchpad/d/`. Non ho usato Context7 (le pagine ufficiali erano raggiungibili); 27 chiamate usate su 35.
Abbreviazioni: COMP = https://code.claude.com/docs/en/plugins/components.md · MAN = .../plugins/manifest-reference.md · HOOKS = .../hooks.md · MEM = .../memory.md · SKILLS = .../skills.md · INST = .../plugins/install.md · LOAD = .../plugins/loading.md · CLOUD = .../cloud-environments.md · CLI = .../plugins/cli-reference.md

## 1. Componenti
Risposta CERTA per i componenti; NON TROVATO per impostazioni/`permissions.deny`.
- Tabella «Standard layout» (MAN, riga 620-635): manifesto `.claude-plugin/plugin.json`; skill `skills/`; comandi `commands/`; agenti `agents/`; hook `hooks/hooks.json`; server MCP `.mcp.json`; server LSP `.lsp.json`; stili d'uscita `output-styles/`; workflow `workflows/`; temi `themes/`; monitor `monitors/monitors.json`; eseguibili `bin/`.
- Frase (COMP riga 17): "A Claude Code plugin is built from components, such as skills, agents, hooks, and MCP servers."
- Altre chiavi del manifesto (MAN righe 134-168): `userConfig`, `dependencies`, `engines`, `network` (solo elenco host, "The field doesn't allow or block any host"), `outputStyles`, `workflows`, `experimental.themes/monitors/evals`, `channels`.
- Impostazioni / `permissions.deny`: NON TROVATO. Nessuna voce «settings» nella tabella del layout né nei campi del manifesto. Unica chiave collegata: `userConfig` ("so users don't edit `settings.json` themselves", MAN riga 432), che salva i valori in `pluginConfigs`, non regole.
- Riga di stato: NON TROVATO nelle pagine plugin (solo una riga del changelog: "Fixed `${CLAUDE_PLUGIN_ROOT}` not being substituted in a plugin-provided `subagentStatusLine` command", changelog.md r.3736, https://code.claude.com/docs/en/changelog.md, non è una descrizione di componente).
- Comandi: "Prefer `skills/` for new plugins" (MAN riga 626).
- Plugin `bin/`: "claude.ai and Cowork don't install a plugin that has a top-level `bin/` directory" (COMP riga 489).

## 2. Hook di un plugin
- Si sommano: "When a plugin is enabled, its hooks merge with your user and project hooks." (HOOKS riga 680). Tabella posizioni: "Plugin `hooks/hooks.json` | When plugin is enabled | Yes, bundled with the plugin" (HOOKS riga 271).
- Ordine: NON TROVATO un ordine. La guida dice: "When an event fires, its matching hooks run in parallel." (HOOKS riga 435).
- Negare con PreToolUse: la guida dice per ogni hook: "Exit with code 2 to block the action ... a `PreToolUse` hook blocks the tool call" (HOOKS riga 874); esempio con `permissionDecision: "deny"` (hooks-guide.md righe 105-122). La guida non fa un esempio specifico «da plugin»; vale perché gli hook del plugin sono nello stesso formato ("in the same shape as the `hooks` object in `settings.json`", COMP riga 330).
- Sottoagenti: sì. "Hooks from settings files, managed policy settings, and plugins also run inside subagents." (HOOKS riga 279).
- Variabili: `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}`, `${CLAUDE_PROJECT_DIR}`. Cartella dati che resta: "`${CLAUDE_PLUGIN_DATA}`: a directory that survives updates ... It resolves to `~/.claude/plugins/data/<id>/` and is created when first referenced" (COMP riga 626). Le variabili sono esportate al processo dell'hook (HOOKS riga 517). Solo per hook di plugin: `${user_config.*}`, solo in forma exec (HOOKS riga 519).
- Limite: "In Claude Code v2.1.304 or later ... each plugin count[s] as separate source. ... at most 1,024 hooks" (HOOKS riga 742; riguarda gli hook in frontmatter delle skill).
- Con policy `strictPluginOnlyCustomization` e simili le regole cambiano (HOOKS righe 283-286): non approfondito.

## 3. Doppioni
- Frase (HOOKS riga 437): "If you define the same handler in more than one settings file, it runs once. A plugin's or skill's copy of the same handler stays separate."
- Quindi progetto + plugin: copie separate, ci si aspetta che girino tutte e due (la guida non lo dice con queste parole, ma "stays separate" e "run in parallel" lo coprono). Regola di unicità fra plugin e progetto: NON TROVATA, oltre alla frase sopra.

## 4. Istruzioni sempre caricate
- CLAUDE.md in un plugin: NO. "Claude Code doesn't load a `CLAUDE.md` at the plugin root, and `claude plugin validate` warns `CLAUDE.md at the plugin root is not loaded as project context`." (COMP riga 252). Alternativa che dice la guida: "To include instructions in a plugin, write them as a skill." (stessa riga; MAN riga 670).
- `additionalContext`: "A hook's `additionalContext`, `systemMessage`, and `initialUserMessage` strings, and its plain stdout, are capped at 10,000 characters" (HOOKS riga 1136). Oltre il limite: salvato in un file, sostituito da percorso + anteprima di 2.000 caratteri, e "Claude Code doesn't ask Claude to read the file".
- Dopo la compattazione: sì. Valori di SessionStart: `startup`, `resume`, `clear`, `compact`, `fork` (HOOKS riga 320). Context-window.md riga 83: "SessionStart hooks that match the `compact` source | Claude Code runs them and adds their output to the compacted context" (https://code.claude.com/docs/en/context-window.md).
- Import `@percorso` fuori dal repo: sì. "Both relative and absolute paths are allowed." (MEM riga 114); esempio `@~/.claude/my-project-instructions.md` (riga 139).
- Approvazione: per un CLAUDE.md di PROGETTO sì: "The first time you start an interactive terminal session in a project with external imports, Claude Code shows an approval dialog listing the files. If you decline, the imports stay disabled" (MEM riga 144). Per file utente (`~/.claude/CLAUDE.md`): "Claude Code loads their imports without the dialog" (MEM riga 146). Come si comporta la finestra nelle sessioni cloud: NON TROVATO (la guida dice "interactive terminal session").

## 5. Skill di un plugin
- Prefisso: sì. "Wherever the plugin is enabled, as `/plugin-name:skill-name`" (SKILLS riga 176); "plugin skills are namespaced as `/plugin-name:skill-name`" (riga 236). Con `name: fancy` diventa `/my-plugin:fancy`; il nome nudo `/fancy` funziona pure "unless another command already uses that name" (riga 490).
- Dopo la compattazione: tagliate. "Claude Code re-attaches the most recent invocation of each skill after the summary, keeping the first 5,000 tokens of each. Re-attached skills share a combined budget of 25,000 tokens." (SKILLS riga 647). Riga 1094: "invoke the skill again to restore its full content ... put the most important instructions near the top".

## 6. Aggiornamento
- Negozio aggiunto da claude.ai (account): la frase di claude.com (letta nel file già noto, plugin-account.md, 15/12/2026): "For a marketplace you added yourself from github.com, you can also turn on **Sync automatically**." Quanto spesso, per i negozi dell'account: NON TROVATO.
- Nel terminale: "marketplaces added from claude.ai" hanno auto-update ACCESO di default (INST riga 375: "on for marketplaces added from claude.ai"); gli altri negozi di terzi: spento. Quando: "after you send your first message, Claude Code waits a random delay of up to ten minutes. It then refreshes every marketplace with auto-update on" (LOAD riga 400).
- Sessione già aperta: la guida dice: "When you see `Plugin updated: <name> · Run /reload-plugins to apply`, run `/reload-plugins` ... Whether or not you reload, the new versions load on your next launch." (LOAD riga 402). Per le sessioni cloud: i plugin dell'account "download when you start a session or Claude starts a thread" (LOAD riga 128); "If nothing has changed after a few messages, start a new session." (LOAD riga 133, riferito a Cowork cloud).
- Fissare una versione: sì per i negozi git: "Add `#ref` to pin a branch or tag." (INST riga 210). Per i plugin: "Either increment `version` on every release, or omit it in a git-hosted marketplace so Claude Code uses the commit SHA instead." (https://code.claude.com/docs/en/plugins/publish.md riga 52). Fissare la versione di un negozio dell'account su claude.ai: NON TROVATO.
- Negozio su repo GitHub PRIVATO nelle sessioni cloud: la guida claude.com (file già noto): "To add a private GitHub repository, connect your GitHub account when the dialog asks and give the Claude GitHub App access to the repository." Che l'accesso valga poi nel download dentro la sessione cloud: NON TROVATO come frase. Nel terminale: "Claude Code clones it with the git credentials already on your machine" (INST riga 265); l'auto-update in background "uses the user's configured git credential helpers and never prompts" (https://code.claude.com/docs/en/plugins/host-marketplace.md riga 143).

## 7. Sessioni cloud
- Plugin dell'account: SÌ vengono caricati. "Synced plugins load in Cowork sessions, cloud sessions, and terminal sessions where you sign in with your claude.ai account" (LOAD riga 125). "To use a plugin in a cloud session, add it to your claude.ai account at claude.ai/customize/plugins, then start a new session." (INST riga 140).
- Hook dei plugin dell'account nel cloud: frase esplicita NON TROVATA. Per il terminale: "a synced plugin's skills, agents, hooks, MCP servers, and LSP servers all load" (LOAD riga 120). Per il cloud la guida dice solo che i plugin "download" e che sono caricati. CLOUD riga 596 (hook nel cloud) elenca solo impostazioni gestite dall'organizzazione e repo, non i plugin.
- Negozio dichiarato nel repo: NO nel cloud Anthropic. "An Anthropic-hosted cloud session doesn't add the marketplaces a repository lists under `extraKnownMarketplaces`, because that requires the workspace trust dialog, which the session doesn't show." (LOAD riga 80). Tabella CLOUD riga 412: "Plugins enabled only in your user settings | No". `enabledPlugins` nel `.claude/settings.json` del repo nel cloud: NON TROVATO come frase (la riga LOAD 84 dice solo che i plugin di repo passano un controllo di fiducia).
- Fili dei Projects: "Hooks in `.claude/settings.json` | Not run." (https://code.claude.com/docs/en/claude-projects.md, tabella; letto nel file già noto). Plugin account nei fili: "the cloud threads that Claude starts load them".
- Sessioni aperte da un'altra sessione o da compito programmato: NON TROVATO. routines.md e scheduled-tasks.md non nominano i plugin (grep su "plugin": 0 righe utili).
- Setup script: i plugin del negozio possono essere installati via `claude plugin install` solo se lo script lo fa; la guida cloud non dà istruzioni (già noto).

## 8. Prove (CLI, https://code.claude.com/docs/en/plugins/cli-reference.md)
- `claude plugin validate`: "Validate a plugin manifest, a marketplace manifest, or the skills, agents, and commands in a directory, and exit with a code a CI job can act on." (CLI riga 627). `--strict` "Treat warnings as errors". Limite: "An invalid `.lsp.json` file still passes the `claude plugin validate` command" (COMP riga 454).
- `claude plugin test`: "Run the tests for a mod, a plugin whose code registers event handlers. The command needs no session, sign-in, or network." Esegue i file `*.test.ts`/`*.test.tsx`; uscita 1 se un test fallisce (CLI righe 609-620). Non è per plugin con soli hook/skill.
- `claude plugin eval`: "Run a plugin's eval cases and report scored results. Requires Claude Code v2.1.269 or later. ... Claude Code runs it several times in an isolated session with only the target plugin loaded, and by default also without the plugin so the report shows the difference." (CLI righe 487-494). Dettagli: https://code.claude.com/docs/en/plugin-evals.md.

## Dubbi (cosa la guida non dice)
1. Se un plugin può portare impostazioni o `permissions.deny`: nessuna chiave trovata. Da provare.
2. Ordine di esecuzione degli hook: nessuno (girano "in parallel").
3. Hook dei plugin dell'account nelle sessioni cloud: nessuna frase esplicita. Il file già noto prova-kit-mod.md ha provato solo il terminale con `claude -p`.
4. Sessioni aperte da altre sessioni o da compiti programmati: la guida non nomina i plugin.
5. Frequenza di «Sync automatically» per i negozi dell'account e fissare versione su claude.ai: non trovati.
6. Negozio GitHub privato dentro la sessione cloud: la guida dice come collegare l'accesso (GitHub App) ma non conferma il download nella sessione.
7. Il cloud non mostra la finestra di approvazione degli import esterni: la guida parla solo di sessione interattiva da terminale.
8. `enabledPlugins` di repo nel cloud: nessuna frase.
Domande NON FINITE: nessuna.
