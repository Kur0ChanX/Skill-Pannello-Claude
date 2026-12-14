# C9 · 12 · Giudizio: Mario e le regole (14/12/2026)

Giudice 2 di 3 (aiutante, Opus). Solo letture: nessun file del progetto toccato, niente commit, nessun hook lanciato.
Fonti: `archivio/messaggi-mario/2026-12.md` (unito fino al 14/12 15:05), `docs/STORIA-REGOLE.md`, `docs/kit-progetto/REGOLE.md`
e `PREFERENZE-CHAT.txt` (v43), diari C8 e C9, rapporti 09, 10, 11, 13, 14, prototipi nello scratchpad.

## Tabella (in testa)

| # | Proposta | Verdetto | Cosa cambia per Mario | Classe (prezzo) | Chi decide | Prio |
|-|-|-|-|-|-|-|
| N | Unire la propria scorta anche dopo il riassunto | REGGE | niente da fare; le sue parole restano nel ramo, così non gli rifaccio domande già decise | ✅ solo vantaggi | Claude | 1 |
| 13-P2 | Ogni blocco falso diventa una prova | REGGE SE la riga «⛔ blocco falso» non va nel messaggio a Mario | meno attese dopo i blocchi | ✅ | Claude | 1 |
| 13-P4 | Le mie sveglie non fermano il turno | REGGE | meno turni fermi | ✅ | Claude | 2 |
| 14-c | «o irreversibili» in REGOLE:35 | REGGE | qualche domanda in più, come dice il suo testo | ✅ | Claude | 2 |
| 14-b | Ricerche sul web all'analista, non al cercatore | REGGE | ricerche migliori | ⚖️ costano di più (da misurare) | Claude (già detto da Mario) | 2 |
| 09-P2 | Analista senza CLAUDE.md | REGGE SE porta con sé «prova o non è successo» | niente | ⚖️ piccolo: regole tenute a mano | Claude | 2 |
| 11-4 | Raffica (unire le letture sopra 150k) | REGGE | niente | ⚖️ minimo: a volte un passo in più | Claude | 3 |
| 13-P1 | «Da solo» resta acceso | REGGE SE si correggono 3 difetti provati | meno «vai avanti», turni più lunghi | ⚖️ più spesa; resoconti forse nascosti | **Mario** | 1 |
| 11-1 | Riassunto a fine turno da 250k | REGGE SE va nella stessa versione della mod con le altre | ~4 min al giorno di attesa in meno | ⚖️ cambia una scelta legata a Mario (B301); il giorno di prova riparte | **Mario** | 2 |
| 13-P3 | I 🔎 misurabili li chiude Claude | REGGE SE le voci «👁» le chiude ancora Mario | meno foto e meno attese | ⚖️ cambia la sua regola delle promesse | **Mario** | 2 |
| 14-a | Workflow su `main` (pulizia notturna) | REGGE SE ok di Mario | niente | ⚖️ tocca il negozio, oppure un testo 🔒 | **Mario** | 2 |
| 11-3 | Suggerimenti grigi spenti | REGGE SE prima un 🔎 e la prova della causa | forse sparisce una frase grigia che usa | ⚖️ se la vede, ✅ se no | 🔎 a Mario, poi Claude | 3 |
| 11-2 | Skill «in tasca» | REGGE SE dopo la pubblicazione e nella stessa versione | niente da vedere; rischio sulle domande | ⚖️ il giorno di prova riparte | Claude | 3 |
| 09-P6 | Skill grandi a pezzi | REGGE SE non tocca `domande`; si sceglie lei OPPURE «in tasca» | rischio sulle domande a Mario | ⚖️ riscrittura del kit | Claude | 3 |
| 10-A | `agent.spawn` nella mod | CADE adesso | aiutanti abbassati da Fable a Opus senza dirlo | ⚖️ contro le sue parole del 14/12 15:05 | Claude (non farla) | — |
| 09-P4 | `skillListingMaxDescChars: 400` | CADE | sbagliare skill su Word, PDF, slide | ⚖️ già scartata in C8 | Claude (non farla) | — |

## Le prove, una per una

**N · Scorta dopo il riassunto (REGGE, ✅).**
- Serve a una regola di Mario: «le cose già decise non si chiedono» (REGOLE:35) e «Domande scadute» leggono il registro.
- Rapporto 14 n. 3: il registro nel ramo era fermo al 13/12 16:05.
- Allarga il passo 🔒 «Avvio: SCORTA → unisco solo la mia» (REGOLE:65) senza cambiarlo: niente consenso da chiedere.
- Unico limite: è un merge normale, e con un conflitto mi fermo (REGOLE:54). Mario lo sente solo in quel caso.

**13-P2 · Blocco falso → prova (REGGE SE).**
- La regola fissa «⛔ blocco falso: perché» va scritta da Claude dopo il blocco (`p2-casi-veri/raccogli_blocchi.py:6`).
- Quel testo è il messaggio che Mario legge. Sarebbero circa 15 righe al giorno (35 falsi in 54 ore, rapporto 13 §3): contro «Solo l'essenziale… niente cronaca» (REGOLE:20, PREFERENZE «niente cronaca»).
- Correzione: l'etichetta va in un file (`.claude/casi-veri/`) con un comando, fuori dal messaggio.
- Un filtro che allenta `promesse.py` (la difesa delle promesse che Mario voleva) entra solo se i casi utili restano presi. Il prototipo lo fa: utili 5/6 come prima, 17/17 frasi ufficiali. Va detto a Mario in una riga.

**13-P4 · Sveglie (REGGE, ✅).** Il motivo del controllo (E357: messaggi di altre chat) resta: blocca ancora (`p4-sveglie/prova.py`). Una sveglia che Mario ha chiesto arriva comunque come turno nuovo.

**14-c · «irreversibili» (REGGE, ✅).**
- È il testo di Mario stesso: PREFERENZE v43, «🛑 decisive (… cose irreversibili)». REGOLE:35 dice di meno.
- Non è 🔒. Margine del tetto: 29 token (rapporto 14 n. 1). Bastano 2-3 parole.

**14-b · Web all'analista (REGGE, decidere senza chiedere).**
- Mario l'ha già detto: 13/12 09:39 «la ricerca con sonnet … da Fable a sonnet fa' ridere»; 14/12 07:57 «valutare bene anche sonnet»; 15:05 «priorità a migliorare il lavoro».
- REGOLE:35: il già detto non si richiede. A Mario una riga col costo stimato (REGOLE:84 «costo stimato»).

**09-P2 · Analista senza CLAUDE.md (REGGE SE).**
- Pro vero per la qualità: io stesso ho in testa ordini che non sono per me («Ho capito:», «⚠️ Aspettano te», commit e push).
- Le 3 righe della patch non portano «Prova o non è successo», «le stime le chiamo stime», «ipotesi finché non provata», «chiavi mai». Vanno aggiunte: sono le regole che rendono i rapporti affidabili per Mario.

**11-4 · Raffica (REGGE).** Gli avvisi vanno a Claude, non a Mario. Guadagno ≤0,6 $/giorno, e cala se passa 11-1 (vedi sovrapposizioni).

**13-P1 · «Da solo» resta acceso (REGGE SE, da chiedere).**

Difetti provati, con la regola del prototipo (`p1-autonomia/autonomia.py:19-21`, provata con `python3 -I`):
- «ferma» da solo NON spegne (False). È il comando ufficiale di Mario (REGOLE:12, PREFERENZE «"ferma" fermati e dimmi dove sei»).
- «pausa pranzo, continua da solo» SPEGNE (True). «aspetta un attimo che guardo» spegne: questo va bene.
- `ASPETTA_MARIO` guarda solo ❓ DOMANDE, 👉 DA FARE TU e 🛑. Mancano «🔎 DA PROVARE» e «⚠️ ATTENZIONE».
  - Il turno ripartirebbe dopo un controllo per Mario o dopo l'avviso di spreco.
  - Questo va contro «sempre nell'ultimo messaggio» (REGOLE:21) e «Spreco di token → cambio subito modo» (REGOLE:82).

Contro nascosti:
- Con un blocco a ogni fine turno, i resoconti di mezzo diventano testo fra gli strumenti. Mario potrebbe non vederli (C9-1-1, mai provato: serve la foto 🔎).
- I «a che punto sei?» (9 nel rapporto 13) potrebbero crescere.
- Va contro «Turni brevi» (REGOLE:22, Mario 21/10 in `turno-breve.py:2`). Il rapporto 13 però misura 21 messaggi in coda su 23 arrivati a metà turno, quindi il motivo di quella regola forse è vecchio (da verificare).
- Più spesa: Mario la vuole («per un bel po'», 14/12 08:41), ma ha avuto paura dello spreco (13/12 09:31-09:35).

Perché a Mario: cambia come lavora la chat e quanto spende («soldi», REGOLE:35); lui sceglie le ore di default (oggi 4); prima serve la foto di C9-1-1.

Sovrapposizione: 7 dei 19 «vai avanti» venivano dopo un blocco. P2 e P4 ne tolgono una parte, quindi i 76 minuti di P1 non si sommano a loro.

**11-1 · Riassunto a fine turno (REGGE SE, da chiedere).**
- Tocca la regola «mai /compact a mano» (`handoff-check.py:80`). È nata dal B301 di Mario (10/12 «non voglio rompere nulla»).
- La soglia sta in `riassunto.json` e non nel testo 🔒 (REGOLE:63), però la scelta è legata alle sue parole.
- Tocca la mod in prova: il giorno di prova di B10 («2», 13/12 19:29) riparte e la pubblicazione slitta.
- Pro che Mario vede: niente attese di 42-46 s quando scrive (3 al giorno). Va con «senza perdere lucidità» solo perché i riassunti restano 6 e non aumentano (rapporto 11). C8:57 aveva scartato la soglia a 200k proprio per i riassunti in più.
- Correzione: una sola versione della mod con 11-1 e 11-2, così la prova riparte una volta sola. Poi un 🔎 dal vivo: il «/compact» in cloud non è mai partito.

**13-P3 · Chiusura dei 🔎 (REGGE SE, da chiedere come regola).**
- Il caso portato a prova è B13, e B13 ha «👁 Lo vedi» (`docs/DA-FARE.md:16`). Per le promesse: «si chiude solo quando Mario la vede nell'app» (REGOLE:44), PREFERENZE «chiusa solo quando la vedo io nell'app», `domande:91` («1 va / 3 non serve più» chiudono).
- E1 (`docs/ERRORI.md:33`): il registro non è il telefono.
- Il prototipo sposta la riga in «0b. Chiusi da Claude» (`autoverifica.py:84-86`). Non chiude la scheda della pagina «Da fare» e non lo dice a Mario.
- Da fare subito, senza chiedere: la scheda di B13 col numero misurato («0 su 47») come prova, scelte «1 va · 2 non va». Mario tocca 1, senza foto.
- Da chiedere: Claude chiude da solo i 🔎 senza «👁», e lo dice in una riga.

**14-a · Workflow su `main` (da chiedere).**
- Strada a: il file su `main` tocca il negozio (CLAUDE.md: `main` = negozio, «solo col sì di Mario»).
- Strada b: togliere «ogni notte» cambia un testo 🔒 (REGOLE:65 «la pulizia delle altre la fa la notte», :69 «ogni notte su GitHub»).
- Tutte e due vogliono Mario. Intanto il 🔒 dice il falso e CLAUDE.md:15 lo contraddice (CLAUDE.md vince nei dettagli: regge fino alla risposta).
- Dopo N, l'archivio dei messaggi di questa chat è coperto. Resta la pulizia delle scorte (2 oggi): valore piccolo. Consiglio a), se i minuti sono pochi (stima del 14: ~1 al giorno su 2000 al mese).

**11-3 · Suggerimenti grigi (🔎 prima).**
- Docs lette il 14/12/2026 (code.claude.com «interactive-mode», «settings-reference», «desktop»): il suggerimento è una «short background request», si spegne con `promptSuggestionEnabled: false`.
- Issue GitHub #102227 (15/10/2026) e #106323 (31/10/2026): nell'app desktop la richiesta non parte proprio, al suo posto c'è il riquadro «next-step» di fine turno.
- Ipotesi: nel cloud e sul telefono di Mario la chiamata nascosta potrebbe essere un'altra. Allora spegnere non fa risparmiare niente.
- Se invece Mario vede la frase grigia, magari la usa per i suoi 19 «vai avanti»: toglierla è un contro visibile.
- Ordine: prima la prova della causa (lo scarto del 6 % col metodo del gemello), poi un 🔎 «dopo una mia risposta vedi una frase grigia nella casella?».

**11-2 e 09-P6 · Skill (scegline una).**
- Risparmiano lo stesso testo (le skill rimesse dopo il riassunto): non si sommano.
- `domande` regola tutto quello che Mario legge da me. Con P6 sarebbe sempre a pezzi, con «in tasca» solo quando non è usata da 3 ore. Per Mario è meno rischiosa «in tasca», dopo la pubblicazione.
- Poi un 🔎 sui blocchi di `domande-chiare` e `titolo-giallo`, prima e dopo.
- P6 solo per `consegne` e `nuova-funzione`, se serve.

**10-A · `agent.spawn` (CADE adesso).**
- Abbassa da Fable a Opus, e da Max ad Alto, gli aiutanti **in silenzio** (rapporto 10, tabella dei rischi). Mario 14/12 15:05 vuole gli aiutanti «per migliorare il lavoro», e prima «pensiero non compromesso».
- La qualità Opus al posto di Fable è un'IPOTESI non misurata (rapporto 10 «Dubbi»).
- B (`workflow-motore.py`, fatto) prende la stessa leva: Claude sceglie e lo vede. A in più vale ~0.
- In più tocca la mod in prova. Al massimo dopo, come rete, con il conto che si vede in `/sforzo aiutanti`.

**09-P4 · Descrizioni a 400 (CADE).**
- Già scartata con le sue ragioni: `docs/lavori-in-corso/C8-risparmio-lucido.md:57` (13/12 21:5x): «NON trimmare le descrizioni… si perdono i "quando usarla": malus», sotto il «senza malus» di Mario (13/12 20:08).
- Fatto nuovo, ma contro: i «Do NOT use…» di docx, pptx, xlsx, docs e claude-api stanno in coda e si perderebbero. Negli altri 6 progetti Mario chiede documenti.

## Già fatte: regressioni viste dal lato di Mario
- **Regole nuove non ancora caricate.** Le istruzioni che ho ricevuto come aiutante sono REGOLE di PRIMA di `dec875f`.
  - Prova: contengono «solo se fanno guadagnare tempo» e «una alla volta (Mario 04/12)».
  - `git show dec875f^:…REGOLE.md` le ha (1 e 1); `dec875f` e `3944af6` no (0).
  - Quindi la regola Aiutanti di Mario (15:05) e le patch 01-08 non arrivano agli aiutanti.
  - IPOTESI, non provata: gli aiutanti prendono la copia caricata dalla chat all'ultimo avvio o riassunto, e la chat stessa ha il testo vecchio fino al prossimo riassunto.
  - Rimedio economico: nel brief degli aiutanti, «regole cambiate oggi: …» finché non c'è un riassunto.
- **STORIA-REGOLE.** Le patch 01-08 (`3944af6`) cambiano testi di regole: `add_repo`, «mai aggirarla» spostata, notte in CLAUDE.md. In STORIA-REGOLE non c'è la riga (`nuova-regola:33`). Piccolo: una riga.
- **Testo 🔒 falso** su «la notte» (REGOLE:65, :69) contro CLAUDE.md:15: aspetta 14-a.
- `workflow-motore.py`, `quotepath`, `per-il-kit.py`, `ora-futura.py`: niente che Mario veda, nessun conflitto con le sue parole. `workflow-motore` lascia Fable quando è scritto: va d'accordo con «prima la qualità».

## Sovrapposizioni (non si sommano)
- 10-A e B (fatto): stessa leva dei Workflow (20-25 $/giorno, rapporto 10). A aggiunge ~0.
- 11-2 e 09-P6: stesso testo delle skill. Una delle due.
- N e 14-a: l'archivio dei messaggi di questa chat lo copre N; `main` serve solo per le scorte delle chat chiuse.
- 11-1, 11-3, 11-4: crescono col contesto. 11-1 lo abbassa, quindi le altre due rendono meno (11 lo dice già: «stima, non somma»).
- 13-P1 con 13-P2/P4: una parte dei «vai avanti» la tolgono già i blocchi falsi in meno.
- 11-1, 11-2, 10-A toccano tutte la mod: una versione sola, sennò il giorno di prova di B10 riparte più volte.

## Domande a Mario, in ordine (una alla volta, REGOLE:36)
1. Prima un 🔎 (controllo, non domanda): la foto di C9-1-1 (vedi i resoconti a metà turno?). Senza, P1 ha un contro non misurato.
2. P1 «da solo resta acceso»: sì o no, e per quante ore. Consiglio: sì, con i 3 difetti corretti.
3. 11-1 riassunto a fine turno, insieme a quando pubblicare Sforzo. Consiglio: dopo la pubblicazione, in una versione sola con 11-2.
4. 13-P3: posso chiudere da solo i 🔎 senza «👁» che il registro prova? Consiglio: sì; le «👁» restano sue.
5. 14-a: workflow su `main` (a) o togliere «ogni notte» dal 🔒 (b). Consiglio: a.
- 🔎 a parte, quando capita: la frase grigia dei suggerimenti sul telefono (11-3).

## Cosa NON ho provato
- Nessuna proposta dal vivo (prototipi solo letti, tranne la regola di P1 con `python3 -I`); C9-1-1; i suggerimenti sul telefono; il perché delle regole vecchie negli aiutanti; le parole di Mario prima del 12/12 (solo dalle citazioni).
