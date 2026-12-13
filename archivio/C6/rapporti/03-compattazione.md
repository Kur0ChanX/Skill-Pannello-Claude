# 03 · Compattazione Ynoy: quanto ricorda Claude dopo il riassunto

Studio del 13/12/2026 (ripreso dopo un primo aiutante fermato dal limite). Nessun file del repo toccato, tranne questo.
`S` = `/tmp/claude-0/s/232122482971/scratchpad/c6/03-compattazione` (script di misura). Ogni script si lancia con `cd S && python3 -I -B <nome>`.
Token = caratteri / 3,5.

**In una riga:** la memoria dopo il riassunto regge (0 «no» di Mario, 0 lavori rifatti). Il ponte pesa poco (2-4 % del contesto). I guai veri sono quattro difetti del ponte, tutti con la prova rossa già scritta, e una riga del riassunto che sbaglia 3 volte su 4.

## 1. Misure

| Cosa | Numero | Comando |
|---|---|---|
| Riassunti veri | 4, non 6: la frase «This session is being continued» sta in 11 righe, ma 7 la citano soltanto | `m02_conta_riassunti.py` |
| Contesto prima → dopo (conto del motore) | 301.494→12.561 · 300.700→15.673 · 302.013→18.420 · 301.051→19.089 | `m04_ponte.py` |
| Contesto VERO alla prima richiesta dopo | 77.366 · 81.470 · 88.858 · 89.403 token | `m17_costo.py` |
| Riassunto | 2.815 · 3.186 · 3.177 · 3.244 token | `m04_ponte.py` |
| Ponte A + B | 1.411 · 2.239 · 3.967 · 2.806 token (più 62 della «rete») | `m04_ponte.py` |
| Testo fisso del ponte, uguale ogni volta | ~535 token (testa A 104, titolo 135, dettagli 108, testa B 57, quiz 40, rete 62, altro 29) | `m16_sezioni.py` |
| Base64 delle foto dentro «ULTIME PAROLE» | ponte 3: 4.532 caratteri su 5.034; ponte 4: 616 | `m16_sezioni.py` |
| Attesa del riassunto | 39 · 40 · 43 · 47 secondi | `m04_ponte.py` |
| Richieste al modello per tratto | 150 · 110 · 72 (media 111): 1.000 token nel ponte = ~111.000 token riletti | `m17_costo.py` |
| Messaggi di Mario interi dopo il riassunto | 28 su 41 (68 %); di quelli oltre 100 caratteri 4 su 15 (27 %) | `m18_retro_quiz.py` |
| Gli stessi messaggi sul disco al momento del riassunto | 15 su 15 interi (`docs/MESSAGGI-MARIO.md`) | `m12_su_disco.py` |
| «ULTIMA RICHIESTA» del riassunto = ultimo messaggio vero | 1 su 4 (nei riassunti 2, 3, 4 è il penultimo) | `m19_ultima.py` |
| Riletture nelle prime 30 chiamate dopo (prima erano 1 · 4 · 4 · 1) | 10 · 6 · 0 · 3; «no» di Mario 0; rifatti 0 | `HOME=S/casa python3 -I tools/cerca-chat.py --inciampi --registro <registro>` |
| Quiz chiesto dal ponte | 4 su 4; il file non c'è; 3 chiamate a vuoto (righe 949, 2410, 4161) | `m08_quiz.py` |
| Avviso «nessun file del lavoro aggiornato» | falso 3 volte su 4 | `m15_falso_allarme.py` |
| `cerca-chat.py` lanciato in tutta la chat | 1 volta | `m13_ricerche.py` |
| Le 4 prove sul codice di adesso | 4 ROSSE su 4 | `prove_rosse.py` |

Limite delle misure: in `m18` il conto dei commit è rotto (dà 0), quindi non lo uso. `m19` cerca i doppioni sui primi 120 caratteri: è un'indicazione.

## 2. Trovate

Per tutte: `tools/cerca-chat.py` e `.claude/hooks/ponte-riassunto.py` sono file del kit. Il cambio va anche in `docs/per-il-kit/`, sennò il prossimo aggiornamento lo cancella. Le prove nuove vanno in `tools/test-ponte-riassunto.py` (funzione `controlla(cond, nome)`); sono già pronte in `S/prove_rosse.py` (P1-P4).

### 03-1 · Difetto: la foto cancella le parole di Mario nel ponte
- **Prova (misurata):** P1 rossa: un messaggio «foto + testo» diventa 6.120 caratteri di base64 e il testo sparisce dopo il taglio. Nel ponte 3 l'ultimo messaggio vero («5 risposte sforzo risolvi beneee») non c'è; al suo posto 4.532 caratteri di base64 (~1.295 token, portati per 72 richieste: ~93.000 token riletti, stima). Lo ha salvato solo la coda che il motore tiene da sé.
- **Causa (letta nel codice e provata da P1):** `testo_di` (`tools/cerca-chat.py` righe 60-67) trasforma un blocco senza `text` in JSON intero, base64 compreso.
- **Rimedio:** in `testo_di`, ramo `dict`: se `contenuto.get('type') == 'image'` → `'[foto]'`; se `'document'` → `'[file]'`.
- **Prova da scrivere:** dato `testo_di([{type:image, source:{data:'A'*6000}}, {type:text, text:'5 risposte sforzo risolvi beneee'}])` → atteso `'[foto] 5 risposte sforzo risolvi beneee'`.
- Valore 4 · costo 1 · rischio 1.

### 03-2 · Difetto: «ERRORI NUOVI» stampa versioni vecchie e doppie
- **Prova (misurata):** P4 rossa. Ponte 3: E12 due volte, più E10 con la «causa provata (sonda)» poi smentita. Ponte 4: E10 due volte, una dice «Causa provata», l'altra «Causa (ipotesi forte)». Sono 12 righe (3.700 caratteri) per un tetto di 900: l'ultima voce esce tagliata.
- **Causa (letta e provata):** righe 621-625 di `parte_b`: `git log -p` dà ogni riga aggiunta da ogni commit, anche quelle poi riscritte.
- **Rimedio:** in `parte_b` confronta il file di adesso con quello dell'ultimo commit prima di `da`: `rev = git('rev-list','-1',f'--before={da}','HEAD')`; `vecchie` = righe di `git show rev:docs/ERRORI.md`; `nuovi` = righe di oggi che cominciano con `- **` e non stanno in `vecchie`. Con questo: 4 righe (1.068 caratteri) e 3 righe (812).
- **Prova da scrivere:** dato un repo di prova dove `docs/ERRORI.md` ha la voce E12 riscritta in 2 commit dopo `da` → atteso nel ponte B una sola riga `**E12**`, uguale al file.
- Valore 4 · costo 2 · rischio 2.

### 03-3 · Difetto: il ponte non vede i file del lavoro scritti con Bash
- **Prova (misurata):** P3 rossa: `cat >> docs/lavori-in-corso/X.md` più `git add -A` → scritti `[]`. Avviso falso in 3 ponti su 4; nel ponte 1 manca anche la «coda del file del lavoro».
- **Causa (letta e provata):** `file_della_chat` (righe 167-184) conta solo `file_path` e i nomi dopo `git add`.
- **Rimedio:** nella stessa funzione, per ogni comando Bash con `>`, `>>`, `tee`, `sed -i` o `write(`: aggiungi agli scritti ogni percorso `docs/lavori-in-corso/[\w.-]+\.md` nominato.
- **Prova da scrivere:** dato il comando di P3 → atteso `docs/lavori-in-corso/C1-sforzo-e-kit.md` fra gli scritti e nessuna riga «ATTENZIONE: … nessun file».
- Valore 3 · costo 2 · rischio 2 (un `>` di sola lettura darebbe un falso «scritto»: poco grave).

### 03-4 · Difetto: «ULTIMA RICHIESTA» del riassunto è vecchia 3 volte su 4
- **Prova (misurata):** `m19`: nei riassunti 2, 3 e 4 la riga cita il penultimo messaggio; l'ultimo vero è arrivato 40-70 secondi prima del confine.
- **Causa:** ipotesi (lo dice il motore stesso: «il riassunto è scritto senza vedere gli ultimi messaggi»; non ho un esperimento).
- **Rimedio:** in `parte_a`, nella testa: una riga fissa presa da `p['utente'][-1]`: «ULTIMA RICHIESTA VERA (registro, ore HH:MM): «…»: vale questa, non quella del riassunto». Serve prima 03-1.
- **Prova da scrivere:** dato un registro con ultimo messaggio di Mario «B» (dopo «A») → atteso nella parte A la riga `ULTIMA RICHIESTA VERA` con «B».
- Valore 4 · costo 1 · rischio 1.

### 03-5 · Difetto: il ponte chiede un quiz che non esiste
- **Prova (misurata):** P2 rossa: `quiz_previsto('Principale')` = True, `tools/quiz-riassunto.py` assente. 3 chiamate fallite e una nota scritta a mano.
- **Rimedio:** prima riga di `quiz_previsto`: se manca `tools/quiz-riassunto.py` → `return False`.
- **Prova da scrivere:** dato `.claude/riassunto.json` con `quiz: giorno` e nessun file del quiz → atteso ponte A senza «QUIZ DI LUCIDITÀ».
- Valore 2 · costo 1 · rischio 1.

### 03-6 · E10: il riassunto è innocente
- **Prova (misurata, `m10_e10.py`):** «Causa provata» l'ha scritta Claude 5 volte nei file PRIMA del riassunto 3 (righe 2708-3211). Il riassunto l'ha copiata fedele, e anche il ponte (03-2). Dopo il riassunto la causa vera è uscita in 8 minuti (00:46 → 00:54).
- **Rimedio:** a monte, nel kit: una riga con «causa provata» in `docs/ERRORI.md` o `docs/lavori-in-corso/` deve avere «(prova: comando → esito)», sennò l'hook avvisa. Nel ponte, `ISTRUZIONI` voce 4: «PROVATA solo con l'esperimento fra parentesi; se nel tratto non c'è, scrivi ipotesi».
- **Prova da scrivere:** dato l'ingresso `prima` → atteso nel testo stampato la frase «solo con l'esperimento».
- Valore 3 · costo 1 · rischio 1. Effetto sul riassunto: ipotesi (il riassunto 4 l'esperimento l'ha già messo da solo).

## 3. Idee valutate

| Idea | Giudizio | Perché |
|---|---|---|
| a) evento `session.compact` della mod | Bocciata per ora | Può cambiare istruzioni, messaggi da riassumere e risultato (tipi, righe 16971-17086). Ma la mod vive nel contenitore e non c'è in tutti i progetti: sarebbe un secondo ponte da tenere uguale al primo. Che scatti sul riassunto automatico è un'ipotesi. |
| b) fotografia prima del riassunto | Esiste già | È `ponte-pronto.json`, scritto dal PreCompact in 335 ms. Va riparata (03-1, 03-3), non rifatta. |
| c) quiz di lucidità | Sì, ma in due pezzi | Sotto. |
| d) «provato: come» / «ipotesi» nei file | Sì, a monte | Vedi 03-6: il guaio nasce prima del riassunto. |
| e) ridurre i token del ponte | Vale poco | Ponte = 2-4 % del contesto dopo il riassunto. Togliendo tutto il testo fisso: ~535 token, lo 0,3 % dei token riletti in un tratto. Il taglio utile è solo il base64 (03-1). Il «mio ultimo messaggio» è doppione della coda del motore 2 volte su 4: non lo tolgo, le altre 2 serve. |
| f) riassunto a 200k invece di 300k | Da misurare, serve il sì di Mario | Stima: contesto medio per richiesta da ~185k a ~140k, ma un terzo di riassunti in più (40 s e ~85k token riscritti ognuno). Nessuna prova. |

**Quiz (idea c), progetto di `tools/quiz-riassunto.py`:**
1. `prepara` (lo lancia l'hook PreCompact, zero token): salva la verità in `~/.claude/registri-chat/<chat>/quiz-<n>.json`. Sei voci: ultimo messaggio di Mario; ultimo commit; file del lavoro più scritto; domande aperte (`docs/DA-FARE.md` «0. Aspetta Mario»); ultima prova col suo esito; codici C/B/E usati almeno 2 volte.
2. `copertura` (lo lancia l'hook dopo, zero token): cerca le sei voci in riassunto + ponte + coda. Hash, percorsi e codici: uguali. Messaggio: almeno 90 % delle parole in ordine. Stampa in chat SOLO le voci mancanti («MANCAVA NEL RIASSUNTO: …»): ripara invece di dare un voto. Il voto va in `docs/misure/c575-serie-<sigla>.md`.
3. `domande` e `voto` (il quiz a Claude, ~500-800 token): solo se la copertura è sotto 5 su 6, o una volta ogni 5 riassunti. Cinque domande con risposta nel file della verità; Claude risponde in un file; `voto` confronta a macchina.
4. Voto basso (copertura sotto 4 su 6 per due riassunti di fila): «⚠️ ATTENZIONE» a Mario con la proposta di tornare alle consegne per quella catena. Il cambio automatico del metodo: serve il sì di Mario.

Base già misurata: `m18` (senza token) e `m19` trovano i buchi veri (messaggi lunghi 27 %, ultima richiesta 1 su 4). Ipotesi da provare: che l'hook «dopo» veda già il riassunto nel registro; se no, `copertura` parte alla prima chiamata dopo.

## 4. Ordine consigliato

1. **03-1** foto → `[foto]` (una riga di codice, salva l'ultimo messaggio di Mario).
2. **03-4** riga «ULTIMA RICHIESTA VERA» nella testa del ponte.
3. **03-2** «ERRORI NUOVI» dal file di adesso, non dalla storia.
4. **03-5** niente quiz se il file non c'è (insieme a 03-1: stesso giro di prove).
5. **03-3** file del lavoro scritti con Bash; poi 03-6 e il pezzo `prepara` + `copertura` del quiz.
