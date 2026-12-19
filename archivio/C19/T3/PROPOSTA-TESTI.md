# C19 · T3 · Proposta dei testi (gruppo 2: conflitti e doppioni)

Scritto il 19/12/2026 alle 12:21 (ora italiana, dal comando `TZ=Europe/Rome date`) da un aiutante `analista`. Nessun file del progetto è stato cambiato: qui ci sono solo la proposta e i file «dopo».

**In una riga.** Su 19 cambi proposti, 13 si possono fare senza il sì di Mario e 6 lo chiedono. Alla fine `REGOLE.md` (testo unito) resta sotto il tetto: 7.307 → 7.276 token senza i sì, 7.289 con tutti i sì (tetto 7.320). Un punto di R1 secondo me NON va fatto (il n. 7). Ho trovato 7 conflitti NUOVI.

## Per chi decide (Mario)

| n. | Cosa tolgo o unisco, in parole semplici | Cosa cambia per te | Serve il tuo sì |
|---|---|---|---|
| 1 | Tre testi dicono tre cose diverse su dove un aiutante scrive il suo rapporto: ne resta una | niente da vedere; meno fermate a fine turno | no |
| 2 | Il limite di grandezza delle regole è scritto in 4 posti con 4 numeri: resta in un posto solo | niente | no |
| 3 | Un passo «delicato» fatto da un aiutante Fable mentre la chat è su Opus: oggi due controlli si bloccano a vicenda. Scrivo cosa fare | ti chiedo «rimetti Fable» o «tutto con Opus» prima, non dopo | **sì** (tocca i motori) |
| 4 | L'avviso «stai sprecando» diceva di cambiare modo anche contro un tuo ordine: il tuo ordine vince | una riga di avviso, poi il lavoro continua come hai chiesto | no |
| 5 | Dopo un riassunto la chat vede solo la fine del file del lavoro: lo scrivo nelle regole | meno domande ripetute dopo un riassunto | no |
| 6 | I comandi «rapido, piano, spiegami, ferma» sono scritti due volte: tolgo la copia nelle regole del kit (restano nelle tue Preferenze) | niente: i comandi funzionano come prima | no |
| 7 | (R1 propone di togliere i rimandi alla skill delle domande) | **non lo faccio**: servono a leggere solo il pezzo giusto | — |
| 8 | Nel file del progetto c'è un elenco delle skill che arriva già da solo: lo tolgo | niente | no |
| 9 | Una lezione del diario dice «Fable solo per pensare», la skill dice che a volte Fable fa tutto: le metto d'accordo | niente di nuovo: vale quello che hai già scelto | **sì** (tocca i motori) |
| 10 | La regola «ogni domanda ha la scheda nella pagina» qui non si può rispettare (lo strumento è vietato dal kit stesso) | se scegli «niente pagina qui», le domande restano solo in chat e in «Aspetta Mario» | **sì** (permessi e Preferenze) |
| 11 | Il «❓N» del titolo è spiegato in 8 righe: ne accorcio 4 e dico di usare lo strumento che lo conta | titolo giusto più spesso | in parte (**sì** per le 3 righe bloccate 🔒) |
| 12 | L'avviso della scorta diceva «fai un commit del lavoro a metà», contro la regola «salva solo il finito e provato» | niente | no |
| N1-N7 | 7 conflitti nuovi (sotto): 5 senza sì, 2 nelle regole bloccate 🔒 | niente da vedere | **sì** per N3 e N7 |

Conto: 12 punti di R1 guardati (9 del gruppo più 3 fuori), 1 scartato (n. 7), 2 rimandati al gruppo 3 (strumenti nuovi), 7 nuovi. Chiedono il sì di Mario: n. 3, 9, 10, 11b, N3, N7 (più la variante 5b). Tutto il resto è dentro il «fai tutto» del 19/12 11:15.

## Come leggere i punti

- **Basi.** Le regole: testo unito `archivio/C17/rapporti/13-K4-unioni/REGOLE-unita.md` (sigla «unita»). Per ogni punto dico cosa cambia con l'alternativa `REGOLE-unita-senza-il-blocco-sessioni.md` («alt») e col file di oggi `docs/kit-progetto/REGOLE.md` («oggi»). Le skill: il file di oggi in `.claude/skills/<nome>/SKILL.md`; per `consegne` anche `consegne-SKILL-unita.md`.
- **Testi PRIMA e DOPO.** Li ha copiati e applicati un programma (`archivio/C19/T3/cambi.py`, solo sostituzioni esatte; uso: `python3 -I archivio/C19/T3/cambi.py <repo> <cartella di uscita>`): ogni PRIMA si trova UNA volta sola nel suo file, sennò il programma si ferma. Il programma non giudica niente: i confronti sono fatti a mano.
- **File pronti.** `archivio/C19/T3/dopo/senza-si/` (solo i cambi senza sì) e `archivio/C19/T3/dopo/con-si/` (tutti), con gli stessi percorsi del progetto, salvo due nomi: `.claude/` diventa `punto-claude/` e `CLAUDE.md` diventa `CLAUDE.md.txt` (sennò Claude Code potrebbe caricarli come skill e regole vere da una cartella annidata: rischio non provato, evitato). Le stesse cose in due patch: `archivio/C19/T3/senza-si.patch` e `archivio/C19/T3/con-si.patch`. Attenzione: le patch hanno i cambi su tutte e tre le basi delle regole e su tutte e due le `consegne`; se ne applica una sola per file.
- **Prova fatta.** Copia del repo nello scratchpad, file «dopo» messi sopra: `python3 -I tools/tutte-le-prove.py` → «68 prove · 68 verdi · 0 rosse» sia senza i sì sia con tutti i sì (19/12, ultima alle 12:20, coi file «dopo» finali). Prove mirate verdi anche da sole: `test-aiutanti` (24 controlli), `test-ponte-riassunto`, `test-kit-check` (200), `test-nuova-regola` (21), `test-skill-intestazioni`, `test-titolo` (13). Non provato: l'effetto sulle chat vere.
- **Per ogni cambio** (vale per tutti, non lo ripeto): per `tools/classe-cambio.py` OGNI cambio a questi file è «rosso», quindi serve il file del sì (`proposte/approvate/…`, come in T1). I file in `.claude/` e `CLAUDE.md` li può fermare il controllo «Self-Modification»: serve l'ok di Mario scritto nella chat che li applica (`nuova-regola:30`, E59, E69).

---

## I 9 del gruppo 2

Elenco R1 «gruppo 2» non scritto da nessuna parte: la Sintesi dice «9 conflitti e doppioni (elenco in R1)», R1 ha 10 punti più 6 «altri». Lo leggo così (mia lettura, è un'ipotesi): i punti di R1 che si chiudono con un solo cambio di testo, cioè 2, 4, 5, 8, 9 della tabella e 4 degli «Altri problemi» (comandi, rimandi, `CLAUDE.md:6`, E37). I punti 1, 3, 6 li tratto sotto, «fuori dai 9»; 7 e 10 chiedono uno strumento nuovo (gruppo 3).

### 1 · Dove scrive il rapporto un aiutante (R1 punto 2) · senza sì

Conflitto, provato:
- `chat-parallela/SKILL.md:47`: «rapporti e file nello scratchpad, mai nel progetto; li copio io».
- `.claude/agents/analista.md:12` e `.claude/agents/cercatore.md:13`: «solo nella cartella del brief (scratchpad)», «mai scrivere … nel progetto».
- `fable-opus/SKILL.md:41`: «Ognuno scrive SUBITO il suo rapporto in `archivio/<C>/rapporti/NN-<tema>.md`».
- Prova dal vivo: questo stesso brief mi chiede di scrivere in `archivio/C19/T3/`, contro il mio file (`analista.md:12`).

Chi vince: un testo unito. Vince la regola di `chat-parallela` (di norma lo scratchpad; il commit lo fa la chat principale prima del messaggio finale), più il caso di `fable-opus` (cartella del progetto quando il rapporto deve sopravvivere a un riassunto). Perché: il motivo dello scratchpad è il controllo git di fine turno (13 fermate il 13/12), e lo toglie già «li salvo io prima del messaggio finale»; il motivo dell'archivio è che dopo un riassunto i file devono esserci (`C19-revisione-kit-completo.md`, PROSSIMO PASSO T1: «se dopo un riassunto mancano i file in `archivio/C19/T1/`, si rilanciano»).

Dove: `.claude/skills/chat-parallela/SKILL.md:47`

PRIMA (A1):
~~~text
- Nel brief di ogni aiutante: «rapporti e file nello scratchpad, mai nel progetto»; li copio io nel progetto e li salvo in un commit solo, prima del messaggio finale. Sennò
~~~
DOPO:
~~~text
- Nel brief di ogni aiutante la cartella del rapporto: di norma lo scratchpad; una cartella del progetto (es. `archivio/<C>/rapporti/`) solo se il rapporto deve restare dopo un riassunto o un riavvio. L'aiutante non fa mai commit: i file nuovi nel progetto li salvo io in un commit solo, prima del messaggio finale. Sennò
~~~

Dove: `.claude/agents/analista.md:12` (solo l'inizio della riga; il resto non cambia)

PRIMA (A2):
~~~text
Regole fisse: file e rapporti solo nella cartella del brief (scratchpad), mai commit nel progetto;
~~~
DOPO:
~~~text
Regole fisse: file e rapporti solo nella cartella del brief (lo scratchpad o, se il brief lo dice, una cartella del progetto), mai commit nel progetto;
~~~

Dove: `.claude/agents/cercatore.md:13`

PRIMA (A3):
~~~text
- File e rapporti solo nella cartella indicata dal brief (lo scratchpad); mai scrivere, salvare o fare commit nel progetto.
~~~
DOPO:
~~~text
- File e rapporti solo nella cartella indicata dal brief (lo scratchpad o, se il brief lo dice, una cartella del progetto); fuori da quella mai scrivere nel progetto; mai salvare né fare commit.
~~~

Dove: `.claude/skills/fable-opus/SKILL.md:41` (pezzo della riga)

PRIMA (A4):
~~~text
Ognuno scrive SUBITO il suo rapporto in `archivio/<C>/rapporti/NN-<tema>.md` e mi risponde in 3 righe.
~~~
DOPO:
~~~text
Ognuno scrive SUBITO il suo rapporto in `archivio/<C>/rapporti/NN-<tema>.md` (cartella scritta nel brief; il commit lo faccio io: skill `chat-parallela` «Aiutanti») e mi risponde in 3 righe.
~~~


Rischio: nessuna regola sparisce. «L'aiutante non fa commit» resta, anzi è detto meglio. Il divieto di commit nei due agenti resta parola per parola.
Controlli: `tools/test-aiutanti.py:54-55` cerca nel testo dell'`analista` «REGOLE.md», «italiano semplice», «Prova o non è successo», «stime», «ipotesi», «fonte e la data», «date», «rm -rf», «chiavi»: ci sono ancora. `test-aiutanti.py:62-64` cerca due righe fisse dei due agenti, `:76-80` le parti «4 FERMATI QUANDO», «Rapporto a strati», «Chi giudica» di `chat-parallela`: non toccate. Prova: verde nella copia.
Basi: le regole non c'entrano.

### 2 · Il tetto di `REGOLE.md` scritto in 4 posti (R1 punto 4) · senza sì

Conflitto, provato: i numeri sono QUATTRO, non tre come dice R1.
- `kit-check.py:27`: 7.320 (il solo che conta: lo usa `kit-check.py:170-174`).
- `nuova-regola/SKILL.md:35`: «~6.740», «li controlla `tools/fai-kit.py`» (qui `tools/fai-kit.py` non c'è: `ls` → «No such file»).
- `kit-check.py:7-8` (testa del file): «REGOLE.md ~6.475». NUOVO rispetto a R1.
- `docs/lavori-in-corso/C17-casa-del-kit.md:334` (passo L11): «circa 7.190 token su 7.160».

Chi vince: `kit-check.py:27`, perché è il solo che un programma legge; gli altri testi dicono dove guardare, senza numero.

Dove: `.claude/skills/nuova-regola/SKILL.md:35` (inizio della riga; il resto non cambia)

PRIMA (B1):
~~~text
- Tetti (li controlla `tools/fai-kit.py`): `CLAUDE.md` ~1.000 token, `REGOLE.md` ~6.740 token, `PREFERENZE-CHAT.txt` 2.520 caratteri. Regola valida che deve restare sempre caricata e non ci sta nemmeno coi «Due livelli» (riga sotto): alzo il tetto del minimo (`fai-kit.py` e `kit-check.py`)
~~~
DOPO:
~~~text
- Tetti: quelli di `CLAUDE.md` e `REGOLE.md` stanno solo in `TETTI` dell'hook `kit-check.py` (un posto solo: qui niente numeri); `PREFERENZE-CHAT.txt` 2.520 caratteri (`tools/fai-kit.py`, dove c'è). Regola valida che deve restare sempre caricata e non ci sta nemmeno coi «Due livelli» (riga sotto): alzo il tetto del minimo (`kit-check.py`, e `fai-kit.py` dove c'è)
~~~

Dove: `.claude/hooks/kit-check.py:7-8` (testa del file, solo commento)

PRIMA (B2):
~~~text
e se i tetti sono superati (CLAUDE.md ~1.000 token,
REGOLE.md ~6.475, stimati dai caratteri).
~~~
DOPO:
~~~text
e se i tetti sono superati (numeri in TETTI qui
sotto, token stimati dai caratteri).
~~~


Non tocco `C17-casa-del-kit.md:334`: è il passo 💎 L11 del piano di Fable (il sigillo non c'è ancora: `C17-casa-del-kit.md:55`); la premessa la corregge Fable quando riprende L11 (il piano è suo, gruppo 6).
Rischio: nessuno; il tetto delle Preferenze (2.520 caratteri) resta solo qui, dove già stava.
Controlli: `tools/test-kit-check.py:174` legge il tetto dalla riga 27 di `kit-check.py` con una regex (`/REGOLE\.md", (\d+)\)\)`): la riga 27 non cambia. Prova verde nella copia.

### 3 · Passo 💎 di un aiutante Fable con la chat su Opus (R1 punto 5) · SERVE IL SÌ DI MARIO SU QUESTA RIGA

Conflitto, provato: `fable-opus/SKILL.md:43` («Eseguo io i passi 💎 … commit e push»), `:41` (aiutanti Fable sì, ma solo nel tempo 1), nessuna riga sul caso «💎 fatto da un aiutante Fable con la chat su Opus». `piano.py:478-484` nega il push guardando il motore della CHAT. `REGOLE` (tutte e tre le basi, riga 77/78) chiede commit e push a ogni pezzo.
Perché il sì: dice quale motore fa cosa. Mario il 19/12 11:15 ha tenuto per sé «i cambi a … motori» (`C19-revisione-kit-completo.md`, PROSSIMO PASSO, punto 0).
Chi vince: `piano.py` (è il controllo vero); il testo dice come non finirci contro. La correzione nel codice (`piano.py` che riconosce l'aiutante) è di R2, non di qui.

Dove: `.claude/skills/fable-opus/SKILL.md:43` (si aggiunge in fondo alla riga)

PRIMA (C1 · SERVE IL SÌ DI MARIO):
~~~text
Resta aperto solo un 💎 che dipende da un passo lasciato a Opus (la «coda di Fable»).
~~~
DOPO:
~~~text
Resta aperto solo un 💎 che dipende da un passo lasciato a Opus (la «coda di Fable»). Un 💎 lo esegue la chat su Fable, non un aiutante Fable lanciato da una chat su Opus: `piano.py` guarda il motore della chat e nega quel push. Serve Fable per un 💎 e la chat è su Opus: a Mario «1 · rimetti Fable · 2 · scrivimi «tutto con Opus»».
~~~


Rischio: niente si toglie. Dubbio: se Mario vuole davvero aiutanti Fable per i 💎 con la chat su Opus, serve il codice (R2) e questa riga cambia.
Controlli: nessuna prova legge `fable-opus`. Il messaggio di `piano.py:480-484` resta e dice le stesse due strade.

### 4 · L'avviso dello spreco contro un ordine di Mario (R1 punto 8) · senza sì

Conflitto, provato: `REGOLE` unita:82 «all'avviso … cambio subito modo di lavorare»; Mario 18/12 23:48 «usa anche fable al massimo» (citato in R1). Il tetto degli aiutanti vive solo in `spreco-token.py:48-49`.
Chi vince: l'ordine scritto di Mario (il kit lo mette sempre sopra le sue regole: «Mario mi sblocca», unita:33). L'avviso resta; cambia solo cosa fa la chat dopo.

Dove: `REGOLE` unita:82 · alt:83 · oggi:82 (testo uguale nelle tre basi)

PRIMA (D1):
~~~text
una riga a Mario in «⚠️ ATTENZIONE» e cambio subito modo di lavorare.
~~~
DOPO:
~~~text
una riga a Mario in «⚠️ ATTENZIONE» e cambio subito modo di lavorare, salvo un ordine scritto di Mario che lo copre: lo dico e continuo.
~~~


Rischio: «cambio subito modo» resta la regola di base. Peso: +32 token circa (stima).
Controlli: nessuno legge questa frase. `kit-check.py` conta i token: vedi il conto in fondo.

### 5 · Il prossimo passo in coda al file del lavoro (R1 punto 9) · 5a senza sì · 5b SERVE IL SÌ

Buco provato: `ponte-riassunto.py:732` mostra dopo un riassunto solo gli ultimi 1.800/n caratteri del file del lavoro; nessuna regola lo dice (`grep` di «coda» nelle regole: niente). Il trucco vive solo nella testata di `C19` («## PROSSIMO PASSO (coda mostrata dal ponte dopo il riassunto)»).

5a, consigliata se Mario non prende il blocco 🔒 unito. Dove: `REGOLE` unita:47 · alt:47 · oggi:46 (testo uguale)

PRIMA (E1):
~~~text
con le parole intere di Mario e le scelte in corsa, scritte subito; Da fare,
~~~
DOPO:
~~~text
con le parole intere di Mario e le scelte in corsa, scritte subito; il prossimo passo IN CODA (dopo un riassunto il ponte mostra solo la coda); Da fare,
~~~


5b, consigliata se Mario prende il testo unito (è il posto giusto: il «come» del riassunto sta in `consegne` «Compattazione Ynoy»; costa 0 token in `REGOLE`). Regola bloccata 🔒: SERVE IL SÌ DI MARIO SU QUESTA RIGA. Dove: `archivio/C17/rapporti/13-K4-unioni/consegne-SKILL-unita.md:47` (non è nei file «dopo»: o 5a o 5b)

PRIMA (E2 · SERVE IL SÌ DI MARIO):
~~~text
punto del lavoro e prossimo passo nel file `docs/lavori-in-corso/<C>.md` appena succedono; commit e push a ogni pezzo.
~~~
DOPO:
~~~text
punto del lavoro e prossimo passo nel file `docs/lavori-in-corso/<C>.md` appena succedono, il prossimo passo IN CODA al file (dopo un riassunto il ponte ne mostra solo la coda); commit e push a ogni pezzo.
~~~


Rischio: nessuno, è una riga nuova. Con 5b la frase in `REGOLE` non serve.
Controlli: nessuno legge questa frase.

### 6 · I comandi «rapido, piano, spiegami, ferma» (R1 «Altri problemi» 1) · senza sì, con un dubbio

Doppione, provato: `REGOLE` riga 11 (tre basi uguali) e `PREFERENZE-CHAT.txt:6`. Usati 0 volte in due misure (R1:67, C6 05).
Chi vince: la copia nelle Preferenze, che arriva anche in Claude Code. Indizio, non provato da me: `kit-check.py:13` e `:177-180` fanno confrontare a Claude la riga «v…» «delle Preferenze ricevute da claude.ai», quindi la chat le riceve.
Occhio critico: il doppione è VOLUTO dal disegno del kit: `nuova-regola/SKILL.md:24` dice che una regola su come parlare a Mario va in Preferenze E in `REGOLE.md` («D + A»). Toglierla è un'eccezione a quel disegno. La consiglio lo stesso (79 token, mai usata), ma va detta a Mario in una riga.

Dove: `REGOLE` riga 11 (unita, alt e oggi)

PRIMA (F1):
~~~text
- Comandi di Mario: «rapido» = solo il risultato; «piano» = prima il piano, niente codice; «spiegami» = passo passo coi termini; «ferma» = mi fermo e dico dove sono.
~~~
DOPO:
~~~text
(riga tolta)
~~~


Rischio: in un account senza le Preferenze incollate i comandi non sono scritti da nessuna parte (restano parole normali, che la chat capisce comunque). La frase resta in `PREFERENZE-CHAT.txt:6`.
Controlli: `tools/consegne.py:46` (`FONTI_QUIZ`) cerca le parole della chiave del quiz anche in `REGOLE.md`: una chiave futura con «spiegami» non le troverebbe più lì (ipotesi di rischio basso: succede solo alle consegne).

### 7 · I rimandi alla skill `domande` (R1 «Altri problemi» 2) · NON lo farei

R1 dice: gli 11 rimandi si possono ridurre perché l'elenco delle skill ora arriva con la descrizione. Conto mio nel testo unito: 11 rimandi (righe 9, 18, 21, 22, 23, 37 due volte, 38, 52, 54, 55).
Perché no: (1) il rimando è il disegno del kit: `nuova-regola/SKILL.md:37` vuole che la regola corta «finisca col rimando → skill `nome`»; (2) 7 su 11 nominano la SEZIONE («Passi a mano», «Domande scadute»…), che la descrizione della skill non dice, e R1 stesso ha visto che `domande` si legge a pezzi (R1:36); (3) il guadagno è piccolo, circa 5 token l'uno. Nessun cambio.

### 8 · L'elenco delle skill in `CLAUDE.md:6` (R1 «Altri problemi» 3) · senza sì

Doppione, provato: `CLAUDE.md:6` ripete 6 nomi di skill; l'elenco delle skill arriva già con la descrizione (R1:29). I due segni 🔒 restano nelle descrizioni: `consegne/SKILL.md:3` e `cambio-account` («Regola bloccata 🔒»).

Dove: `CLAUDE.md:6`

PRIMA (H1):
~~~text
- Il resto quando serve: skill del kit (`consegne` 🔒, `chat-parallela`, `cambio-account` 🔒, `pr`, `nuova-regola`, `ricerca-aggiornata`). Servizi esterni:
~~~
DOPO:
~~~text
- Servizi esterni:
~~~


Rischio: nessuno. La frase sui servizi esterni resta. `CLAUDE.md` scende da 983 a 909 token (tetto 1.000; con N2 sotto).
Controlli: `kit-check.py:27` (tetto 1.000). `consegne.py:46` legge `CLAUDE.md` per il quiz (come al punto 6).

### 9 · E37 in `ERRORI.md` contro «Resta a Fable» (R1 «Altri problemi» 4) · SERVE IL SÌ DI MARIO SU QUESTA RIGA

Conflitto, provato, ma diverso da come lo racconta R1. R1 cita «ora salva Fable» del PROSSIMO PASSO di C19: quella frase oggi non c'è più (era un caso di un giorno, commit `2a537ef`, punto 4: «ora salva Fable (Mario ha rimesso Fable…)»). Il conflitto vero è un altro:
- `docs/ERRORI.md:58` (E37, letto a ogni avvio): «Difesa: Fable solo per pensare e per i passi delicati».
- `fable-opus/SKILL.md:21`: «Resta a Fable: tutti i passi sono 💎, o a Opus ne resterebbero meno di 3 … a piano scritto eseguo io».
Chi vince: la skill (è la regola scelta da Mario, «prima la qualità», `fable-opus:8`); E37 la cita invece di contraddirla.
Perché il sì: dice quale motore fa cosa (come il punto 3).

Dove: `docs/ERRORI.md:58` (fine della riga)

PRIMA (I1 · SERVE IL SÌ DI MARIO):
~~~text
Difesa: Fable solo per pensare e per i passi delicati; a Opus solo passi blindati da Fable.
~~~
DOPO:
~~~text
Difesa: Fable per pensare e per i passi delicati; il resto a Opus, salvo «Resta a Fable» (skill `fable-opus`) o una scelta di Mario scritta nel piano; a Opus solo passi blindati da Fable.
~~~


Rischio: nessuno; la lezione resta.
Controlli: `avvio-check.py` fa leggere `ERRORI.md` a ogni avvio (R1:32); `consegne.py:46` lo usa per il quiz. `tools/test-consegne-push.py:66` conta le scritture su `ERRORI.md` (diario): un commit normale basta.

---

## Fuori dai 9 (punti di R1 con un cambio di testo provato)

### 10 · Le schede della pagina «Da fare» (R1 punto 1) · SERVE IL SÌ DI MARIO SU QUESTE RIGHE

Conflitto, provato: `.claude/settings.json:493` nega `mcp__claude-artifacts__*` (lo vedo anche io: è nella lista dei divieti di questa sessione); `REGOLE` unita:37 «Ogni domanda: scheda nella pagina», `PREFERENZE-CHAT.txt:11`, `domande/SKILL.md:63`.
Perché il sì: tocca un permesso (la scelta (a) di R1 toglie un divieto) e le Preferenze. La scelta è di Mario: (a) togliere il divieto dopo una prova di `db_write` = nessun cambio di testo qui; (b) `"pagina_da_fare": "altro account"` in `.claude/progetto.json` (già letto da `foto-chieste.py:314-318`; oggi NON c'è, `grep` vuoto) più i testi qui sotto. Testi scritti per la (b).

Dove: `REGOLE` unita:37 · alt:37 · oggi:36 (stesso testo)

PRIMA (J1 · SERVE IL SÌ DI MARIO):
~~~text
- Ogni domanda: scheda nella pagina «Da fare per Mario»; in chat
~~~
DOPO:
~~~text
- Ogni domanda: scheda nella pagina «Da fare per Mario» (salvo `"pagina_da_fare": "altro account"` in `progetto.json`); in chat
~~~

Dove: `docs/kit-progetto/PREFERENZE-CHAT.txt:11`

PRIMA (J2 · SERVE IL SÌ DI MARIO):
~~~text
- Domande nuove: schede nella pagina «Da fare»; in chat
~~~
DOPO:
~~~text
- Domande nuove: schede nella pagina «Da fare» (dove c'è); in chat
~~~

Dove: `.claude/skills/domande/SKILL.md:63` (inizio della sezione «Scheda della pagina»)

PRIMA (J3 · SERVE IL SÌ DI MARIO):
~~~text
Ogni riga di «## 0. Aspetta Mario» (domanda, 🛑, passo a mano, controllo 🔎) ha la sua scheda nella pagina «Da fare per Mario»
~~~
DOPO:
~~~text
Con `"pagina_da_fare": "altro account"` in `.claude/progetto.json` questa sezione non vale: niente scheda e niente «📮» (la pagina qui non si scrive). Sennò ogni riga di «## 0. Aspetta Mario» (domanda, 🛑, passo a mano, controllo 🔎) ha la sua scheda nella pagina «Da fare per Mario»
~~~


Rischio: nessuna regola sparisce; la scheda resta dove la pagina c'è. Peso in `REGOLE`: +30 token circa (stima). Con la (b) anche `domande:12` («scheda nella pagina») e `:57` («📮 B<n>») vanno lette «dove la pagina c'è»: la frase in testa alla sezione le copre solo per chi legge la sezione; se Mario sceglie la (b), conviene la stessa parentesi anche lì (non scritta qui).
Controlli: Preferenze: tetto 2.520 caratteri (`nuova-regola:35`): diventano 2.517 (stima con `len`, margine 3). Cambiare il testo delle Preferenze vuol dire Preferenze v44: la riga 1 del file, `docs/kit-progetto/VERSIONE` e `docs/PREFERENZE-CLAUDE.md` devono dire lo stesso numero (`kit-check.py:160-168`), e Mario incolla il testo in claude.ai (`nuova-regola` §5). `foto-chieste.py:314-318` smette di chiedere il «📮» con la chiave scritta.

### 11 · Il «❓N» del titolo scritto in 8 righe (R1 punto 3) · 11a senza sì · 11b SERVE IL SÌ

Doppione, provato: `REGOLE` unita:66; `consegne/SKILL.md:25` e `:40`; `domande/SKILL.md:12`, `:39`, `:49`, `:81`, `:110`. In più un BUCO nuovo: `tools/titolo.py` (nato con T1 D3, «il titolo non si scrive più a mano») non è citato da nessuna regola né skill (`grep titolo.py` in skill, regole, `CLAUDE.md`, `ERRORI.md`: niente; lo cita solo un commento di `titolo-giallo.py:44`). Resta una casa sola: `consegne` fase 6 (riga 25) col conto, più la riga corta di `REGOLE`. Restano anche `domande:49` e `:81`, che dicono cose sue (i controlli 🔎 e i promemoria non contano).

11a, righe non bloccate. Dove: `.claude/skills/domande/SKILL.md:12`

PRIMA (K1):
~~~text
commit e push, titolo con « ❓N», notifica;
~~~
DOPO:
~~~text
commit e push, titolo da `python3 -I tools/titolo.py "<segno>" "<cosa fa>" --ho-chiesto` (il « ❓N» lo conta lui), notifica;
~~~

Dove: `.claude/skills/domande/SKILL.md:39`

PRIMA (K2):
~~~text
finché Mario risponde: nessuna si perde; il titolo della sessione che l'ha FATTA la mostra con « ❓N» (E289: il «❔» bianco non si vede; skill `consegne` fase 6; le righe ereditate no, B48).
~~~
DOPO:
~~~text
finché Mario risponde: nessuna si perde (il « ❓N» del titolo: skill `consegne` fase 6).
~~~

Dove: `.claude/skills/domande/SKILL.md:110`

PRIMA (K3):
~~~text
- Aspetta Mario (E291 E289): la riga porta la chat che ha EREDITATO la domanda, dove leggerla e dove rispondere; « ❓N» solo nel titolo della sessione che ha fatto la domanda (sopra).
~~~
DOPO:
~~~text
- Aspetta Mario (E291): la riga porta la chat che ha EREDITATO la domanda, dove leggerla e dove rispondere.
~~~


11b, righe bloccate 🔒 (SERVE IL SÌ DI MARIO SU QUESTE RIGHE). Dove: `REGOLE` unita:66

PRIMA (L1 · SERVE IL SÌ DI MARIO):
~~~text
r<N> = versione della chat (→ skill `consegne` fase 6); nome fisso della catena, segno con la sua forma, colore = cosa fa adesso (→ skill `consegne` fase 6); « ❓N» dopo la versione = domande di QUESTA sessione ancora aperte, mai un promemoria né un controllo 🔎 (B48, C544). Il resto (numero, 3 parole) → skill `consegne` (fase 6 e «Avvio»).
~~~
DOPO:
~~~text
r<N> = versione della chat; nome fisso della catena, segno con la sua forma, colore = cosa fa adesso; « ❓N» dopo la versione = domande di QUESTA sessione ancora aperte, mai un promemoria né un controllo 🔎 (B48, C544). Il resto (3 parole, colori, conto del « ❓N») → skill `consegne` (fase 6 e «Avvio»).
~~~

Con l'alternativa (riga 67) e col file di oggi (riga 66) il testo è quello col «numero»:

PRIMA (L1o · SERVE IL SÌ DI MARIO):
~~~text
colore = cosa fa adesso (→ skill `consegne` fase 6); « ❓N» dopo il numero = domande di QUESTA sessione ancora aperte, mai un promemoria né un controllo 🔎 (B48, C544). Il resto (numero, 3 parole) → skill `consegne` (fase 6 e «Avvio»).
~~~
DOPO:
~~~text
colore = cosa fa adesso; « ❓N» dopo il numero = domande di QUESTA sessione ancora aperte, mai un promemoria né un controllo 🔎 (B48, C544). Il resto (numero, 3 parole, colori, conto del « ❓N») → skill `consegne` (fase 6 e «Avvio»).
~~~

Dove: `consegne/SKILL.md:40` · `consegne-SKILL-unita.md:42`

PRIMA (L2 · SERVE IL SÌ DI MARIO):
~~~text
- Titoli: numero subito dopo il nome, mai in fondo; cosa fa al massimo 3 parole (`titolo_breve` di `tools/consegne.py`). Domande di QUESTA sessione che aspettano Mario: « ❓N» (N risposte attese) dopo il numero, su verde e giallo; chiusa: niente «❓» (B48).
~~~
DOPO:
~~~text
- Titoli: fase 6 (forma, colore, « ❓N»); il titolo intero lo stampa `python3 -I tools/titolo.py "<segno>" "<cosa fa>"`.
~~~

Dove: `consegne/SKILL.md:25` · `consegne-SKILL-unita.md:27` (fine della riga)

PRIMA (L3 · SERVE IL SÌ DI MARIO):
~~~text
e `titolo-giallo.py` (a fine turno dà il titolo giusto da mettere: un solo strumento, zero letture).
~~~
DOPO:
~~~text
e `titolo-giallo.py` (a fine turno dà il titolo giusto da mettere: un solo strumento, zero letture); prima, il titolo intero lo stampa `python3 -I tools/titolo.py "<segno>" "<cosa fa>"` (stesso conto).
~~~


Rischio: «❔ bianco» (E289) e «righe ereditate no» (B48), tolti da `domande:39` e `:110`, restano in `consegne:25` («Mai il «❔»», «Le righe ereditate … NON contano»). La riga `consegne:40` tolta diceva cose che restano in `consegne:21` (numero subito dopo il nome), `:23` (3 parole), `:25` (« ❓N»). In `REGOLE` restano il senso del « ❓N» e i codici B48 e C544 (dentro una riga 🔒 non li tocco: C6 E, R1:72).
Controlli: `titolo-forma.py:231` scrive «(REGOLE.md «Titoli», skill consegne fase 6)»: vale ancora. `titolo-giallo.py` e `tools/titolo.py` non leggono il testo. `test-titolo.py` verde nella copia.

### 12 · L'avviso della scorta (R1 punto 6) · senza sì (testo di un controllo)

Conflitto, provato: `ponte-riassunto.py:602-603`: «prima un commit del lavoro in corso, poi il merge normale e git push»; contro `REGOLE` unita:77 («commit e push appena un pezzo è finito e provato», blocco 🔒) e `domande/SKILL.md:20` («il codice non provato resta nel contenitore (lo copre `scorta.py`)»).
Chi vince: la regola 🔒. Non la cambio: allineo il controllo a lei, quindi non serve il sì sulla regola. È però codice di un controllo («rosso» per `classe-cambio.py`).
Perché serve comunque aspettare: la scorta contiene anche le copie dei file non salvati di questa chat (commento in `ponte-riassunto.py:593-595`), quindi un `git merge` con quei file a metà si ferma («would be overwritten»). Il modo pulito è finire e provare, poi commit e merge.

Dove: `.claude/hooks/ponte-riassunto.py:602-603` (la riga diventa due, per la lunghezza)

PRIMA (M1):
~~~text
'non ha; prima un commit del lavoro in corso, poi il merge normale e git push; con un conflitto fermati e dillo)')
~~~
DOPO:
~~~text
'non ha; prima finisci e prova il pezzo in corso, poi commit, merge normale e git push: mai un commit apposta di '
                'lavoro a metà; con un conflitto fermati e dillo)')
~~~


Rischio: i messaggi di Mario nella scorta arrivano nel ramo un po' più tardi (sono già al sicuro su GitHub, nella scorta).
Controlli: `tools/test-ponte-riassunto.py:577`, `:584`, `:598` cercano solo l'inizio «SCORTA DA UNIRE: git merge --no-edit …», che non cambia. Verde nella copia.

### Non in T3
- R1 punto 7 (ora del diario, `tools/lavoro.py`) e punto 10 (file fra chat, `tools/pacco.py`): il testo ha senso solo con lo strumento. Gruppo 3 (T4).
- R1 «rimandi a file che qui non ci sono» (`tools/fai-kit.py`, `tools/prove-scelte.mjs`, `atlante/bacheca.json`): R1 stesso dice che lo decide il confronto con RVC (K4). Per `fai-kit.py` ho scritto «dove c'è» (punto 2).
- R1 «Cosa si può togliere» 2, 4, 6 (sezione «Scheda» di `domande`, Bacheca, 20 lezioni RVC in `ERRORI.md`): non sono conflitti né doppioni fra regole; dipendono dalla scelta del punto 10 e da K4.

---

## NUOVI (R1 non li ha visti)

### N1 · `fable-opus` cita una regola che non c'è più · senza sì
- `fable-opus/SKILL.md:41`: «(eccezione alla regola «Aiutanti col motore leggero», SOLO nel tempo 1)».
- Nessun file la contiene: `grep "motore leggero"` trova solo la storia (`ERRORI.md:41`, E19) e questa riga. La regola di oggi è `REGOLE` unita:84 («prima per fare meglio il lavoro …») e `chat-parallela/SKILL.md:46` («Fable solo col piano → skill `fable-opus`»).

PRIMA (N1):
~~~text
5. **Aiutanti** (eccezione alla regola «Aiutanti col motore leggero», SOLO nel tempo 1):
~~~
DOPO:
~~~text
5. **Aiutanti Fable** (SOLO nel tempo 1: il caso «Fable solo col piano» della skill `chat-parallela` «Aiutanti»):
~~~

Rischio: nessuno. Controlli: nessuno.

### N2 · `CLAUDE.md:5` scrive il titolo col «numero», le regole unite con «r<N>» · senza sì
- `CLAUDE.md:5`: «Titoli `<segno> 🧩 <Nome> <numero> · <cosa fa>`».
- `REGOLE` unita:66: «`<segno della catena> <icona> <Nome> r<N> · <cosa fa>`».
Con l'alternativa e col file di oggi non è un conflitto (dicono «<numero>» tutti e due); lo diventa con il testo unito. Tengo in `CLAUDE.md` solo ciò che è del progetto: l'icona.

PRIMA (N2):
~~~text
Titoli `<segno> 🧩 <Nome> <numero> · <cosa fa>` (catene in `docs/CHI-FA-COSA.md`; REGOLE.md «Titoli»).
~~~
DOPO:
~~~text
Icona dei titoli 🧩 (forma: REGOLE.md «Titoli»; catene in `docs/CHI-FA-COSA.md`).
~~~

Rischio: la forma resta in `REGOLE` «Titoli». Controlli: `consegne/SKILL.md:23` dice «Icona del progetto nel suo CLAUDE.md»: c'è ancora.

### N3 · «Consegne vere solo quando…»: due elenchi diversi · SERVE IL SÌ DI MARIO SU QUESTE RIGHE (🔒)
- `REGOLE` unita:64: «solo quando la chat finisce (cambio account, catena chiusa, o lo chiede l'hook)» — 3 casi, con «solo».
- `consegne-SKILL-unita.md:8` e `:49`: 7 casi (in più: ponte mancato due volte, quiz sotto 8, metodo «consegne», progetto senza `.claude/riassunto.json`). Lo stesso elenco è scritto due volte nella stessa skill.
- Col file di oggi e con l'alternativa: `REGOLE` oggi:63 / alt:64 «Consegne solo quando l'hook le chiede» contro oggi:76 / alt:77 («Cambio account»: skill `cambio-account`, che fa l'handoff) e `consegne/SKILL.md:8` («o al cambio account»).
Chi vince: l'elenco lungo della skill, in un posto solo (la sezione «Compattazione Ynoy», riga 49).
Dove: `REGOLE` unita:64

PRIMA (N3 · SERVE IL SÌ DI MARIO):
~~~text
- **Consegne vere** (skill `consegne`, 8 fasi) solo quando la chat finisce (cambio account, catena chiusa, o lo chiede l'hook).
~~~
DOPO:
~~~text
- **Consegne vere** (skill `consegne`, 8 fasi) solo quando la chat finisce (i casi, tutti: skill `consegne` «Compattazione Ynoy»).
~~~

Dove: `REGOLE` oggi:63 · alt:64

PRIMA (N3o · SERVE IL SÌ DI MARIO):
~~~text
Consegne solo quando l'hook le chiede (riassunto che non parte): finito
~~~
DOPO:
~~~text
Consegne solo quando l'hook le chiede (riassunto che non parte) o al cambio account: finito
~~~

Dove: `consegne-SKILL-unita.md:8`

PRIMA (N3c · SERVE IL SÌ DI MARIO):
~~~text
Le 8 fasi qui sotto valgono SOLO per le consegne vere: cambio account, catena chiusa, ponte mancato due volte, quiz sotto 8, catena con `"metodo": "consegne"` in `.claude/riassunto.json`, progetto senza quel file, o quando lo chiede l'hook.
~~~
DOPO:
~~~text
Le 8 fasi qui sotto valgono SOLO per le consegne vere (i casi: «Consegne vere» nella sezione «Compattazione Ynoy» in fondo).
~~~

Rischio: i 3 casi di `REGOLE` restano nell'elenco della skill (riga 49). Controlli: nessuno legge queste frasi.

### N4 · «meglio in una chat nuova» contro «mai una chat nuova» · senza sì
- `nuova-funzione/SKILL.md:19`: «Mario lo cambia con `/model` … meglio in una chat nuova».
- `REGOLE` unita:63 (🔒): «Mai una chat nuova per continuare un lavoro»; `consegne-SKILL-unita.md:50`: «Cambio di motore nella stessa chat: prima `/compact`»; `fable-opus/SKILL.md:90`: «Stessa chat: prima scrivi /compact, poi cambia motore». Col file di oggi il conflitto c'è lo stesso con `fable-opus:90`.
Chi vince: la regola 🔒 e `fable-opus`. Cambio solo la riga non bloccata.

PRIMA (N4):
~~~text
Mario lo cambia con `/model` o dal menu dell'app, meglio in una chat nuova (a metà chat il motore nuovo rilegge tutto senza memoria veloce).
~~~
DOPO:
~~~text
Mario lo cambia con `/model` o dal menu dell'app, nella stessa chat dopo `/compact` (il motore nuovo rilegge tutto senza memoria veloce: skill `fable-opus` «Cambio di motore»).
~~~

Rischio: nessuno. Dubbio: «motori» nella lista dei sì di Mario; qui non cambia chi fa cosa, solo il modo, già deciso in due testi: per me non serve il sì.

### N5 · «Aspettano te: fino a 3» detto in due modi · senza sì
- `REGOLE` unita:52 · alt:52 · oggi:51: «(tutte le righe della mia catena, poi le altre a turno fino a 3)»: si può leggere «3 delle altre».
- `domande/SKILL.md:91` e il codice `avvio-check.py:1055-1057`: «poi le altre fino a 3 righe in tutto».
Chi vince: il codice (il blocco lo stampa lui).

PRIMA (N5):
~~~text
poi le altre a turno fino a 3)
~~~
DOPO:
~~~text
poi le altre a turno fino a 3 in tutto)
~~~

Rischio: nessuno. +4 token circa (stima).

### N6 · «Ogni regola che deve valere sempre diventa un hook» · senza sì
- `REGOLE` unita:83 · alt:84 · oggi:83: «Una regola che deve valere sempre diventa un hook.»
- `nuova-regola/SKILL.md:21`: hook solo se «deve valere sempre e un programma la può controllare»; `:30`: «se si può controllare, va imposta»; la Sintesi di C19: «Cosa NON fare: controlli che «capiscono» i testi».
Chi vince: `nuova-regola` (ha la condizione giusta). La frase in `REGOLE` toglie la condizione e spinge verso i controlli che leggono il senso.

PRIMA (N6):
~~~text
- Regola nuova sul modo di lavorare: → skill `nuova-regola`. Una regola che deve valere sempre diventa un hook.
~~~
DOPO:
~~~text
- Regola nuova sul modo di lavorare: → skill `nuova-regola`.
~~~

Rischio: la regola resta intera in `nuova-regola:21` e `:30`, letta proprio quando si scrive una regola. Per gli errori resta `REGOLE` unita:49 («se si può controllare, una prova o un hook»).

### N7 · « ❓N» «su ogni colore» contro «mai su rosso e nero» · SERVE IL SÌ DI MARIO SU QUESTA RIGA (🔒)
- `consegne/SKILL.md:25` (e `consegne-SKILL-unita.md:27`): « ❓N» «su ogni colore, verde compreso».
- `consegne/SKILL.md:40`: «su verde e giallo; chiusa: niente «❓»»; `titolo-forma.py:14` e `:125`: «mai sulle chiuse (rosso o nero)»; `tools/titolo.py:13`: «Segno rosso o nero: mai « ❓»».
Chi vince: i controlli (fanno già così).

PRIMA (L4 · SERVE IL SÌ DI MARIO):
~~~text
su ogni colore, verde compreso; niente quando Mario ha risposto
~~~
DOPO:
~~~text
su verde e giallo, mai su rosso e nero; niente quando Mario ha risposto
~~~

Rischio: nessuno. Controlli: `titolo-forma.py` già ferma il « ❓» sul nero.

---

## Conto finale

Stima dei token con la formula di `kit-check.py` (modulo caricato, `round(len(testo) / CARATTERI_PER_TOKEN)`, `CARATTERI_PER_TOKEN = 2.1`, riga 28). Sono stime.

| File | Prima | Dopo, senza i sì | Dopo, con tutti i sì | Tetto (`kit-check.py:27`) |
|---|---|---|---|---|
| REGOLE unita (base) | 7.307 token · 15.344 car · 85 righe | 7.276 token · 15.279 car · 84 righe | 7.289 token · 15.306 car · 84 righe | 7.320 |
| REGOLE alt (senza blocco sessioni) | 7.285 token · 15.298 car · 86 righe | 7.254 token · 15.233 car · 85 righe | 7.292 token · 15.313 car · 85 righe | 7.320 |
| REGOLE di oggi | 7.190 token · 15.098 car · 85 righe | 7.159 token · 15.033 car · 84 righe | 7.197 token · 15.113 car · 84 righe | 7.320 |
| CLAUDE.md | 983 token · 2.064 car · 19 righe | 909 token · 1.908 car · 19 righe | 909 token · 1.908 car · 19 righe | 1.000 |

- Il guadagno sulle regole sempre caricate è piccolo (`REGOLE` unita −31 token, `CLAUDE.md` −74): come dice R1 (C9:703), il valore di questo gruppo è la chiarezza, non i token. Contando tutti i file toccati il testo cresce un poco (+240 caratteri senza i sì, +632 con tutti), perché alcuni punti aggiungono una frase che mancava (1, 3, 11, 12).
- Margine sul tetto 7.320 col testo unito: 44 token senza i sì, 31 con tutti i sì. Con 5b al posto di 5a: circa 36 token in meno in `REGOLE` (stima).
- Righe intere tolte: 1 (`REGOLE` riga 11). Le altre si accorciano o si correggono dentro la riga. Righe toccate sulla base unita più skill e altri file: 19 senza i sì, 29 con tutti i sì (conto di `difflib` sui file «dopo»).

## Dubbi che restano
- La lista dei «9» è una mia lettura (sopra).
- «Motori» nella lista dei sì di Mario: l'ho letto come «quale motore fa cosa» (punti 3 e 9 col sì; N4 senza). Se Mario intendeva solo le impostazioni, 3 e 9 non chiedono il sì.
- Che le Preferenze arrivino in Claude Code lo deduco da `kit-check.py`, non l'ho provato (punto 6).
- Le prove verdi sono della copia nello scratchpad, non del repo vero: chi applica rifà `tutte-le-prove.py`.
