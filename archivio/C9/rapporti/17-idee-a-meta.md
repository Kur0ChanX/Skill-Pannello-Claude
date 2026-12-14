# 17 · Idee rimaste a metà (giro 3 di C9)

Aiutante Opus, solo studio. Iniziato lun 14/12/2026 18:39 (ora di Roma, da `date`).
Nessun file del repo né di `~/.claude/` toccato. Esperimenti solo in `/tmp/claude-0/s/232122482971/scratchpad/c9/esperimenti/`.
Claude Code qui: 2.1.346. 15 lanci di `claude -p` con haiku, in cartelle vuote dello scratchpad (nessun hook del progetto; gli hook di prova solo in `hook-prova/`): **0,065 $ in tutto**.

## In una riga
Delle idee rimaste a metà ne ho provate 7 con esperimenti veri e 1 sulla guida e sui registri: 6 reggono (E1, E2, E4, E5, E6, E8), 1 è smontata (19-5: la memoria persa dopo 4 riassunti ha 4 cause vere, e nessuna è l'elenco degli strumenti scoperti), 1 è chiusa perché non serve (E7). In più il gemello conta male le cache rotte (`tools/gemello-token.py:276`) e gonfia S7 e S8 di ~40%. La cosa più utile da fare subito, senza toccare la mod: togliere agli aiutanti il server `claude-code-remote` con una riga nell'intestazione di `analista` e `cercatore` (E1-d: ~2,2 $/giorno, stima; e nessun aiutante può più scrivere alla chat o rinominarla). Poi le prove del kit 4 alla volta: da 293 a 84 secondi, stessi esiti (E8).

## Esperimenti

### E1 · C6 18-5: gli strumenti mai usati nel prompt (`Artifact`)

PROVA A, cosa fa un divieto (4 lanci `claude -p "rispondi ok" --model haiku --output-format stream-json --verbose`, cartella vuota):

| lancio | impostazione | strumenti | token della prima chiamata (entrata+scritti+letti) |
|---|---|---|---|
| r02 | nessuna | 39 | 39.055 |
| r03 | `--disallowedTools Artifact` | 36 | 26.034 (−13.021) |
| r04 | `--settings '{"permissions":{"deny":["Artifact"]}}'` | 36 | 26.034 (−13.021) |
| r05 | `--disallowedTools "ArtifactData,ArtifactComments"` | 37 | 38.420 (−635) |

- Il divieto col nome nudo **toglie davvero** lo strumento dal prompt (non lo nega soltanto). `deny` e `--disallowedTools` danno lo stesso numero.
- Ma `Artifact` si porta via la famiglia: spariscono anche `ArtifactData` e `ArtifactComments`. La guida lo dice: aggiungere `Artifact` a `permissions.deny` è uno dei tre modi per **spegnere gli artifact** (code.claude.com/docs/en/artifacts, «Disable artifacts», letta 14/12/2026). Quindi niente più schede `ArtifactData` (usate 24 volte in 2,4 giorni) né foto sulla pagina «Da fare».
- `Artifact` da solo ≈ 12.400 token (13.021 − 635), contati da haiku (Opus può contare un po' diverso: stima ±10%).

PROVA B, la chat principale di oggi (registro vivo, `pesi_strumenti`/`pesi-strumenti-chat.txt`, `usi_strumenti.py`):
- Ultima istantanea del prompt (riga 15615, dopo il riassunto delle 18:16): 33 strumenti caricati, 191.979 caratteri. `Artifact` 60.153 (31%), server `claude-code-remote` 62.328 (32%, 17 strumenti), `context7` 8.834.
- `Artifact` non compare mai tra i differiti (20 righe `deferred_tools_delta`): in questa chat è caricato intero a ogni passo.
- **La mod Sforzo lo ha già risolto** (0.9.4, 13/12 sera, `docs/lavori-in-corso/C8-risparmio-lucido.md:45`: `tool.describe` → `isDeferred` per Artifact, Workflow, ReportFindings, request_credential, update_trigger, confirm_repository_trust). Prova che funziona: nei registri degli aiutanti `Artifact` e `request_credential` sono **differiti in tutti i 24 aiutanti partiti dal 14/12 07:12 UTC** (questo compreso), e **caricati** in tutti i 22 di prima (`aiutanti_differiti.py`). La chat principale invece tiene il blocco strumenti dell'avvio (12/12) anche dopo 14 riassunti: l'effetto arriva solo alla prossima chat nuova.

CAUSA: confermata in parte. Nella chat principale quali strumenti sono differiti resta deciso all'avvio (12/12, prima della 0.9.4): dopo 5 riassunti con la mod già attiva (righe 9989-15562) `Artifact` è ancora caricato, con la stessa descrizione di 22.222 caratteri in tutte le 15 istantanee. Al riassunto il motore rifà le descrizioni (E3: `Read` cambiata il 12/12), ma non la scelta dei differiti. Perché esattamente: non provato (C8 dice «vale da una chat nuova», e i dati concordano).

RIMEDIO: nessun divieto (spegnerebbe le schede). Basta la mod già fatta; resta da **verificare alla prossima chat nuova**: nella prima riga `deferred_tools_delta` deve esserci `Artifact`.

✅ solo vantaggi (con la mod: lo strumento resta, serve un passo `ToolSearch` quando si usa; usato 0 volte in 2,4 giorni). Valore di questa chat finché vive: 12.400 token × 1.535 letture + 10 riscritture = **~2,1 $/giorno** (`conto_fisso.py … 12400`), che si prendono solo aprendo una chat nuova.

IDEA NUOVA (aperta, non provata dal vivo) · E1-c · differire anche gli altri strumenti mai o quasi mai usati: `add_repo` 6.355 car., `create_session` 5.982, `send_message` 5.328, `SendUserFile` 5.259, `context7` (2 strumenti, 8.834), `ListAgents` 3.516, `list_triggers` 4.442, `read_documentation` 3.881, `delete_trigger` 2.600, `get_trigger` 1.782, `subscribe/unsubscribe_pr_activity` 3.052. Usi in 2,4 giorni (chat + 45 aiutanti): 0 per 8 di loro, 2-10 per gli altri. Totale ~51.000 caratteri ≈ 10.500 token (stima a 4,85 caratteri per token, rapporto misurato su Artifact).
- Che si possa fare: la mod lo fa già per `request_credential` e `update_trigger` (strumenti MCP dello stesso server) → stesso meccanismo.
- Stima: chat ~1,8 $/giorno + aiutanti ~2,4 $/giorno (`conto_fisso.py`/`conto_fisso_aiutanti.py` con T=10.500; gli aiutanti con meno strumenti pesano meno: intervallo 1,4-4,2 $/giorno in tutto).
- Si sovrappone a E1-d (sotto): negli aiutanti 9 di questi strumenti sono del server remoto. Fatta E1-d, a E1-c resta soprattutto la chat principale (~1,8 $/giorno); `context7` negli aiutanti (~0,4 $/giorno, `conto_fisso_aiutanti.py R 1800`) lo lascerei, perché il cercatore lo usa per le versioni.
- ⚖️ prezzo piccolo: quando servono, un passo `ToolSearch` in più (~9 usi al giorno × ~0,03 $ a 150k di contesto ≈ 0,3 $/giorno, qualche secondo ciascuno). `Grep` e `Glob` li lascerei caricati (sono strumenti di base).

IDEA NUOVA (aperta, provata solo sulla guida e sui registri) · **E1-d · gli aiutanti senza il server `claude-code-remote`**:
- Negli aiutanti recenti (23 su 24 di quelli partiti dal 14/12 08:05 UTC in poi, ultima istantanea del prompt nel registro; `pesi_strumenti_aiutanti.py`) il blocco strumenti è di 24 strumenti e 80.548 caratteri: **43.646 (54%) sono i 13 strumenti caricati di `claude-code-remote`** (`add_repo` 6.355, `create_session` 5.982, `send_message` 5.328, `list_triggers` 4.442, `read_documentation` 3.881, `list_sessions` 3.536, `send_later` 3.485, …, `set_session_title` 750), `context7` 8.834. Gli altri 3 del server la mod li differisce già.
- Uso da parte degli aiutanti (46 registri, 2,2 giorni): **2 chiamate** in tutto (`get_session` senza argomenti, 14/12 13:22 e 14:10 UTC; `usi_remoto_aiutanti.py`). Tutti gli altri 0. E alcuni sono vietati dalle regole fisse degli aiutanti (`send_message` a `@parent`) o pericolosi in mano a un aiutante (`set_session_title` rinomina la chat principale, `create_session`, `add_repo`).
- Chi copre: dal 14/12 07:12 UTC la chat ha chiesto 25 aiutanti: **24 `analista` o `cercatore`**, 1 `general-purpose`; prima delle 07:12 erano tutti `general-purpose` (22). L'intestazione dei due file copre quindi quasi tutti gli aiutanti di oggi; un `general-purpose` resterebbe com'è.
- In più, un contrasto visto dal vivo: nel prompt di questo stesso aiutante c'è l'istruzione del server remoto «send that session one short message… Use this server's send_message tool with session_id "@parent"», che dice il contrario della regola fissa degli aiutanti («mai `send_message` a `@parent`»). Senza gli strumenti del server l'aiutante non può sbagliare. Dubbio: non so se con il divieto sparisce anche quel testo di istruzioni (poche centinaia di caratteri).
- Come: `disallowedTools: mcp__claude-code-remote` nell'intestazione di `.claude/agents/analista.md` e `cercatore.md` (oggi hanno solo `name`, `description`, `model`, `omitClaudeMd`). Guida code.claude.com/docs/en/sub-agents#restrict-which-tools-a-subagent-can-use (letta 14/12/2026): «Withhold one server's tools · `disallowedTools` · `mcp__github` or `mcp__github__*`»; il campo toglie lo strumento («remove»), come il divieto di E1. **Non tocca la mod**: si può fare prima di C1.
- Valore (stima): 43.646 car. ≈ 9.000 token a ogni chiamata di aiutante (4,85 car./token di E1; con 3,5 sarebbero 12.500) → `conto_fisso_aiutanti.py R 9000`: **~2,2 $/giorno** (1.755 chiamate di aiutanti in 2,2 giorni, 98% lette dalla memoria); 1,6 con 6.500 token, 3,0 con 12.500. Più: niente `send_message` a `@parent` né cambio di titolo per sbaglio, per codice e non per brief.
- Prezzo: gli aiutanti perdono `get_session` (vedere il proprio motore: 2 usi in 2,2 giorni; il motore si legge anche dal registro), `read_documentation` (la guida dell'ambiente: 0 usi) e `send_later` (0 usi). Quasi ✅. Prova da fare dopo il cambio: nel registro del primo aiutante nuovo, l'istantanea del prompt senza strumenti `mcp__claude-code-remote__*` (un lancio di aiutante vero, non provato qui: i 15 lanci `claude -p` erano finiti).

PROVA C, strumenti dei server MCP (server finto `mcp-finto/server.py`, 3 strumenti con descrizioni lunghe marcate `anthropic/alwaysLoad`, `--strict-mcp-config --mcp-config`):

| lancio | impostazione | token prima chiamata |
|---|---|---|
| r02 | senza server | 39.055 |
| r06 | server caricato all'avvio | 43.956 (+4.901) |
| r07 | + `permissions.deny: ["mcp__finto__uno"]` | 42.322 (−1.634, uno strumento in meno) |
| r08 | server con `"alwaysLoad": false` nella configurazione | 39.084 (+29: solo i nomi) |

- Anche per gli strumenti MCP il divieto del nome intero **toglie** la definizione; `alwaysLoad: false` li manda dietro la ricerca (code.claude.com/docs/en/mcp, «Defer a server's tools», letta 14/12/2026).
- `claude-code-remote` e `context7` arrivano dall'ambiente (non sono in `~/.claude.json`): Mario non può mettere `alwaysLoad: false` sulla loro configurazione. La strada è la mod (`tool.describe`), già provata.

### E1-bis · difetto nel gemello: «cache rotta» contata troppo (✔ provato)
PROVA: `python3 -I confronta_gemello.py` (scratchpad). Il gemello segna «ricostruzione» (`ricostr`, `tools/gemello-token.py:276`) **ogni chiamata con un motivo di cache mancata, anche se ha riscritto pochissimo**. Sul registro vivo: 42 chiamate segnate, ma **36 hanno riscritto meno del 10%** del contesto (29 `messages_changed`, 6 `unavailable`, 1 `previous_message_not_found`; nessuna tra 10% e 50%). Su quelle il gemello fa pagare la differenza di contesto a prezzo di scrittura (8 $/M) invece che di lettura (0,20 $/M): 40 volte di più.

Copia corretta nello scratchpad (`ricostr` solo se scrive più del 50% del contesto: 6 chiamate):

| scenario | gemello di oggi | copia corretta |
|---|---|---|
| S7 skill vecchie tolte dopo il riassunto | 6,85 $/giorno (4,71..8,71) | 3,92 (2,64..4,99) |
| S8 ponte più corto | 0,95 (0,32..1,21) | 0,56 (0,24..0,71) |
| Artifact tolto (11-14k token) | 4,46 (0,56..4,99) | 2,61 (1,72..2,92) |

Controllo indipendente: il conto diretto di E1 (2,14 $/giorno) sta vicino alla copia corretta, non all'originale.

CAUSA: confermata (riga 276 + conteggio).
RIMEDIO: in `tools/gemello-token.py:276` togliere `e['miss'] is not None or` (resta la soglia sulle scritture); in `tools/test-gemello-token.py` una chiamata «messages_changed, 59 token scritti» che non deve contare come ricostruzione.
✅ solo vantaggi (solo numeri più giusti). Effetto per Mario: le scelte fatte guardando S7 e S8 valevano circa il 40% in meno di quanto detto. Dubbio: per S7/S8 i token tolti stanno subito dopo il riassunto, quindi anche alcune delle 6 riscritture «vere» potrebbero non toccarli: anche la copia corretta può sovrastimare un poco.

### E2 · C6 18-4: `updatedToolOutput` accorcia l'esito di Bash? (✔ provato: sì)
PROVA: cartella `hook-prova/` con `.claude/settings.json` = un hook PostToolUse su Bash (`accorcia.py`) che risponde `{"hookSpecificOutput":{"hookEventName":"PostToolUse","updatedToolOutput":{"stdout":"ACCORCIATO-DAL-HOOK","stderr":"","interrupted":false,"isImage":false}}}`.
Comando: `claude -p "Usa lo strumento Bash per eseguire esattamente: seq 1 5 . Poi scrivi SOLO il testo esatto dell'esito che hai ricevuto…" --model haiku --allowedTools Bash --output-format stream-json --verbose`.
Esito: l'hook ha ricevuto `stdout "1\n2\n3\n4\n5"`; il modello ha risposto `"ACCORCIATO-DAL-HOOK"`; nel flusso il `tool_result` è già quello nuovo. La guida dice lo stesso (code.claude.com/docs/en/hooks, «PostToolUse decision control», letta 14/12/2026: «Prefer `updatedToolOutput`, which also works for built-in tools»; la forma per Bash è `stdout/stderr/interrupted/isImage`).

CAUSA: confermata. Il dubbio del 18-4 («vale solo per MCP?») è smontato.
Valore (registro vivo, `uscite_lunghe.py`, solo chat principale, 2,1 caratteri per token, eccesso riletto da ogni chiamata fino al riassunto):

| tetto | esiti oltre | eccesso | valore |
|---|---|---|---|
| 4.000 car. | 73 | 250k car. | ~0,72 $/giorno |
| 8.000 | 22 | 82k | ~0,25 $/giorno |
| 12.000 | 6 | 34k | ~0,11 $/giorno |

⚖️ con un prezzo: la chat non vede le righe tagliate (rischio di lavorare su un esito monco) e deve rileggerle a pezzi dal file (~0,03 $ a rilettura a 150k di contesto). Con tetto 8.000 e coda «tagliato, N caratteri in FILE» il guadagno netto è ~0,2 $/giorno: piccolo. Oggi c'è già un avviso (`USCITA ENORME (C433)` dopo l'uscita). C8 aveva già rimandato la stessa idea nella mod (`tool.call`, valore piccolo): **confermo la scelta**; ora si sa che anche un hook può farlo, senza toccare la mod.

### E3 · C6 19-5: l'elenco degli strumenti scoperti rompe la memoria dopo il riassunto? (✘ smontata, con la causa vera di tutti e 4 i casi)
PROVA 1, registro vivo (`r19_5_riassunti.py`, `r19_5_snapshot.py`, `r19_5_pausa.py`): 14 riassunti; la prima chiamata dopo legge 42-51k (il prefisso fisso) in 10 casi, **0 in 4**:

| riassunto | letto dopo | causa trovata |
|---|---|---|
| 12/12 22:52 | 0 | **blocco strumenti cambiato dal motore**: la descrizione di `Read` passa da «Reads up to 2000 lines by default» a «By default, returns up to 25,000 tokens a call…» (istantanee 951 → 2415; `r19_5_strumenti.py` dice «cambiati: ['Read']», poi ['Bash'] ai due cambi di motore); stesso modello, stesso prompt di sistema, pausa 3 min |
| 13/12 07:03 | 0 | prompt di sistema cambiato: cambio Opus→Fable alle 06:52; il prompt nuovo si fissa solo al riassunto (istantanea `964f84c4`) |
| 13/12 15:23 | 0 | idem al contrario: Fable→Opus alle 15:05, prompt rifatto al riassunto (`eea44d47`) |
| 14/12 13:16 | 0 | pausa di 288 minuti prima del riassunto: memoria scaduta (dura 1 ora) |

- 13/12 08:14: l'elenco degli scoperti cambia (+`TaskList`, +`web_fetch`) e la memoria **regge** (letto 50.634) → l'elenco da solo non rompe.

PROVA 2, esperimento (`claude -p`, haiku): sessione che carica `WebSearch` con ToolSearch (r10), poi `/compact` sulla stessa sessione (r12), poi «rispondi ok» (r13). Registro della prova: `preCompactDiscoveredTools ['WebSearch']`, dopo il riassunto `loadedBeforeSummaryNames ['WebSearch']`, e la prima chiamata **legge 28.871** = lo stesso prefisso letto prima (r10). Anche caricare `WebSearch` o `Monitor` a metà turno non rompe niente (r10, r11: la chiamata dopo legge tutto, 39.097).

CAUSA: l'ipotesi 19-5 è **smontata** (C8 13/12 20:08 l'aveva già detta smentita a occhio; qui c'è l'esperimento e la causa vera di **tutti e 4** i casi). Il blocco strumenti e il prompt di sistema si rifanno solo al riassunto (`prompt_snapshot`; impronta del blocco strumenti con `r19_5_strumenti.py`); se nel frattempo è cambiato qualcosa, la memoria si perde lì:
- una descrizione di strumento cambiata dal motore stesso durante la chat (`Read`, 12/12): non dipende dal kit, non si evita;
- un cambio di motore (13/12 due volte): oltre al prompt cambia anche la descrizione di `Bash` (su Fable ha 327 caratteri in più, «IMPORTANT: Avoid using this tool to run `find`, `grep`…»). **Cambiare motore a metà chat costa due volte**: subito (memoria per motore) e di nuovo al riassunto dopo;
- una pausa oltre l'ora (14/12): la memoria scade.
RIMEDIO 19-5 («caricare gli strumenti dall'avvio»): non serve. Costo di una memoria persa così: ~49k token di prefisso scritti invece che letti ≈ 0,38 $ su Opus (49k × 7,8 $/M), 0,77 $ su Fable (× 15,8 $/M).
✅ niente da fare (non spendere tempo su 19-5). Effetto per Mario: nessuno.

Nota: le ore della tabella E3 sono UTC (come nel registro); ora di Roma = UTC + 1.

### E4 · C9-2-1 e C9-2-2: lo stato degli hook si perde quando scrivono in tanti insieme (✔ provato: sì)
Il 07 le aveva date «IPOTESI non riprodotte, ✅ `os.replace` non costa nulla», ma **non sono mai state fatte**: oggi `os.replace` c'è solo in `da-solo.py`, `ponte-riassunto.py`, `riquadro-sessioni.py`; `open(...,'w')` resta in 7 hook (handoff-check 9 volte, spreco-token 3, avvio-check 3, …).
PROVA: copia di `spreco-token.py` in `esperimenti/gara/codice/` con un finto progetto (`CLAUDE_PROJECT_DIR` nello scratchpad, `SPRECO_NO_GIT=1`). `gara.py N P` lancia N volte `spreco-token.py tool`, P alla volta, ognuno con un comando diverso: alla fine il file di stato dovrebbe avere N voci.

| versione | 60 lanci, 1 alla volta | 30 lanci, 3 insieme (3 volte) | 60 lanci, 6 insieme | 120 lanci, 6 insieme |
|---|---|---|---|---|
| hook di oggi (`open('w')`) | 60 salvate | 30, 30, 30 | **16 (44 perse)** | **4 (116 perse)** |
| con file temporaneo + `os.replace` | — | — | 57 (3 perse) | 111 (9 perse) |
| `os.replace` + `flock` attorno a leggi-cambia-scrivi | — | — | **60** | **120** |

CAUSA: confermata. Due cose diverse: (1) un lettore trova il file a metà scrittura → `json.load` fallisce → lo stato riparte da `{}` (le perdite enormi); (2) leggi-cambia-scrivi in due insieme → vince l'ultimo (le poche perdite che restano con il solo `os.replace`). Il 07 diceva che basta `os.replace`: **non basta**, serve anche il lucchetto (`flock`, come già fa `tools/cerca-chat.py`).
Quando capita dal vivo: più strumenti chiamati in parallelo nello stesso messaggio (i PostToolUse partono quasi insieme) e aiutanti in parallelo, che scrivono lo stesso file di stato della chat madre (stesso `session_id`, C9-2-1). Con 3 insieme non ho visto perdite; con 6 sì. Effetto: tetti «al massimo 2 avvisi» e «già detto» che ripartono da zero → avvisi ripetuti; contatore «stesso comando N volte» che non arriva mai a N.
RIMEDIO: una funzione comune `scrivi_json(percorso, dati)` (temporaneo + `os.replace`) e, dove leggono-cambiano-scrivono in tanti, `flock` su un file `.lock`; prima `spreco-token.py` e `handoff-check.py`. Prova: la `gara.py` stessa (60 lanci, 6 insieme → 60).
Danno dal vivo: **non misurato** (nel registro della chat principale 0 avvisi «USCITA ENORME»: stanno negli aiutanti; contare lì i doppioni è il prossimo passo).
✅ solo vantaggi (nessun testo in più nella chat; il lucchetto aspetta millisecondi). Valore in $: piccolo e non misurato (meno avvisi doppi); valore vero = gli avvisi «una volta sola» tornano a valere.

### E5 · C6 01-1: `updatedInput` (titolo col « ❓N» corretto dall'hook) funziona dal vivo? (✔ provato: sì)
- `docs/per-il-kit/LEGGIMI.md:56` dice ancora «Mai provato dal vivo: resta spento finché Mod Claude non lo prova». Ma in `.claude/progetto.json` è acceso (`titolo_auto: segno true, verde true`).
- PROVA dal registro vivo: riga 14418, 14/12 15:10:58 UTC: il modello chiede `🟢 🧩 Principale r15 · lavoro da solo`, `set_session_title` risponde `🟢 🧩 Principale r15 ❓1 · lavoro da solo`. L'hook `titolo-forma.py` ha aggiunto il « ❓1» da solo. Su 107 titoli è l'unico caso in cui serviva.
- PROVA in laboratorio (r14): hook PreToolUse che risponde `updatedInput: {"command": "echo RISCRITTO-DAL-HOOK"}`; il modello chiede `echo ORIGINALE`, l'esito è `RISCRITTO-DAL-HOOK`.
- RIMEDIO: aggiornare la riga 56 di LEGGIMI («provato dal vivo il 14/12, 1 caso») perché la chat del kit possa accenderlo anche negli altri progetti. ✅ solo vantaggi (solo un testo). Valore: ogni titolo corretto evita un fine turno respinto (~0,04 $ secondo 07) e il giro che ne segue.

### E6 · C9-3-4 e C6 13 «Hook PostCompact»: vede il riassunto? Arriva prima del ponte? (✔ provato)
PROVA (r15): nella stessa cartella, hook di registro su PreCompact, SessionStart (`compact`) e PostCompact; `claude -p "/compact" --resume <sessione>`. `ordine.log`:
- +0,00 s PreCompact (`trigger manual`)
- +4,84 s SessionStart `source=compact` (qui gira il ponte «dopo»)
- +4,87 s PostCompact, con `compact_summary` di 2.862 caratteri.
Guida (code.claude.com/docs/en/hooks, «PostCompact input», letta 14/12/2026): riceve `trigger` e `compact_summary`; «PostCompact hooks have no decision control».

CAUSA: confermata per l'ordine. PostCompact vede il riassunto intero, ma arriva **dopo** il ponte e non può scrivere nella chat. Questo concorda con C9-03 («non contate» 5/5: quando gira il ponte il riassunto non è ancora nel registro); il registro nel momento esatto del SessionStart non l'ho guardato.
RIMEDIO: un hook PostCompact piccolo che (a) conta PROVATA/IPOTESI e le parti mancanti nel `compact_summary` e lo scrive nel diario `riassunti.jsonl` (voto vero, zero token); (b) se manca qualcosa di grave, lascia un file che il primo `UserPromptSubmit` dopo il riassunto trasforma in una riga «MANCA NEL RIASSUNTO: …». E togliere dal ponte il conto che non conta mai.
✅ (a) solo vantaggi (zero token, solo diario). ⚖️ (b) qualche decina di token al primo messaggio dopo un riassunto, solo quando manca qualcosa. Dubbio: un solo lancio; 30 ms fra SessionStart e PostCompact (potrebbero partire quasi insieme: l'ordine va ricontrollato nel diario dal vivo).

### E7 · C9-03 «`autoCompactWindow` nel frontmatter di cercatore e analista: da verificare» (✔ verificato sulla guida)
Guida code.claude.com/docs/en/sub-agents#auto-compaction (letta 14/12/2026): «set `autoCompactWindow` in its frontmatter to a token count of `100000` or more. Requires Claude Code v2.1.296 or later». Qui c'è la 2.1.346: si può. Non l'ho provato dal vivo. Serve solo se gli aiutanti arrivano a riassumersi. Misura: 1 aiutante su 46 di questa chat è arrivato a un riassunto (`grep compact_boundary subagents/*.jsonl`): valore quasi nullo, **chiusa**.

### E8 · C6 02-8: le prove del kit in parallelo (✔ provato)
PROVA: copia del repo nello scratchpad (`batteria/repo`, `git remote remove origin`, `HOME` finta e vuota), `batteria/lancia.sh`: le 60 `tools/test-*.py` prima in fila, poi 4 alla volta (`xargs -P 4`), `timeout 240` ciascuna (nel registro la chat usa 240 o 300).
- In fila: **293 s** (somma dei 60 tempi, `batteria/fila.txt`: 292,6 s). Dal registro: 17 batterie intere in 2,4 giorni, ~7 al giorno.
- 4 alla volta: **84 s** (`batteria/tempi.txt`), cioè il tempo della prova più lenta (`test-avvio-check.py` 83,8 s anche da sola). Le prove non si rallentano a vicenda: la somma dei tempi delle singole prove resta 292,7 s (`batteria/par4.txt`). Oltre 4 non si guadagna, finché `test-avvio-check.py` resta intera.
- Esiti identici: per tutte le 60 l'ultima riga è uguale in fila e in parallelo; copia del repo pulita dopo (0 file cambiati); `HOME` finta ancora vuota.
- Una rossa in tutti e due i giri, `test-guardia.py` (6 su 266, `add_repo` di un repo estraneo «atteso ask/deny, avuto passa»): **colpa della mia copia senza `origin`** (la guardia non sa qual è il repo di casa). Nel repo vero la stessa prova è verde (C9-15: 266/266). Dubbio piccolo: senza `origin` la guardia lascia passare: un caso raro (repo senza remote), ma è un «fallisce aperto».

CAUSA: confermata (le prove non si pestano i piedi in questo giro).
RIMEDIO: `tools/tutte-le-prove.py` (o una riga nella skill `pr`/`nuova-funzione`): lancia le prove 4 alla volta, stampa solo le rosse e il totale. E spezzare `test-avvio-check.py` (84 s) porterebbe la batteria sotto il minuto.
✅ solo vantaggi (stessi esiti; il contenitore ha 4 processori, `nproc` = 4). Effetto per Mario: ~3,5 minuti in meno a batteria, ~25 minuti al giorno di attesa in meno nei giorni come questi (stima: 7 batterie al giorno, solo quando la chat aspetta la batteria). Dubbio: un solo giro; due prove che usano lo stesso file temporaneo potrebbero urtarsi in futuro (oggi no).

## Inventario (idee nate «non provate», «ipotesi», «da verificare»)
Legenda stato: **FATTA** (commit) · **TOLTA** (dove e perché) · **PROVATA ORA** / **SMONTATA ORA** (esperimento di questo rapporto) · **APERTA** (col motivo). Fonti: `grep -n` dei marcatori nei 38 rapporti (`esperimenti/marcatori-c6.txt`, `marcatori-c9.txt`: 149 + 96 righe), C6 §F2, C8, C9 «Giro 2» e «DECISIONI», `git log`.

| idea | rapporto | stato oggi | prova |
|---|---|---|---|
| ❓N corretto dall'hook (`updatedInput`) | C6 01-1 | FATTA (e403ee4) e **PROVATA ORA dal vivo** | E5: riga 14418 del registro; r14 |
| Verde a inizio turno (`sessionTitle`) | C6 01-2 | FATTA in prova (e403ee4) | effetto sul titolo di claude.ai: APERTA, serve l'occhio di Mario (non è nel registro) |
| Avvisi ripetuti, C458, ora nel futuro | C6 01-3…6 | FATTA (patch «avvisi», C6 r8) | C6 doc |
| Centralino unico degli hook | C6 02-4 | SMONTATA nel rapporto stesso | 02 |
| `handoff-check stop` e `foto-check` senza `timeout` | C6 02-7 | APERTA (in parte): c'è il paracadute `[ -f ] || exit 1` (85a4728), il `timeout` no | `settings.json`: timeout None. Valore piccolo (hook da 0,1-0,5 s, C9-02) |
| Prove in parallelo | C6 02-8 | **PROVATA ORA**: 293 s → 84 s, esiti uguali | E8 |
| «Causa provata» difesa a monte | C6 03-6 | APERTA → strada nuova con E6 | E6 |
| Aiutanti ereditano Max | C6 04-4 | FATTA (Sforzo 0.8.2; `workflow-motore.py` 1f09a6b) | C6 doc, C9 15 |
| Codice morto della strada Haiku | C6 04-5 | APERTA: mod intoccabile fino a C1 | C9 «Vincoli» |
| Regola delle consegne in conflitto | C6 05-1 | FATTA col sì di Mario (af57430) | git |
| Regole spostate nelle skill | C6 05-2 | SMONTATA nel rapporto | 05 |
| Mod che mette il titolo a fine turno | C6 06-2 | APERTA: aspetta la prova di `$.mcp.call` in cloud | C6 doc |
| Notifica sul telefono (`untilBack`) | C6 06-3 | APERTA: serve il telefono di Mario | 06 |
| Livello per tipo di aiutante | C6 06-4 | FATTA in altra forma (cercatore/analista, 6d66db5) | C8 |
| Guardia dentro la mod | C6 06-5 | TOLTA nel rapporto (la mod fallisce «aperta») | 06 |
| Skill senza «quando usarla» | C6 07-1 | FATTA, causa vera trovata (f0aa2bc) | git |
| «Promessa» su chi fa l'azione | C6 07-2 / 17-4 | FATTA (26c6b5c) | git |
| Guardia «stamperebbe tutte le variabili» su script di lettura | C6 08-4 | APERTA, e **ancora viva**: oggi ha fermato il mio `env \| grep … \| sed 's/=.*/=<nascosto>/'` (che nascondeva i valori) | mia prima chiamata di oggi |
| Ora a memoria | C6 08-8 | FATTA (`ora-futura`, 2ba1279) | git |
| Finestra 395k contro 301k | C6 09-7 | CHIUSA (C9-2-4: la rete a 355k non scatta; C9-03: non toccare) | C9 07 |
| Consigliere al posto del cambio di motore | C6 09-8 | APERTA; dato nuovo a favore: ogni cambio di motore costa una seconda memoria persa al riassunto dopo (E3) | E3 |
| Avviso prima del cambio di motore | C6 09-9 | APERTA (`PreModelSwitch` solo sul manuale, C9 07) | non si prova con `claude -p` |
| Meno processi / hook in sottofondo | C6 09-11, 09-12 | APERTE, valore piccolo (hook veloci, C9-02) | C9-02 |
| Heredoc conta come comando | C6 10-3 | TOLTA (allenta un controllo, C6 doc) | C6 doc |
| Regola del ramo su GitHub | C6 10-5 / 22-2 | FATTA con Mario (foto `github-regola`) | archivio/C6 |
| Scorta propria a ogni riavvio | C6 11-2 | FATTA (a5cea33; dopo il riassunto 6dd4905) | git |
| Troppe scorte con gli aiutanti | C6 11-6 | APERTA in parte (02-2 fatta, b3fec7d): 156 commit «Scorta automatica» il 13/12 | `git log` |
| Hook di Stop che riaprono il turno | C6 12-6 / 22-5 | IN CORSO (C8: conto dei respinti del 14-15/12, sveglia 16/12) | C8 |
| Prezzi dentro la mod | C6 12-8 | FATTA in altra forma (spesa vera, Sforzo 0.9.1, fbae478) | git |
| Riassunto a cache calda prima della pausa | C6 13-4b / 19-6 | FATTA (battito 0.9.6 + riassunto preparato del motore, C8) | C8 |
| Etichetta PROVATA/IPOTESI nel ponte | C6 13-5 | FATTA ma **non conta mai** (C9-03: 5/5) → causa e rimedio in E6 | E6 |
| Hook PostCompact | C6 13 tabella / C9-3-4 | **PROVATA ORA**: vede il riassunto, arriva dopo il ponte, non scrive in chat | E6 |
| Memoria letta 0 dopo i riassunti 2 e 4 | C6 13 / 19-5 | **SMONTATA ORA** (l'ipotesi degli strumenti); trovate le cause vere di tutti e 4 i casi | E3 |
| 4 turni a Medio | C6 14-4 | APERTA (scatola nera della mod) | — |
| «Genialità» come correzione | C6 14-6 | non verificata da me | — |
| Prove mancanti, fusibili | C6 15, 16 | FATTE (a9d2304, 1247da2, 85a4728, 4352767) | git |
| Ordini di modo non scritti | C6 17-1 | FATTA in parte («da solo» in `.git/da-solo/`, C9 B14) | C9 |
| Scelta «0 · non ho capito» | C6 17-6 | APERTA: 0 righe in `domande` e `domande-chiare.py` | `grep -c` = 0 |
| Livello medium per i passi di sola esecuzione | C6 18-1 | TOLTA (il livello per passo non arriva al motore, 04-1; C8 «DA NON FARE») | C8 |
| Tanti `sed` piccoli | C6 18-2 | TOLTA (raffica, C9 DECISIONI) | C9 |
| Tetto agli esiti di Bash (`updatedToolOutput`) | C6 18-3/18-4 | **PROVATA ORA**: funziona su Bash; valore piccolo, la scelta di C8 (rimandata) regge | E2 |
| Strumenti mai usati (`Artifact`) | C6 18-5 | FATTA dalla mod (0.9.4) e **PROVATA ORA** negli aiutanti; `deny` **smontato** come rimedio | E1 |
| Caratteri per token | C6 18-6 | CHIUSA (misura 14/12 14:51: 1,8 e 2,1) | C9 |
| Foto più piccole | C6 18-7 | TOLTA (C8: le foto sono lavoro vero) | C8 |
| Pause lunghe a chat piena | C6 19-1 | FATTA (battito, C8) | C8 |
| Limite ≠ dollari | C6 19-2 | APERTA; ora misurabile (Sforzo 0.9.1 salva `rateLimits` e spesa vera) | — |
| Cambio motore dopo una pausa | C6 19-4 | spiegata in parte da E3 | E3 |
| Costo degli aiutanti | C6 19-7 | CHIUSA (C9-06, gemello) | C9 |
| Versione rotta del pannello | C6 20-7 | FATTA (6529517) | git |
| Tante chat sul PC | C6 20-8, 20-9 | APERTA «con Mario, dopo» | C6 doc |
| Risposta nascosta dietro un blocco | C6 21-1 / C9-1-1 | APERTA: serve la foto di Mario | C9 |
| Testi intermedi sul telefono | C6 21-3 | APERTA: idem | — |
| Trascrizione riletta da tanti processi | C6 22-6 | APERTA (C9-p in DA-FARE, bassa) | DA-FARE |
| Misure in una mod, padrone di ogni 🔒 | C6 22-9, 22-10 | APERTE (architettura) | — |
| Riquadro che arriva nel cloud e sul telefono | C9-01 riga 109 | APERTA: serve il telefono | — |
| Stato degli hook senza protezione | C9-2-1, 2-2 | **PROVATA ORA**: perdite vere con 6 insieme; segnata ✅ nel 07 ma **mai fatta** | E4 |
| Scorta con la rete lenta, «ultimo ok» | C9-2-3 | APERTA: ✅ nel 07 ma **mai fatta** (`scorta-ultimo-ok` non c'è) | `grep` = 0 |
| Quattro «inizio turno» | C9-2-5 | APERTA (⚖️, 07) | — |
| Ponte che ripete il riassunto | C9-2-7 / C9-3-3 | APERTA; il suo valore (S8) era gonfiato del ~40% | E1-bis |
| Gara avvio-check / kit-check | C9-2-9 | APERTA (07: «prima la misura») | — |
| Skill vecchie dopo il riassunto | C9-3-1 | APERTA ⚖️ (mod dopo C1); valore 3,9 $/giorno, non 6,85 | E1-bis |
| Riassunto a fine turno | C9-3-2 | APERTA: domanda 3 a Mario dopo C1 | C9 |
| `autoCompactWindow` per gli aiutanti | C9-03 riga 222 | CHIUSA (si può dalla 2.1.296; 1 aiutante su 46 si riassume) | E7 |
| Aiutanti dei Workflow senza Fable | C9-4-2 | FATTA (`workflow-motore.py`); `agent.spawn` TOLTA | C9 DECISIONI |
| Ragionamento vecchio tolto (94 blocchi) | C9-04 riga 322 | APERTA, causa ignota | 07 |
| 21 $ fuori dai registri | C9-07 | APERTA (ipotesi: classificatore auto) | — |
| «Giro di servizio» 0,65 × contesto nel gemello | C9-08 riga 178 | APERTA; e nuovo difetto del gemello trovato (E1-bis) | E1-bis |
| Analista senza CLAUDE.md | C9-09 P2 | FATTA (DECISIONI; questo aiutante non riceve CLAUDE.md) | brief |
| Descrizioni delle skill a 400 | C9-09 P4 | TOLTA (DECISIONI) | C9 |
| `agent.spawn` nella mod | C9-10 A | TOLTA (DECISIONI) | C9 |
| Skill «in tasca» | C9-11 | APERTA: domanda a Mario dopo C1 | C9 |
| Suggerimenti grigi spenti | C9-11 | CHIUSA (B16 = 3: restano) | C9 |
| Aiutanti con la copia vecchia delle regole | C9-12 riga 125 | PROVATA (dubbio 3, fdd73ea) | git |
| Ponte «prima» lento | C9-12 riga 51 | PROVATA (dubbio 2, 1f1b921) | git |
| Skill lanciata da Mario con `/nome` non passa da `tool.call` | C9-12 tecnica riga 85 | APERTA (mod) | — |
| `UserPromptSubmit` sui messaggi in coda | C9-13 riga 91 | APERTA: con `claude -p` non si mette un messaggio in coda | — |
| Scorta unita dopo il riassunto | C9-14 riga 57 | FATTA (6dd4905) | git |
| Un secondo repo spegne gli hook | C9-14 riga 73 | APERTA | — |
| `onFailure` con guardia lenta | C9-15 riga 71 | FATTA in parte (`workflow-mario`, 5b35612); dal vivo APERTA | git |
| **Nuova**: differire altri ~15 strumenti mai usati | questo rapporto | APERTA ⚖️ piccola (mod, dopo C1) | E1-c |
| **Nuova**: aiutanti senza il server `claude-code-remote` | questo rapporto | APERTA, quasi ✅ (intestazione degli aiutanti, non la mod) | E1-d |
| **Nuova**: difetto `ricostr` del gemello | questo rapporto | PROVATA ORA ✅ | E1-bis |

## Aperte ordinate per valore (stime dichiarate)
Prima le ✅ che si fanno subito, poi quelle che chiedono la mod o una scelta.

| # | idea | valore | come lo so | tipo | chi e quando |
|---|---|---|---|---|---|
| 1 | **E1-d aiutanti senza `claude-code-remote`** (una riga nell'intestazione di `analista` e `cercatore`) | ~2,2 $/giorno (1,6-3,0) + gli aiutanti non possono più scrivere alla chat né rinominarla | stima: `conto_fisso_aiutanti.py` con 9.000 token; pesi e usi misurati nei registri; guida letta | quasi ✅ (perdono `get_session`: 2 usi in 2,2 giorni) | Claude (kit), **subito, senza la mod**; verifica sull'istantanea del primo aiutante dopo |
| 2 | `Artifact` già differito, ma solo nelle chat nuove | ~2,1 $/giorno finché vive questa chat | conto diretto, 1.535 letture | ✅ | basta la prossima chat nuova; verifica: `Artifact` nella prima riga `deferred_tools_delta` |
| 3 | E8 prove in parallelo, 4 alla volta | 293 s → 84 s a batteria: ~25 minuti al giorno di attesa in meno (stima, 7 batterie al giorno) | batteria vera, esiti uguali | ✅ | Claude (kit) |
| 4 | C9-3-1 skill vecchie tolte al riassunto | 3,9 $/giorno (2,6-5,0) | gemello corretto (E1-bis) | ⚖️ (07) | dopo C1 (mod) |
| 5 | E1-c differire altri ~15 strumenti mai usati (mod `tool.describe`) | ~1,8 $/giorno dopo E1-d (1,4-4,2 senza) | stima: `conto_fisso*.py` con 10.500 token; meccanismo provato dalla mod negli aiutanti | ⚖️ piccolo (un passo `ToolSearch` quando servono, ~0,3 $/giorno) | dopo C1 (mod) |
| 6 | E4 stato degli hook con `os.replace` + `flock` | robustezza (avvisi «una volta sola» che restano tali) | gara: 44 perse su 60 → 0 | ✅ | Claude (kit) |
| 7 | E1-bis difetto del gemello (riga 276) | decisioni giuste (S7, S8 gonfiati ~40%) | confronto originale/copia | ✅ | Claude |
| 8 | E6 PostCompact che vota il riassunto | qualità del riassunto, zero token | ordine provato | ✅ (a) / ⚖️ (b) | Claude (kit) |
| 9 | E2 tetto agli esiti di Bash | ~0,2 $/giorno netti (tetto 8.000) | `uscite_lunghe.py` | ⚖️ (righe nascoste) | si può lasciare |
| 10 | E5 riga 56 di LEGGIMI | gli altri 6 progetti possono accendere il « ❓N» automatico | registro riga 14418 | ✅ | Claude (nota kit) |
| 11 | C9-2-3 «ultimo ok» della scorta | silenzioso finché la rete va; evita giorni senza salvataggi | solo codice letto (07) | ✅ (07) | Claude |

## Come rifare le misure
Cartella: `/tmp/claude-0/s/232122482971/scratchpad/c9/esperimenti/` (R = registro vivo `/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl`).
- E1 strumenti: in `vuota/`: `claude -p "rispondi ok" --model haiku --output-format stream-json --verbose [--disallowedTools Artifact | --settings '{"permissions":{"deny":["Artifact"]}}']`, poi `python3 ../misura.py <uscita>`. Uscite r02-r08 già lì.
- E1 server MCP finto: `mcp-finto/server.py`, configurazioni `cfg.json` e `cfg-differito.json` (`--strict-mcp-config --mcp-config …`).
- E1 pesi e usi nella chat: `python3 pesi_strumenti.py R <riga>` (vecchio) / `pesi-strumenti-chat.txt`; `python3 usi_strumenti.py R`.
- E1 aiutanti differiti: `python3 aiutanti_differiti.py R`.
- E1 valore: `python3 conto_fisso.py R 12400`; `python3 conto_fisso_aiutanti.py R 10500`; gemello: `python3 -I gemello_artifact.py 11000 14000`.
- E1-bis: `python3 -I confronta_gemello.py` (usa `gemello_copia_corretta.py`, copia con la riga 276 cambiata).
- E2: `hook-prova/accorcia.py` (oggi la cartella ha le impostazioni di E5-E6: per rifare E2 rimettere il PostToolUse in `hook-prova/.claude/settings.json`); valore: `python3 uscite_lunghe.py R`.
- E3: `python3 r19_5_riassunti.py R`, `r19_5_snapshot.py R`, `r19_5_pausa.py R`, `r19_5_strumenti.py R` (impronta del blocco strumenti); laboratorio: r1x-carica-*.jsonl, r12, r13 in `vuota/`.
- E4: `cd gara; python3 -I gara.py 60 6` (e `gara-codice-replace.py`, `gara-codice-lock.py`).
- E5: r14 in `hook-prova/` (`cambia.py`).
- E6: r15 in `hook-prova/` (`registra.py`, `ordine.log`).
- E1-d: `python3 -I pesi_strumenti_aiutanti.py R` (peso del blocco strumenti per server, aiutanti dal 14/12 07:12); `python3 -I usi_remoto_aiutanti.py R` (chiamate al server remoto); `python3 -I conto_fisso_aiutanti.py R 9000` (e 6500, 12500). Dopo il cambio: rifare `pesi_strumenti_aiutanti.py` sul primo aiutante nuovo, la colonna «remoto» deve dire 0.
- E8: `bash batteria/lancia.sh` (copia del repo in `batteria/repo` senza remote, HOME finta in `batteria/home`); elenchi `batteria/fila.txt` e `batteria/par4.txt`, tempi in `batteria/tempi.txt`, uscite `batteria/out-*.txt`. Nota: nello script la funzione `uno` riusa le variabili `s`/`e`, per questo manca la riga «FILA» del totale; il tempo in fila è la somma dei tempi (293 s, coerente con gli orari dei file).
- Righe con ipotesi nei rapporti: `marcatori-c6.txt`, `marcatori-c9.txt`.
- Costo dei 15 lanci `claude -p`: 0,065 $ in tutto (somma di `total_cost_usd`).

