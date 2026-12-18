# C19 · R1 · Regole e testi (analista Opus, 19/12 00:47)

Letto dall'istantanea `kit-HEAD/` (HEAD `81480da`, 18/12 23:41 UTC). Registro guardato: `~/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-….jsonl` (18/12 12:41 → 23:41 UTC, 6.192 righe; ogni comando compare due volte, col e senza `cd …`: conto i distinti). Token = caratteri / 2,1 (`kit-check.py:28`): sono stime. Studi di partenza: C6 rapporti 05, 07, 21; C9 rapporti 01, 14; C9 «Strade scartate» (`C9-ricerca-kit-intero.md:703`).

**In una riga.** Le regole non costano troppo: si contraddicono. Il conflitto più grosso l'ha messo il kit stesso. `settings.json:493` nega `mcp__claude-artifacts__*`, cioè l'unica via rimasta per le schede della pagina «Da fare». Così la regola «ogni domanda ha la scheda» non si può rispettare (F8), e i segni «📮 B<n>» in `DA-FARE.md` dicono una cosa falsa. Poi: la stessa cosa (❓N, salvare, aiutanti) è scritta in 3-6 posti, che vanno ognuno per conto suo. E tre testi danno tre tetti diversi a `REGOLE.md`.

## Tabella dei 10 punti (ordine: valore su costo)

| # | Cosa | Prova corta | Danno | Rimedio più semplice | Colore | Costo · rischio |
|---|---|---|---|---|---|---|
| 1 | Le schede «Da fare» sono impossibili, e il blocco lo mette il kit stesso (F8) | `settings.json:493` nega `mcp__claude-artifacts__*` (dal commit `3ef5fae`, Kit 76; nessun motivo scritto: `grep` vuoto). `ArtifactData` non c'è fra gli strumenti della sessione (0 chiamate, non è nell'elenco degli strumenti caricati a richiesta) | Regola impossibile (`REGOLE:36`, Preferenze:11, `domande:63`). «📮 B346/B347» falsi (`DA-FARE.md:24-25`) che `foto-chieste.py:48` prende per buoni. Numeri doppi (E40, F7) | Scelta di Mario: (a) togliere la riga del divieto, dopo una prova di `db_write` sulla pagina; oppure (b) `"pagina_da_fare": "altro account"` in `progetto.json` (c'è già: `foto-chieste.py:314-318`) e in `REGOLE:36` «scheda se lo strumento c'è» | rossa (permessi) | 1 · 2 |
| 2 | Gli aiutanti hanno 3 ordini diversi su dove va il rapporto (I8) | `chat-parallela:47` «rapporti e file nello scratchpad, mai nel progetto; li copio io» · `analista.md:12` e `cercatore.md:14` uguale · brief C19 e `fable-opus:41`: «rapporto in `archivio/<C>/rapporti`» | La chat principale si ferma a fine turno per file non salvati (13 volte il 13/12, `chat-parallela:47`). L'aiutante deve indovinare | Una regola sola: «il brief indica il percorso; un file nel progetto lo salva in commit la chat principale prima del messaggio finale». Stessa frase in `chat-parallela:47`, `analista.md`, `cercatore.md` | rossa (testo) | 1 · 1 |
| 3 | Il «❓N» del titolo è scritto in 8 righe di 3 file e in 2 controlli (F1, I3) | `grep -c '❓N'`: REGOLE 1, consegne 2, domande 5; più `titolo-forma.py` e `titolo-giallo.py`. Nel registro 3 fermate a fine turno: 15:22, 16:42, 23:22 UTC (aggiungi ❓1 → togli ❓1 → ❓2). `titolo_auto.segno` è acceso (`progetto.json`), ma corregge solo quando la chat chiama `set_session_title` | Turni rifatti (ogni volta si rilegge tutto il contesto); 3 testi da tenere uguali | Il numero lo mette il programma (il verde lo mette già `titolo-giallo.py:245-260`). Nel testo resta 1 riga: «❓N lo calcola l'hook» | rossa (codice) | 2 · 1 |
| 4 | Tre tetti diversi per `REGOLE.md`; il tetto sale insieme al testo (lo diceva già C6 05-3) | `nuova-regola:35` dice ~6.740 e cita `tools/fai-kit.py`, che qui non esiste. `kit-check.py:27` dice 7.320, messo il 18/12 alle 22:55 (commit `2e06c22`, K3, «dal kit 82»). C17 L11 (`C17:330`) dice 7.160 e «sopra il tetto». Oggi il file è a 7.190 token, e la sua prima riga dice ancora «Kit 76» | Il passo L11 parte da una premessa vecchia. Il tetto non frena niente | Togliere il numero da `nuova-regola:35` (il tetto vive solo in `kit-check.py`) e aggiornare la premessa di L11 | rossa (testo) | 1 · 1 |
| 5 | Lo scontro fra salvare e il sigillo del piano manca nella skill (F2) | `fable-opus:43`: «Eseguo io i passi 💎 … commit e push». `fable-opus:41`: aiutanti Fable sì. Nessuna riga sul caso «💎 fatto da un aiutante Fable con la chat su Opus» (`grep aiutant`: righe 41, 47, 82, 83). `piano.py:480` nega il push guardando il motore della chat. `REGOLE:77` chiede commit e push a ogni pezzo | Due controlli in conflitto diretto, lavoro fermo | Una riga in `fable-opus` §7 con quel caso. Il codice (il `piano.py` riconosce l'aiutante Fable) è di R2 | rossa | 2 · 2 |
| 6 | L'avviso della scorta dice il contrario delle regole (F17) | `ponte-riassunto.py:603-604`: «SCORTA DA UNIRE … prima un commit del lavoro in corso». Contro `REGOLE:77` («commit … appena un pezzo è finito **e provato**») e `REGOLE:65` | Codice non provato nel ramo, oppure un conflitto dopo | Testo: «scorta con lavoro a metà di un aiutante → unisci solo i messaggi, il resto dopo il suo commit». L'avviso che fa la differenza è di R2 | rossa | 2 · 2 |
| 7 | La difesa di E20 è una regola travestita da programma (F5, F16, I2) | `ERRORI.md:42`: «l'ora la mette il programma», ma il programma non c'è: la chat lo riscrive a mano. Nel registro: 10 comandi distinti Python+«Diario»+`git push` in 11 ore, 926-14.758 caratteri (mediana circa 1.500 ≈ 700 token, stima), 8 su 10 col calcolo dell'ora. Già proposto da C6 07 (`tools/aspetta.py`, 13/12), mai fatto | E20 tornato 3 volte; token | `tools/lavoro.py diario|punto|spunta|salva` con l'ora dal programma (I2). Nel testo: «diario e punto solo con lo strumento» | rossa (codice nuovo) + verde (la sua prova) | 2 · 1 |
| 8 | L'avviso dello spreco non sa dell'ordine di Mario (F11) | `REGOLE:82`: «all'avviso … cambio subito modo di lavorare». Il tetto vive solo nel codice (`spreco-token.py:48-49`: 3 aiutanti se la chat è Opus, 6 se è Fable). Mario 18/12 23:48: «usa anche fable al massimo» | La regola dice di disobbedire a Mario, o lascia la chat nel dubbio | `REGOLE:82` + «salvo un ordine scritto di Mario: lo dico in una riga e continuo» | rossa | 1 · 1 |
| 9 | Il ponte del riassunto mostra la coda del file, ma nessuna regola lo dice (F6, I6) | `ponte-riassunto.py:733`: mostra gli ultimi 1.800/n caratteri del file del lavoro. Il trucco «PROSSIMO PASSO in coda» vive solo in C19 | Quiz saltato (F6) | Subito, nel testo: 1 riga in `consegne` o `REGOLE:46`: «ciò che serve dopo il riassunto va IN CODA al file del lavoro». Poi I6 nel codice | rossa (testo) | 1 · 1 |
| 10 | Trasporto fra chat senza regola (F13) | Nessuna riga in `chat-parallela` (`grep base64`: 0). Un solo caso riuscito: `C17:647-648` (25.095 byte, sha256 uguale) | Testi rovinati («›» → «&gt;») senza che nessuno se ne accorga | `tools/pacco.py` (gzip, base64, sha256) con la sua prova, più 1 riga in `chat-parallela` «Aiuto fra le chat» | verde (prova nuova) + rossa (riga) | 1 · 1 |

## Pesi (sempre caricato nella chat principale; stime a 2,1 caratteri per token)

| Pezzo | Caratteri | Token | Prova |
|---|---|---|---|
| `REGOLE.md` | 15.098 | 7.190 (tetto 7.320) | `python3 -I` len/2,1; `kit-check.py:27` |
| `CLAUDE.md` | 2.064 | 983 (tetto 1.000) | idem |
| `PREFERENZE-CHAT.txt` v43 | 2.506 | 1.193 | idem |
| Elenco delle 13 skill del kit (nome + descrizione; nessuna in `skillOverrides`) | 2.479 | 1.180 | `settings.json:513-544` |
| Descrizioni dei 2 aiutanti | 443 | 211 | `agents/*.md` |
| **Totale fisso** | | **≈ 10.760** | |
| `docs/ERRORI.md`, letto a ogni avvio (`avvio-check.py:1163`) | 10.484 | 4.992 (13/12: 3.232, cioè +54%); 49 voci, 20 di RVC = 1.128 token | |
| Skill (corpi, a richiesta) | | 64.417 in tutto; `domande` 13.886, `consegne` 8.466, `nuova-funzione` 7.392 | |

- **Il peso non è il problema.** C6 05-2 lo ha misurato: tutta `REGOLE.md` costava 0,62 $ in 22 ore (1,3%). C9 ha scartato «limare» perché fa risparmiare meno dello 0,5% (`C9:703`). Quindi I7 si regge solo per la chiarezza, non per i token.
- **Uso delle skill** (registro di 11 ore): con lo strumento `Skill` ne sono entrate solo 2 del kit (`fable-opus`, `nuova-regola`) più `plugin-authoring`. Lette a pezzi: `domande` (3 sezioni), `chat-parallela` (righe 45-48), `nuova-funzione` (2 righe). Mai toccate: `consegne`, `cambio-account`, `debug`, `foto`, `minuti-github`, `pr`, `ricerca-aggiornata`, `unione-pr`. È coerente col lavoro sul kit e con C6 07 (2 su 12 in 111 turni). In `domande`, la sezione «Scheda della pagina» pesa 5.403 caratteri, oggi inutilizzabili (punto 1). C6 07 proponeva di staccarla (13/12): non fatto.
- **Proposta di strati, per la chiarezza.** (0) Sempre caricato: in `REGOLE.md` il «cosa» di ogni regola. Per le 8 righe che nominano un controllo (`:44 :47 :63 :65 :69 :71 :77 :82`, 2.482 caratteri ≈ 1.180 token) più i Titoli (`:66`), resta 1 riga: «lo fa `<hook>`; se ferma, segui il suo messaggio». (1) Il «come» nelle skill, tagliate a sezioni piccole (`domande` in 3). (2) Il dettaglio nei messaggi dei controlli, che sono già la fonte vera. Risparmio stimato: circa 1.000 token fissi. Conta di più che spariscono 7 copie del ❓N e 5 dei salvataggi.

## Fatti vivi e idee: confermati o smontati

| Voce | Verdetto | Prova |
|---|---|---|
| F1 | **Confermato** (3 fermate viste; F1 ne conta 4: la quarta forse è dopo le 23:41 UTC, fuori dal registro) | punto 3 |
| F2 | **Confermato** come buco della skill più conflitto fra controlli | punto 5 |
| F3 | **Metà confermato**. «CHIUSO (DOMANDA)» = regola vecchia: lo ammette la skill stessa (`domande:21`: «l'hook … conosce ancora la regola di prima», passo P8 di C10). Il resto è **ipotesi**: «sveglia anche con aiutanti aperti». Il commento in testa a `da-solo.py:21` dice che con un aiutante aperto non la chiede: se è successo, è un difetto. Serve una prova rossa (R2) | `da-solo.py:12,21` |
| F4 | **Confermato come famiglia nota** (C9 01: «NON riscrivere» contro «l'app nasconde il testo»). La regola scritta c'è già (`domande:12`: «Prima di scrivere… sennò gli hook fanno riscrivere»), eppure non regge: sostiene I1 e I4 | `domande:12` |
| F5 | **Confermato** | `ERRORI.md:33` (E4: 12/12, tornato 14 e 18/12) e `:42` (E20) |
| F6 | **Confermato** | `ponte-riassunto.py:733` |
| F7 | **Confermato il meccanismo**. `numero-scheda.py:3-5` legge solo i file del repo; senza la pagina manca la rete del «numero già usato = rifiutato» (`domande:64`) | |
| F8 | **Confermato, con causa diversa**: non il modo automatico in generale, ma il divieto scritto nel kit stesso | punto 1 |
| F11 | **Confermato** sul testo | punto 8 |
| F13 | **Confermato**: 1 caso solo | punto 10 |
| F15 | **Chiuso nei fatti**: L10 è spuntato (`C17:329`), quindi il conflitto è stato di un giorno. Resta il tetto di 400 caratteri (`file-snelli.py:23`) | |
| F16 | **Metà confermato**: 10 comandi distinti in 11 ore, non 15 (il registro si ferma alle 23:41 UTC). Ognuno è più grosso di quanto si stimava (mediana circa 700 token, non 400) | punto 7 |
| F17 | **Confermato** nel codice | punto 6 |
| F9, F10, F12, F14, F18, F19 | Non sono di R1 (R2, R3, R4). Per F10: conflitto noto fra Preferenze:18 e `REGOLE:47`, già nei passi K19 e L7 di C17 | `C17:302,326` |
| I1 | **Sostenuta** (F4 più `domande:12`: il testo da solo non tiene). La fattibilità tecnica la prova R2 | |
| I2 | **Sostenuta**, ed era già proposta (C6 07, `tools/aspetta.py`, 13/12) | punto 7 |
| I3 | **Sostenuta**: ❓N in 8 righe e 2 controlli; «commit e push» in 13 righe di 6 file (`grep -ci`), più 4 controlli | |
| I4 | **Sostenuta in parte**. 3 voci su 49 «tornate» (E4, E20, E33), e tutte e 3 avevano una difesa di solo testo, o affidata alla chat. Il conto automatico basta con `grep -c tornat` | `ERRORI.md:33,42,54` |
| I6 | **Sostenuta** | punto 9 |
| I7 | **Smontata sul risparmio** (C6 05-2, C9:703), **sostenuta sulla chiarezza** | sezione Pesi |
| I8 | **Va bene, ma scontra 3 testi** | punto 2 |
| I5, I9 | Di R4 e R2 | |

## Altri problemi (fuori dalla tabella)
- **Comandi «rapido / piano / spiegami / ferma»** (`REGOLE:11` più Preferenze:6). Usati 0 volte su circa 29 messaggi in questo registro; anche C6 05 aveva contato 0 su 34. È la seconda chat a zero. In `REGOLE` si possono togliere (79 token); nelle Preferenze restano, perché servono nelle chat senza kit (C6 05, «Cosa NON toccare» 1). Rossa · 1 · 1.
- **Il motivo di C6 per tenere gli 11 rimandi a `domande` non vale più.** C6 05 («Cosa NON toccare» 3) li teneva perché l'elenco delle skill dava solo il nome. Oggi tutte le 13 skill del kit arrivano con la descrizione (nessuna è in `skillOverrides`). Si possono ridurre. Rossa · 1 · 1.
- **`CLAUDE.md:6`** ripete 6 nomi di skill che l'elenco dà già con la descrizione (circa 60 token). Rossa · 1 · 1.
- **`ERRORI.md:58` (E37)** dice «registrare e salvare lo fa Opus». Ma C19 (PROSSIMO PASSO 4) scrive «ora salva Fable», per scelta di Mario. La riga letta a ogni avvio dà ancora la regola di prima: serve un «salvo scelta di Mario» o la data. Rossa · 1 · 1.
- **Rimandi a file che qui non ci sono.** `tools/fai-kit.py` (`nuova-regola:35`, `kit-check.py:27`), `tools/prove-scelte.mjs` (`unione-pr:20`), `atlante/bacheca.json` (`domande:73`, bacheca tolta da Mario il 04/12). In tutto 13 percorsi citati nelle skill e nelle regole che qui mancano; molti sono di altri progetti (va bene per un kit comune). Dubbio: quali sono buchi veri lo dice solo il confronto con RVC (K4).
- **Già risolto da C6** (non riaprire): il conflitto 🔒 delle consegne (C6 05-1; oggi `REGOLE:63` è giusta), i cambi A, B e G di C6 05. Non fatti: E (codici dentro le righe 🔒: `C450`, `C469` 2 volte, `C474`, `B48`, `C544`) e la parentesi di `:71`. Servono il sì di Mario.

## Cosa si può togliere
1. In `REGOLE:11`, i comandi mai usati (79 token).
2. La sezione «Scheda della pagina» di `domande` (5.403 caratteri), se Mario sceglie la strada (b) del punto 1: diventa una skill a parte, letta solo dove la pagina c'è.
3. Le 7 copie del ❓N nel testo (resta 1 riga), quando il numero lo mette il controllo.
4. `domande:73` (Bacheca) e la parte «Bacheca» di `numero-scheda.py:4`: residui di prima del 04/12.
5. `CLAUDE.md:6`, l'elenco delle skill.
6. Le 20 lezioni RVC in `ERRORI.md` (1.128 token a ogni avvio) che ripetono `REGOLE` (es. RVC E1 = `REGOLE:8`, come già notato in C6 05-7): vanno spostate in `ERRORI-STORIA.md`.

## Dubbi aperti
- Il divieto `mcp__claude-artifacts__*` può essere voluto (per esempio contro le pubblicazioni automatiche del server). Non c'è nessuna nota che lo dica: va chiesto prima di toglierlo.
- La quarta fermata per il ❓N (F1) e i 5 o più ritorni di E4 (F5) non stanno nel registro che ho letto.
- Il rapporto l'ho scritto in `archivio/C19/rapporti/` come chiede il brief. Questo va contro il mio stesso file (`analista.md:12`, «solo scratchpad») e contro `chat-parallela:47`: il file è nuovo e non salvato (punto 2). Lo salva in commit chi coordina.
