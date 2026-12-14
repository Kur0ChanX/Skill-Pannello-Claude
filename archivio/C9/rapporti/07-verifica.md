# C9 · 07 · Verifica avversaria dei rapporti 01-06 (14/12/2026, 13:15-13:45 UTC)

Analista avversario (Opus). Solo lettura: nessun file del progetto toccato, nessun hook lanciato.
Script in `/tmp/claude-0/s/232122482971/scratchpad/c9/verifica/`, lancio `python3 -I <nome>`:
- `load.py` crea `R.pkl` (registri della chat e degli 82 aiutanti, un id una volta sola; listino del 05);
- `tot.py` fa i conti per ora e per chi; `wf.py` i Workflow;
- `pbm.py` … `pbm5.py` studiano il ragionamento tolto; `adv.py` guarda i campi di consigliere e classificatore.

Doppioni fra file: 0 id in più di un file (`load.py`). Le risposte `<synthetic>` sono escluse.

## In testa: i verdetti che contano
1. **Conti.** Claude Code usa proprio il listino del 05, Fable compreso (lettura 0,20). Prova: riga `cost-state` del registro, Fable = 199,96 $ esatti.
2. **get_session non è «la sola chat».** Comprende gli aiutanti. I 21 $ in più rispetto ai registri sono chiamate che il registro non scrive.
3. **C9-3-1 confermata.** Vale ~2,1 $/giorno, non 4,8. Ma ha un prezzo: oggi il testo di `domande` resta in memoria solo grazie al difetto.
4. **C9-4-2 confermata nei numeri:** 105,43 $ → 61,10 $. `agent.spawn` c'è nei tipi, ma non è provato. `turn.step` funziona solo come ripiego.
5. **I 437 «ragionamenti tolti» sono 130 blocchi veri.** Il resto sono gli stessi blocchi contati di nuovo a ogni richiesta. 94 li toglie il server senza un perché visibile, 27 un cambio di livello. La cache non si perde.
6. **Il mistero dei 301k è risolto.** Il server dice `threshold: 300000` (get_session).

## 1. I conti in dollari, rifatti

Listino ($ per milione, 05): Opus 5.5 4 · 20 · 5 · 8 · 0,20; Fable 5.2 8 · 40 · 10 · 16 · 0,20; Sonnet 5.5 2 · 10 · 2,5 · 4 · 0,10.

**Prova che è il listino di Claude Code.** L'ultima riga `cost-state` del registro ha Fable con 0,02M entrata, 2,09M uscita, 152,086M lettura, 5,772M scrittura a 5 minuti e 1,754M a 1 ora.
- Col listino: 0,16 + 83,60 + 30,42 + 57,72 + 28,06 = 199,96 $.
- `costUSD` scritto da Claude Code: 199,9594 $. Opus torna allo stesso modo (53,81 $).

| periodo (ora UTC) | chat | aiutanti Agent | aiutanti Workflow | totale |
|-|-|-|-|-|
| registri fino alle 08:25 del 14/12 | 132,38 | 65,66 | 108,34 | **306,39** |
| registri 08:25-13:17 | +0,47 (5 risposte) | +1,73 | 0 | +2,20 |
| registri fino alle 13:17 (= 14:17 in Italia) | 132,85 | 67,40 | 108,34 | **308,59** |
| `get_session` alle 13:17 | — | — | — | **329,66** |
| `get_session` alle 13:21 (rilanciato da me) | — | — | — | 333,54 (registri 311,91) |

Per giorno (ora italiana): 12/12 34,15 $ · 13/12 240,22 $ · 14/12 37,55 $ (fino alle 14:21).
- Fable: aiutanti 146,31 $ (Agent 40,88 + Workflow 105,43); chat 44,60 $.

**Riconciliazione 301 → 329,66 $:**
- **04 contro me.** 301,31 $ contro 306,39 $ alle 08:25. L'istantanea del 04 è di pochi minuti prima, con gli aiutanti di C9 ancora al lavoro: +5 $, cioè 1,7%.
- **Ore dopo le 09:00.** Valgono quasi niente: +2,20 $. La chat era ferma, con 5 risposte fra 09:25 e 14:17 ora italiana.
- **Aiutanti.** `get_session` li comprende. La sola chat fa 132,85 $ con 248,2M letti, contro i 422,1M di get_session.
  - La frase del brief «per la sola sessione principale» è sbagliata.
- **Fable a prezzo doppio.** Non c'entra: Claude Code lo prezza come la tabella.
- **Restano 21,07 $ (6,4%) fuori dai registri.** Token in più: lettura +19,7M, scrittura +1,46M, entrata +0,18M, uscita +0,08M.
  - A prezzi Opus (1 ora) fanno 17,9 $. Con 0,46M scritti su Fable si arriva a 21,6 $.
  - I 0,46M vengono da `cost-state`: Fable ha 1,754M di scritture a 1 ora, i registri 1,29M.
  - Chi sono queste chiamate:
    - (a) i riassunti stessi: 12, e il loro testo non è nel registro (06 §2);
    - (b) Haiku per titoli e ricerche: 0,09 $ in `cost-state`;
    - (c) IPOTESI: il classificatore della modalità auto (`serverClassifierRequest` c'è su quasi ogni risposta) e i riepiloghi di fine turno.
  - Il consigliere invece no: `iterations` contiene solo `message`.
- **Regola per il gemello (08):** tarare su `get_session` o `cost-state`, oppure aggiungere ~6,5% ai registri.

**Conti del 03 rifatti.**
- Il suo P1 (0,2 · 8 · 20) è il listino giusto di Opus: le cifre del 03 fatte con P1 reggono.
- Vanno tolte tutte le cifre P2 (0,5 · 10 · 25, dal 06 sbagliato):
  - C9-3-1 «4,8 $/giorno» → **2,1 $**;
  - C9-3-3 «0,38 $» → **0,15 $**;
  - C9-3-6 «18 $» → **3,6 $** in 2 giorni.
- Il P3 resta un'ipotesi.

**C9-3-1 col listino giusto.**
- Testo delle skill: 14k token. È una stima: 50.287 caratteri ÷ 3,5.
- Scrittura: 14k × 8 $/M = 0,11 $.
- Lettura: 14k × ~99 passi a tratto (1.283 risposte ÷ 13 tratti) × 0,20 $/M = 0,28 $.
- Totale: ~0,39 $ a riassunto (su Fable 0,50 $). Con 5,4 riassunti al giorno (12 in 53 ore) fa **~2,1 $/giorno**.

**Conti del 04.** Tutti giusti col listino; li ho rifatti:
- Workflow 105,43 → 61,10 $;
- aiutanti Agent Fable 40,88 → 22,21 $;
- chat Fable 44,60 → 26,98 $.

Una sola correzione: «Haiku mai usato» vale per la mod. Claude Code usa Haiku per i suoi lavori di contorno (0,09 $).

**Conto del 02 smontato.** «~480k token riletti a blocco, ~5M al giorno, la voce più grossa» è sbagliato.
- La chat legge in media 198.750 token a risposta (`R.pkl`), e il riassunto scatta a 300k.
- Quindi 11 blocchi al giorno ≈ 2,2M token ≈ **0,45 $/giorno**.
- È piccola. Non è la voce più grossa.

## 2. Le affermazioni del 05, contro il nostro registro

| affermazione | verdetto | prova |
|-|-|-|
| Riassunto a riposo: in cloud no | **SMONTATA** (E17 ha ragione) | 3 riassunti `precomputed: true` preparati dal motore: 13/12 18:00 e 22:50, 14/12 13:16 UTC. Lo stato della mod dice `fermo.ultimo = "motore"`, mod `n: 0`. `compacted_while_away` compare 15 volte nel registro |
| `PreModelSwitch` con il costo | CONFERMATA solo sul manuale | `web/hooks.md` 3758-3761: `prompt_cache_warm`, `estimated_cache_write_usd`, `pricing`. Non provato dal vivo |
| `model` e `context_window_size` negli hook | NON VERIFICATA | solo il changelog 2.1.345; da noi gira la 2.1.346. Nessun hook li registra |
| La cache resta al cambio di livello | CONFERMATA, con una riserva | 28 cambi su 28 tengono la lettura. Ma in 5 su 28 Claude Code toglie 1-13 blocchi di ragionamento recenti (`thinking_drop` con `effortChanged`, 27 blocchi) |
| Lettura di Fable 5.2 a 0,20 | CONFERMATA | `cost-state` (§1) |
| Riassunto a ~367k (manuale) | Non vale qui | `get_session`: `autocompact_state` threshold 300000, effective_window 375000, max 395000, source settings. Spiega i «301k» di 03 e 05 |

## 3. I 437 `prefix_binding_mismatch`

- **Quanti sono davvero.** Oggi sono 441 su 72 risposte. Lo stesso blocco però si ritoglie a ogni richiesta dopo. I blocchi unici sono **130, in 39 eventi**.
- **Da dove viene la causa.** Ogni evento ha un allegato `thinking_drop` scritto da Claude Code. Il campo `clientChange.kinds` dice che cosa è cambiato:

| causa scritta da Claude Code | eventi | blocchi | quando |
|-|-|-|-|
| `none` (dal programma non è cambiato niente: lo decide il server) | 25 | 94 | al primo passo di un messaggio nuovo di Mario. Pause da 0,4 a 53 minuti |
| `effortChanged` (cambio di livello, cioè la mod Sforzo o «ultrathink») | 5 | 27 | 12/12 13:12 e 13:39; 13/12 08:03, 08:29, 08:39 |
| `messagesHistoryChanged` (± sistema e strumenti) | 9 | 9 | il passo subito dopo un riassunto: 1 blocco, normale |
| cambio di motore | 0 | 0 | i 2 cambi sono avvenuti dopo pause di oltre un'ora |

- **Legami cercati (`pbm5.py`).** Gli eventi `none` cadono in 23 degli 83 turni di Mario.
  - Turno prima con un blocco di Stop: 10 su 27, cioè 37%. Senza blocco: 13 su 56, cioè 23%. È un legame debole.
  - Livello uguale nel turno prima: 20 casi su 23. Quindi non c'entra il livello.
  - Ora e pause: nessuno schema.
  - **La causa dei 94 resta ignota (IPOTESI: una regola del server sul legame fra firma e prefisso).**
- **La cache non si perde.** La diagnosi dice «messages_changed», con 100-180k token «mancati». Però la stessa risposta legge 170-300k token e ne scrive meno di 10k (`pbm4.py`). Il guaio è solo il pensiero: il modello perde da 1 a 22 blocchi di ragionamento vecchio.
- **Effetto sulla mod Sforzo.** Ogni cambio di livello ha circa il 18% di probabilità di togliere il ragionamento recente (5 su 28). È un costo nascosto del cambio di livello a ogni messaggio, che il 04 non conta.

## 4. Proposte: verdetto, prova, prezzo
✅ = solo vantaggi · ⚖️ = con un prezzo (detto in una riga) · ✓ = già fatta.

**C9-1 (regole)**

| id | verdetto | prova | tipo e prezzo |
|-|-|-|-|
| 1-1 | INDEBOLITA | Conflitto nel testo vero: `REGOLE.md:21` contro «NON riscrivere» in 4 hook (`titolo-giallo`, `domande-chiare`, `nastro-check`, `handoff-check`) e in `foto-chieste:359,365`; «già letto» in 3. Ma il «nascosto» è misurato come «testo corto dopo un testo lungo», non come cosa che Mario non vede | ⚖️ 1-3k token di uscita a blocco e rischio di messaggio doppio, che Mario ha vietato. Prima la foto 🔎 |
| 1-2 | CONFERMATA | `ERRORI.md:12` (RVC E20, «a parte») contro `:48` (E16, «SEMPRE &&»). `guardia.py:51-52` vede solo npm, vitest e playwright. 1 comando con `claude plugin test sforzo \| grep` nel registro | ✅ una regola sola; ⚖️ la guardia più larga nega di più (in 47 ore i suoi 3 blocchi erano tutti falsi) |
| 1-3 | ✓ | `pagina_da_fare` non c'è più in `progetto.json` | — |
| 1-4 | CONFERMATA | `avvio-check.py:745-778` conta dall'ultimo commit di `PASSAGGIO-CONSEGNE.md` (13/12 00:40 UTC). Il registro mostra 4 → 10 → 32 «leggili TUTTI». Codice non cambiato | ✅ il codice; la riga 🔒 di REGOLE:65 va a Mario |
| 1-5 | INDEBOLITA | Conflitto vero: `CLAUDE.md:14` contro `REGOLE:72`, `pr:28`, `unione-pr:9`. Però `REGOLE.md:3` dice già che CLAUDE.md vince, e la pratica lo segue | ⚖️ «ask» = un tocco in più per Mario; non è provato che arrivi sul telefono, e se non arriva blocca le unioni |
| 1-6 | CONFERMATA | `settings.json:460,468` vietano `get_environment` | ✅ |
| 1-7 | regge | `ERRORI.md` ha 8.338 caratteri (stamattina 7.799): continua a crescere | ✅ (la storia resta in STORIA) |
| 1-8 | CONFERMATA | REGOLE ha 15.037 caratteri = 7.160 token = tetto (`kit-check.py:27,153`) | ✅ |
| 1-9 | CONFERMATA | `.claude/agents` = analista, cercatore; `docs/piani-finiti` non esiste | ✅ |
| 1-10 | non rifatta | — | ⚖️ tocca il kit di 7 progetti (modulo «app») |
| 1-11 | non rifatta | — | ⚖️ regole più larghe, meno controlli |
| 1-12 | non rifatta | `domande/SKILL.md:67` conferma il silenzio-assenso | ⚖️ tocca le scelte di Mario: va chiesta |
| 1-13 | non rifatta | — | 🔒 domanda unica con 1-4 |

**C9-2 (hook)**

| id | verdetto | prova o nota | tipo e prezzo |
|-|-|-|-|
| 2-1, 2-2 | IPOTESI (non riprodotte) | gara dedotta dal codice | ✅ `os.replace` non costa nulla |
| 2-3 | IPOTESI | nessun origin lento simulato | ✅ «ultimo ok»; ✅ tetti alla scadenza dell'hook |
| 2-4 | CONFERMATA | soglia del server a 300k: la rete a 355k non scatta mai | ✅ (solo la testa del file) |
| 2-5 | IPOTESI | — | ⚖️ cambia quando scattano 3 hook |
| 2-6 | ✓, ma il valore era gonfiato | un blocco vale ~199k token letti ≈ 0,04 $, non 480k | — |
| 2-7 | regge, piccola | 2,6k token × ~99 passi × 0,20 $/M ≈ 0,05 $ a riassunto (~0,3 $/giorno). **Doppione di C9-3-3:** farne una sola | ⚖️ rischio di togliere una parte che serve di rado |
| 2-8, 2-10 | reggono | — | ✅ |
| 2-9 | IPOTESI | prima la misura | ✅ (solo il log) |
| 2-11 | CONFERMATA | `guardia.py:23` «lascia passare» contro `settings.json:269` «rotta = nega»; manca `-I` | ✅ |
| 2-12 | regge | — | ⚖️ se `comune.py` si rompe, cadono tutti gli hook che lo usano (serve la copia di riserva) |

**C9-3 (compattazione)**

| id | verdetto | prova | tipo e prezzo |
|-|-|-|-|
| 3-1 | **CONFERMATA** | Archivio della mod senza `skill-usate` (chiavi lette alle 13:21). Solo 4 chiamate `Skill` in 53 ore, l'ultima il 13/12 07:37 UTC, prima della mod. `invoked_skills` = 50.287 caratteri (domande e workflow-authoring) in tutti i 9 riassunti dal 13/12 07:43 al 14/12 13:16, anche con la mod 0.10.2. `filtraSkill` tiene ciò che non ha l'ora (`register.tsx:633-645`). Torna a ogni contenitore nuovo | ⚖️ ~2,1 $/giorno. Però il testo di `domande` sparisce 3 ore dopo l'uso e Claude la richiama di rado (1 volta in 53 ore): regole delle domande fuori dalla memoria. In più fa ripartire il giorno di prova della mod (C1) |
| 3-2 | INDEBOLITA | Il motore prepara già il riassunto da fermo (3 volte, 0 secondi di attesa). Il `/compact` della mod non è mai partito (`fermo.n = 0`) | ⚖️ ~17% di riassunti in più (da 25k a 260k invece che a 300k): ~0,6 $/giorno, mai provato in cloud, serve il sì di Mario |
| 3-3 | regge, piccola | 0,15 $/giorno (P1) | ⚖️ come 2-7, di cui è il doppione |
| 3-4 | regge | l'ordine PostCompact/SessionStart non è provato | ✅ zero token; un hook in più |
| 3-5 | regge, con un solo caso | caso #6 | ✅ (~170 token a ponte) |
| 3-6 | regge | 3,6 $ in 2 giorni | ⚖️ rapporti spezzati, più aiutanti in fila |
| soglia | CONFERMATA «non toccare» | soglia vera 300.000 dal server (§2) | — |

**C9-4 (motore)**

| id | verdetto | prova | tipo e prezzo |
|-|-|-|-|
| 4-1 | CONFERMATA | `cost-state` (§1) | ✅ |
| 4-2 | **CONFERMATA nei numeri; rimedio non provato** | Aiutanti dei Workflow: 32 Fable con `modelNotNamed: true` (meta `workflow-subagent`) + 2 «opus» scritti, 105,43 → 61,10 $, tutto il 13/12. Il «−15 $/giorno medio» vale solo se ogni 3 giorni c'è un giro così. `agent.spawn` nei tipi: `index.d.ts:588` e seguenti, «workflow… A rewrite of its `prompt` and `model` applies»; il prompt no, per i copioni nascosti | ⚖️ chi vuole Fable lo deve scrivere; vale solo dove c'è la mod; tocca Sforzo (giorno di prova) |
| 4-2 bis | `turn.step` al posto di `agent.spawn`: **INDEBOLITA** | `TurnStepInput.model` si riscrive per ogni richiesta, anche degli aiutanti (`agentId`, `index.d.ts:22045`). Ma va riscritto a ogni passo: un passo saltato (guasto, `copiaAttiva` falsa) = cambio di motore a metà, con la cache riscritta a prezzo Fable. La scheda dell'aiutante e i suoi riassunti restano Fable, e `spreco-token` lo conta Fable | Ripiego, non scelta. Alternativa per tutto il kit: allargare `workflow-mario.py` (c'è già un PreToolUse su Workflow) a «chat su Fable → scrivi `model` in ogni agent()». Fragile: i copioni passano anche per `scriptPath` |
| 4-3 | INDEBOLITA | Già fatta in parte. La mod (`register.tsx:1116-1131`) abbassa gli aiutanti di un gradino; la scatola nera del 14/12 ha 7 aiutanti passati da xhigh a high e 2 rimasti a medium. Con la chat a «max» però vanno a xhigh. Il risparmio resta IPOTESI | ✅ `effort` nei 2 agenti |
| 4-4 | regge, valore ~0 | 0 cambi a cache calda in 3 giorni | ⚖️ se l'hook non risponde in 30 s, blocca il cambio |
| 4-5, 4-7, 4-9 | reggono | — | ✅ |
| 4-6 | regge come prova | — | ⚖️ crediti fuori dal piano, senza tetto |
| 4-8 | regge | — | ⚖️ ~20 s di attesa |
| 4-10 | d'accordo: non ora | — | — |
| 4-11 | regge | — | ⚖️ Mario non può più accendere il fast mode |
| 4-12 | regge, con una correzione | i registri non vedono il 6,4% della spesa (§1) | ✅ se legge anche `cost-state`/`get_session` |

## 5. Cosa NON ho provato
- **`agent.spawn` e `turn.step` dal vivo:** letti solo nei tipi.
- **PreModelSwitch e i campi `model`/`context_window_size` negli hook:** solo manuale e changelog.
- **Chi spende i 21 $ fuori dai registri:** è un'ipotesi. Il classificatore della modalità auto non è provato.
- **La causa dei 94 blocchi tolti con `none`:** ignota.
- **C9-1-10…13 e C9-2-1/2/3/5/9:** non li ho rifatti; ho letto solo i loro rapporti.
- **Il «nascosto» di C9-1-1:** solo Mario lo può vedere (foto).
- **I token delle skill (14k):** stima, caratteri ÷ 3,5.
