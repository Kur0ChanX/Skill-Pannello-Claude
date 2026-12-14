# C9 · tema 4 · Scelta e cambio del motore (14/12/2026)

Aiutante `analista` (Opus 5.5). Solo studio: nessun file del progetto toccato, nessun commit.
- Fonte: registro della chat `65300bd8…jsonl` più 80 file di aiutanti (`subagents/`, anche `workflows/`).
- Istantanea: 14/12 verso le 08:25 UTC.
- Script in `/tmp/claude-0/s/232122482971/scratchpad/c9/motore/` (lancio `python3 -I <nome>`):
  - `carica.py` crea `rows.pkl`; `a1.py` crea `R.pkl` e fa i totali;
  - `a2.py` … `a9.py` fanno i conti dei punti sotto (a4 ha l'uscita in `a4.txt`);
  - `prezzi.py` contiene il listino.
- Listino usato (skill claude-api `models.md` e `prompt-caching.md` della 2.1.346, uguale al 05 e al C1 riga 23). Prezzi in $ per milione di token:

| motore | entrata | uscita | scrittura cache 5 min | scrittura cache 1 ora | lettura cache |
|-|-|-|-|-|-|
| Opus 5.5 | 4 | 20 | 5 | 8 | 0,20 |
| Fable 5.2 | 8 | 40 | 10 | 16 | 0,20 |
| Sonnet 5.5 | 2 | 10 | 2,5 | 4 | 0,10 |
| Haiku 5.5 (fino a 100k) | 0,10 | 0,50 | 0,125 | 0,20 | 0,01 |
| Haiku 5.5 (oltre 100k) | 0,50 | 2,50 | 0,625 | 1 | 0,05 |

## In una riga
La sola leva del motore che conta davvero è non far **ereditare Fable** (e il livello «max») agli aiutanti dei Workflow.
- Il 13/12 sono costati 105 $; con gli stessi token su Opus sarebbero stati 61 $.
- Il buco c'è ancora: `aiutanti.py` e `spreco-token.py` guardano solo lo strumento `Agent`, non `Workflow`.
- Tutto il resto vale meno di 1-3 $ al giorno, o fa perdere soldi: Haiku, Sonnet a passi, opusplan, fast mode, consigliere.
- Prima di tutto una correzione: la spesa vera dei 3 giorni è circa **301 $, non 526 $**. Il 06 usava un listino sbagliato.

## 0. Correzione al rapporto 06 (PROVA)
- Il 06 (`c9/misure/m.py` riga 6) prezza Opus 5/25, Fable 10/50, Sonnet 3/15, con lettura a 0,1 volte l'entrata.
  - Così la lettura di Fable vale 1 $/M invece di 0,20 $/M.
- Con il listino giusto (`a1.py`) il totale è **301,31 $**:

| chi, motore | spesa | come si divide |
|-|-|-|
| aiutanti Fable | 146,32 $ | scrittura 57,69 · lettura 20,31 · uscita 68,30 |
| chat Opus | 86,90 $ | — |
| chat Fable | 44,60 $ | — |
| aiutanti Opus | 19,94 $ | — |
| aiutanti Sonnet | 3,55 $ | — |

- Per giorno: 12/12 34,15 $ · 13/12 240,22 $ · 14/12 26,95 $ (giorno ancora aperto).
- La proporzione resta: Fable fa il 63% della spesa (191 $ su 301 $), tutta il 13/12.
- Il hook `spreco-token.py` riga 148 ha già i prezzi giusti: l'errore è solo nello script del 06.

## 1. Verifiche (vero o falso, con la misura)
Nel registro, ogni risposta del motore porta tre cose che finora non usavamo:
- `effort`: il livello usato;
- `diagnostics.cache_miss_reason`: il motivo di un colpo mancato, con `cache_missed_input_tokens`;
- `input_transformations`: per esempio `thinking_dropped`, cioè ragionamento tolto.

Sono la spia ufficiale delle rotture di cache.

**1a. «La cache si perde a ogni cambio di motore»: NON VERIFICABILE sul nostro registro. È vero per i manuali.**
- Nella chat ci sono 2 cambi in 3 giorni (`a2.py`). Tutti e due dopo una pausa oltre l'ora, con la cache già scaduta (motivo `previous_message_not_found`):

| quando | cambio | pausa | scritto | costo |
|-|-|-|-|-|
| 13/12 07:52 | Opus → Fable | 347 min | 214.005 | 3,51 $ |
| 13/12 16:05 | Fable → Opus | 154 min | 251.998 | 2,02 $ |

- Costo dovuto al solo cambio: **0 $**, perché la ricostruzione ci sarebbe stata lo stesso.
  - Differenza di prezzo per lo stesso contesto: il primo cambio è costato 1,71 $ in più (Fable scrive a 16 $/M, Opus a 8), il secondo 2,01 $ in meno.
- Cambi a cache calda: 0. La regola «cache per motore» viene solo dai manuali:
  - `prompt-caching.md` righe 85-93: «each model has its own cache»;
  - skill claude-api `cost-optimization.md`: «a mid-conversation switch cold-starts the cache».
- Misura vecchia: C575 D13, Opus → Fable a 171k = 2,74 $ in una chiamata (`fable-opus/SKILL.md` riga 90).
- Ragionamento: a 16:05 l'API non segnala ragionamento tolto (0 `thinking_dropped`). Claude Code lo toglie prima, da sé (C1 riga 115: «dropping thinking that other models signed»).
  - Manuale: Opus 5.5 non legge il ragionamento di Fable 5.2 (`models.md` riga 78: «no model released earlier reads its thinking blocks»).
  - Quindi tornando da Fable a Opus il ragionamento di Fable si perde: **PROVA dal manuale, non dal registro**.

**1b. Quanto costa un cambio a cache calda (stima con il contesto vero).**
- Contesto medio della chat: 190-210k (`a7.py`). Riscrivere 200k sul motore nuovo, con cache a 1 ora, costa:

| motore nuovo | costo | volte una lettura Opus (0,04 $) |
|-|-|-|
| Fable | 3,20 $ | 80 |
| Opus | 1,60 $ | — |
| Sonnet | 0,80 $ | 20 |
| Haiku (oltre 100k: 1 $/M) | 0,20 $ | 5 |

- Subito dopo un /compact (contesto 25-50k): da 0,20 a 0,80 $.

**1c. «Cambiare livello tiene la cache su Opus 5.5»: VERO, 28 su 28. Anche su Fable 5.2.**
- `a3.py`: 28 cambi di livello nella chat a meno di 60 minuti dal passo prima. Su Opus: medium↔xhigh, medium→high, high→xhigh; su Fable: max↔xhigh, max→high, medium↔high.
- In tutti e 28 la lettura dalla cache è almeno il 90% del contesto di prima (es. 12/12 14:07: 181.723 → letti 181.780, scritti 128).
- 6 cambi hanno il motivo `unavailable` (diagnosi non disponibile), ma senza danno: scritti al massimo 9.780.
- Conferma la ricerca del C1 (102/104) e il manuale (`prompt-caching.md` riga 107).

**1d. Altre misure utili.**
- Fast mode: mai usato (2.453 risposte su 2.453 con `speed: standard`).
- Haiku: mai usato (`conto.haiku = 0` nell'archivio della mod `plugins/store/sforzo_inline-…json`).
- Livello nella chat su Opus: `xhigh` in 949 risposte su 1.018.
- Livello degli aiutanti Fable: **`max` in 521 risposte su 874**, ereditato dalla chat (`a1.py`, `a4.txt`).

## 2. Dove pesa il motore oggi (3 giorni, listino giusto)

| zona | spesa | motore, livello | leva del motore |
|-|-|-|-|
| aiutanti dei Workflow | 105,4 $ | Fable, ereditato («modelNotNamed»: true), max/high | **grande**: Opus con gli stessi token = 61,1 $ |
| aiutanti generici Agent | 40,9 $ | Fable ereditato | già chiusa dal 14/12 (`aiutanti.py`); stessi token su Opus = 22,2 $ |
| chat su Fable (13/12, 07:52-16:05) | 44,6 $ | Fable max/xhigh/medium | media: stessi token su Opus = 27,0 $ |
| chat su Opus | 86,9 $ | Opus xhigh | piccola: lettura 39,5, scrittura 26,6, uscita 20,8 |
| analista e cercatore | 23,5 $ | Opus high, Sonnet medium | piccola |

- **Chat principale.** Passi «meccanici» (solo grep, sed, cat, git o letture): 350 passi Opus = 23,89 $, cioè 0,068 $ a passo (`a7.py`).
  - Lettura del contesto: ~0,036 $; uscita: ~825 token a xhigh, cioè ~0,017 $.
  - Un motore piccolo a metà turno costa di più: rileggere tutto senza cache (vedi 1b).
  - Il livello per passo il motore non lo applica. Nei tipi delle mod: «a level on tool results alone is not sent if another is in force» (`index.d.ts`, `TurnStepInput.effort`, riga ~22066). È la causa provata dello «0 su 370» del C1.
- **Haiku mai usato: perché.** La mod lo usa solo per un saluto, con la chat sotto 80k e al primo passo del turno.
  - Messaggi di Mario nel registro: circa 71. Solo 1 con la chat sotto 80k, nessuno che sia un saluto (`a5.py`).
  - Col kit le chat stanno a 150-300k.
- **La soglia di 80k è giusta?** Sì, anzi è prudente. Sotto 100k la scrittura di Haiku a 1 ora (0,20 $/M) costa quanto la lettura di Opus (0,20 $/M).
  - Si risparmia solo l'uscita: Opus ~300 token = 0,6 centesimi, Haiku = 0,015.
  - Sopra 100k Haiku costa 5 volte di più.
  - Alzarla a 95k non cambia nulla, perché i messaggi in quella fascia sono circa 0. Valore circa 0 $: non spenderci altro lavoro.
- **Lavori meccanici in chat, fatti da un motore piccolo.** Non conviene cambiare motore a metà (1b).
  - Darli a un aiutante conviene solo per catene lunghe. Catene di passi meccanici di fila (`a7.py`):

| lunghezza | 1 | 2 | 3 | 4 | 5 o più |
|-|-|-|-|-|-|
| catene | 91 | 40 | 34 | 10 | 16 |

  - Le 16 catene da 5 passi o più fanno ~104 passi, ~7 $ in 3 giorni. Darle a un aiutante risparmierebbe ~2-3 $ in tutto (C9-4-9).

## 3. Trovate e idee
Formato: PROVA · risparmio (conto) · effetto sul ragionamento · cosa serve · rischio · valore/costo/rischio da 1 a 5 (5 = alto).
Giorno «pesante» = 13/12; giorno «medio» = 301 $ / 3 giorni.

**C9-4-1 · Listino giusto nei conti (correzione del 06)**
- PROVA: §0.
- Risparmio: 0 $, ma evita scelte su numeri gonfiati del 75%.
- Effetto sul ragionamento: nessuno.
- Cosa serve: il listino di `prezzi.py` (o quello di `spreco-token.py` riga 148) in ogni script di misura. Meglio uno strumento solo (C9-4-12).
- Rischio: nessuno.
- Valore/costo/rischio: 4/1/1.

**C9-4-2 · Aiutanti dei Workflow: mai Fable ereditato** ⭐
- PROVA:
  - 28 aiutanti dei Workflow il 13/12 tutti con `modelNotNamed: true` e motore della chat (Fable): 105,43 $.
  - Lo script `audit-kit` dà `model: 'opus'` solo alla fase Verifica (riga 148); la fase Audit (riga 144) non lo dà.
  - `aiutanti.py` riga ~28 guarda solo `tool_name == 'Agent'`.
  - `spreco-token.py` riga 236 conta solo `Agent`/`Task`: il tetto di 6 aiutanti Fable non vede i Workflow (ne sono partiti 22 in 8 minuti).
- Risparmio: con gli stessi token su Opus 61,10 $ (`a9.py`).
  - Giorno pesante: −44 $ (−18% del giorno).
  - Giorno medio: −15 $.
- Effetto sul ragionamento: IPOTESI, da neutro a leggero calo, solo dove Fable serviva davvero.
  - Rimedio: chi vuole Fable lo scrive (`model: 'fable'`) per i pensatori della skill fable-opus. Sparisce solo l'eredità per caso.
- Cosa serve: un hook `agent.spawn` nella mod Sforzo.
  - Regola: `model` assente, non `fork`, `parentModel` Fable → `model: 'opus'`, più una riga a Mario.
  - Per i tipi delle mod, la riscrittura di `model` vale anche per gli agenti dei Workflow (`index.d.ts` righe 584-586 e 700-703: «A rewrite of its prompt and model applies»).
  - In più, una riga nella skill `chat-parallela` «Aiutanti»: ogni `agent()` di un copione dichiara il motore.
- Rischio: la mod riscrive in silenzio un aiutante che doveva pensare. Per questo serve la riga visibile.
  - Il «nega» farebbe fallire l'`agent()` e quindi l'intero copione: meglio riscrivere.
  - NON provato nel banco: va provato.
- Valore/costo/rischio: 5/2/2.

**C9-4-3 · Livello degli aiutanti dichiarato, mai «max» ereditato**
- PROVA:
  - 521 risposte di aiutanti Fable a `max`. Nessun copione chiedeva `max` per quei temi: chiedeva `max` solo ai temi 12 e 13 (riga 144). È il livello della chat in quell'ora (13/12 08:0x, chat Fable max).
  - Il risparmio NON si vede nei nostri dati: uscita per risposta a `max` 1.381 token, a `high` 2.821. Sono compiti diversi, quindi non si confrontano.
- Risparmio: IPOTESI.
  - Dato esterno: Opus 5.5 xhigh costa 2,5 volte high per +1,4 punti (05, hjerpbakk 17/11, che cita Osmani).
  - Se `max` → `high` togliesse il 30-50% dell'uscita sui 69,8 $ «max», cioè circa 28,8 $ di uscita più 27,3 $ di scrittura, il risparmio sarebbe 9-14 $ nel giorno pesante.
- Effetto sul ragionamento: IPOTESI, piccolo. `high` resta il livello predefinito di Fable.
- Cosa serve: `effort` nel frontmatter di `analista` e `cercatore`, `effort:` in ogni `agent()` dei copioni.
  - Per i senza livello: nella mod, `turn.step` con `agentId` e `index 0`. Per i tipi, un livello messo su un passo con entrata «stays for later tool steps» (IPOTESI, non provato).
- Rischio: basso.
- Valore/costo/rischio: 3/2/2.

**C9-4-4 · Hook `PreModelSwitch` «quanto costa il cambio»**
- PROVA: il manuale (hooks.md 3747-3800) dà all'hook `prompt_cache_warm`, `context_tokens`, `estimated_cache_write_usd` e `cache_ttl`, e accetta `allow`/`deny`/`ask`.
  - Nel progetto c'è solo `PostModelSwitch` (`settings.json` riga 102, `fermo-fable.py`). La regola «prima /compact, poi cambia motore» esiste solo a parole (`fable-opus/SKILL.md` riga 90).
- Risparmio: 1,6-3,2 $ per ogni cambio a cache calda evitato (1b).
  - Nei 3 giorni: 0 casi. Prima ce n'era almeno 1 (C575 D13, 2,74 $).
  - Stima: 0-1 $ al giorno.
- Effetto sul ragionamento: positivo. Dopo /compact il riassunto passa al motore nuovo; senza, il ragionamento di Fable si perde comunque tornando a Opus.
- Cosa serve: un hook di ~25 righe. Con cache calda e stima oltre 0,50 $ → `ask` con il testo «Cambiare motore ora costa ~X $; con /compact prima ~0,4 $, oppure dopo una pausa di oltre un'ora».
  - Mai `deny`: decide Mario (`fable-opus` riga 87).
- Rischio: in claude.ai/code il cambio arriva come `source: "sdk"`. Come si vede lì un `ask` non è scritto nel manuale: da provare.
  - Tempo massimo 30 s: se scade, blocca. Quindi l'hook deve essere veloce, non leggere il registro.
- Valore/costo/rischio: 2/1/1.

**C9-4-5 · Chat su Fable: solo per il «tempo 1» (il piano), poi Opus**
- PROVA: 13/12, 232 risposte Fable = 44,60 $ (con gli stessi token su Opus 26,98 $).
  - 116 di queste sono passi di strumenti meccanici o di esecuzione: bash 77, letture 32, git 7, altro 4 = ~19,6 $.
- Risparmio: per un giorno con Fable in chat, se i passi esecutivi andassero a Opus: 19,6 × (1 − 0,6) ≈ −8 $.
- Effetto sul ragionamento: neutro sul piano (resta a Fable). I passi esecutivi li fa già Opus nella regola fable-opus.
- Cosa serve: niente di nuovo. La regola c'è; l'hook `spreco-token` già avvisa dopo 2 turni Fable «leggeri».
  - In più: col C9-4-4, il cambio di ritorno costa poco se fatto dopo /compact.
- Rischio: basso.
- Valore/costo/rischio: 2/1/1.

**C9-4-6 · Consigliere (`/advisor`): Opus in chat con Fable consigliere, invece di passare la chat a Fable**
- PROVA (advisor.md, letto il 14/12):
  - accenderlo o spegnerlo non rompe la cache della chat;
  - «The advisor model's own read of the conversation is not cached. Each advisor call processes the full transcript anew»;
  - nessun tetto alle chiamate (decide Claude);
  - Fable consigliere si paga con i crediti d'uso sui piani dove Fable li usa;
  - abbinamento Opus 5.5 + Fable accettato.
  - Skill claude-api `cost-optimization.md`: il consigliere «bought roughly what more effort did», e la frequenza delle consultazioni è «fragile».
- Risparmio: una consultazione a 200k costa 200k × 8 $/M = 1,60 $ più l'uscita; dopo /compact, a 50k, 0,40 $.
  - Contro +17,6 $ di un giorno di chat su Fable, conviene sotto ~11 consultazioni a 200k.
  - Senza tetto non si può garantire.
- Effetto sul ragionamento: IPOTESI. Il consigliere vede tutta la chat (meglio di un brief), ma dà 400-700 token di consiglio, non un turno di Fable intero.
- Cosa serve: `/advisor fable` (impostazione utente) e, se richiesto, il consenso ai crediti.
- Rischio: soldi veri fuori dal piano, e nessun tetto.
- Valore/costo/rischio: 2/1/3. Solo una prova misurata, non come regola.

**C9-4-7 · Fable come aiutante col brief, non come chat**
- PROVA: la partenza di un aiutante generico Fable è di 53k scritti, cioè 0,53 $ (`a4.txt`).
  - Un tipo dedicato con `omitClaudeMd` parte da ~28k (cercatore), cioè ~0,28 $ con Fable.
  - Esiste già come idea: `consulente-fable` (`fable-opus` riga 82).
- Risparmio: per una domanda puntuale, ~1 $ contro passare la chat a Fable, che costa 1,6-3,2 $ di cambio più l'uscita a 40 $/M.
- Effetto sul ragionamento: Fable vede solo il brief. Va bene per «❓ Per Fable» puntuali, non per i piani grandi.
- Cosa serve: un file `.claude/agents/consulente-fable.md` (model `fable`, `omitClaudeMd`, pochi strumenti).
- Rischio: basso.
- Valore/costo/rischio: 2/1/2.

**C9-4-8 · Aiutanti dello stesso tipo: il primo, poi gli altri**
- PROVA: alle 13:23 del 13/12 sono partiti 12 aiutanti generici Fable insieme. Ognuno ha scritto ~53k e letto 0.
  - Gli aiutanti dei Workflow, partiti a catena, leggevano 38.837 token già in cache (`a4.txt`).
  - Due `analista` partiti a 1 minuto da un altro `analista` già al lavoro hanno letto 19.410 token.
- Risparmio: nel gruppo delle 13:23 sarebbero stati 11 × 38,8k × (10 − 0,2) $/M = −4,2 $.
  - Con 2-4 analista Opus: −0,1/−0,3 $ a gruppo.
- Effetto sul ragionamento: nessuno.
- Cosa serve: una riga nella skill `chat-parallela` «Aiutanti». Con 3 o più aiutanti dello stesso tipo, il primo in un passo e gli altri al passo dopo (un passo in più in chat: ~0,05 $).
- Rischio: ~20 s di attesa in più.
  - Il tempo minimo perché la cache sia leggibile non l'ho misurato.
- Valore/costo/rischio: 2/1/1.

**C9-4-9 · Quando un aiutante NON conviene (regola con numeri)**
- PROVA, partenze misurate:

| aiutante | token di partenza | costo di partenza |
|-|-|-|
| cercatore (Sonnet) | 28,1-28,9k | 0,07 $ |
| analista (Opus) | 36,3k (17,3k se un altro analista è caldo) | 0,18 $ (0,09 $) |
| generico Opus | 53k | 0,27 $ |
| generico Fable | 53k | 0,53 $ |

  - Un passo in chat costa 0,068 $ (§2). Ogni uscita lasciata in chat si rilegge a ogni passo dopo: 3k token × 0,20 $/M × ~100 passi = ~0,06 $.
- Conto (stima):
  - in chat, N passi costano ~0,14 × N $;
  - con un aiutante analista: 0,32 $ fissi (partenza, 2 passi in chat e il rapporto) + 0,065 × N $;
  - pareggio a N ≈ 4.
- Regola: aiutante solo per 5 o più passi, o per uscite grosse (oltre 5k token) che la chat non deve vedere intere; mai per 1-3 passi.
- Risparmio: piccolo, ~1 $ al giorno (16 catene da 5 o più nei 3 giorni). Il valore vero è evitare aiutanti inutili.
- Effetto sul ragionamento: la chat non vede i dati grezzi. Per questo la regola è «solo catene lunghe».
- Cosa serve: una riga nella skill `chat-parallela`.
- Rischio: basso.
- Valore/costo/rischio: 2/1/2.

**C9-4-10 · Cercatore «contatore» con Haiku, solo per misure**
- PROVA: i 3 cercatore Sonnet del 14/12 sono costati 1,35 $ in tutto. Haiku costa circa 20 volte meno.
- Risparmio: ~1,2 $ ogni 3 lavori, ~0,4 $ al giorno.
- Effetto sul ragionamento: rischio di script di misura sbagliati, quindi decisioni sbagliate (IPOTESI).
- Cosa serve: un agente nuovo.
- Valore/costo/rischio: 1/1/3. **Non ora.**

**C9-4-11 · Fast mode spento per il progetto**
- PROVA:
  - mai usato;
  - in abbonamento si paga solo coi crediti d'uso (fm.md riga 39);
  - costa 2 volte: Opus fast 8/40 $/M;
  - ha una cache separata: la prima volta riscrive tutta la chat (200k × 16 $/M ≈ 3,2 $);
  - `PreModelSwitch` non lo vede se il motore resta lo stesso (hooks.md: solo «when that changes the session's model»).
- Risparmio: assicurazione, 0 $ oggi.
- Cosa serve: `CLAUDE_CODE_DISABLE_FAST_MODE=1` in `env` di `.claude/settings.json` (sr.md riga 478), oppure solo una riga della mod quando vede `speed: "fast"`.
- Rischio: Mario non lo potrebbe accendere senza togliere la riga. Va chiesto a lui.
- Valore/costo/rischio: 1/1/1.

**C9-4-12 · Strumento «conto dei motori» dal registro**
- PROVA: il registro ha per ogni risposta `effort`, `speed`, `diagnostics.cache_miss_reason` (5 motivi visti: `messages_changed` 27, `previous_message_not_found` 9, `unavailable` 6, `system_changed` 4, `tools_changed` 1 nella chat). I file `.meta.json` degli aiutanti hanno `agentType`, `model` e `modelNotNamed`.
- Risparmio: indiretto. Mostra subito eredità di Fable, livelli «max» e cambi caldi.
  - Il conto del 06 era sbagliato del 75% proprio per un listino scritto a mano.
- Cosa serve: `tools/conto-motori.py` (base: `carica.py`, `a1.py`, `a4.py`, `a9.py`) e una riga nella pagella settimanale di `spreco-token`.
- Rischio: nessuno.
- Valore/costo/rischio: 3/2/1.

**Idee scartate, col conto**

| idea | perché no | conto |
|-|-|-|
| Sonnet o Haiku per passi meccanici in chat | rileggere tutto costa più del risparmio | a 190k: Sonnet 0,76 $, Haiku 0,19 $, Opus dalla cache 0,038 $ (1b). La decisione C8 resta: NO |
| opusplan | due cambi di motore a ogni ciclo piano/esecuzione; in plan mode il riassunto usa Opus (05, 2.1.326); Sonnet in esecuzione già deciso NO | ~0,76 + 1,52 = 2,3 $ a ciclo |
| cache a 1 ora per gli aiutanti | toglie solo 2 ricostruzioni (2,68 $) | sui 5,77M token scritti dagli aiutanti Fable: +6 $/M × 5,77 = +34,6 $ |
| livello più basso nella chat | nessun fatto nuovo che riapra la decisione C8 | uscita Opus xhigh 19,9 $ in 3 giorni; anche dimezzata, ~3 $ al giorno contro un rischio sul pensiero |
| Haiku per i saluti: altro lavoro | 0 casi in 3 giorni | 0,6 centesimi a saluto |

## 4. Classifica (risparmio a parità di qualità)

| # | idea | risparmio | qualità | prima mossa |
|-|-|-|-|-|
| 1 | C9-4-2 Workflow senza Fable ereditato | −44 $ giorno pesante, ~−15 $/giorno medio | uguale se i pensatori scrivono `fable` (IPOTESI) | hook `agent.spawn` nella mod, provato nel banco con un copione di 2 agenti |
| 2 | (già fatto 14/12) `aiutanti.py` sugli Agent | −18,7 $ giorno pesante | uguale | controllo: il 14/12 solo cercatore e analista (`a4.txt`) |
| 3 | C9-4-3 livello degli aiutanti dichiarato | −9/−14 $ giorno pesante (IPOTESI) | quasi uguale | `effort: high` nei 2 agenti; confronto su 2 temi uguali, high contro max |
| 4 | C9-4-5 Fable in chat solo per il piano | ~−8 $ per giorno con Fable | uguale | niente di nuovo, misura col C9-4-12 |
| 5 | C9-4-8 aiutanti uguali uno dopo l'altro | −4 $ per un gruppo Fable grosso | uguale | riga nella skill; prova con 3 cercatore |
| 6 | C9-4-4 hook PreModelSwitch | 1,6-3,2 $ per cambio caldo evitato | meglio | hook di 25 righe; prova con /model a cache calda in una chat piccola |
| 7 | C9-4-12 conto dei motori | indiretto | — | script dallo scratchpad |
| 8 | C9-4-9 regola «quando no» | ~1 $/giorno | uguale | riga nella skill |
| 9 | C9-4-11 fast mode spento | assicurazione | — | domanda a Mario |
| 10 | C9-4-6 consigliere | incerto, ± | incerto | una sola prova, misurata, solo col sì di Mario (crediti) |

Conto del tetto:
- con 1+2+3 un giorno come il 13/12 passa da 240 $ a circa 165-170 $ (−30%);
- l'eredità di Fable negli aiutanti Agent è già chiusa dal 14/12;
- la chat Opus resta com'è: qualità invariata.

Dimezzare la spesa senza toccare il pensiero della chat con il motore non si può: con 1-3 si arriva a circa −30%. Il resto della spesa sta nella lettura del contesto della chat (39,5 $ su 86,9 $), che è il tema della compattazione, non del motore.

## 5. Cosa NON ho verificato
- Un cambio di motore a cache calda nel nostro registro: non c'è. Il «per motore» viene dai manuali e da C575 D13.
- `agent.spawn` che riscrive il motore degli agenti dei Workflow: letto nei tipi, non provato nel banco.
- `effort` messo dalla mod al primo passo di un aiutante: letto nei tipi, non provato.
- L'effetto di `max` contro `high` sui nostri compiti: i dati non permettono il confronto.
- La qualità di Opus contro Fable sugli audit: nessuna prova di confronto.
- Il consigliere nella nostra sessione cloud: disponibilità, consenso ai crediti, costo vero. Solo il manuale.
- La resa di `ask` di PreModelSwitch in claude.ai/code (`source: "sdk"`).
- Il ritardo minimo perché un secondo aiutante legga la cache del primo.
- I messaggi di Mario (~71) sono contati con un filtro semplice: forse ne mancano alcuni in coda. Non cambia la conclusione su Haiku.
- Dubbio aperto, fuori tema: nella chat ci sono 437 `thinking_dropped` con motivo `prefix_binding_mismatch`, fino a 23 in una risposta (12/12 14:25-17:29, 13/12 19:38-19:55).
  - Vuol dire ragionamento vecchio tolto dall'API. Causa non trovata (IPOTESI: testi di hook o mod cambiati su messaggi vecchi).
  - Tocca il «pensiero non compromesso»: lo segnalo al tema compattazione/hook.
- Le cifre del 14/12 crescono finché gli aiutanti di C9 lavorano.
