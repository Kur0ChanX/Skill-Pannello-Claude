# C17 · K4 · Per Mario: cosa ho unito, cosa resta, cosa decidi tu

Fable (aiutante della chat «Casa del Kit»), 19/12/2026 00:49. Io non ho salvato niente su GitHub: lo fa la chat che coordina.

## In breve

- Ho unito il **kit** di RVC (Kit 82) con le nostre correzioni. Il kit sono le regole e i programmini uguali in tutti i tuoi progetti.
- 12 file sono già al loro posto. Prove: 67 verdi su 67.
- 2 testi non li ho toccati: le regole (`REGOLE.md`) e la **skill** `consegne` (una skill è un foglio di istruzioni che leggo prima di un lavoro). Cambiano una regola bloccata 🔒. Li leggi prima tu: era scritto nella domanda D1, a cui hai detto sì.
- Le impostazioni (`settings.json`) restano come sono. Nessun divieto cambia.
- Aspetto da te 2 risposte: la domanda D5 (punto 2) e la lettura delle regole (punto 3).
- Ho trovato un buco nel confronto con RVC: 18 file (punto 5). Tu non devi fare niente: lo chiede la chat che coordina.

## 1 · Le correzioni «rimaste»

Sono correzioni nostre che RVC non ha mai messo nel suo kit. Stanno già nei nostri file e qui lavorano. Il piano dice che il kit partirà da questo repo: da quel giorno arrivano a tutti i progetti.

- 🔴 **Rossa** = cambia un programmino, una regola o un'impostazione del kit. Esce verso tutti solo col tuo sì.
- 🟢 **Verde** = è solo una prova nuova, che non cambia nient'altro. Esce senza chiedere.
- Verdi non ce ne sono: ogni riga qui sotto cambia qualcosa del kit.

«Nota 9» vuol dire: la correzione numero 9 del nostro elenco (`docs/per-il-kit/LEGGIMI.md`).

| | Correzione | Cosa fa, in parole semplici | Colore | Il mio consiglio |
|---|---|---|---|---|
| A | Titoli che si aggiustano da soli (note 9 e 16) | Se nel titolo della chat manca il segno « ❓N» delle domande, o il verde a inizio turno, oggi un controllo mi blocca e correggo io. Con questa correzione lo sistema da solo un **hook** (un programmino che parte da solo). Nasce spenta: ogni progetto la accende con una riga. Qui è accesa dal 13/12. Una misura scritta di quanto aiuta non l'ho trovata. RVC aveva risposto: «No per ora: mai provato dal vivo nemmeno in Mod Claude». | 🔴 | Sì: viaggia spenta. Negli altri progetti non cambia niente finché non la accendi tu. |
| B | «Da solo» capisce «LAVORO FINITO» (nota 52) | La mod Sforzo scrive la sua riga «🧠 Sforzo» in fondo a ogni risposta. Il controllo del modo «da solo» guardava l'ultima riga: non vedeva mai «LAVORO FINITO» e non capiva che il lavoro era finito. Ora salta quella riga. | 🔴 | Sì. Dove la mod Sforzo non c'è, non cambia niente. |
| C | Nome della chat di più parole (nota 53) | I controlli dei titoli volevano il nome in una parola sola («CasaDelKit»). Ora accettano fino a 4 parole («Casa del Kit»), ma solo se il nome è scritto così nella tabella delle catene. | 🔴 | Sì. |
| D | Regole, riga «Un posto solo per il lavoro» | Dice dov'è la copia intera dei tuoi messaggi. La nostra riga: `archivio/messaggi-mario/`. Quella di RVC: il registro `docs/MESSAGGI-MARIO*.md`. La nostra dice il vero: il registro si accorcia, l'archivio tiene tutto. | 🔴 | Sì: tengo la nostra. |
| E | Aiutanti: quanto far ragionare ognuno | Una riga nella skill `chat-parallela`: a ogni aiutante scelgo quanto deve ragionare (basso, medio, alto…) e scrivo il perché. L'hai chiesto tu il 18/12. | 🔴 | Sì. |
| F | Lo strumento «registro» (nota 43) | `tools/registro.py` legge il registro delle chat: consumi e cosa è successo. RVC lo usa, ma non stava nel suo pacchetto: era troppo grande per viaggiare nei messaggi (65,6 KB, il tetto era 64). Qui quel tetto non c'è più: viaggia intero. Dividerlo non serve. | 🔴 | Sì. |
| G | Riga «Brief modello» | Nella skill `chat-parallela` c'è il percorso di un nostro file d'esempio (`archivio/C10/…`). Negli altri progetti quel file non esiste. RVC l'aveva tolta apposta. | 🔴 | La tolgo dal kit. Il file resta qui. |
| H | Skill `security-review` «solo nome» | Un'impostazione: di quella skill arriva solo il nome, non la descrizione. Fa risparmiare un po' di token a ogni chat. RVC la tiene intera, perché là è una skill del progetto. | 🔴 | Resta solo qui, per ora. Come un'impostazione cambia da progetto a progetto lo decide un passo più avanti del piano (K31). |
| I | Riga di prova a fine turno (nota 42) | Il codice di una prova dal vivo: una riga scritta dal programma a fine turno, una volta sola. Aspetta ancora il tuo controllo B21 (dal 15/12). Nasce spenta; qui è accesa. | 🔴 | Resta solo qui. Sta in un file del kit: viaggia spenta. Dopo il tuo controllo B21 resta o si toglie. |
| L | Rami protetti su GitHub (nota 10) | Una regola sul sito di GitHub: nessuno può cancellare o forzare il ramo. Qui l'hai creata tu il 13/12. | Non è un file: né verde né rossa | La crei tu dal sito, 2 minuti per progetto. I passi sono in `docs/GUIDE-GIUSTE.md`. |

Restano «solo qui» e non ti chiedo niente:

- Nota 23: è solo un appunto sulla mod Sforzo. Nessun file.
- Nota 30: `tools/per-il-kit.py` serviva a mandare le correzioni a RVC. Il piano lo toglie (passo K23).
- Note 49 e 50: la sentinella «kit non caricato» e la seconda guardia. Servono il plugin «kit», che esiste solo qui. Negli altri progetti restano mute.
- Il programma notturno che pulisce le scorte ha una riga nostra (se manca il file col nome del ramo, usa il nome scritto dentro). Il piano l'ha già deciso: diventa un modello col nome del ramo da riempire.

Due sorprese buone:

- Nota 8 (avvisi degli hook): la credevamo presa a metà. È tutta nel kit di RVC: l'ultimo pezzo è entrato il 15/12.
- Nota 51 («da solo» non si ferma per una domanda): la regola è nel kit. Il codice non esiste ancora, né qui né in RVC. È un lavoro da fare (passo P8 del piano C10), non una correzione da portare.

## 2 · ❓ Domanda D5

A cosa serve: decidere quali correzioni rosse escono verso tutti i tuoi progetti, col primo kit pubblicato da qui.

1. Sì, come consigliato nella tabella: A, B, C, D, E, F viaggiano · G la tolgo dal kit · H e I restano solo qui.
2. Come la 1, ma A (i titoli che si aggiustano da soli) resta solo qui finché non la vedi lavorare tu.
3. Decido riga per riga: fammi una domanda alla volta.
4. No a tutte: tolgo le nostre correzioni dai file e resta solo il Kit 82 di RVC.

💡 Consiglio: la 1. Sono correzioni già provate qui, con le prove verdi. A nasce spenta. Le altre correggono difetti visti dal vivo. La 4 la sconsiglio: qui tornerebbero i difetti di prima (per esempio «Casa del Kit» non sarebbe più un nome valido).

## 3 · Le regole (`REGOLE.md`): da leggere prima che le metta

Nella domanda D1 c'era scritto: «il testo unito di regole e impostazioni te lo faccio vedere prima». Il 18/12 hai risposto «Sì, a tutti». Quindi il testo unito NON è al suo posto: aspetta te.

Il testo unito è quello di RVC (Kit 82) con 2 sole differenze: la prima riga resta «Kit 76 · 11/12/2026» (il numero nuovo lo scrive il robot, più avanti) e la riga D della tabella sopra.

Testo intero, pronto: [REGOLE-unita.md](13-K4-unioni/REGOLE-unita.md). Rispetto alle nostre regole di oggi cambiano 5 punti.

**1 · Una riga nuova, presa uguale da RVC** (l'hai chiesta tu il 18/12):

> - **Ogni progetto i suoi limiti**: ogni progetto (un cliente) usa solo i suoi account e i suoi limiti (GitHub, Firebase, Cloudflare, Claude…); il lavoro di Mario, del kit o di un altro progetto non consuma mai i limiti né i soldi di un cliente; ogni lavoro automatico ha un tetto suo che lo ferma e avvisa Mario (come → riga «Lavori automatici» di `nuova-funzione`).

**2 · «Allineamenti e simmetria»: più corta.** Il dettaglio resta nella skill `nuova-funzione`.

- Prima: «… mai a occhio; un pezzo attaccato o fuori centro voluto si scrive nel codice col perché, caso per caso (→ skill `nuova-funzione` §4).»
- Dopo: «… mai a occhio; i pezzi fuori centro voluti → skill `nuova-funzione` §4.»

**3 · «Follow-up»: più corta.** Tolto l'elenco in fondo.

- Prima: «… (→ skill `domande` «0. Aspetta Mario»: cosa, foto e video, struttura e nastro).»
- Dopo: «… (→ skill `domande` «0. Aspetta Mario»).»

**4 · «Aiutanti»: più corta.** Tolta una parentesi, che sta già nella skill `chat-parallela`.

- Prima: «… prima per fare meglio il lavoro (secondo sguardo, angoli diversi, verifica che prova a smontare), poi per il lavoro meccanico lungo …»
- Dopo: «… prima per fare meglio il lavoro, poi per il lavoro meccanico lungo …»

**5 · Il blocco 🔒 sulle sessioni: è il punto che conta.**

Il nostro di oggi:

> **🔒 Sessioni e passaggio di consegne**
>
> - Regola bloccata, per ogni progetto: risparmio token + handoff con chiusura della sessione e consegne. **La sessione nuova la apro io con `create_session`** fino a 8 di fila (`lineage`), col motore giusto (C474, → skill `consegne`); a 8, al cambio account o se fallisce, la apre Mario da `docs/PROSSIMA-SESSIONE.md`.
> - **Quando**: niente consegne di routine: la Compattazione Ynoy riassume la chat e si continua (Mario 11/12 e 13/12); metodo e soglie in `.claude/riassunto.json`, li applica l'hook `handoff-check.py`. Consegne solo quando l'hook le chiede (riassunto che non parte): finito il pezzetto in corso, SUBITO; attesa lunga → skill `consegne`.
> - **Come**: skill `consegne` (8 fasi, consegne snelle, confronto dei messaggi di Mario con `docs/DA-FARE.md`, titoli). Mai dare il testo della sessione nuova se anche un solo controllo è falso: mi fermo e scrivo a Mario.
> - **Avvio** (anche di una sessione aperta a mano): faccio quello che scrivono gli hook `avvio-check.py` e `kit-check.py` (ATTENZIONE → mi fermo e avviso Mario; SCORTA → unisco solo la mia; la pulizia delle altre la fa la notte), leggo diario e consegne, titolo verde della mia catena, sveglie mie, poi i «Prossimi passi» senza aspettare il «via»; i passi → skill `consegne` «Avvio della sessione nuova».
> - **Titoli** `<segno della catena> <icona> <Nome> <numero> · <cosa fa>`: nome fisso della catena, segno con la sua forma, colore = cosa fa adesso (→ skill `consegne` fase 6); « ❓N» dopo il numero = domande di QUESTA sessione ancora aperte, mai un promemoria né un controllo 🔎 (B48, C544). Il resto (numero, 3 parole) → skill `consegne` (fase 6 e «Avvio»).

Quello di RVC (dal Kit 78). Nel testo unito ho messo questo, parola per parola:

> **🔒 Sessioni e Compattazione Ynoy**
>
> - Regola bloccata, per ogni progetto: risparmio token + lucidità con la **Compattazione Ynoy**. **La chat resta la stessa**: si riassume da sola a ~300k (interruttore unico `.claude/riassunto.json`) e continua. **Mai una chat nuova per continuare un lavoro**, anche dopo giorni ferma o al ritorno da un altro account. Prima e dopo il riassunto, quando tornare alle consegne, cambio di motore → skill `consegne` «Compattazione Ynoy».
> - **Consegne vere** (skill `consegne`, 8 fasi) solo quando la chat finisce (cambio account, catena chiusa, o lo chiede l'hook). Mai dare il testo della sessione nuova se anche un solo controllo è falso: mi fermo e scrivo a Mario. La sessione nuova la apro io con `create_session` fino a 8 di fila, col motore giusto (C474); a 8, al cambio account o se fallisce, la apre Mario da `docs/PROSSIMA-SESSIONE.md`.
> - **Avvio** (anche di una sessione aperta a mano o al posto di una chat morta): faccio quello che scrivono gli hook `avvio-check.py` e `kit-check.py` (ATTENZIONE → mi fermo e avviso Mario; SCORTA → unisco solo la mia; la pulizia delle altre la fa la notte), leggo diario e consegne, titolo verde della mia catena, sveglie mie, poi i «Prossimi passi» senza aspettare il «via»; i passi → skill `consegne` «Avvio della sessione nuova».
> - **Titoli** `<segno della catena> <icona> <Nome> r<N> · <cosa fa>`: r<N> = versione della chat (→ skill `consegne` fase 6); nome fisso della catena, segno con la sua forma, colore = cosa fa adesso (→ skill `consegne` fase 6); « ❓N» dopo la versione = domande di QUESTA sessione ancora aperte, mai un promemoria né un controllo 🔎 (B48, C544). Il resto (numero, 3 parole) → skill `consegne` (fase 6 e «Avvio»).

Cosa cambia, in parole semplici:

- Lo scopo cambia nome: da «handoff con chiusura della sessione e consegne» a «lucidità con la Compattazione Ynoy» (la chat si riassume da sola e continua).
- Una frase nuova, chiara: «Mai una chat nuova per continuare un lavoro», anche dopo giorni ferma o al ritorno da un altro account. Da noi oggi c'è scritto solo «niente consegne di routine».
- Le consegne vere restano, ma solo quando la chat finisce: cambio account, catena chiusa, o quando lo chiede l'hook. Come oggi, la sessione nuova la apro io fino a 8 di fila, poi tu.
- L'avvio vale anche «al posto di una chat morta».
- Nei titoli c'è «r<N>» (la versione della chat) al posto del numero. Qui lo facciamo già: il titolo di questa chat è «Casa del Kit» più «r» e un numero.
- Alcuni dettagli escono dalle regole corte e restano nella skill `consegne` (le 8 fasi, «SUBITO», l'attesa lunga).
- Niente si allenta: «Mai dare il testo della sessione nuova se anche un solo controllo è falso» resta parola per parola.

Insieme al blocco va la skill `consegne` del kit (anche lei 🔒 e ferma). Cambiano 3 cose: la descrizione, l'inizio, e una parte nuova «Compattazione Ynoy» che spiega il «come» (7 punti). Testo pronto: [consegne-SKILL-unita.md](13-K4-unioni/consegne-SKILL-unita.md).

### ❓ Domanda sulle regole (è la lettura scritta nella D1)

A cosa serve: decidere quale testo delle regole metto al suo posto.

1. Sì: metti il testo unito com'è, col blocco di RVC, e la skill `consegne` del kit.
2. Sì al resto, ma il blocco 🔒 resta il nostro. Allora anche la skill `consegne` resta la nostra, e rivedo 2 righe della skill `chat-parallela` che vengono da RVC e parlano già di «consegne vere». Testo pronto: [REGOLE-unita-senza-il-blocco-sessioni.md](13-K4-unioni/REGOLE-unita-senza-il-blocco-sessioni.md).
3. Aspetta: voglio cambiare una frase (scrivimi quale).

💡 Consiglio: la 1. Tre motivi.

- Quel blocco nasce da una nostra proposta (nota 12, col tuo sì del 13/12). RVC l'ha scritto nel Kit 78.
- Qui lavoriamo già così: la chat si riassume e continua, i titoli hanno «r» e un numero.
- Il kit partirà da qui. Se resta il nostro blocco, il primo kit lo rimette in RVC e negli altri progetti al posto di quello nuovo.

⚠️ Il testo unito sta sotto il tetto delle regole per poco: 7.307 token stimati su 7.320. Con la scelta 2: 7.285. La prossima riga nuova vorrà un taglio da un'altra parte.

## 4 · Le impostazioni (`settings.json`)

Le ho unite: vengono identiche alle nostre, byte per byte. Non ho scritto niente.

| Cosa | Qui | Kit di RVC |
|---|---|---|
| Divieti (`permissions.deny`) | 44 | 44, gli stessi, nello stesso ordine |
| Permessi «allow» e «ask» | 0 | 0 |
| Hook collegati | 62 | 61 |
| Riga che lancia la sentinella `kit-sentinella.py` (nota 49) | c'è | non c'è |
| `security-review` «solo nome» (riga H) | c'è | non c'è |

Le due righe in più sono nostre e restano. Nessun divieto, permesso o controllo viene tolto o allargato.

## 5 · Un buco trovato: 18 file
AGGIORNAMENTO 19/12 02:48: buco chiuso da O13 per 13 file su 18 (`archivio/C17/rapporti/17-O13-unioni/RAPPORTO.md`). Restano nostri 5 file: 3 file degli aiutanti (`analista.md`, `cercatore.md`, `test-aiutanti.py`: una riga sola, `tools/registro.py` da noi e `tools/cerca-chat.py` nel Kit 82; decide la D5 riga F) e i 2 dell'avvio (`avvio-check.py` e la sua prova: il Kit 82 li divide con `avvio_liste.py`, escluso da K4, `13-K4-per-mario.md` §6).

- La chat di RVC che cura il kit (l'Officina) ha diviso i file in classi. 33 file sono «solo nostri»: per quelli non ha mandato il suo testo, perché vale il nostro.
- Ho controllato tutti e 33. Per 15 il testo di RVC è una nostra versione vecchia: a posto.
- Per 18 il testo di RVC qui non è mai esistito. Vuol dire che RVC ci ha cambiato qualcosa, e non sappiamo cosa.
- La prova: due idee nostre (una riga nella skill `pr`, una tabella nella skill `nuova-funzione`) RVC le ha messe nel suo kit. Qui non ci sono.
- Il rischio: quando il kit parte da qui, quelle cose di RVC spariscono dai progetti senza che nessuno l'abbia deciso.
- Il consiglio: chiedere all'Officina le differenze di quei 18 file prima che chiuda. Lo fa la chat che coordina, con un messaggio.

I 18 file: `.claude/agents/analista.md`, `.claude/agents/cercatore.md`, `.claude/hooks/avvio-check.py`, `.claude/hooks/ponte-riassunto.py`, `.claude/hooks/promesse.py`, `.claude/hooks/scorta.py`, `.claude/skills/nuova-funzione/SKILL.md`, `.claude/skills/pr/SKILL.md`, `tools/archivio-messaggi.py`, `tools/test-aiutanti.py`, `tools/test-archivio-messaggi.py`, `tools/test-avvio-check.py`, `tools/test-numero-scheda.py`, `tools/test-ponte-riassunto.py`, `tools/test-promesse.py`, `tools/test-pulisci-scorte.py`, `tools/test-scorta.py`, `tools/test-skill-intestazioni.py`.

## 6 · Cosa è già al suo posto

| File | Come l'ho unito |
|---|---|
| `.claude/hooks/da-solo.py` e la sua prova `tools/test-da-solo.py` | Il testo di RVC (con la sua correzione sulle frasi «continuiamo» e «devi andare avanti») più la nostra riga B. Nessun conflitto. |
| `.claude/hooks/riquadro-sessioni.py`, `tools/test-riquadro-sessioni.py`, `tools/test-hook-mancante.py`, `docs/kit-progetto/PROPOSTE.md` | Presi uguali a RVC: dentro c'erano già le nostre righe. |
| `.claude/skills/chat-parallela/SKILL.md` | Il testo di RVC più le 3 righe nostre (E, F, G della tabella). |
| `.claude/skills/nuova-funzione/SKILL.md` | Il nostro testo più la riga «Lavori automatici» del Kit 82, parola per parola (la tua scelta 5 sulla D6). |
| `.claude/hooks/handoff-check.py`, `tools/test-guardia.py` | Solo un commento preso dal kit. Il codice non cambia. |
| `.claude/hooks/avvio-check.py` e la sua prova `tools/test-avvio-check.py` | Un controllo nuovo, preso da RVC: all'avvio cerco nei documenti i segni che restano quando un'unione finisce male. In RVC erano rimasti 11 giorni nell'archivio dei tuoi messaggi senza che nessuno li vedesse. |

Un file di RVC non entra: `avvio_liste.py`. Era un pezzo tagliato da un file grande, solo per farlo stare nei messaggi. Qui quel tetto non c'è più. L'unica cosa nuova che aveva dentro è il controllo dell'ultima riga della tabella: l'ho portato nel nostro file.

Prove fatte, tutte verdi:

- Il giro completo: 67 prove, 67 verdi. Fatto tre volte: su una copia, nel repo vero, e ancora dopo aver scritto i documenti.
- La guardia: 266 casi su 266. La seconda guardia: 28 controlli, 0 errori.
- Il controllo nuovo dell'avvio: rosso prima (7 errori), verde dopo (0 errori). Sul nostro ramo non trova niente, in 15 millesimi di secondo.
- Le impronte: i 4 file presi uguali hanno l'impronta scritta nell'elenco di RVC (4 su 4). I 6 modelli ricostruiti anche (6 su 6).

Non provato: l'avvio vero di una chat nuova col controllo nuovo (parte al prossimo avvio). I testi delle skill non hanno una prova automatica del contenuto: li ho confrontati riga per riga.
