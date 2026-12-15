# Brief X2 · i passi della chat divisi per tipo (lavoro meccanico, solo numeri)

Stesso brief per due aiutanti con motori diversi. Lavora da solo: NON leggere i file `passi-*` che non sono tuoi.

## Cosa devi produrre
1. Un programma Python `archivio/C9/giro5/passi-<TUO NOME>.py` (lanciato con `python3 -I`).
2. Il suo risultato in `archivio/C9/giro5/passi-<TUO NOME>.md`.
`<TUO NOME>` te lo dice chi ti lancia. Niente commit, niente push, nessun altro file toccato.

## Regola di riservatezza (repo pubblico)
Nei due file e nel rapporto SOLO numeri, nomi di strumenti, nomi di categorie e schemi di ricerca. MAI testo di messaggi, di comandi interi o di risposte preso dal registro.

## Dati
- Registro (JSONL, una riga = un record): `/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl`
- Finestra: `timestamp` da `2026-12-14T08:00:00Z` (compreso) a `2026-12-15T08:30:00Z` (escluso). La fine è fissa apposta: il registro cresce mentre lavori.
- Formato: se ti serve un esempio di lettura guarda SOLO le funzioni di lettura di `archivio/C9/giro5/misura-base.py` (non i suoi risultati).
- Passo = una risposta del modello: record `type: "assistant"` con lo stesso `message.id`. Una risposta può stare su PIÙ righe (una per blocco di contenuto) e ogni riga ripete `message.usage`: unisci le righe con lo stesso `message.id`, tieni i blocchi di tutte e l'`usage` UNA volta (quello con `output_tokens` più alto). Salta i record con `isSidechain: true`.
- Costo di un passo in dollari (prezzi di Fable del 15/12, per milione di token): `input_tokens` × 8 + `cache_creation_input_tokens` × 16 + `cache_read_input_tokens` × 0,20 + `output_tokens` × 40. Usa questi prezzi per tutti i passi e riporta a parte quanti passi hanno un `message.model` diverso da Fable.

## Categorie
Ogni blocco `tool_use` di un passo è una «chiamata». Il passo e il suo costo si dividono in parti uguali fra le sue chiamate (un passo con 4 chiamate dà 0,25 passi e un quarto del costo a ognuna). Un passo senza chiamate va in «solo testo».
Per ogni chiamata vale la PRIMA categoria che corrisponde, in quest'ordine. «Tocca un percorso» = il percorso compare in `input.file_path`, `input.path`, `input.pattern` o `input.command`.
1. **prove e codice** · `Edit`, `Write` o `NotebookEdit` su `sforzo/`, `sessioni/`, `tools/`, `ambiente/`, `.claude/` (ma NON `.claude/riassunti/`); oppure `Bash` il cui comando contiene `test-`, `claude plugin`, `tsc`, `pytest` o `node --test`.
2. **riti di carta** · qualunque strumento che tocca `docs/DA-FARE`, `docs/CHI-FA-COSA`, `docs/ERRORI`, `docs/MESSAGGI-MARIO`, `docs/ULTIMA-RISPOSTA`, `docs/PROSSIMA-SESSIONE`, `docs/DIARIO`, `docs/per-il-kit/`, `.claude/riassunti/`.
3. **riti di chat** · strumenti `mcp__claude-code-remote__set_session_title`, `…send_later`, `…list_triggers`, `…get_trigger`, `…delete_trigger`, `…update_trigger`, `PushNotification`, `WrapUp`, `ReadNotifications`, `MarkChapter`; oppure `Bash` il cui comando contiene `avvio-check.py`, `numero-scheda.py`, `promesse.py`, `ponte-riassunto.py` o `cerca-chat.py`.
4. **pagina** · `ArtifactData`, `Artifact`, `ArtifactComments`.
5. **salvataggi** · `Bash` fatto di soli comandi git: dividi il comando su `&&`, `;`, `|` e a capo; togli i pezzi vuoti e quelli che iniziano con `cd `, `echo ` o `true`; se resta almeno un pezzo e tutti iniziano con `git ` è un salvataggio.
6. **documento del lavoro** · qualunque strumento che tocca `docs/lavori-in-corso/` o `archivio/`.
7. **foto** · `SendUserFile`; `Read` di un file `.png`, `.jpg`, `.jpeg`, `.webp`, `.mp4`; `Bash` il cui comando contiene `playwright`, `confronta-foto`, `taglia-foto`, `convert ` o `ffmpeg`.
8. **aiutanti** · `Agent`, `SendMessage`, `TaskStop`, `TaskList`, `TaskGet`, `Monitor`, `SubagentHandback`, `Workflow`.
9. **skill** · `Skill`, `ToolSearch`.
10. **letture** · `Read`, `Grep`, `Glob`, `WebFetch`, `WebSearch`, strumenti che iniziano con `mcp__Parallel_Search__` o `mcp__context7__`, `mcp__claude-code-remote__read_documentation`, `…get_session`, `…list_sessions`, `…list_events`; oppure `Bash` in cui ogni pezzo (divisione come al punto 5) inizia con `grep`, `sed -n`, `cat`, `head`, `tail`, `ls`, `wc`, `find`, `cut`, `sort`, `uniq`, `date`, `stat` o `git ` (misto di letture e git).
11. **altro** · tutto il resto.
12. **solo testo** · passi senza chiamate.

## Tabella da scrivere in `passi-<TUO NOME>.md`
- Riga per categoria: chiamate (numero intero), passi (con 2 decimali), % dei passi, dollari (2 decimali), % dei dollari. In fondo il totale: passi, chiamate, dollari.
- I 10 nomi di strumento più usati col numero di chiamate.
- Controlli: somma dei passi per categoria = numero dei passi; somma dei dollari = totale.

## Blocchi degli hook (seconda parte)
Trova TU nel registro come sono scritti (cerca nei record della finestra): 
- (a) chiamate negate da un hook prima di partire (`PreToolUse`): quante, e per quale strumento;
- (b) fine turno respinti da un hook (`Stop`): quanti;
- (c) passi del modello fatti DOPO un fine turno respinto e prima del successivo messaggio vero dell'utente o del fine turno accettato: quanti passi e quanti dollari.
Scrivi lo schema di ricerca che hai usato (il campo e la parola chiave, non il testo dei messaggi) e quanto sei sicuro.

## Rapporto a chi ti ha lanciato (al massimo 25 righe)
La tabella delle categorie, i tre numeri dei blocchi, i totali, i dubbi sull'interpretazione di una regola (quale regola, quante chiamate tocca). Niente altro.
