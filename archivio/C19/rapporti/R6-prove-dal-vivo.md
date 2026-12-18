# R6 · Prove dal vivo di Claude Code (18/12/2026)
Versione: `claude --version` = 2.1.353. Motore: haiku (`claude-haiku-5-5`), `claude -p ... </dev/null`, `timeout 120`.
Progetto finto: /tmp/claude-0/s/221577547265/scratchpad/r6/proj (git init, `.claude/settings.json` cambiato a ogni prova). Hook che salva lo stdin: proj/h.sh -> r6/log/.
Doc: https://code.claude.com/docs/en/hooks (letta oggi, estratti). R5 letto.

| Prova | Esito | Una riga |
|---|---|---|
| P1 sessionTitle | FUNZIONA | UserPromptSubmit e SessionStart: il titolo finisce nel file della sessione come riga `custom-title`. |
| P1b elenco claude.ai | NON PROVABILE QUI | Se cambia anche il titolo nell'elenco delle chat su claude.ai: non provabile da qui. |
| P2 Stop | FUNZIONA | `last_assistant_message` arriva; `decision:block`+`reason` fa un secondo giro; `stop_hook_active` è true al secondo. |
| P3 `if` | FUNZIONA | `Bash(git push *)`: l'hook con `if` parte solo su `git push`; quello senza `if` parte su tutti e due. |
| P4 `updatedInput` | FUNZIONA | Il comando eseguito è quello riscritto (`seq 1 10 \| head -2` -> uscita 1, 2). |
| P5 rules con `paths` | NON PROVABILE QUI | Claude Code non carica `.claude/rules` se il progetto è nello scratchpad (debug, riga 112). Anche la regola senza `paths` non si è caricata. |
| P6 `async` | FUNZIONA (con nota) | Hook con sleep 5: totale 7 s senza async, 4 s con async. In `-p` l'hook async è stato fermato prima di finire. |
| P7 MessageDisplay | FUNZIONA | `displayContent` ha sostituito il testo mostrato (`result` di `-p`); il file della sessione ha il testo originale. |
| P8 PreCompact/PostCompact | FUNZIONA | Pre: lo stdout entra come istruzioni del riassunto. Post: riceve `compact_summary`; non aggiunge contesto. |

## P1 sessionTitle
- Config 1: UserPromptSubmit, comando `h.sh ups; echo '{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","sessionTitle":"TITOLO-UPS-PROVA"}}'`.
- Comando: `claude -p "rispondi solo OK" --model haiku --output-format json`.
- Visto: in `~/.claude/projects/-tmp-...-r6-proj/<id>.jsonl` 3 righe `{"type":"custom-title","customTitle":"TITOLO-UPS-PROVA","sessionId":...}`. Nell'uscita `--output-format json` il titolo NON compare (0 occorrenze di «TITOLO»; result «OK»).
- Config 2: SessionStart con `hookSpecificOutput.hookEventName:"SessionStart"`, `sessionTitle:"TITOLO-SS-PROVA"`. Stesso esito: 3 righe `custom-title` nel file; 0 nell'uscita json.
- Lo stdin di UserPromptSubmit non conteneva `session_title` (nessun titolo prima). Lo stdin di SessionStart: source "startup".
- Elenco chat su claude.ai: non provabile da qui.

## P2 Stop
- Config: Stop -> proj/stop.sh: salva stdin; se `stop_hook_active` è false stampa `{"decision":"block","reason":"Aggiungi alla risposta la parola BLOCCATO-DAL-HOOK."}`.
- Comando: `claude -p "rispondi solo OK" --model haiku --output-format json`.
- Visto: `num_turns` 2, result «OK BLOCCATO-DAL-HOOK». Hook chiamato 2 volte.
- Chiavi dello stdin: background_tasks, context_window, cwd, effort, hook_event_name, last_assistant_message, model, permission_mode, prompt_id, session_crons, session_id, stop_hook_active, transcript_path.
- Giro 1: `stop_hook_active` false, `last_assistant_message` «OK». Giro 2: true, «OK BLOCCATO-DAL-HOOK».

## P3 `if`
- Config: PreToolUse, matcher Bash, due hook: `{"if":"Bash(git push *)", comando h.sh pushif}` e `{comando h.sh senzaif}`.
- Comandi: `claude -p "esegui il comando: echo ciao" --allowedTools Bash` poi `... "esegui il comando: git push --dry-run origin x"`.
- Visto: dopo `echo ciao`: solo senzaif.0. Dopo `git push`: pushif.0 (tool_input.command = `git push --dry-run origin x`), senzaif.0, senzaif.1. Il git push è fallito (nessun remoto): irrilevante.

## P4 updatedInput
- Config: PreToolUse Bash -> upd.py stampa `{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"allow","updatedInput":{command: <originale> + " | head -2", ...}}}`; PostToolUse salva lo stdin.
- Comando: `claude -p "esegui il comando: seq 1 10" --allowedTools Bash --output-format json`.
- Visto: PostToolUse `tool_input.command` = `seq 1 10 | head -2`, `tool_response.stdout` = `1\n2`. Haiku ha detto che l'uscita era incompleta (ha visto solo 1, 2) e ha rilanciato il comando.
- `updatedInput` va dentro `hookSpecificOutput`; l'input va rimandato intero (qui copiato con description).

## P5 rules con paths
- Config: proj/.claude/rules/prova.md con `paths: ["src/**"]` e la parola PAPAVERO77; proj/.claude/rules/libera.md senza `paths` (GIRASOLE55); hook InstructionsLoaded.
- Comandi: domanda sola; «Leggi src/a.txt, poi dimmi la parola»; domanda sulla regola libera.
- Visto: risposta sempre «NESSUNA»; nessun file in log/ (InstructionsLoaded mai partito).
- Causa dal debug (`--debug-file`, r6/dbg.txt riga 112): `[CLAUDE.md] not loading .../proj/.claude/rules: it, or what it links to, is in a session's scratchpad ... To load it, move it out of that folder.`
- Per provarlo serve un progetto fuori dallo scratchpad: vietato dal brief. Esito: NON PROVABILE QUI. La documentazione (R5, M) promette il carico solo a file combaciante: non verificato.

## P6 async
- Config: PostToolUse Bash, `{"async":false|true,"command":"sleep 5; date +%s > log/fine-<modo>"}`.
- Comando: `claude -p "esegui il comando: echo ciao; date +%s" --allowedTools Bash`, tempo con `date`.
- Visto: async=false: 7 s, file `fine-false` scritto. async=true: 4 s, file `fine-true` NON scritto nemmeno dopo altri 6 s (l'hook è stato chiuso con l'uscita di `-p`). Una sola misura per modo.

## P7 MessageDisplay
- Doc: ingresso = campi comuni + turn_id, message_id, index, final, delta (righe nuove; in `claude -p` una sola chiamata col messaggio intero). Uscita = `hookSpecificOutput.displayContent` sostituisce il testo mostrato; solo visualizzazione: trascrizione e ciò che vede Claude restano originali; nessun blocco; `systemMessage` e `continue` scartati. Timeout 10 s.
- Config: MessageDisplay -> md.sh: salva stdin e stampa `{"hookSpecificOutput":{"hookEventName":"MessageDisplay","displayContent":"TESTO-SOSTITUITO"}}`.
- Comando: `claude -p "rispondi solo OK" --output-format json`.
- Visto: `result` = «TESTO-SOSTITUITO». Stdin: index 0, final true, delta «OK». Nel file della sessione: 0 occorrenze di «TESTO-SOSTITUITO», testo «OK».
- Non provato: la schermata interattiva (a pezzi, riga per riga).

## P8 PreCompact / PostCompact
- Doc: PreCompact riceve trigger (manual/auto) e custom_instructions (null se vuoto); stdout exit 0 = istruzioni per il riassunto (sotto 10.000 caratteri); exit 2 o decision block blocca la compattazione; `systemMessage` e `continue` scartati. PostCompact riceve trigger e compact_summary; nessun controllo, solo effetti esterni.
- Config: PreCompact -> stampa «Nel riassunto scrivi la parola ZUCCA-COMPATTA.»; PostCompact salva stdin.
- Comandi: `claude -p "ricorda il numero 4242, rispondi solo OK"`, poi `claude -p "/compact" --continue`.
- Visto: pre chiavi: custom_instructions (null), cwd, hook_event_name, prompt_id, session_id, transcript_path, trigger=manual. post chiavi: compact_summary, cwd, hook_event_name, prompt_id, session_id, transcript_path, trigger. `compact_summary` inizia con «<summary>\nZUCCA-COMPATTA\n\n1. Primary Request...»: l'istruzione è entrata nel riassunto.
- Non provato: `trigger` auto.
