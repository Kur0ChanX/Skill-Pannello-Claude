# 13 · Memoria della chat progettata da zero (seconda opinione sulla Compattazione Ynoy)

Stesura finale · 13/12. Solo studio: nessun file del repo toccato, tranne questo.

**Come rifare le misure.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/13-memoria-da-zero; cd $S; R=registro-foto.jsonl` (copia ferma del registro: 4335 righe, 12,86 MB). Poi `python3 -I <script> $R`. Gli script che caricano il ponte vero vogliono davanti: `HOME=$S/home CLAUDE_PROJECT_DIR=$S/proj PONTE_PASSATI=25` (così scrivono solo nella cartella di prova).

**In una riga.** L'impianto di oggi (verità estratta dal registro prima, testo esatto rimesso dopo, zero token) è lo stesso che avrei disegnato io: non va rifatto. Ha però 5 buchi misurati, quasi tutti da poche righe.

## 1. Misure

| Cosa | Numero | Comando |
|---|---|---|
| Riassunti in 22 ore | 4, tutti «auto» a 300.700–302.013 token, 38,7–46,9 secondi l'uno | `m05_contesto.py` |
| Contesto subito dopo | 77.366 · 81.470 · 88.858 · 89.403 token | `m08_cache.py` |
| Peso del riassunto | 9.853–11.353 caratteri (circa 2.800–3.250 token) | `m12_riassunti.py` |
| Peso del ponte (parti A+B) | 5.156–14.105 caratteri (circa 1.500–4.000 token) | `m13_fedelta.py` |
| Memoria vera sul contesto dopo | circa 6–8%: il resto è carico fisso | le tre righe sopra |
| Parole di Mario in tutta la chat | 39 messaggi, 4.429 caratteri (circa 1.265 token); tratto più pieno 2.624 caratteri (750 token) | `m13_fedelta.py` |
| Parole intere nel riassunto | 17 su 38 | `m13_fedelta.py` |
| Parole intere in riassunto + ponte | 24 su 38 | `m13_fedelta.py` |
| Parole intere nella sola parte A del ponte | 20 su 39 (tratto 2: 6 su 19) | `test_13.py $R tagli` |
| Parole intere nei file su GitHub (docs + archivio/messaggi-mario) | 39 su 39 | `m16_durevole.py $R /home/user/Skill-Pannello-Claude` |
| Valori scritti dai riassunti (commit 10, file 79, codici 54, numeri 43) mai visti prima nel registro | 0 su 186 (1 falso allarme: viene dalle istruzioni) | `m14_obbedienza.py` |
| Schema: 9 voci, «ULTIMA RICHIESTA», «PROSSIMO PASSO» | 4 su 4 | `m14_obbedienza.py` |
| Lunghezza chiesta 1.500 parole | 1.456 · 1.614 · 1.633 · 1.603 | `m14_obbedienza.py` |
| Errori (voce 4) senza «provata» né «ipotesi» | 30 su 38 | `m14_obbedienza.py` |
| Comandi falliti sul quiz che non esiste | 3 (righe 950, 2411, 4162) | `m13_fedelta.py` (fondo) |
| Base64 di foto nel ponte vero | 4.532 caratteri dopo il riassunto 3 (metà della parte A), 616 dopo il 4 | `m15_foto.py $R tagli` |
| Pause oltre 2 ore con contesto sopra 200k | 4; cache riscritta 293.194 + 278.302 + 286.328 + 214.005 = 1.071.829 token | `m08_cache.py` |
| Quota sulla cache scritta in tutto (2.213.311) | 48% | `m08_cache.py` |
| Riassunti «da fermo» partiti in quelle 4 pause | 0 | `m05_contesto.py` + `m08_cache.py` |
| Riassunti arrivati 6, 7 e 11 minuti dopo un rientro a freddo | 3 su 4 | `m05_contesto.py` + `m08_cache.py` |
| Prezzo che il motore conta per la cache scritta (Opus) | 8 $ per milione; le prime 3 pause = 6,86 $ su 51,00 $ | `m11_prezzi.py`, `m10_costo_riassunto.py` |

## 2. Trovate

**13-1 · Le foto di Mario finiscono nel ponte come base64 (difetto).**
Prova: misurata (tabella; prova T4 rossa). Causa provata: `tools/cerca-chat.py`, `testo_di`, ramo `dict`: una foto diventa `json.dumps` intero (da 165.000 a 1.065.394 caratteri). Il ponte la taglia a 700 o 4.000 caratteri: resta solo base64, e le parole scritte con la foto (stanno dopo, 3 casi su 3) escono dal blocco «ULTIME PAROLE». `ponte-pronto.json` arriva a 816.203 caratteri.
Rimedio: in `testo_di`, prima del `json.dumps`: se `contenuto.get('type') == 'image'` torna `'[foto]'`.
Prova: `tools/test-cerca-chat.py` · dato `testo_di([foto con 5.000 caratteri di base64, testo «cambia metodo»])` → atteso `'[foto] cambia metodo'` (oggi 5.101 caratteri). In `tools/test-ponte-riassunto.py` · dato un registro con quel messaggio → atteso: parte A senza blocchi `[A-Za-z0-9+/=]{200,}`.
Valore 4 · costo 1 · rischio 1.

**13-2 · A ogni riassunto il ponte ordina un quiz che in questo progetto non c'è (difetto, errore ripetuto 3 volte).**
Prova: misurata (T1 rossa; riga QUIZ in 4 parti A su 4). Causa provata: `ponte-riassunto.py`, `quiz_previsto`: col quiz «giorno» e senza tabella risponde sempre vero, e non guarda se `tools/quiz-riassunto.py` esiste. Effetto: nessun controllo della memoria è attivo.
Rimedio: in `quiz_previsto`, prima riga: `if not os.path.exists(os.path.join(DIR, 'tools', 'quiz-riassunto.py')): return False`.
Prova: `tools/test-ponte-riassunto.py` · dato `riassunto.json` con `metodo: riassunto`, `quiz: giorno`, senza lo strumento → atteso `quiz_previsto('Principale') == False` (oggi `True`); con lo strumento presente → `True` come oggi.
Valore 3 · costo 1 · rischio 1.

**13-3 · Le parole di Mario del tratto non tornano tutte intere, anche se costano 750 token (difetto).**
Prova: misurata (T2 rossa: 20 su 39; nel tratto 2 la parte A usa 2.996 caratteri su 9.500). Causa provata: `parte_a` rimette solo gli ultimi 3 interi e 8 a 12 parole.
Rimedio: in `parte_a`, al posto del blocco `if n_tratto > 3:`: tutti i messaggi del tratto interi (`taglia_utente(t, 700)`), dal più nuovo, fino a 3.000 caratteri; solo quelli che non ci stanno restano «in breve» come oggi.
Prova: `tools/test-ponte-riassunto.py` · dato un tratto con 19 messaggi per 2.624 caratteri → atteso 19 interi (oggi 6). Dato 40 messaggi da 300 caratteri → atteso parte A sotto 9.500, i più nuovi interi, riga «gli altri N: cerca-chat».
Valore 4 · costo 2 · rischio 1.

**13-4 · Il riassunto «da fermo» è promesso ma non è mai partito (spreco).**
Prova: misurata l'assenza (0 su 4) e il costo (1.071.829 token). Causa: **ipotesi** (la chiave `idleCompaction` non compare nei tipi 2.1.346; forse non vale in cloud). Il preavviso `T_P1` di `handoff-check.py` dice a Claude una cosa non provata: lo stesso sbaglio di E10.
Rimedio a) subito: togliere da `T_P1` la frase «una pausa di circa un'ora fa partire il riassunto da fermo». b) farlo davvero con una mod: a fine turno, se `$.session.usage()` dà contesto sopra `preavvisi[0]`, timer di 50 minuti (`$.clock.after`); se non arriva un turno nuovo, `$.session.compact()` a cache ancora calda. **Serve il sì di Mario** (cambia quando parte il riassunto).
Prova: a) nella prova di `handoff-check.py` (nome del file da controllare) · atteso `T_P1` senza «fa partire». b) `claude plugin test` · dato contesto 214k e 50 minuti fermi → 1 chiamata a `compact`; dato 150k → 0; dato un turno nuovo al minuto 10 → 0. Sul campo: `m08_cache.py` · atteso 0 righe «pausa oltre 60 min, contesto sopra 200k, letta 0» (oggi 4).
Risparmio stimato: circa 600.000 token di cache ogni 3 pause (stima). Rischio: timer in cloud da provare.
Valore 5 · costo 3 · rischio 3.

**13-5 · «Provata» o «ipotesi» manca in 30 errori su 38 (difetto).**
Prova: misurata. Causa provata: l'istruzione 4 lo chiede a parole libere e nessuno lo conta.
Rimedio: in `ISTRUZIONI`, voce 4: «ogni riga comincia con PROVATA: oppure IPOTESI:». Nuova funzione `cause_senza_prova(testo)` nel ponte; `parte_a` aggiunge «CAUSE SENZA ETICHETTA: N → valgono come ipotesi».
Prova: T3 · dato una voce 4 con «- PROVATA: a», «- IPOTESI: b», «- c» → atteso 1; dato il riassunto 4 vero → 10.
Valore 4 · costo 2 · rischio 2 (il riassunto si legge dal registro: ordine di scrittura da provare; se manca, riga MANCA).

**13-6 · Voto a macchina del riassunto al posto del quiz (idea).**
Nuovo `tools/voto-riassunto.py` (da `m13` + `m14`): a ogni riassunto una riga nel diario: parole intere, valori mai visti, voci presenti, cause senza etichetta. Zero token; legge il registro in 0,08 secondi (`m06_tempo.py`).
Prova: dato `registro-foto.jsonl` → atteso 4 righe con i numeri della tabella; dato un riassunto finto con un commit mai visto → «valori mai visti 1».
Valore 4 · costo 3 · rischio 1.

## 3. Confronto e idee valutate

| Punto | Mio progetto | Oggi | Scelta |
|---|---|---|---|
| Verità estratta prima, a macchina | sì | sì (`prima`) | tenere |
| Testo esatto rimesso dopo | sì | sì (parti A e B) | tenere |
| Git, regole di zona, promesse, sospesi, orologio, righe MANCA, «erede» | non li avevo | ci sono | oggi è meglio |
| Parole di Mario | tutte quelle del tratto | 3 + 8 accorciate | mio (13-3) |
| Controllo | a macchina, ogni volta | quiz col modello, assente | mio (13-2, 13-6) |
| Provato / ipotesi | etichetta contata | parole libere | mio (13-5) |
| Momento | a fine turno, cache calda | a 301k in mezzo al lavoro | mio (13-4) |

| Idea | Verdetto |
|---|---|
| Riassunto fatto da noi senza modello (mod che risponde a `session.compact`) | Bocciata: quello del modello non inventa (0 su 186) e pesa 3.000 token |
| Togliere la voce 6 dal riassunto | Bocciata: fa risparmiare al massimo 340 token |
| Quiz col modello a ogni riassunto | Bocciata: costa token; lo sostituisce 13-6 |
| Hook PostCompact (riceve `compact_summary`) | Rimandata: non provato che possa scrivere nella chat |
| Finestra più bassa | Bocciata: ogni riassunto ripaga 77–89k di carico fisso |
| Cache letta 0 dopo i riassunti 2 e 4 | Ipotesi non spiegata, circa 95.000 token: da studiare a parte |

## 4. Ordine consigliato

1. 13-1 foto (una riga).
2. 13-2 quiz (una riga).
3. 13-3 parole intere.
4. 13-5 etichetta PROVATA / IPOTESI, con 13-4a (frase di `T_P1`).
5. 13-6 voto a macchina; poi 13-4b (mod, col sì di Mario).

`cerca-chat.py`, `ponte-riassunto.py` e `handoff-check.py` sono file del kit: le correzioni vanno portate anche alla fonte del kit.

Non provato: i tempi veri degli hook, il timer delle mod in cloud, il prezzo Fable.
