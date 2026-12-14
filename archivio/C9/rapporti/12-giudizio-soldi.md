# C9 · 12 · Giudizio: SOLDI E MISURA (14/12/2026)

Giudice 1 di 3 (Opus 5.5). Solo letture e misure: nessun file del progetto toccato, niente commit, hook lanciati solo con `< file`.
Script e uscite: `/tmp/claude-0/s/232122482971/scratchpad/c9/giudici/soldi/` (`g1.py`, `g2.py`, `tutti.txt`, `scen.txt`, `g1.txt`, `g2.txt`).
Prezzi: solo dal gemello (= 05 riga 51). Spesa di riferimento dopo C8 (rapporto 11, `m7.txt`): chat 53,3 + aiutanti 20,8 = **~74 $/giorno**.

## In testa

| Proposta | Verdetto | $/giorno netti (mio conto) | Attesa di Mario | Classe | Pr. |
|-|-|-|-|-|-|
| 11 riassunto a fine turno 250k (`confine.py`) | REGGE SE | 3,9 (2,2..6,9) | −2 min/giorno (non −4) | ⚖️ sì di Mario, mod in prova, mai dal vivo | 2 |
| 11 skill «in tasca» | REGGE SE | 2,1..6,9 lordi, meno 0,6..0,9 di riletture | +6 s a rilettura | ⚖️ mod in prova; sostituto di P6 e di S7, non si somma | 2 |
| 11 suggerimenti grigi spenti | REGGE | 0,9..1,1 (identità della chiamata = ipotesi) | 0 | ✅ se l'app non li mostra (🔎), sennò ⚖️ | 1 |
| 11 «raffica» | CADE (come leva di soldi) | ≤0,6 tetto, vero sotto il rumore (~1 $) | −1 min se seguita | ⚖️ righe d'avviso in chat | 3 |
| 13 P1 «da solo» resta acceso | REGGE SE | prezzo: 0..1,5 $ a ripartenza inutile (tetto ~11 $/giorno) | −34 min/giorno di lavoro fermo | ⚖️ token in più, non misurati | 2 |
| 13 P2 ogni blocco falso = prova | REGGE | 0,23 oggi, tetto 2,7 | −4 s a blocco | ✅ (0,3 s per Stop) | 1 |
| 13 P3 🔎 misurabili li chiude Claude | REGGE | ~0 | ore di attesa sulle righe 🔎 | ✅ (0,16 s a giro) | 1 |
| 13 P4 sveglie mie non fermano il turno | REGGE | 0,30 | −8 s/giorno | ✅ | 1 |
| 10 A `agent.spawn` nella mod | CADE adesso | ~0 in più di B (già fatto) | 0 | ⚖️ ferma la prova della mod; utile dopo come rete | 3 |
| 09 P2 analista senza CLAUDE.md | REGGE SE | ~1,3 solo nei giorni di ricerca | 0 | ⚖️ regole a mano nel file dell'analista | 2 |
| 09 P4 `skillListingMaxDescChars: 400` | REGGE | 1,2..1,5 (conto rifatto: torna) | 0 | ⚖️ perse le code «non usarla per…» | 2 |
| 09 P6 skill grandi a pezzi | REGGE SE | si sovrappone per ~90% a «in tasca» | +6 s a rilettura | ⚖️ riscrittura nel kit | 2 |
| 14 workflow su `main` | REGGE | 0 token; ~30-60 minuti GitHub al mese (stima) | 0 | ⚖️ tocca il negozio | 2 |
| 14 ricerche web dal cercatore all'analista | REGGE | costo IN PIÙ: ~+2 $ a ricerca (0,40 → 2,6 $ a giro, stima) | 0 se in sottofondo | ⚖️ prezzo voluto da Mario (qualità) | 2 |
| 14 «cose irreversibili» in REGOLE:35 | REGGE | 0; costa 8 token di REGOLE (margine 29) | 0 | ✅ | 3 |
| Nuova: unire la scorta dopo il riassunto | REGGE | 0 | +1-2 s a riassunto, di solito con Mario via | ✅ | 1 |

**Risparmio netto di tutte le ✅ insieme: ~1,5 $/giorno (2% di 74 $)**: suggerimenti 0,9-1,1 + P4 0,30 + P2 0,23; P3, scorta e REGOLE:35 valgono 0 $.
Senza i suggerimenti (se l'app li mostra) restano **~0,5 $/giorno**. Le ✅ valgono per qualità e tempo di Mario, non per soldi.
**Con anche le ⚖️ di soldi** (confine, in tasca OPPURE P6, P4 400, P2 analista, raffica) e tolte le sovrapposizioni: **~8-10 $/giorno (11-14%)**. Stima, non somma provata.
La leva grossa resta S4/B (`workflow-motore.py`, già fatto): 20-25 $/giorno, ma solo nei giorni con Workflow.

## 1 · I numeri reggono? (conti rifatti)
- Gemello oggi (`--tutti`, 2,24 giorni, `tutti.txt`): S4 30,5 · S6 13,3 · S2-200k 7,25 · S2-250k 6,6 · S7 6,3 · S3 4,3 · S8 0,9 $/giorno. Uguali al rapporto 08 entro il 2% (più dati).
- **Blocco di fine turno**: S3 = 9,68 $ per 57 blocchi = **0,17 $ a blocco** (0,11..0,23). Da qui P4: 4 × 0,17 / 2,24 = 0,30 $/giorno. P2 oggi: 3 falsi che bloccano ancora = 0,23; tetto se sparissero tutti i 35 falsi = 2,7.
- **P4 descrizioni a 400**: 5.763 car / 2,1 = 2,7k token × 2.743 richieste × 0,20 $/M = 1,5 $ + 80 scritture × 2,7k × 5-8 $/M = 1,1-1,7 $ → 2,6-3,2 $ in 2,2 giorni = **1,2-1,5 $/giorno. Torna.**
- **P2 analista**: 869 passi di analista nel gemello (570 + 299) × 8,1k × 0,20 $/M = 1,4 $ + 22 scritture × 8,1k × 8 $/M = 1,4 $ → **1,3 $/giorno** sui 2,24 giorni (tutti giorni di ricerca).
- **Cercatore → analista**: cercatore 1,59 $ in 4 giri (0,40 $ l'uno), analista 57,84 $ in 22 (2,6 $ l'uno). Lavori di grandezza diversa: il +2 $ a ricerca è una STIMA.
- **Suggerimenti**: col contesto vero a fine turno (238k di media dopo C8) il costo nascosto è 1,11 $/giorno (`g2.txt`); l'inventore dava 0,94 (contesto medio di tutti i passi). Uso 0,9-1,1.
- **Tempi provati**: `workflow-motore.py` 0,04 s (legge solo la coda del registro da 36 MB); `autoverifica.py` (P3) 0,16 s; `raccogli_blocchi.py` (P2) 0,30 s sul registro intero; `git ls-remote` delle scorte 0,48 s (lo fa già il ponte).

## 2 · Il gemello è tarato bene per questi scenari?
La taratura (+0,03% sul totale) prova il TOTALE, non le differenze. Cinque difetti per gli scenari giudicati:
1. **La base di S2 non ha il riassunto da fermo.** Il rigioco «a soglia vera» (`gemello-token.py:342-410`, con `soglia` data ignora i riassunti veri) toglie i 3 riassunti pronti di C8 (247-280k, 0 s).
   - Effetto sull'attesa (PROVATO, `g1.txt`): dopo C8 il vero ha 135 s di attesa nei riassunti; il gemello confronta con 224 s. Il confine fa risparmiare **147 s/giorno, non 243**. Meno le collisioni (4 × 16 s in 2,19 giorni, `m10.txt` = 29 s/giorno): **~−2 min/giorno**.
   - Effetto sui $: il rigioco a soglia vera costa **meno** del vero (−2,96 $/giorno dopo C8). Rispetto al vero il confine farebbe risparmiare 6,9 $/giorno, rispetto al rigioco 3,9. Il 3,9 è prudente; il vero sta fra i due. Lo scarto (3 $/giorno) è più grande del rumore dichiarato (±2,4 $ sul periodo intero).
2. **154k scritti a riassunto** sono di un'altra causa (rapporto 11, scoperta 3). Per il confine conta poco (6 riassunti contro 6); per S1 e S2 a soglie basse, che aggiungono riassunti, il gemello li fa sembrare peggio.
3. **Dopo C8 il fattore dei suggerimenti è di riserva** (`k_turno` 0,65: righe `cost-state` finite il 13/12 12:31). La prova fuori campione (5,10 contro 5,05 $) regge in blocco, ma la parte «suggerimenti» dopo C8 non è misurata da sola.
4. **«Al giorno» su tratti diversi.** S4 = tutto il 13/12 (vale ~20 $/giorno solo con un giro di Workflow ogni 2 giorni). «In tasca»: i 44,2k caratteri tolti stanno tutti nei tratti 7-12, cioè dopo C8 (0,92 giorni), ma l'inventore divide per 2,19 giorni. Con lo stesso metro del confine (futuro = dopo C8) diventa **4,9-6,9 $/giorno**. Dipende da quanto spesso `domande` viene chiamata: chiamata spesso resta «recente» e intera, e il guadagno scende verso 2,1.
5. **«Fine turno» = stesso costo di «al messaggio».** Regge solo con la cache ancora calda: Mario risponde in 332 s (mediana), sotto l'ora della cache. Con le pause lunghe il riassunto di fine turno costa una riscrittura della base in più (~95k × 8 $/M = 0,76 $). Dopo C8 il battito le copre quasi tutte: va bene.

## 3 · Doppi conteggi e sovrapposizioni (non si sommano)
| Gruppo | Cosa risparmiano | Regola per il totale |
|-|-|-|
| S1 · S2 · confine · C9-3-2 | lo stesso riassunto anticipato | uno solo: il confine (S2-250k a fine turno, dopo C8) |
| S7 (C9-3-1) · «in tasca» · P6 | lo stesso testo delle skill rimesse dopo il riassunto | uno solo. «In tasca» ≈ 46% di S7 (tiene le recenti e l'indice). P6 toglie ~41k dei 45,5k caratteri (`domande` 29k + `consegne` 18k → indici) |
| «prezzo delle skill tolte» | il risparmio di «in tasca» e P6 | le riletture di `domande` costano: ~7 domande al giorno × 0,08 $ a passo + la sezione letta che resta nel contesto ≈ **0,6-0,9 $/giorno da togliere** (STIMA). Se Claude NON rilegge, il prezzo diventa qualità |
| S3 · P2 · P4 (· P1) | gli stessi blocchi di fine turno | P2 e P4 sono parte di S3 (4,3 $). P1 aggiunge blocchi «continua», che però sono lavoro |
| S4 · B (fatto) · A | gli aiutanti dei Workflow su Fable | B e A prendono gli stessi 44 $. A dopo B ≈ 0 in più |
| confine · suggerimenti | il contesto letto dalla chiamata di fine turno | 0,08 $/giorno contati due volte (`g2.txt`) |
| «in tasca» · suggerimenti | idem | ~0,11 $/giorno |
| confine · raffica | le riletture sopra 250k | piccola (la raffica parte da 150k) |
| P1 · confine · riposo | il confine parte a fine turno | con P1 i fine turno sono meno: il confine scatta meno spesso. Non misurato |
| P2 analista · cercatore→analista | il peso dei passi dell'analista | più analisti = P2 rende di più; il costo in più del cambio resta |

## 4 · Attesa di Mario (secondi)
- **Meno attesa**: P1 −76 min di lavoro fermo in 54 h (~−34 min/giorno; Mario spesso guardava), più ~10 «vai avanti» in meno da scrivere; confine ~−2 min/giorno; raffica fino a −1 min/giorno se seguita; P2+P4 ~−4 s a blocco (S3: 250 s / 57).
- **Più attesa**: «in tasca» e P6 ~+6 s per ogni rilettura (passo medio della chat 6,2 s: 140 min / 1.357 chiamate); scorta dopo il riassunto +1-2 s a riassunto (~6 al giorno, di solito con Mario via); B «nega» qualche secondo a copione rifatto.
- **Zero**: suggerimenti, P3, P4 descrizioni, P2 analista, A, workflow su `main`, REGOLE:35.

## 5 · Proposta per proposta (solo ciò che cambia rispetto ai rapporti)
- **Confine**: i $ reggono (positivi in tutte le varianti, 2,2..6,9); l'attesa risparmiata è la metà del dichiarato. Prima di accenderlo: un 🔎 dal vivo che `/compact` della mod parte in cloud (`fermo.n = 0` oggi).
- **In tasca**: più forte del dichiarato in $ (stesso metro del confine), più debole se si conta il prezzo delle riletture. Fra «in tasca» e P6 se ne sceglie UNA. Per i soldi si equivalgono; P6 non tocca la mod e vale anche per le skill recenti; «in tasca» copre anche le skill di sistema (`workflow-authoring`, `plugin-authoring`).
- **Suggerimenti**: la prova che chiude il dubbio c'è già: dopo il cambio, lo scarto fra `get_session` e il registro deve scendere sotto il 6%.
- **Raffica**: 0,64 $ è il tetto «se Claude unisce tutto»; il gemello §5 dice che sotto ~1 $/giorno non si distingue. Non vale il rumore in chat.
- **P1**: il prezzo in $ non è misurato. Le ripartenze prima di un messaggio diverso da «vai avanti» sono 17 in 2,25 giorni; un turno dopo C8 fa in media 18,7 passi × 0,08 $ = 1,5 $. Tetto: ~11 $/giorno se fossero tutte inutili. Serve un contatore delle ripartenze (quante, quanti passi) nel primo giorno.
- **P2**: attenzione al margine di REGOLE (7.131 su 7.160, 29 token, misurato oggi). La riga «⛔ blocco falso» va nella skill o nel testo dell'hook, non in REGOLE.
- **A**: come leva di soldi oggi vale ~0 (B prende gli stessi 44 $). Ha senso dopo la pubblicazione della mod, come rete per i Workflow salvati per nome e i figli.
- **REGOLE:35**: « e irreversibili» = 8 token; ci sta nei 29 di margine, ma dopo restano 21.
- **Già fatte**: nessuna regressione di costo o di tempo trovata (`workflow-motore.py` 0,04 s; REGOLE dentro il tetto). Unico segnale: la regola «prima la qualità» sposta spesa verso gli aiutanti, che nel gemello sono già 216 $ su 356 (61%).

## 6 · Provato / ipotesi / dubbi
- **Provato** (comandi in `soldi/`): uscite del gemello; rigioco vero, base e confine dopo C8 (`g1.txt`); sovrapposizione suggerimenti (`g2.txt`); tempi degli hook e prototipi; margine di REGOLE.
- **Stime mie**: prezzo delle riletture (0,6-0,9), costo di P1 (0..11), +2 $ a ricerca, minuti GitHub, «in tasca» al ritmo dopo C8.
- **Dubbi**: chi sia la chiamata nascosta di fine turno (suggerimenti o un altro lavoro di sfondo, es. il riepilogo); quale fra 3,9 e 6,9 sia il guadagno vero del confine; quanto spesso `domande` resti «recente»; tutti i «al giorno» vengono da 0,9-2,2 giorni di una sola chat in giorni di ricerca.
