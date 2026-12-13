# 18 · Dove va il contesto: bilancio per categoria fra un riassunto e l'altro

Stesura finale · 13/12. Solo studio: nessun file del repo toccato, tranne questo.

**Come rifare le misure.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/18-bilancio-contesto; cd $S; python3 -I s10_bilancio.py` (poi `s11_fisso.py`, `s12.py`, `s13.py`; libreria `lib.py`). Leggono il registro vivo `/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl` ma solo le prime 4400 righe (`LIMITE` in `lib.py`), così i numeri restano uguali. Token stimati = caratteri/3,5, tranne il ragionamento (preso da `usage.output_tokens_details.thinking_tokens`).

**In una riga.** Il contesto non lo riempiono più gli hook (3,9% della crescita) ma il ragionamento (25-39%) e gli esiti di Bash (circa 16%). La stima a caratteri sottostima di un quarto: ogni cifra qui sotto è un minimo.

## 1. Bilancio per tratto (4 tratti completi, righe 0-4123; riassunti alle righe 921, 2373, 3353, 4123)

| Categoria (token stimati, migliaia) | Tratto 0 | Tratto 1 | Tratto 2 | Tratto 3 |
|---|---|---|---|---|
| Crescita vera del contesto (`usage`: primo→ultimo passo) | 227 (72→299) | 221 (77→298) | 213 (81→294) | 210 (89→299) |
| d · ragionamento | 56,6 | 61,0 | 82,1 | 74,0 |
| a · esiti degli strumenti | 42,9 | 34,6 | 38,0 | 38,2 |
| e · ingressi delle chiamate (comandi, file) | 26,5 | 29,4 | 28,9 | 27,7 |
| b · hook e sistema | 15,7 | 17,6 | 7,3 | 10,1 |
| c · testo per Mario | 3,9 | 9,2 | 4,4 | 1,7 |
| f · messaggi di Mario (testo) | 0,1 | 4,6 | 0,2 | 0,1 |
| f · foto (920×2000, circa 2.453 token l'una, area/750) | 3 = 7,4 | 5 = 12,3 | 2 = 4,9 | 0 |
| Stima totale / crescita vera | 0,64 | 0,71 | 0,76 | 0,72 |

Parte fissa (g), prima richiesta: 71.795 token; dopo i riassunti 77.366 · 81.470 · 88.858 token (`s05_usage.py`). Pesi in caratteri (`s11_fisso.py`): strumenti 191.737 (≈54,8k token, 33 strumenti; il solo `Artifact` 60.153 = 31%), prompt di sistema 21.170, CLAUDE.md + REGOLE.md 17.287, elenco skill 18.554, agenti 4.856, istruzioni dei server MCP 6.175.
Totale tutta la chat (4400 righe, `s10_bilancio.py`): d 291k · a 163k · e 120k · b 83k · c 20k · f 5k.

## 2. Trovate

### 18-1 · idea · Il ragionamento è la voce più grossa, e quasi tutto a «xhigh»
- **PROVA.** `s10_bilancio.py`: 25% / 28% / 39% / 35% della crescita dei 4 tratti. `s12.py`, richieste uniche per livello: Opus xhigh 383 richieste = 238.871 token (624 l'una); Opus medium 34 = 9.102 (268); Fable xhigh 14 = 20.700; Fable max 10 = 22.266 (2.227 l'una). Il ragionamento resta nel contesto: senza contarlo la stima scende a 0,35-0,43 della crescita (non spiegabile), e le firme pesano 4,1-4,8 caratteri per token di ragionamento (`s11_fisso.py`, 247k-363k caratteri per tratto); nei registri `thinkingBlocksSent` sale fino a 89 (riga 2279) con `newlyDropped n=6`.
- **Causa.** Le richieste di sola esecuzione (un comando dopo l'altro) pagano lo stesso livello delle decisioni. Ipotesi: la parte che resta nel contesto è la firma, non il testo (i blocchi hanno testo vuoto: 407 su 411).
- **Rimedio.** La mod Sforzo (già in prova) porti a medium i turni che sono solo seguito di strumenti. Stima, ipotesi (non provato sulla qualità): se il 60% delle richieste xhigh fosse medium, 383×0,6×(624−268) ≈ 82k token in meno su 871k di crescita (circa 9%).
- **Valore 4 · costo 2 · rischio 3** (qualità del ragionamento).

### 18-2 · difetto · Lo strumento Read quasi non si usa: i file entrano con `cat`/`sed` e si rileggono
- **PROVA.** `s13.py`: 98 esiti Bash di lettura (`cat`/`sed -n`/`head`) = 69.833 token, 43% di tutti gli esiti (163k); `Read` usato 2 volte. File letti 4+ volte a pezzi: `hooks/register.tsx` 15 volte (13.811 token), `hooks/sforzo.test.tsx` 11 (5.542), `C1-sforzo-e-kit.md` 11 (4.367), `sforzo/hooks/register.tsx` 8 (5.549), `docs/ERRORI.md` 6 (4.838), `handoff-check.py` 6 (4.585). Letture o grep identici nello stesso tratto: 8 casi = 8.888 token.
- **Causa.** Ipotesi: la regola «prima `grep -n`, poi solo le righe utili» spinge a tanti `sed` piccoli sullo stesso file, che alla fine costano più di una lettura unica. Il registro non dice la ragione.
- **Rimedio.** Una riga in REGOLE.md («stesso file letto la 3ª volta: lo riassumo in `docs/lavori-in-corso/<C>.md` e non lo rileggo»); misura di controllo: stessi conti di `s13.py` dopo una settimana.
- **Valore 3 · costo 1 · rischio 1.**

### 18-3 · idea · Un tetto agli esiti lunghi di Bash (oggi `uscite-corte.py` copre solo `set_session_title`)
- **PROVA.** `.claude/hooks/uscite-corte.py`: `CORTI` ha una sola voce. Esiti Bash 351 = 138.220 token (85% degli esiti). Sopra 4.000 caratteri: 29 esiti, 217.366 caratteri; tagliandoli a 4.000 si risparmiano 28.962 token (sopra 2.000: 73 esiti, 56.870; sopra 8.000: 12 esiti, 7.813). Il più lungo: 16.516 caratteri. Il titolo invece funziona: 64 esiti su 66 accorciati (`mcpOutputReplaced`), 217 caratteri l'uno.
- **Causa.** Nessun tetto sugli esiti Bash; gli altri strumenti non titolo sono poca cosa (`get_session` 6 volte = 4.509 token, `Workflow` 3.650, `ReadNotifications` 2.703).
- **Rimedio.** Ipotesi da verificare prima (non l'ho provato): se `updatedToolOutput` vale anche per Bash (la guida citata nell'hook parla di strumenti MCP), allora tetto a 4.000 caratteri con coda «tagliato, N caratteri in /tmp/…»; altrimenti la variabile `BASH_MAX_OUTPUT_LENGTH` nell'`env` di `settings.json` (nome da confermare con la guida). Il taglio nasconde il fondo: tenere fuori `git`/`prove` (errori in coda).
- **Valore 3 · costo 2 · rischio 3.**

### 18-4 · difetto · Il riavvio del contenitore rimanda ogni volta lo stesso testo d'avvio
- **PROVA.** `s12.py`: 14 messaggi «RIAVVIO del contenitore, stessa sessione: le regole d'avvio le hai già…» da 1.554 a 2.876 caratteri (riga 241 → 3802): ≈7,5k token; con i 4 ponti dopo i riassunti (5.221, 8.149, 14.242, 10.158 caratteri) i SessionStart sono 20.297 token = 24,5% della voce b. Le righe 586, 766, 837 (stesso contesto, 1.874-2.018 caratteri) sono quasi uguali.
- **Causa.** `avvio-check.py` ricalcola e rimanda i dati anche quando non è cambiato nulla.
- **Rimedio.** Se l'impronta (hash) dei dati è uguale all'ultima, una riga («riavvio, niente di nuovo»). Risparmio ≈ 14×1.600/3,5 ≈ 6,4k token su 871k (0,7%).
- **Valore 2 · costo 2 · rischio 1.**

### 18-5 · idea · Strumenti che non si usano pesano 23% del contesto iniziale
- **PROVA.** `s11_fisso.py`: `Artifact` 60.153 caratteri ≈ 17,2k token (23% dei 71.795 iniziali), usato 0 volte nelle 4400 righe (solo `ArtifactData` 2 volte); `Workflow` 9.282 (10 usi), `request_credential` 8.704 e `update_trigger` 6.764 (0-1 usi). Ogni token fisso si rilegge a ogni passo: i passi sono 600 richieste (`s05_usage.py`).
- **Causa.** Ipotesi: gli strumenti li mette l'ambiente; il repo non ha un elenco da accorciare.
- **Rimedio.** Provare `permissions.deny` o `deniedTools` per `Artifact` in una chat di prova e rimisurare il primo contesto (se scende a ≈54k, vale). Non l'ho provato.
- **Valore 4 · costo 2 · rischio 3** (le chat dove serve gli Artifact si bloccano).

### 18-6 · ipotesi · La stima a caratteri sottostima di un quarto
- **PROVA.** Rapporto stima/crescita 0,64 · 0,71 · 0,76 · 0,72 (0,67 · 0,76 · 0,78 senza il tratto 3 con le foto aggiunte). Ipotesi sulla causa: l'italiano e il JSON hanno circa 3 caratteri per token, non 3,5; le firme del ragionamento pesano di più; ogni chiamata ha un'intestazione. Non provato con un esperimento.
- **Rimedio.** Per le soglie che usano caratteri (hook `spreco-token.py`, `uscite-corte.py`), dividere per 3 e non per 3,5, o meglio usare sempre `usage` (già misurato). Controllare con `grep -n "3.5\|3,5" .claude/hooks/*.py` (non fatto).
- **Valore 2 · costo 1 · rischio 1.**

### 18-7 · idea · Foto: 10 immagini da 920×2000 ≈ 24,5k token, rilette a ogni passo
- **PROVA.** `s12.py`: righe 838, 881, 1409 (4 foto), 2359, 3114, 3185. Esempio: le 4 della riga 1409 (≈9,8k token) restano per i ≈100 passi fino al riassunto 2. Stima: ~1M token di lettura dalla cache, circa il 3,5% dei 28M del tratto 1 (`s05_usage.py`).
- **Rimedio.** Se le foto di Mario arrivano grandi, la regola «foto» riduca a metà prima di tenerle (non è chiaro che l'app lo permetta: ipotesi). Poco guadagno.
- **Valore 1 · costo 3 · rischio 2.**

### 18-8 · nota · Cosa NON è più un problema (già corretto, misurato)
- Hook su tutta la chat: SessionStart 20,3k + UserPromptSubmit 4,2k (49 volte, ≈85 token) + PostToolUse 4,4k + Stop 5,0k = 33,9k = 3,9% della crescita (871k). Il «Stop hook» ripetuto 19 volte (262 token l'uno, il più frequente 6 volte) è il caso già sistemato. `task_reminder` 56 volte = 7,6k token è del sistema, non toccabile.
- Il riassunto resta piccolo: 9.853-11.353 caratteri (2,8-3,2k token) contro 300k: la memoria portata avanti è ≈1% del contesto, il resto del costo è la parte fissa da 77-89k (confermato da `13-memoria-da-zero.md`).

## 3. Non misurato
- «Contesto morto» (mai più usato dopo l'ingresso): serve seguire ogni esito riga per riga; non fatto. L'indizio migliore sono i 4 conti di 18-2.
- Il comportamento vero di `updatedToolOutput` su Bash e di `permissions.deny` sugli strumenti: nessuna prova.
- Tratti 4 e 5 (righe 4123+): oltre il `LIMITE`; la chat sale sopra 6.300 righe.
- La quota di cache scritta/riletta in euro: è il tema 19.

## 4. Ordine consigliato
1. 18-2 (una riga in REGOLE.md, nessun codice).
2. 18-5, con prova su una chat (può togliere 17k token da ogni passo: la voce che rende di più per sforzo).
3. 18-1 dentro la mod Sforzo (già in prova).
4. 18-3 dopo aver verificato Bash con `updatedToolOutput`.
5. 18-4, poi 18-6; 18-7 per ultima.

I file toccabili sono del kit (`uscite-corte.py`, `avvio-check.py`, REGOLE.md): le correzioni vanno portate anche alla fonte del kit.
