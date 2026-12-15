# Passi della chat per tipo (sonnet)

Finestra: 2026-12-14T08:00:00Z (compreso) - 2026-12-15T08:30:00Z (escluso). Prezzi Fable 15/12 per milione di token. Passi della chat principale (senza sidechain).

| categoria | chiamate | passi | % passi | dollari | % dollari |
|---|---:|---:|---:|---:|---:|
| prove e codice | 109 | 96.67 | 13.7% | 17.17 | 12.5% |
| riti di carta | 142 | 111.75 | 15.8% | 30.95 | 22.6% |
| riti di chat | 120 | 83.60 | 11.8% | 14.13 | 10.3% |
| pagina | 29 | 20.33 | 2.9% | 3.57 | 2.6% |
| salvataggi | 0 | 0.00 | 0.0% | 0.00 | 0.0% |
| documento del lavoro | 184 | 129.40 | 18.3% | 27.66 | 20.2% |
| foto | 8 | 6.83 | 1.0% | 0.66 | 0.5% |
| aiutanti | 52 | 21.75 | 3.1% | 5.68 | 4.1% |
| skill | 17 | 11.00 | 1.6% | 2.11 | 1.5% |
| letture | 34 | 31.00 | 4.4% | 4.84 | 3.5% |
| altro | 133 | 116.67 | 16.5% | 22.79 | 16.6% |
| solo testo | 0 | 77.00 | 10.9% | 7.61 | 5.5% |
| **totale** | 828 | 706.00 | 100.0% | 137.18 | 100.0% |

Totale: 706 passi, 828 chiamate, 137.18 dollari.

## 10 strumenti piu usati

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
- somma passi per categoria = 706.00, passi = 706: OK
- somma dollari per categoria = 137.1774, totale = 137.1774: OK
- somma chiamate per categoria = 828, chiamate = 828, blocchi tool_use contati per nome = 828: OK

## Modelli
- passi con modello diverso da Fable: 332 su 706
- modelli (nome: passi): {"claude-opus-5-5": 332, "claude-fable-5-2": 374}

## Blocchi degli hook

(a) Chiamate negate da PreToolUse: 9
    per strumento: {"mcp__claude-code-remote__set_session_title": 3, "Bash": 5, "mcp__claude-code-remote__list_sessions": 1}
    schema: record `type:user` con campo `permissionDecision.reasonCode == "hook:PreToolUse"` (decision reject, source hook); lo strumento = `tool_use` con lo stesso id del `tool_result` del record.
    controllo incrociato: tool_result con testo che inizia per `PreToolUse:` = 9
(b) Fine turno respinti da Stop: 20
    schema: record `type:system, subtype:stop_hook_summary` con `hookErrors` non vuoto (20); in piu `attachment.type == hook_blocking_error` con `hookEvent == Stop` (2 record, di cui 0 non gia coperti dal primo schema). I summary senza `hookErrors` (57) sono fine turno accettati.
(c) Passi dopo un respinto, prima del prossimo messaggio utente o fine turno accettato: 71 passi, 7.23 dollari
    chiusura degli episodi: {"fine turno accettato": 18, "messaggio utente": 2}
    schema: passi della chat principale con riga successiva al summary respinto e precedente al primo fra: nuovo respinto, summary accettato, record `user` non isMeta, senza toolUseResult e senza `tool_result` (messaggio vero).
    sicurezza: (a) alta se i due conteggi coincidono; (b) media-alta (la lettura «hookErrors = respinto» e dedotta dal fatto che subito dopo il modello riprende a lavorare); (c) media (dipende da come si riconosce il messaggio vero).

## Dubbi di interpretazione (chiamate toccate)
- Bash con primo pezzo git ma altri pezzi no (messaggi di commit su piu righe, ecc.) -> categoria altro: 10
- Bash con primo pezzo git ma altri pezzi no (messaggi di commit su piu righe, ecc.) -> categoria letture: 6
- Bash con primo pezzo git ma altri pezzi no (messaggi di commit su piu righe, ecc.) -> categoria prove e codice: 5
- Bash con primo pezzo git ma altri pezzi no (messaggi di commit su piu righe, ecc.) -> categoria riti di carta: 20
- Bash con primo pezzo git ma altri pezzi no (messaggi di commit su piu righe, ecc.) -> categoria documento del lavoro: 7
- cat10: letture solo se tolgo prima i pezzi cd/echo/true (ora vanno in «altro»): 10
- Bash con primo pezzo git ma altri pezzi no (messaggi di commit su piu righe, ecc.) -> categoria riti di chat: 3
- cat1 solo per «tsc» nel comando: 1

## Dettaglio

### 1. Dentro «riti di carta» (chiamata su piu percorsi = parti uguali; chiamate contate intere)

| percorso | chiamate | passi | dollari |
|---|---:|---:|---:|
| docs/DA-FARE | 88 | 56.68 | 14.01 |
| docs/CHI-FA-COSA | 9 | 4.92 | 2.05 |
| docs/ERRORI | 22 | 14.67 | 2.34 |
| docs/MESSAGGI-MARIO | 7 | 5.36 | 0.66 |
| docs/ULTIMA-RISPOSTA | 0 | 0.00 | 0.00 |
| docs/PROSSIMA-SESSIONE | 1 | 0.17 | 0.09 |
| docs/DIARIO | 2 | 0.67 | 0.18 |
| docs/per-il-kit/ | 23 | 19.17 | 3.79 |
| .claude/riassunti/ | 19 | 10.13 | 7.83 |
| (totale categoria) | 142 | 111.75 | 30.95 |
| di cui Bash col primo pezzo `git ` (salvataggi misti) | 20 | 12.42 | 4.35 |

### 2. Dentro «riti di chat»

| strumento o programma | chiamate | passi | dollari |
|---|---:|---:|---:|
| set_session_title | 33 | 19.42 | 3.66 |
| send_later | 19 | 9.37 | 1.80 |
| ReadNotifications | 18 | 13.50 | 2.23 |
| avvio-check.py | 12 | 8.37 | 1.56 |
| ponte-riassunto.py | 12 | 11.00 | 1.21 |
| WrapUp | 8 | 5.03 | 0.62 |
| cerca-chat.py | 8 | 6.50 | 1.56 |
| numero-scheda.py | 6 | 4.83 | 0.82 |
| PushNotification | 4 | 2.58 | 0.36 |
| delete_trigger | 1 | 1.00 | 0.09 |
| get_trigger | 1 | 1.00 | 0.08 |
| promesse.py | 1 | 1.00 | 0.14 |
| (totale categoria) | 120 | 83.60 | 14.13 |

### 3a. Stop respinti per hook (nome dedotto: indice «command hook N» di hookErrors = posizione N fra gli hook Stop di .claude/settings.json)

| hook | volte | passi dopo | dollari dopo |
|---|---:|---:|---:|
| hook 10 = promesse.py | 8 | 20.00 | 1.99 |
| hook 8 = titolo-giallo.py | 5 | 11.50 | 0.77 |
| hook 16 = da-solo.py | 2 | 4.00 | 0.22 |
| hook 5 = notifiche-lette.py | 2 | 7.00 | 1.13 |
| senza indice (blocco `hook_blocking_error`) | 2 | 7.00 | 0.68 |
| hook 11 = foto-chieste.py | 1 | 20.00 | 2.32 |
| hook 7 = domande-chiare.py | 1 | 1.50 | 0.12 |
| (totale) | 21 | 71.00 | 7.23 |

### 3b. PreToolUse negate: nome dell'hook

Nei record non c'e il nome dell'hook (solo `PreToolUse:<strumento> hook error`). Lo ricavo dal `matcher` in .claude/settings.json.

| strumento | negate | hook dedotto |
|---|---:|---|
| Bash | 5 | uno fra guardia.py, regole-prove.py, numeri-doppi.py, kit-push.py, piano.py, file-nuovi.py, file-vecchi.py (non si ricava dal nome) |
| mcp__claude-code-remote__set_session_title | 3 | titolo-forma.py (unico hook con quel matcher) |
| mcp__claude-code-remote__list_sessions | 1 | guardia.py (unico hook con quel matcher) |
- fra le Bash, 3 portano il codice «(E319» (copia vecchia): probabile file-vecchi.py, solo per somiglianza col nome; non provato.
- hook Stop con indice 16 e testo sui «cambiamenti non salvati»: il testo non e da-solo.py; l'indice 16 e il 16 di settings.json ma potrebbe essere un hook di piattaforma.
