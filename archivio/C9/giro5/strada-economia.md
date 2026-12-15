# Strada «Economia dei passi» · 15/12/2026 09:25 (ora di Roma)
Lente: ingegnere dei costi. Fonti: i 3 file di fatti, l'uscita di `misura-base.py` (rifatto girare oggi: 703 passi chat, 47 aiutanti, 1.838 passi) e il listino ufficiale.
Prezzi ($ per milione di token; ingresso · scrittura cache 5 min · 1 ora · lettura cache · uscita), da platform.claude.com/docs/en/about-claude/pricing, letta il 15/12/2026:
Fable 5.2: 8 · 10 · 16 · 0,20 · 40 — Opus 5.5: 4 · 5 · 8 · 0,20 · 20 — Sonnet 5.5: 2 · 2,5 · 4 · 0,10 · 10 — Haiku 5.5: 0,10 · 0,125 · 0,20 · 0,01 · 0,50 (fino a 100k di contesto; sopra costa 5 volte tanto).
Le stesse cifre stanno in `archivio/C9/giro5/prezzi.md` (comparso durante il lavoro; coincide). Da lì: i piani Max hanno un limite settimanale a parte per Fable (support.claude.com, art. 11145838, letto 15/12/2026): un motivo in più per usare Fable solo a consulto.
Dubbio aperto: il limite settimanale dell'abbonamento forse non pesa i modelli come il listino (la documentazione non lo dice). Tutti i $ qui sotto sono **stime a listino**.

## 0. Correzione ai fatti (conti miei, a listino vero)
- Su Opus 5.5 la lettura della cache costa 0,05 volte l'ingresso, non 0,1. Ricalcolo della chat principale (stima): lettura 29,1 $ (40%), uscita 29,1 $ (40%), scrittura 15,2 $ (21%). Totale 73,4 $ in ~25 ore. Rileggere pesa **40%**, non «più di metà». L'uscita pesa quanto la lettura.
- Il ragionamento (pensiero interno) è 895.805 token = 17,9 $ = **24% della chat** (stima). Il fatto «sforzo ≤4% della spesa» (C8) qui non torna: dubbio.
- Aiutanti: 120,4 $ contro 73,4 $ della chat = **62% del totale**, non «circa uguale» (stima). Opus fa 1.543 passi su 1.838 e 96,6 $; Sonnet 171 passi, 5,1 $; Haiku 31 passi, 0,24 $.
- Per passo: chat 0,104 $, aiutante 0,066 $, aiutante Sonnet 0,030 $, Haiku ~0,008 $ (stima).
- La stessa chat su Fable costerebbe 117,7 $ (+60%) (stima).

## 1. L'idea in 5 righe
1. Ogni passo va al livello più economico che lo fa bene: codice (0 token) → Haiku → Sonnet → Opus → Fable solo «a consulto».
2. La chat principale è una regia magra: contesto di partenza ≤70k, pochi passi, non legge file grossi, non fa riti.
3. Una sessione = un lavoro. Lo stato sta in un file del repo; si chiude invece di tenere caldo un contesto da 250k.
4. Nessun blocco a fine turno: i controlli li fa il codice (prove, CI), non il modello che rilegge 200k per obbedire.
5. Gli aiutanti hanno brief corti, strumenti minimi, tetti di passi, e restituiscono file brevi, mai trascrizioni.

## 2. Architettura
**Dove vive lo stato.** In ogni repo una cartella `stato/`: `lavori/<nome>.md` (obiettivo, decisioni, prossimo passo, prove fatte), `decisioni.md` (le risposte della persona, con data), `letture/` (riassunti già pagati di file, pagine web, registri). Git è il ponte fra sessioni, progetti e i 2 account (unico ponte sicuro, dai fatti).
**Regole per tutti.** Un repo «strumenti» pubblicato come plugin, acceso nei 2 account (claude.ai/customize/plugins; entra in ogni sessione cloud nuova, dai fatti). Dentro: istruzioni base ≤3k token, 4-5 skill corte (corpo ≤3k: dopo il riassunto rientrano intere solo fino a 5k l'una), 4 agenti, script. Le regole per tipi di file vanno in `.claude/rules` con `paths:` (pagano solo quando servono).
**Chi fa cosa (scala dei costi).**
| livello | cosa fa | contesto | tetti |
|---|---|---|---|
| codice, hook, CI | prove, lint, foto prima/dopo, conteggi, ricerca nei registri, controllo segreti, stato dei lavori | 0 token | — |
| Haiku «lettore» | estrae da log, diff, pagine; riempie moduli fissi | <80k (sopra 100k costa 5x) | `maxTurns` 10, effort basso, solo Read/Grep/Bash in lettura, `omitClaudeMd` |
| Sonnet «operaio» | ricerche, modifiche semplici, correzioni guidate, prove | ≤60k | `maxTurns` 25, effort medio, niente MCP remoti |
| Opus «chat» | parla con la persona, decide l'ordine, scrive codice difficile | parte ≤70k, riassume a ~270k | effort medio; alto solo su richiesta |
| Fable «consulto» | rilegge un diff o un piano e dice cosa manca | 10-30k, contesto fresco | `maxTurns` 3, mai in catena, mai ereditato dai figli |
**Dal telefono.** Un solo messaggio a fine lavoro: esito, prova (link alla foto o alla prova verde), domande numerate col consiglio. Le domande raccolte in `stato/` e mandate insieme. Per notte e allarmi: compiti programmati (routines) e GitHub (issue, PR, auto-fix).

## 3. I 10 scenari
| # | cosa succede, passo per passo (lato costi) |
|---|---|
| S1 | La chat divide il messaggio in 5 voci e le scrive in `stato/lavori/` (1 passo). Lavoro in corso: continua. Le 4 nuove: quelle meccaniche a Sonnet in parallelo; le domande sull'aspetto raccolte in un solo messaggio. Niente 5 conferme. |
| S2 | La riga di stato mostra la percentuale settimanale. All'80%: la chat scrive `stato/lavori/<x>.md` e fa commit (2 passi). Sull'account B la sessione nuova legge solo quel file (~2k) e riparte. Costo del cambio ~0,4 $ (base 70k scritta una volta) invece di un contesto da 250k. |
| S3 | Foto prima/dopo fatta da script; domanda nella PR con 2-3 scelte. La sessione si chiude (0 $ di attesa). Al sì: un evento GitHub avvia un compito che applica e prova. |
| S4 | Allarme → chiamata API a un compito programmato. Sonnet legge i log via script, prova a riprodurre; se la correzione è piccola apre PR con prova verde; se tocca dati veri o è irreversibile: ritorno alla versione buona e messaggio al mattino. |
| S5 | Modifica nel repo «strumenti», nuova versione del plugin. Entra in ogni sessione nuova dei 7 progetti e dei 2 account. Prova con `claude plugin eval` (con/senza, Δ) prima di pubblicarla. |
| S6 | Ogni regola ha un costo misurato (passi causati) e un beneficio (errori evitati) nell'eval. Se costa più di quanto salva: si toglie in una versione. La skill corta si legge in 1 passo. |
| S7 | Non può succedere senza prova: «fatto» richiede l'esito di una prova del codice (CI o script) citato. Se capita lo stesso: la prova mancante diventa un caso di prova automatico (0 token per sempre dopo). |
| S8 | Prima di chiedere, `grep` su `decisioni.md` di tutti i repo (script, 0 token). Trovata: si usa e si cita la data. |
| S9 | Eval del plugin col modello nuovo su 10 casi fissi; confronto $ per caso e successi. Si sposta un livello alla volta (prima gli aiutanti). |
| S10 | Prima del riassunto, un hook fa scrivere `stato/lavori/<x>.md` (decisioni e vincoli). Dopo, la chat rilegge quel file (~2k). Meglio ancora: i lavori delicati non arrivano a 270k perché la lettura pesante sta negli aiutanti. |

## 4. Le leve, con i conti (tutte stime, periodo ~25 ore, 193,8 $ a listino)
| leva | conto | risparmio | rischio per la qualità |
|---|---|---|---|
| A. Aiutanti meccanici da Opus a Sonnet | Sonnet costa metà su ogni voce. Se metà dei 96,6 $ di aiutanti Opus è lettura/ricerca/prove: 48,3 × 0,5 | **~24 $ (12%)** | Sonnet sbaglia di più i giudizi: giudizi e codice difficile restano a Opus |
| B. Lettori di registro scritti una volta in codice | il 15% dei passi aiutanti riscrive lettori di registro: 0,15 × 120,4 | **~18 $ (9%)** | nessuno, se lo script ha le sue prove |
| C. Niente blocchi a fine turno e riti | passi dopo i blocchi ≤20,4% e riti 9-25,8% della chat (misure su altri giorni): 9-20% di 73,4 | **7-15 $** | qualche promessa si perde: la copre `stato/` + prova del codice |
| D. Base della chat 103k → 70k | −33k a ogni passo: 33k × 0,20 $/M × 703 passi + riscritture dopo 11 riassunti (33k × 5 $/M × 11) | **~6,4 $** | skill più corte = meno istruzioni; si compensa con `paths:` |
| E. Partenza aiutanti 30k → 15k | 47 aiutanti × 15k × 5 $/M (prima scrittura) + 1.838 passi × 15k × 0,20 $/M | **~9 $** | meno strumenti: l'aiutante deve chiedere invece di fare |
| F. Aiutanti lunghi spezzati | il costo di lettura cresce col quadrato dei passi (~2,1k in più a passo). 175 passi a 150k medi = 5,2 $ di lettura; 3 da 58 passi a ~65k ≈ 2,3 $ | **~3 $ per aiutante lungo** | il passaggio di consegne fra pezzi può perdere un filo: file di stato obbligatorio |
| G. Ragionamento in base al passo | pensiero chat 17,9 $; effort medio sui passi di routine: se −1/3 | **~6 $** | sui passi difficili serve alto: lo chiede la chat, non è fisso |
| H. Fable solo a consulto | Fable «max» su passi meccanici: 54 chiamate, 24,4 $ (0,451 $ contro 0,074 su Opus). Un consulto su un diff da 20k: 20k × 10 + 3k × 40 = ~0,32 $ | **~20 $ su quei 54 passi** | nessuno se il consulto avviene sempre sui lavori grossi |
| I. Pause senza ripartenze a freddo | 6 ripartenze = 1,517M token riscritti × 5 $/M = 7,6 $. Sessione chiusa a fine lavoro e nuova da 70k: 6 × 70k × 5 $/M = 2,1 $ | **~5,5 $** | la sessione nuova sa solo ciò che è nel file di stato |
| J. Non pagare due volte la stessa lettura | un file da 10k letto al passo 1 di 100 costa 0,05 $ di scrittura + 0,20 $ di riletture. In aiutante che rende 1k: ~0,07 $, e poi resta in `stato/letture/` per tutti | **stima non fatta** (manca la misura delle letture doppie) | il riassunto può tacere un dettaglio: l'aiutante cita file:riga |
Totale delle leve A-I, senza doppi conteggi sicuri: **~70-90 $ su 193,8 (35-45%)**, stima grezza: le leve si sovrappongono (A e E toccano gli stessi passi).
**Soglia del riassunto: non toccarla.** Conto: passi ottimali fra due riassunti = radice(2K / (crescita × prezzo lettura)) = radice(2 × 1,45 / (2.033 × 0,20/M)) ≈ 84 passi → soglia ≈ 100k + 84 × 2k ≈ 270k. Oggi è 300k: guadagno ≤1%, coerente col 4-7% dei fatti.
**Cache.** Un riassunto o una pausa lunga = riscrittura di tutto. Regole: niente testo che cambia in cima (data, uscite variabili degli hook di avvio); battito solo se la pausa è più corta della durata della cache (se è 1 ora, come suggeriscono gli 8 battiti in 7h40: 176k × 0,20 $/M = 0,035 $ a battito contro 1,41 $ a riscrivere a 8 $/M — ipotesi sulla durata, non verificata); sopra 1-2 ore meglio chiudere.

## 5. Cosa la farebbe fallire, e la prova più piccola
| rischio | prova entro 1 ora, contenitore cloud |
|---|---|
| Il limite settimanale non segue il listino (Sonnet non costa davvero metà del limite) | Stesso compito fisso da ~30 passi, una volta con aiutante Sonnet e una con Opus; leggere `seven_day.used_percentage` dalla riga di stato prima e dopo. Se la cifra ha solo l'1% di dettaglio, ripetere 5 volte |
| Haiku e Sonnet perdono lucidità sui compiti «meccanici» | `claude plugin eval` su 10 casi veri (estrazione da log, ricerca, piccola correzione), 3 giri, Haiku/Sonnet/Opus; soglia: stessi successi, costo minore |
| Il plugin dell'account non porta gli hook nel cloud | Plugin di prova con un hook che scrive un file; sessione nuova; il file c'è? |
| La regia magra fa più domande alla persona | Rigiocare 5 messaggi veri con la strada nuova; contare domande e passi |

## 6. Tre idee fuori dagli schemi
1. **Chat su Sonnet, Opus come aiutante.** La chat principale soprattutto parla, smista e riassume. Su Sonnet costerebbe 36,7 $ invece di 73,4 $ (stima). Il codice difficile e le decisioni vanno a un aiutante Opus con brief corto. Da provare con l'eval prima di crederci.
2. **Prezzo nel brief.** Ogni brief porta un tetto in $ (es. «≤0,50 $»). Un hook somma l'uso dal registro dell'aiutante e a 80% gli chiede il rapporto parziale. Il costo diventa visibile e insegna alla persona cosa costa cosa.
3. **Fable che legge solo il diff.** Invece del modello migliore sempre acceso: alla fine di ogni lavoro, un consulto Fable sul solo diff + esito delle prove (~0,3 $). Più occhi dove si rompono le cose (obiettivo 1), a una frazione del costo.

## Provato e ipotesi
- Provato: prezzi letti oggi sulla pagina ufficiale; dollari ricalcolati con uno script dalle somme di `misura-base.py` (uscita rifatta oggi).
- Ipotesi: scrittura cache a 5 minuti (a 1 ora la scrittura costa 1,6 volte); chat principale tutta su Opus; limite settimanale proporzionale al listino; quote «meccaniche» (metà, un terzo) scelte da me, non misurate.
