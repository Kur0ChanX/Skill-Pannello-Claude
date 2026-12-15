# Passi della chat per tipo (motore haiku, brief X2)

Finestra: da 2026-12-14T08:00:00Z (compreso) a 2026-12-15T08:30:00Z (escluso).
Righe JSON non lette: 0. Passi (risposte del modello, no sidechain): 706.

| categoria | chiamate | passi | % passi | dollari | % dollari |
|---|---:|---:|---:|---:|---:|
| prove e codice | 109 | 96.67 | 13.7 | 17.17 | 12.5 |
| riti di carta | 142 | 111.75 | 15.8 | 30.95 | 22.6 |
| riti di chat | 120 | 83.60 | 11.8 | 14.13 | 10.3 |
| pagina | 29 | 20.33 | 2.9 | 3.57 | 2.6 |
| salvataggi | 0 | 0.00 | 0.0 | 0.00 | 0.0 |
| documento del lavoro | 184 | 129.40 | 18.3 | 27.66 | 20.2 |
| foto | 8 | 6.83 | 1.0 | 0.66 | 0.5 |
| aiutanti | 52 | 21.75 | 3.1 | 5.68 | 4.1 |
| skill | 17 | 11.00 | 1.6 | 2.11 | 1.5 |
| letture | 44 | 40.50 | 5.7 | 7.37 | 5.4 |
| altro | 123 | 107.17 | 15.2 | 20.26 | 14.8 |
| solo testo | 0 | 77.00 | 10.9 | 7.61 | 5.5 |
| **totale** | 828 | 706.00 | 100.0 | 137.18 | 100.0 |

Passi con message.model diverso da Fable (claude-fable-5-2): 332
  claude-fable-5-2: 374
  claude-opus-5-5: 332

## I 10 strumenti più usati
- Bash: 544
- Edit: 70
- Agent: 50
- mcp__claude-code-remote__set_session_title: 33
- ArtifactData: 27
- mcp__claude-code-remote__send_later: 19
- ReadNotifications: 18
- ToolSearch: 12
- Write: 10
- WrapUp: 8

## Controlli
- somma passi per categoria = passi totali: True (706.000000 vs 706)
- somma dollari per categoria = totale: True (137.177361 vs 137.177361)
- somma chiamate per categoria = chiamate totali: 828

## Altro: nomi di strumento finiti in categoria 11
- Bash: 110
- mcp__claude-code-remote__send_message: 6
- Write: 4
- Edit: 3

## Casi di confine

## Blocchi degli hook
(a) chiamate negate da hook (permissionDecision: reject, source: hook): 9 (record 9)
  - Bash: 5
  - mcp__claude-code-remote__set_session_title: 3
  - mcp__claude-code-remote__list_sessions: 1
  codici di motivo: {'hook:PreToolUse': 9}
  (non contate: rifiuti da configurazione, source diverso da hook: 3)
(b) fine turno respinti (attachment.type == hook_blocking_error, hookEvent == Stop): 2
  (hook_blocking_error con hookEvent PreToolUse nella finestra: 0)
  - fine turno respinto alla riga 15522: passi dopo = 4, dollari = 0.42, chiuso da: fine turno accettato
  - fine turno respinto alla riga 17781: passi dopo = 3, dollari = 0.25, chiuso da: fine turno accettato
(c) passi dopo fine turno respinto: 7, dollari: 0.68

## Schemi di ricerca
- (a) user con permissionDecision.decision == "reject" e permissionDecision.source == "hook"; nome strumento risolto da tool_result.tool_use_id
- (b) attachment.type == "hook_blocking_error" e attachment.hookEvent == "Stop"
- (c) dopo ogni (b): primo system.subtype == "stop_hook_summary" successivo = inizio; chiusura = il successivo stop_hook_summary oppure un user senza isMeta, senza origin non umano, non solo tool_result; passi = message.id di risposte main con prima riga in (inizio, chiusura)
