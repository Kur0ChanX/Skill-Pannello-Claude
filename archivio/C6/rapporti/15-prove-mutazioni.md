# 15 · Le prove del kit sono vere prove? Mutazioni su guardia, soglia e ponte

Stesura 13/12. Solo studio: nessun file del repo toccato, tranne questo. Le mutazioni sono state fatte solo nella copia.

**Come rifare le misure.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/15-prove-mutazioni; python3 -I $S/muta.py` (tutte, circa 4 minuti, 4 banchi in parallelo dentro `$S/copia/_w/`) oppure `python3 -I $S/muta.py G21 H3` (solo quelle). Elenco delle mutazioni (testo tolto → testo messo) in testa a `muta.py`; esiti in `$S/esiti.json`. Ogni mutazione: file mutato, `python3 -I tools/test-<hook>.py` (120 s al massimo), file rimesso com'era. Versione degli hook: quella del 13/12 (guardia 411 righe, ponte 955, soglia 404).

**In una riga.** 60 mutazioni, 50 uccise, 10 sopravvissute (83%). Guardia e soglia tengono bene (86%), il ponte meno (63%): i buchi del ponte sono quasi tutti nelle righe che parlano di git e del diario.

**Giudizio.** Oggi ci si può fidare della batteria per cambiare `guardia.py` e `handoff-check.py`, dopo aver aggiunto le prove 15-1, 15-2 e 15-4 (tre righe l'una). Per `ponte-riassunto.py` no, finché non ci sono 15-3, 15-5 e 15-6: un guasto lì passerebbe verde.

## 1. Trovate (dalla più grave)

**15-1 · difetto · soglia: il conto del contesto ignora `cache_creation_input_tokens` e nessuna prova lo vede.**
PROVA: H3, tolta la chiave dalla somma di riga 283 → `test-handoff-check.py` 91/91 verde: **sopravvissuta**. Le trascrizioni finte hanno solo `input_tokens` e `cache_read_input_tokens`. Nella vita vera, dopo una pausa oltre l'ora, tutto il contesto sta in `cache_creation`: col guasto la chat leggerebbe circa 0 e l'avviso di handoff non partirebbe.
Rimedio: dato un registro con `usage {input_tokens: 10, cache_read_input_tokens: 0, cache_creation_input_tokens: 360000}` e un messaggio → atteso «PROTOCOLLO DI HANDOFF».
valore 5 / costo 1 / rischio 1.

**15-2 · difetto · soglia: l'esenzione dei mod può allargarsi a tutte le chiamate senza che una prova si accenda.**
PROVA: H2, `startswith("toolu_plugin_")` → `startswith("toolu_")` → verde: **sopravvissuta**. Nessuna prova manda un PostToolUse con un `tool_use_id` vero del modello («toolu_01…»). Col guasto l'avviso dopo uno strumento non parte più: in un turno lungo senza messaggi di Mario la soglia si salta. La stessa mutazione nella guardia (G18) è uccisa: lì la prova c'è.
Rimedio: dato PostToolUse oltre soglia con `tool_use_id: "toolu_01abc"` → atteso avviso completo; con `"toolu_plugin_x"` → atteso muto.
valore 5 / costo 1 / rischio 1.

**15-3 · difetto · ponte: le righe «DA SALVARE O ALLINEARE» non hanno prova.**
PROVA: P10 (tolta «N salvataggi non ancora su GitHub») e P17 (tolta «ramo indietro di N») → verdi: **sopravvissute** tutte e due. È la riga che dopo un riassunto dice che c'è lavoro non salvato.
Rimedio: dato un repo finto con origin finto e 1 commit locale in più → atteso nel ponte A «1 salvataggi non ancora su GitHub (push)»; dato origin avanti di 2 → atteso «ramo indietro di 2 (fetch e merge normale prima di lavorare)»; dato tutto pari → attesa nessuna riga «DA SALVARE».
valore 5 / costo 2 / rischio 1.

**15-4 · difetto · guardia: `zsh -c` e `dash -c` non sono provati.**
PROVA: G21, `(?:ba|z|da)?sh` → `(?:ba)?sh` in `forma_normale` → 265/265 verde: **sopravvissuta**. Col guasto `dash -c "rm -rf x"` passerebbe (dash c'è in ogni contenitore Debian).
Rimedio: dato `dash -c "rm -rf x"`, `zsh -c 'git push -f'`, `sh -lc "git reset --hard"` → atteso deny per tutti e tre.
valore 4 / costo 1 / rischio 1.

**15-5 · difetto · ponte: una riga «user» qualunque può passare per parole di Mario.**
PROVA: P5, in `arrivati()` tolto `and origine == 'human'` → verde: **sopravvissuta**. Col guasto il risultato di uno strumento o il testo di un hook, arrivati durante il riassunto, finirebbero nel ponte come «parole dell'utente».
Rimedio: dato un registro con una riga `type: user` senza `origin.kind = human` (un `tool_result`) con ora dopo `a` → atteso che `arrivati()` non la contenga; con `origin.kind = human` → attesa presente.
valore 4 / costo 1 / rischio 1.

**15-6 · difetto · ponte: il taglio per spazio e il diario possono mentire in silenzio.**
PROVA: P11 (la sezione senza posto sparisce, niente riga «tagliato per spazio») e P13 (`tagliato = False`: il diario scrive «intero» anche se il testo è tagliato) → verdi: **sopravvissute**. Il commento del codice dice «mai sparire in silenzio», ma nessuna prova lo tiene fermo.
Rimedio: dato `componi()` con parti fisse che lasciano 100 caratteri e una sezione di 500 → attesa la riga «(tagliato per spazio: … → cerca-chat)»; dato un ponte che arriva a TETTO e finisce con «…» → attesa nel diario `intero: false`.
valore 3 / costo 2 / rischio 1.

**15-7 · difetto · ponte: un riassunto vecchio può essere contato come nuovo.**
PROVA: P15, tolto il confronto dell'ora in `riassunto_nuovo()` → verde: **sopravvissuta**. Col guasto «CAUSE SENZA ETICHETTA» e il voto del diario verrebbero dal riassunto di prima.
Rimedio: dato un registro con una sola riga `isCompactSummary` con ora PRIMA di `a` → atteso `riassunto_nuovo()` = None e nel ponte «CAUSE … non contate».
valore 3 / costo 1 / rischio 1.

**15-8 · difetto · ponte: nessuna prova controlla che `prima` salvi la storia del registro.**
PROVA: P19, `cc.salva_storia(...)` → `pass` → verde: **sopravvissuta**. Qui si è guardata solo la prova del ponte: `test-cerca-chat.py` forse prova la funzione, ma non che l'hook la chiami (**ipotesi**, non controllata).
Rimedio: dato `ponte-riassunto.py prima` con un registro finto e HOME finta → atteso un file nuovo in `~/.claude/registri-chat/`.
valore 3 / costo 1 / rischio 1.

**15-9 · difetto · guardia: `remove_tree` nel codice in linea non è provato.**
PROVA: G20, tolto `|\bremove_tree\b` → verde: **sopravvissuta**.
Rimedio: dato `python3 -c "from distutils.dir_util import remove_tree; remove_tree('x')"` → atteso deny; dato `grep remove_tree file.py` → atteso passa.
valore 2 / costo 1 / rischio 1.

**15-10 · difetto · soglia: una `create_session` fallita vale come riuscita.**
PROVA: H14, tolto `and not b.get("is_error")` → verde: **sopravvissuta**. Col guasto, dopo un titolo rosso, il messaggio di Mario verrebbe mandato a un id preso da un errore.
Rimedio: dato titolo 🔴 e un `tool_result` di `create_session` con `is_error: true` che contiene «session_…» → atteso «la apre Mario: diglielo», senza quell'id.
valore 2 / costo 1 / rischio 1.

**15-11 · idea · guardia: il tetto dei 20.000 caratteri delle difese del progetto non ha una prova di confine.**
PROVA: G13, `[:20000]` → `[:200]` → verde: **sopravvissuta**. Tutti gli esempi «blocca» sono corti.
Rimedio: dato un comando di 300 caratteri con la parola vietata dalla difesa al carattere 250 → atteso deny.
valore 2 / costo 1 / rischio 1.

**15-12 · difetto · la prova della guardia dipende dal posto dove gira.**
PROVA: in una copia senza `.git`, e senza nessuna mutazione, `test-guardia.py` dà «6 prove ROSSE su 265» (tutte `add_repo`: atteso ask o deny, avuto passa). Con `git init` e `git remote add origin <indirizzo>` nella copia: 265/265. Causa provata: `repo_di_questo_progetto()` legge l'origin vero; senza origin torna vuoto e la guardia lascia passare OGNI `add_repo` (riga 401: `if mio and …`).
Rimedio: la prova si fa il suo repo finto con origin finto (`CLAUDE_PROJECT_DIR` già lo permette); in più: dato un progetto senza origin e `add_repo` di un altro repo → atteso ask (oggi: passa; da decidere con Mario, è un cambio della guardia).
valore 4 / costo 2 / rischio 2.

## 2. Cosa tiene (uccise che contano)

- Guardia: tutti i vietati provati (rm `--recursive`, `killall`, push `--mirror`, `git clean --force`, `update-ref -d`, `tee` su `/etc`), la forma normale (30 prove rosse togliendola), `list_sessions`, `add_repo` «write», «[skip ci]», prove + push.
- Soglia: ogni numero spostato è stato visto (sveglia 60 minuti e 250k, attesa 180k, preavviso 30k, tetto 350k, rete 355k, margine 100k), le scadenze `fino_al`, lo Stop che blocca, gli aiutanti.
- Ponte: tetto 9.500, aiutanti, taglio dichiarato, ponte di un altro tratto, E503, etichette PROVATA / IPOTESI, orologio, fetch fallito.

## 3. Tabella

| Hook | Prova | Mutazioni | Uccise | Sopravvissute | Punteggio |
|---|---|---|---|---|---|
| `guardia.py` | `test-guardia.py` (265 prove, 13 s) | 22 | 19 | 3 (G13, G20, G21) | 86% |
| `handoff-check.py` | `test-handoff-check.py` (91 prove, 5 s) | 22 | 19 | 3 (H2, H3, H14) | 86% |
| `ponte-riassunto.py` | `test-ponte-riassunto.py` (12 s) | 19 | 12 | 7 (P5, P10, P11, P13, P15, P17, P19) | 63% |
| **Totale** | | **60** | **50** | **10** | **83%** |

Le tre basi (G0, H0, P0: nessuna mutazione, stesso banco) sono verdi: le uccise non vengono dal carico dei banchi.

## 4. Ordine consigliato

1. 15-1 e 15-2 (soglia: due prove, poche righe).
2. 15-3 (ponte: stato di git).
3. 15-4 (guardia: `dash -c`).
4. 15-5, 15-7, 15-6, 15-8 (ponte).
5. 15-12 (prova della guardia col suo repo finto), poi 15-9, 15-10, 15-11.

I tre hook sono file del kit: le prove nuove vanno portate anche alla fonte del kit.

Non provato: `scorta.py`, `promesse.py`, `spreco-token.py`, `titolo-forma.py`, `cancello-fatto.py` (l'incarico ne chiedeva 8, il tempo bastava per 3). Per le 12 uccise del ponte ho solo il codice d'uscita rosso, non la riga della prova che si è accesa. Mutazioni «equivalenti» (che non cambiano niente): non cercate; le 10 sopravvissute le ho lette una per una e cambiano tutte il comportamento.
