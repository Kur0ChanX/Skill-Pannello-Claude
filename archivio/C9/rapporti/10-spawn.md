# C9-10 · Aiutanti mai su Fable o «max» ereditati: rimedio A (mod) contro B (kit)
14/12/2026 · aiutante `analista` · niente commit, niente file del progetto toccati (`git status` del repo: nessun file mio; `diff -rq` fra `sforzo/` del repo e la mod accesa in `dev-mods`: uguali come prima).

## In testa
- **Reggono tutti e due sulle prove finte; quello da fare adesso è B («nega»).**
  - A: 79/79 prove verdi (`claude plugin test`), `validate` passa con 0 errori TS.
  - B: 21/21 prove verdi, con entrate finte passate con `< file`, i 3 copioni veri del 13/12 e una prova in node.
  - Nessuno dei due è provato dal vivo (serve un Workflow vero, che qui non posso lanciare).
- **Guadagno sui dati (gemello, 2,22 giorni):** S4 intero = 63,00..73,71 $ (28,4..33,3 $/giorno).
  - Di questi, 18,67 $ (8,4 $/giorno) sono gli Agent generici, **già chiusi** da `aiutanti.py` dal 14/12.
  - Resta, per A e per B allo stesso modo: **44,34..55,04 $ = 20,0..24,8 $/giorno.**
  - Di cui 44,34 $ per Fable → Opus (658 risposte) e 0..10,7 $ per «max» → «high» (521 risposte; stima debole).
- **Verdetti:**
  - B «nega» = ⚖️ prezzo piccolo: un copione rimandato (~0,2 $ e qualche secondo) quando manca `model`.
  - A = ⚖️ prezzo più alto: tocca la mod in giorno di prova, poggia su 2 IPOTESI non provate e non distingue un `effort: 'max'` scritto apposta.
- Consiglio: B nel kit adesso (7 progetti, la mod resta ferma). A dopo la pubblicazione della mod, come rete, con un controllo 🔎 dal vivo.

## A · hook `agent.spawn` nella mod Sforzo (copia 0.11.0)
Copia: `/tmp/claude-0/s/232122482971/scratchpad/c9/spawn/sforzo/`.
Patch pronta: `/tmp/claude-0/s/232122482971/scratchpad/c9/spawn/A-sforzo-agent-spawn.patch`.
- Si applica pulita al `sforzo/` del repo (`patch --dry-run` su una copia: 3 file ok).

**Cosa fa:**
- `agent.spawn` (nuovo):
  - Va su Opus un aiutante con `model` vuoto, chat su Fable (`parentModel`) e tipo che eredita il motore.
  - Tipi che ereditano: `general-purpose`, `workflow-subagent`, `claude`, oppure un `.claude/agents/<tipo>.md` senza `model` o con `inherit`.
  - Restano com'erano:
    - un motore scritto, anche `fable`;
    - fork, ripresa, compagno di squadra;
    - tipi col loro motore: `cercatore` resta Sonnet, `analista` resta Opus;
    - tipi che la mod non conosce: Explore, quelli dei plugin, un file illeggibile.
  - Conta gli spostati nell'archivio (`aiutanti-motore`); `/sforzo aiutanti` dice «Da Fable a Opus finora: N».
  - `/sforzo aiutanti pieno` lo spegne (stesso interruttore del livello).
  - Un guasto lascia l'aiutante com'era (`.catch` → `next(e)`).
- `turn.step` (cambiato, `livelloAiutante`): un livello ereditato sopra Alto ora va **su Alto**.
  - Prima, con la chat su Max, andava su Extra.
  - Un aiutante che gira su Fable tiene il livello della chat: con A accade solo se Fable è stato scritto apposta, cioè per un «pensatore».
  - Un livello diverso da quello della chat resta (scelto apposta), come prima.
- Perché `agent.spawn` e non `turn.step` per il motore: il motore si sceglie una volta, alla partenza.
  - Così niente cambio a metà e niente cache riscritta a prezzo Fable (rischio di 07 §4, 4-2 bis).
- Prima del codice mancava una cosa nel brief: «model assente → opus» alla cieca avrebbe portato `cercatore` da Sonnet a Opus.
  - Nel registro il `modelNotNamed: true` vale anche per `cercatore`/`analista` (gemello, tabella aiutanti).
  - Per questo la mod legge il file del tipo.

**Prove (`a-test.txt`, `a-validate.txt` nella cartella spawn):**
- 74 prove di prima + 5 nuove = **79 pass, 0 fail**.
- 4 prove vecchie aggiornate: Max → Alto invece di Extra, e il testo di `/sforzo aiutanti`.
- Il copione (`$.agent.spawn` contro un motore finto che registra cosa gli arriva):
  - chat su Fable, Workflow con 2 agenti (uno senza motore, uno con `model: 'fable'`), più cercatore, analista, un tipo «libero» senza motore, fork, Explore e generico;
  - arriva `[opus, fable, -, -, opus, -, -, opus]` e il conto dice 3.
- Secondo copione:
  - con la chat su Opus, `aiutanti pieno`, il disco muto o un'altra copia attiva, non cambia niente.
- `claude plugin validate`: passa, 0 `error TS`. Ho provato che il controllo dei tipi c'è davvero: un errore messo apposta in una copia esce come `error TS2322`.
- Prova di partenza sulla copia non toccata: 74 pass.

**IPOTESI non provate (servono dal vivo):**
1. Che un agente del Workflow arrivi ad `agent.spawn` con `subagentType` = `workflow-subagent`.
   - È il nome dei `.meta.json` del 13/12 (`agentType`), ma non l'ho visto nell'evento.
   - Se è diverso, A non sposta niente, senza dare errori.
   - Controllo 🔎: un Workflow di 2 agenti con la chat su Fable, poi `/sforzo aiutanti` deve dire 1.
2. Che `turn.step` con `agentId` scatti anche per gli agenti dei Workflow.
   - La scatola nera del 14/12 ha solo aiutanti Agent.
   - Se non scatta, «max → high» non arriva ai Workflow.

## B · hook `PreToolUse` sul Workflow, per tutto il kit
- File: `/tmp/claude-0/s/232122482971/scratchpad/c9/spawn/B/workflow-motore.py` (prove: `B/test-workflow-motore.py`).
- Patch del kit: `/tmp/claude-0/s/232122482971/scratchpad/c9/spawn/B-kit-workflow-motore.patch`.
  - Contiene l'hook nuovo e una riga in `.claude/settings.json`, dopo `workflow-mario.py`, `|| true`, timeout 10.
  - `--dry-run` ok.

**Cosa fa:**
- Parte solo se la chat è su Fable (motore dell'ultima risposta nella trascrizione) o a «max» (`effort.level` dell'hook, guida hooks letta il 14/12).
- Legge il copione:
  - in linea, oppure il file di `scriptPath`, che il 13/12 è stato **14 lanci su 17** (trascrizione);
  - trova ogni `agent(` nel codice: salta stringhe, template e commenti; le `${...}` contano come codice.
- Chat su Fable: ogni `agent()` deve avere `model` o un `agentType` dedicato.
- Chat a «max»: ogni `agent()` deve avere `effort`.
- Modo «nega» (di serie): nega e dice le righe. Esempio vero sul copione `audit-kit`: «riga 144: manca `model`», mentre la 148 (`model: 'opus'`) passa.
- Modo «metti» (`progetto.json` › `workflow_motore`), solo per i copioni in linea:
  - riscrive ogni `agent(` in `__kitAgent(`;
  - aggiunge in fondo una funzione che mette `opus`/`high` solo dove mancano;
  - risponde `allow` + `updatedInput`.
- «spento»: niente.
- Un guasto lascia passare. La regola «parte solo se lo scrivo io» resta a `workflow-mario.py`.

**Prove (21 verdi, `python3 -I test-workflow-motore.py`):**
- I 3 copioni veri del 13/12 (copie): negati esattamente alle righe senza motore (144, 52, 41); quelle con `opus` passano.
- Copione di prova: negati il senza motore, il `general-purpose` e quello dentro `pipeline`.
- Passano invece:
  - `model: 'fable'` scritto;
  - `agentType: 'cercatore'`;
  - le opzioni in una variabile;
  - un `agent(` scritto dentro il testo.
- Chat su Opus a xhigh: passa. A «max»: chiede solo `effort`.
- Con `scriptPath`: legge il file e nega.
- Guasti (entrata rotta, trascrizione o file che mancano, altro strumento, «spento», copione sbilanciato): passa in silenzio.
- «metti»:
  - il copione riscritto, fatto girare in node con un `agent()` finto, dà `model`/`effort` solo dove mancavano, anche alle opzioni in variabile e in `pipeline`;
  - `pensatore` resta `fable`/`max`;
  - i 3 copioni veri riscritti si leggono ancora (sintassi ok).
- Prova di mutazione: con `GENERICI` rotto la prova 4 diventa rossa, quindi le prove mordono.

## Cosa può rompere (tutti e due)
| Rischio | A (mod) | B «nega» (kit) |
|-|-|-|
| Aiutante che deve pensare forte | Va su Opus/Alto **in silenzio**, salvo `model: 'fable'` scritto (che tiene anche il livello della chat). Un `effort: 'max'` scritto apposta con la chat su Max **non si distingue** e va su Alto (il buco c'era già, prima andava su Extra) | Claude **sceglie lui**, leggendo il motivo del no: `fable` per il pensatore, `effort: 'max'` apposta. Niente di silenzioso |
| Fable chiesto da Mario | Chat su Fable sì; aiutanti su Fable solo se scritto. Spento con `/sforzo aiutanti pieno` | Uguale; spento con `"workflow_motore": "spento"` |
| Cache riscritta a metà | No: il motore si decide alla partenza, il livello al 1° passo (come oggi) | No: motore scritto nel copione, fisso dall'inizio |
| Ripresa di un run (`resumeFromRunId`) | Nessun effetto sul copione | Se un run partito prima dell'hook va ripreso, correggere il file cambia le `agent()` e si rifanno da lì (IPOTESI dalla guida: «first edited call … runs live») |
| Copioni non visti | Nessuno: vede ogni spawn | Workflow salvati per nome, `workflow()` figli, opzioni in variabile o in `...BASE` (passano); uno spread condizionale con `effort` vale come scritto (audit-kit: i temi non 12/13 restavano a «max» ereditato) |
| Dove vale | Solo dove la mod è installata; la pubblicazione fa ripartire il giorno di prova (C1) | 7 progetti, senza mod |
| Costo proprio | ~0 (una lettura di file e una scrittura nell'archivio a spawn) | Un no = copione rimandato: 19.636 caratteri ≈ 5-6k token di uscita su Fable ≈ 0,2 $ (STIMA, prezzi del gemello); con `scriptPath` basta un Edit |

«metti» di B: **sconsigliato per ora**.
- Per far partire il copione cambiato serve `allow`, e `allow` salta la finestra di conferma del Workflow.
- La guida degli hook (letta 14/12) dice che senza `allow`, in auto mode, la chiamata cambiata può essere negata, perché il server ha giudicato il testo di Claude.
- Mai provato dal vivo, come `updatedInput` in `titolo-forma.py` (LEGGIMI riga 56).

## Misure (comandi)
- `python3 -I tools/gemello-token.py --scenario S4`: 68,35 $ (63,00..73,71), 30,93 $/giorno (28,51..33,36); 874 risposte Fable ereditate, 521 «max» ereditate. Uscita in `spawn/gemello-S4.txt`.
- `python3 -I spawn/s4-diviso.py <repo>` (riusa il gemello, filtra per tipo; `spawn/s4-diviso.txt`):
  - Workflow (= B, e = A oltre `aiutanti.py`): 44,34..55,04 $;
  - Agent generici già chiusi: 18,67 $;
  - solo «max»: 0..21,40 $ su tutti, tutto sui Workflow.
- Il mio totale differisce dal gemello di 0,3% al giorno (arrotondamento dei giorni). I dollari sono uguali.
- Attenzione al «al giorno»: tutta la spesa Workflow è del 13/12. Fa ~20 $/giorno solo se un giro così capita ogni 2 giorni (07 §4 lo aveva già detto).

## Dubbi che restano
- La qualità di Opus/high al posto di Fable/max per gli aiutanti dei Workflow: IPOTESI (rapporto 04, gemello §5). Non misurata.
- Per A le 2 IPOTESI sopra. Per B, nei 6 progetti diversi da questo, il guadagno non è misurato: non ho i loro registri.
- Per la patch del kit, le prove di B usano copie dei copioni del 13/12 (`B/copioni/`): per metterle in `tools/` vanno portate con le prove o sostituite con copioni finti.
- Cartelle di prova lasciate nello scratchpad (non cancellate, per regola): `spawn/tipocheck/`, `spawn/prova-patch*/`, `spawn/B/lab/`.
