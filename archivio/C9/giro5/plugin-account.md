# Plugin dell'account - fatti dalla documentazione (letta il 15/12/2026)

## 1. claude.com/docs/plugins/overview (#find-and-add-a-plugin) + /docs/plugins/platform-support.md
- Pagina: https://claude.ai/customize/plugins . "On the plugins page, you can add a plugin that's listed there, add a marketplace of plugins with **Add > Add marketplace**, or upload a plugin with **Add > Upload plugin**".
- (a) Upload: "**Add > Upload plugin**: upload a plugin you have as a folder on your computer, as a `.zip` or `.plugin` file. Zip either the plugin folder itself or its contents; both work as long as the archive holds one `.claude-plugin/plugin.json`".
  Limiti (platform-support.md): "Each plugin can contain up to 5,000 files and 200 MB, and 200 MB is also the largest file that **Upload plugin** accepts." Max "25 marketplaces that you add yourself".
  Da telefono: NON TROVATO (cercato in overview e platform-support; nessuna frase su upload da mobile). Nota: le competenze/comandi/connettori dei plugin lavorano in chat anche su "mobile apps", ma questo non dice nulla sull'upload.
  Avviso: "That review doesn't cover a plugin you add from a marketplace URL or upload yourself, so add those only from sources you trust."
- (b) Add marketplace: "Enter a repository URL such as `https://github.com/your-org/your-plugins` or the `owner/repo` shorthand for GitHub." Host: "GitHub and GitHub Enterprise repositories work, and so do public GitLab and Bitbucket repositories." Privato: "To add a private GitHub repository, connect your GitHub account when the dialog asks and give the Claude GitHub App access to the repository. If access is missing, the dialog says so and shows **Connect GitHub** or **Install the Claude GitHub App**."
  Altri pulsanti: **Check for updates**; "**Add**, then **Manage marketplaces**" (menu -> **Remove**).
  Sync: "To pull the latest from a marketplace you added, select **Check for updates**. For a marketplace you added yourself from github.com, you can also turn on **Sync automatically**." ("After a new version syncs from the source, you get it on your account automatically, with nothing to accept.") Spiegazione piu' dettagliata di cosa faccia: NON TROVATO oltre queste frasi.

## 2. code.claude.com/docs/en/plugins/loading.md (#synced-plugins)
- "A plugin you turn on for your claude.ai account also loads in Claude Code ... Each of these plugins loads as `<name>@synced`".
- "In terminal sessions, a synced plugin's skills, agents, hooks, MCP servers, and LSP servers all load, with the same trust as a marketplace plugin you installed."
- "Synced plugins load in Cowork sessions, cloud sessions, and terminal sessions where you sign in with your claude.ai account".
- Cloud: "they download when you start a session or Claude starts a thread in your project."
- Terminale: "each time you start Claude Code, it syncs once in the background ... requires Claude Code v2.1.273 or later". Cowork: "Claude Code downloads them into the session's own environment when the session starts".
- Hook nelle sessioni CLOUD: la frase esplicita sui hook c'e' solo per il terminale. Per cloud/Cowork il testo rimanda alla tabella claude.com platform-support: Hooks (`hooks/hooks.json`) = Chat "Ignored, except in a conversation with the unified Claude experience"; Cowork "Loads"; Claude Code "Loads". La colonna "Claude Code" = "the terminal, the IDE extensions, and the desktop app's Code tab". Le sessioni cloud NON sono nominate nella tabella -> «hook dei plugin account nel cloud»: NON TROVATO come frase esplicita.
- Componenti esclusi (platform-support): "Executables in a top-level `bin/` directory | Can't be installed" in Chat e Cowork; "Local MCP server ... Ignored" in Chat; LSP/output styles/themes/settings "Ignored" in Chat e Cowork.
- Non vale per i plugin account (vale per plugin di repo): "MCP servers it declares as an MCP bundle ... are skipped" e "Background monitors do not load". Restrizioni su `--plugin-dir`: nessun limite hook indicato.
- Terminale: non sincronizza con `ANTHROPIC_AUTH_TOKEN`, `CLAUDE_CODE_OAUTH_TOKEN`, apiKeyHelper, bare mode, `--safe-mode`, ecc. Si spegne con `syncClaudeAiPlugins` = false.
- Cloud Cowork: "Claude Code ignores `defaultEnabled: false` when it loads a synced plugin".
- "An Anthropic-hosted cloud session doesn't add the marketplaces a repository lists under `extraKnownMarketplaces`, because that requires the workspace trust dialog".

## 3. code.claude.com/docs/en/plugins/security.md
- "A Claude Code plugin you install can execute arbitrary code on your machine with your user privileges."
- "Hooks: a plugin's hooks run as shell commands at points in Claude Code's lifecycle". "command hooks and monitors are shell commands that run with your full user permissions. Claude Code runs hooks, monitors, MCP servers, LSP servers ... outside the sandbox."
- Avviso: "Plugins can run code on your computer, with access to your files and shell. Make sure you trust a plugin before installing, updating, or using it."
- Controlli admin: "Limit hooks to those from managed settings and force-enabled plugins"; "Stop plugins from members' claude.ai accounts from loading in terminal sessions, with `syncClaudeAiPlugins`".
- Frase specifica su fiducia dei plugin dell'account: NON TROVATO (solo loading.md: "with the same trust as a marketplace plugin you installed").

## 4. code.claude.com/docs/en/cloud-environments.md
- "A setup script is a Bash script that runs when a new cloud session starts, before Claude Code launches." "Scripts run as root on Ubuntu 24.04".
- Tabella: "Plugins enabled only in your user settings | No | User-scoped `enabledPlugins` lives in `~/.claude/settings.json` on your machine."; "Marketplaces declared in your repo's `.claude/settings.json` | No, in an Anthropic-hosted environment".
- Setup script che installa plugin: NON TROVATO (la parola "plugin" compare solo 3 volte, nessuna istruzione). Per i plugin l'indicazione e' "enable them for your claude.ai account".
- Credenziali repo privato: "In Anthropic-hosted environments, all GitHub operations go through a dedicated proxy that keeps your real GitHub credentials outside the session's VM". "Setup script requests: Claude Code connects to the agent proxy when it launches, after the setup script has run" (cioe' il proxy dei segreti di rete non e' attivo durante lo script). Segreti: "Anyone who uses the environment can read its environment variables and setup script."
- Hook nel cloud: "Anthropic-hosted environment: Claude Code runs hooks from your organization's server-managed settings and, outside a project thread, from the repository." Tabella: "Your repo's `.claude/settings.json` hooks, plus `deny` and `ask` permission rules | Yes, in a session with one repository"; "`allow` rules ... No, in an Anthropic-hosted environment".

## 5. code.claude.com/docs/en/claude-projects.md
- (a) "Projects are in public beta on Pro, Max, Ultra, Team, and Enterprise plans." "Pro, Max, and Ultra: Projects are rolling out gradually. If you don't see the **Projects** item, join the waitlist."
- (b) Tabella "In each repository | In a cloud thread":
  - CLAUDE.md, .claude/CLAUDE.md, .claude/rules/ : Loaded from every repository (path-specific rules non all'avvio)
  - "Skills, agents, and commands under `.claude/` | Loaded from every repository, except in threads that skip them"
  - "MCP servers in `.mcp.json` | Not loaded."
  - "Permission rules in `.claude/settings.json` | Not applied."
  - "Hooks in `.claude/settings.json` | Not run. To use your hooks, run the thread as a Remote Control session"
  - "`env` in `.claude/settings.json` | Not applied."
  Plugin account: "Plugins: enable them for your claude.ai account at claude.ai/customize/plugins, and the cloud threads that Claude starts load them." Hook dei plugin account nei fili: NON TROVATO (la tabella non li cita).
  Altro: "Cloud threads don't read permission rules from a repository's `.claude/settings.json`"; fili in auto mode.
