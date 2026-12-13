# 09 · Idee dal mondo (dicembre 2026): fatti dai manuali e dal web, con data e fonte

Stesura del 13/12/2026. Solo studio: nessun file del repo toccato, tranne questo.

**Come ho letto.** I manuali ufficiali sono le copie scaricate oggi 13/12 alle 07:02–07:09 UTC dal lavoro interrotto (risposta 200), in `/tmp/claude-0/s/232122482971/scratchpad/c6/09-idee-dal-mondo/docs/` (`code/` = code.claude.com/docs/en, `platform/` = platform.claude.com/docs/en). Le ho rilette io con `grep` e `sed`; non le ho riscaricate. Le pagine dei manuali non hanno una data propria: vale «lette il 13/12/2026». Il web (domanda 5): Parallel Search, una ricerca, il 13/12. Versione di Claude Code qui: 2.1.346.

**In una riga.** Nessuna sorpresa che smonti il kit. Tre cose contano: la guardia oggi resta «a porte aperte» se si rompe (09-1), la cache dura 5 minuti e non 1 ora appena l'account passa ai crediti (09-2), e le mod arrivano in cloud solo dall'account, non dal repo (09-3).

## 1. Fatti verificati (parole esatte)

| # | Fatto | Fonte (letta 13/12/2026) |
|---|---|---|
| F1 | Cambiare livello: «On most models, changing the effort level mid-session means the next request reads the entire conversation history with no cache hits.» Ma: «With an API key or a Claude subscription, changing effort keeps the cache on Fable 5.1 and later, Opus 5.5, Sonnet 5.5, and Haiku 5.5.» Si rompe invece su Bedrock, Google Cloud, gateway, con `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` o HIPAA. Prima della v2.1.260 si rompeva anche su Fable 5.1. | https://code.claude.com/docs/en/prompt-caching.md («Changing effort level») |
| F2 | API: «A per-message change leaves everything before it unchanged, so the cached prefix still matches. A top-level change can invalidate all or part of the cache.» Il livello per messaggio è «in beta on select models» (Fable 5.2 e Opus 5.5 ci sono). | https://platform.claude.com/docs/en/build-with-claude/effort-per-message |
| F3 | Cambio motore: «Each model has its own cache»: la richiesta dopo rilegge tutta la chat senza cache. Vale anche per skill con `model:` e per il ripiego automatico. Il consigliere (`/advisor`) no: «keeps the cached prefix intact». | prompt-caching.md («Switching models», «Connecting or removing an MCP server») |
| F4 | Prezzi per milione di token. Fable 5.2: entrata 8 $, scrittura cache 5 min 10 $, 1 ora 16 $, lettura 0,20 $ (0,025x), uscita 40 $. Opus 5.5: 4 · 5 · 8 · 0,20 (0,05x) · 20 $. Regola: 5 min = 1,25x, 1 ora = 2x. | https://platform.claude.com/docs/en/about-claude/pricing |
| F5 | Durata: con abbonamento dentro il piano la chat principale ha 1 ora; «Once you go over your plan's usage limit and Claude Code draws on usage credits… Claude Code drops the main conversation to the five-minute TTL». Aiutanti e riassunto: 5 minuti. Si sceglie con `promptCacheTtl` (`5m`/`1h`, v2.1.242+). | prompt-caching.md («Cache lifetime») |
| F6 | Riassunto: la richiesta che lo scrive legge la chat dalla cache se è calda; a cache scaduta la ripaga intera. Consiglio ufficiale: «run `/compact` at a natural break in your work… instead of waiting for auto-compaction to trigger mid-task». | prompt-caching.md («Compacting the conversation») |
| F7 | Dopo il riassunto: CLAUDE.md riletto dal disco; regole con `paths:` e contesto aggiunto dagli hook «summarized with the rest»; corpi delle skill rimessi fino a un tetto, «oldest dropped first»; al massimo 5 file recenti; gli hook SessionStart con `compact` girano e il loro testo entra. | https://code.claude.com/docs/en/context-window.md («What survives compaction») |
| F8 | PreCompact: l'uscita diventa istruzioni del riassunto, «under 10,000 characters per hook», oltre viene tagliata; può bloccare il riassunto. PostCompact: «No decision control», l'errore lo vede solo l'utente. | https://code.claude.com/docs/en/hooks.md («PreCompact», tabella dei codici d'uscita) |
| F9 | Hook: quelli dello stesso evento «run in parallel»; `additionalContext`, `systemMessage` e uscita: tetto 10.000 caratteri, oltre va in un file con anteprima di 2.000; le note per una chiamata di strumento: 2.000 caratteri in tutto, «shared across every hook». | hooks.md (righe 435, 1136–1139, 2495) |
| F10 | Hook che fallisce: «when a hook fails or times out, Claude Code still carries out the action. A policy hook with a wrong path or a crashing script then lets everything through. To block the action instead, set `"onFailure": "block"`» (v2.1.295+). | hooks.md («Block the action when a hook fails») |
| F11 | Hook in sottofondo: `"async": true` solo per hook `command`; non può bloccare; niente `timeout`. `asyncRewake` sveglia Claude con uscita 2. `PostToolBatch` gira una volta per gruppo di strumenti; `if` filtra con la sintassi dei permessi (es. `Bash(git *)`). | hooks.md («Run hooks in the background», «PostToolBatch», riga 450) |
| F12 | Cloud: parte da un clone nuovo. Arrivano CLAUDE.md, hook, `deny`/`ask`, `.mcp.json`, regole, skill del repo. NON arrivano: i negozi scritti nel repo (`extraKnownMarketplaces`) e i plugin installati sul computer. Per un plugin in cloud: «add it to your claude.ai account at claude.ai/customize/plugins, then start a new session». | https://code.claude.com/docs/en/cloud-environments.md · https://code.claude.com/docs/en/plugins/install.md |
| F13 | Note di rilascio. 2.1.346 (11/12/2026): il modo automatico controlla le modifiche di Claude agli script degli hook. 2.1.345 (10/12): agli hook di strumenti, permessi e Stop arrivano `model` e `context_window.context_window_size`; gli hook in sottofondo che falliscono ora si vedono; `/autocompact` resta salvato per le sessioni cloud dopo. 2.1.341 (9/12): riassunto più veloce (scritto senza brutta copia). 2.1.340 (8/12): le modifiche alla scheda di un plugin di un negozio di terzi arrivano «only with a new version or a reinstall». 2.1.339 (7/12): mod, opzione `from` che «continues a conversation from its cached prefix». | https://code.claude.com/docs/en/changelog.md |
| F14 | Altri, livello o motore passo per passo. Vals Router Index (aggiornato 9/12/2026): i router «appear to run models at a lower reasoning effort by default»; quando l'ultimo passo va al motore debole passa il 25% contro il 46%. LiteLLM (2/9/2026, 21 compiti): scelte più stabili = più cache letta (87% contro 82%), costo per compito risolto 0,70 $ contro 1,28 $. LangChain (1/10/2026): costo mediano −64%, qualità uguale (p = 0,49). CodeRouteBench (arXiv 2612.10245, dicembre 2026): il motore minimo che basta «is barely predictable from request-side features». Relay-Router (arXiv 2612.10269, 7/12/2026): motore forte nei primi 3 passi, poi un solo cambio, per limitare la riscrittura della cache; −42% di costo. | https://www.vals.ai/benchmarks/vals_router_index · https://docs.litellm.ai/blog/heuristic-v2 · https://www.langchain.com/blog/how-to-build-a-model-router-in-the-harness · https://arxiv.org/html/2612.10245 · https://arxiv.org/html/2612.10269v1 |

## 2. Trovate

**09-1 · idea · La guardia non deve restare aperta se si rompe** (valore 5 · costo 1 · rischio 2)
FONTE: F10. Oggi (`.claude/settings.json`): 15 hook PreToolUse, nessuno con `onFailure`; `guardia.py` gira con `2>/dev/null || true` e 20 secondi. Se lo script va in errore o scade, il comando pericoloso passa. Cambio: per `guardia.py` (e `chiave-ambiente.py`) togliere `|| true` e mettere `"onFailure": "block"`; una prova con lo script rotto apposta. Rischio: un difetto della guardia ferma ogni comando Bash finché non si corregge. Non è fra le correzioni di oggi (forme travestite, rami).

**09-2 · idea · Avviso «cache a 5 minuti»** (valore 4 · costo 2 · rischio 1)
FONTE: F4, F5. Su Fable 5.2 riscrivere 300.000 token costa circa 4,80 $ (1 ora) o 3,00 $ (5 minuti); leggerli 0,06 $ (conto mio dai prezzi di F4). Quando l'account passa ai crediti la cache dura 5 minuti: i «turni brevi» da 20 minuti e le attese diventano tutte riscritture. Cambio: `spreco-token.py` guarda nel registro `cache_creation.ephemeral_5m_input_tokens` della chat principale; se è sopra zero, una riga in «⚠️ ATTENZIONE». `promptCacheTtl: "1h"` è una scelta di soldi: la decide Mario.

**09-3 · idea · Le mod in cloud passano dall'account** (valore 4 · costo 1 · rischio 1)
FONTE: F12, F13 (2.1.340). Il negozio «ynoy» scritto nel repo non viene aggiunto in cloud. Cambio: in `docs/kit-progetto/CAMBIO-ACCOUNT.md` (oggi parla solo dei Connectors, riga 16) un passo «aggiungi il negozio e le mod in https://claude.ai/customize/plugins»; nella skill `pr` una riga: ogni pubblicazione di una mod alza il numero di versione, sennò non arriva.

**09-4 · idea · Modello e finestra letti dall'ingresso degli hook** (valore 3 · costo 2 · rischio 1)
FONTE: F13 (2.1.345). `handoff-check.py`, `spreco-token.py` e `termo-fable.py` possono leggere `model` e `context_window.context_window_size` dall'ingresso, invece di ricavarli dal registro. Meno codice e soglie giuste per ogni motore.

**09-5 · idea · Prova del tetto di 10.000 caratteri** (valore 3 · costo 1 · rischio 1)
FONTE: F8, F9. Una prova che l'uscita di `ponte-riassunto.py prima` resti sotto 10.000 caratteri (oltre viene tagliata, non salvata) e che gli avvisi sommati di una chiamata restino sotto 2.000. Se il lavoro di oggi sul ponte la ha già, si salta.

**09-6 · idea · Dopo il riassunto le skill si rileggono** (valore 3 · costo 1 · rischio 1)
FONTE: F7. I corpi delle skill più vecchie possono sparire. Cambio: una riga nella parte «dopo» del ponte: «prima di consegne, domande o pr rileggi la skill». Una regola con `paths:` che deve valere sempre va nel `CLAUDE.md`. Nota: la cartella `.claude/rules/` oggi non c'è (`ls`, 13/12), mentre il `CLAUDE.md` del progetto la nomina.

**09-7 · ipotesi · Finestra del riassunto: 395.000 scritto, 301.000 misurato** (valore 4 · costo 1 · rischio 1)
FONTE: `.claude/settings.json` (`autoCompactWindow: 395000`, commit 3ef5fae dell'11/12) contro i rapporti 03 e 13 (4 riassunti a 300.700–302.013); F13 (2.1.345: `/autocompact` salvato per account). Ipotesi, non provata: un valore salvato nell'account o per motore vince su quello del repo. Se è così l'handoff a 350.000 non scatta mai prima del riassunto. Prova: `/autocompact` in una sessione cloud e leggere il valore.

**09-8 · ipotesi · Consigliere al posto del cambio di motore** (valore 4 · costo 2 · rischio 3)
FONTE: F3; https://code.claude.com/docs/en/advisor.md («experimental»; «a Fable advisor bills to usage credits on plans where Fable usage does»). Per «Fable pensa, Opus esegue»: Opus lavora, Fable consigliere nei punti di scelta, senza perdere la cache. Da misurare prima; tocca i soldi, quindi è una domanda per Mario.

**09-9 · ipotesi · Avviso prima del cambio di motore** (valore 3 · costo 2 · rischio 2)
FONTE: F3; hooks.md («PreModelSwitch»: se non risponde in 30 secondi blocca il cambio). Il kit ha solo PostModelSwitch (`termo-fable.py cambio`). Un hook PreModelSwitch che sopra una soglia dice il costo stimato della rilettura.

**09-10 · idea · Sforzo: ultimo passo a livello pieno, e due misure in più** (valore 3 · costo 2 · rischio 1)
FONTE: F14 (Vals, LiteLLM). Sforzo ha già il freno sulle rotture della cache (`register.tsx` righe 936–941) e la lista «mai abbassare». Aggiungere alla lista i messaggi di chiusura (unisci, pubblica, push). Nel banco di `14-sforzo-banco.md`: quota di cache letta e costo per compito riuscito.

**09-11 · ipotesi · Meno processi per ogni strumento** (valore 3 · costo 3 · rischio 2)
FONTE: F9, F11. Oggi a ogni strumento partono 15 hook prima e 11 dopo. Spostare i contatori (`handoff-check tool`, `turno-breve tool`, `spreco-token tool`) su `PostToolBatch`; filtrare con `if` quelli che guardano solo `git push`. Prima si misura: girano già in parallelo, il guadagno può essere piccolo. Non ho letto la tabella di `if` per i comandi composti.

**09-12 · ipotesi · Hook in sottofondo per chi salva soltanto** (valore 2 · costo 2 · rischio 3)
FONTE: F11, F13. `scorta.py tool` (60 secondi) con `async: true`. Rischio: git della scorta insieme al git di Claude.

## 3. Idee scartate

| Idea | Perché no |
|---|---|
| Hook PostCompact per scrivere nella chat | F8: non può; la strada giusta è SessionStart con `compact`, che il kit usa già. Chiude il «rimandata» del rapporto 13 |
| Bloccare il riassunto automatico con PreCompact | Si può (F8), ma il contesto si riempie e la chat si ferma |
| Riassunto a riposo (`idleCompaction`) | Vale solo in terminale, VS Code e app sul proprio computer, con cache da 1 ora e 200.000 token: le sessioni cloud non sono nell'elenco (settings-reference.md) |
| Router di motori esterni (Databricks 9/12, Baseten 4/11, Divyam 8/12, Copilot Fusion 7/12) | Numeri dichiarati da chi vende; servono un gateway e più fornitori; ogni cambio di motore perde la cache (F3) |
| Livello per messaggio mandato da noi (F2) | La richiesta la costruisce Claude Code; Sforzo misura già le rotture |
| `lockedEffortLevel` (2.1.340) | Impostazione per organizzazioni: bloccherebbe Sforzo |
| Context editing, strumento memoria, task budgets | Sono dell'API (in beta) per chi scrive la propria app. Nei manuali di Claude Code letti: come accenderli da un kit, non trovato |
| Mod con `from` per un quiz a basso costo (2.1.339) | Solo un'idea: costo vero non misurato, e il rapporto 13 ha già un voto a macchina |

## 4. Ordine consigliato

1. 09-1 guardia chiusa in caso di errore (una riga e una prova).
2. 09-7 la prova della finestra (un comando): decide se la soglia dell'handoff ha senso.
3. 09-3 passo delle mod nel cambio account; 09-5 e 09-6 (una riga l'una).
4. 09-2 avviso cache a 5 minuti; 09-4 modello dall'ingresso.
5. 09-10 Sforzo; poi le ipotesi 09-8, 09-9, 09-11, 09-12, ognuna con una misura prima.

Non guardato: Context7 (ho usato le pagine ufficiali già scaricate); i tempi veri degli hook; i prezzi scritti dentro Sforzo contro F4; le pagine sul pensiero (`extended-thinking`, `preserved-thinking`); le note di rilascio prima della 2.1.339; i rapporti 04, 14, 18, 19 li ho confrontati solo per parole chiave, quindi un doppione è possibile.
