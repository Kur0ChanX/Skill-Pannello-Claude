# Prova kit-mod: plugin da negozio separato con `claude -p`
Cartella di lavoro: /tmp/claude-0/s/232122482971/scratchpad/prova-kit-mod/ (config: `config`, `config-vuota`). Repo non toccato, salvo questo file.

## Passo 0
- `grep "claude -p"` in tools e .claude/hooks: nessun risultato.
- `claude --version`: 2.1.347. `claude plugin` ha: configure, details, disable, enable, eval, ... (anche validate, marketplace, install, list).
- `claude plugin eval --help`: ESISTE (esegue casi in evals/ con baseline senza plugin, con-senza).
## Passo 1
- Negozio vero: .claude-plugin/marketplace.json (name ynoy, plugins sessioni e sforzo con "source": "./nome"). sforzo/ ha .claude-plugin/plugin.json, hooks/hooks.json, hooks/register.tsx, types/.
- Pagina ufficiale hook: https://code.claude.com/docs/en/plugins-reference. NON riuscita a leggerla (curl senza risultato utile); formato usato = hooks/hooks.json con {"hooks":{Evento:[{matcher,hooks:[{type:command,command}]}]}}, e ha funzionato.
## Passo 2-3
- Negozio: negozio/.claude-plugin/marketplace.json (negozio-prova) + negozio/kit-prova/{.claude-plugin/plugin.json, hooks/hooks.json, skills/saluto/SKILL.md}.
- `claude plugin validate negozio/kit-prova`: passato con avvisi (non letti nel dettaglio).
- Con CLAUDE_CONFIG_DIR=.../config: `plugin marketplace add <negozio>`, `plugin install kit-prova@negozio-prova` (scope user), `plugin list`: enabled, versione 0.0.1.
## Passo 4-5 (cartella progetto-vuoto, git init, haiku, --output-format json)
Avviso innocuo: "no stdin data in 3s" (risolto con `</dev/null`). Nessun errore di accesso.

| Chiamata | turni | input | lettura cache | scrittura cache | uscita | costo USD |
|---|---|---|---|---|---|---|
| 4: "Rispondi solo: OK", config-vuota, SENZA plugin | 1 | 2 | 26980 | 12008 | 4 | 0.002674 |
| 5a: echo ciao + OK, CON plugin | 2 | 4 | 67278 | 9659 | 115 | 0.002662 |
| 5b: elenco skill, CON plugin | 1 | 2 | 28881 | 10144 | 365 | 0.002500 |

Confronto pulito a 1 turno: senza plugin 26980+12008 = 38988 token di contesto; con plugin (5b) 28881+10144 = 39025. Differenza trascurabile (+37; la 5b ha però un prompt diverso). 5a ha 2 turni (uso di Bash), quindi non è confrontabile con la 4. Le due configurazioni non sono state provate con lo stesso identico prompt.

## Cosa è scattato (hook.log)
- Chiamata 5a: SessionStart, PreToolUse Bash, Stop: tutti e 3.
- Chiamata 5b (senza Bash): SessionStart, Stop (PreToolUse no, giusto).
- Skill: `kit-prova:saluto` compare in testa all'elenco (insieme alle skill di sistema).

## Non ha funzionato / da sapere
- Pagina doc non letta (vedi sopra). Avvisi di validate non esaminati.
- `claude plugin eval` non eseguito, solo verificato che esiste.
- Il costo/token qui includono il prompt di sistema e le skill predefinite; la sessione è su haiku.
