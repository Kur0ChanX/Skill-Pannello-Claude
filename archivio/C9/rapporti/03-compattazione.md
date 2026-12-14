# C9 · tema 3 · La compattazione: meno token, stessa memoria (14/12/2026)

Solo studio, nessun file del progetto toccato. Registro: `65300bd8-…jsonl`, istantanea delle 08:18 UTC del 14/12 (12.138 righe, 11 riassunti). Ore in ora italiana (UTC+1).
Script in `/tmp/claude-0/s/232122482971/scratchpad/c9/compatta/` (lancio: `python3 -I <nome>.py`): `lib.py` (lettura), `q1.py`, `q1b.py`, `q1c.py`, `q1d.py`, `q1e.py`, `q1f.py` (qualità), `q2a.py`, `q2b.py`, `q2m.py` (costo e soglia), `q3a.py`…`q3d.py` (ponte). Testi veri estratti: `ponte1..11.txt`, `riass1..11.txt`.
Token = caratteri / 3,5 (stima; il rapporto 18 dice che sottostima di circa un quarto).

**In una riga:** la memoria dopo il riassunto regge (misurato: 0 domande rifatte, 0 errori ripetuti, appena +1,5 riletture a riassunto). La soglia conta poco (±5 %). Le leve vere sono tre:
1. la «base» che il motore rimette dopo ogni riassunto (99k token), dove 14k sono skill vecchie che la mod Sforzo dovrebbe togliere ma non toglie (difetto provato);
2. **quando** parte il riassunto: oggi parte quasi sempre mentre Mario aspetta;
3. i vincoli di Mario, che il riassunto conserva ma seppellisce.

## 1. Qualità dopo ogni riassunto (misurata sul registro)

Finestra: i primi 30 strumenti dopo ogni riassunto. «Persi» = strumenti che rileggono un file letto solo nel tratto prima (nei suoi ultimi 60 strumenti) e non ancora riletto dopo.

| # | ora | prima → motore | dove è caduto | persi / riletture | token persi | comandi rifatti | errori (ripetuti) | ULTIMA RICHIESTA giusta | cache letta al 1° passo |
|-|-|-|-|-|-|-|-|-|-|
| 1 | 12/12 13:18 | 301k | 1 passo dopo un msg di Mario | 1 / 13 | 237 | 0 | 1 (0) | sì | 42.745 |
| 2 | 12/12 23:52 | 301k | appena arrivato un msg di Mario | 2 / 11 | 780 | 0 | 0 | **no** | **0** |
| 3 | 13/12 01:46 | 302k | 2 passi dopo un msg | 3 / 7 | 1.561 | 0 | 0 | sì | 49.151 |
| 4 | 08:03 | 301k | appena arrivato un msg | 4 / 15 | 2.353 | 0 | 0 | **no** | **0** |
| 5 | 08:43 | 302k | 1 passo dopo un msg | 3 / 12 | 1.151 | 0 | 1 (0) | sì | 42.903 |
| 6 | 09:14 | 300k | lavoro da solo, 31 passi | 5 / 17 | 3.791 | 0 (3 «ReadNotifications») | 1 (0) | sì | 50.634 |
| 7 | 16:23 | 300k | 1 passo dopo un msg | 5 / 23 | 2.623 | 0 | 0 | sì | **0** |
| 8 | 19:00 | 248k, preparato da fermo | al ritorno | 2 / 13 | 271 | 0 | 0 | sì | 49.151 |
| 9 | 20:13 | 301k | lavoro da solo, 37 passi | 4 / 10 | 1.432 | 0 | 0 | **no** (il ponte corregge) | 49.151 |
| 10 | 23:50 | 279k, preparato da fermo | al ritorno | 3 / 16 | 1.081 | 0 (1 «ReadNotifications») | 1 (0) | sì | 49.151 |
| 11 | 14/12 08:44 | 301k | lavoro da solo, 10 passi | 2 / 22 | 1.115 | 0 | 1 (0) | sì | 49.151 |

Totali e confronti:

**Riletture.** Dopo un riassunto il 48,2 % degli strumenti rilegge un file già letto (159 su 330). A metà di un tratto è il 43,6 % (249 su 571, `q1b.py`). Quindi c'è un eccesso di circa 4,6 punti, cioè circa 1,5 strumenti a riassunto. Le riletture di file «persi» sono 34 in tutto, circa 16k token, ~1,5k a riassunto.
- Limite: alcune riletture sono legittime, perché il file intanto è cambiato. Questo eccesso è un tetto massimo.

**Errori.** 5 su 330 nei primi 30 strumenti dopo un riassunto (1,5 %), contro 13 su 925 negli altri tratti (1,4 %). Nessun errore uguale a uno del tratto prima (`q1.py`, `q1f.py`). Gli errori sono blocchi della guardia, il classificatore e un `git add` di un file mancante: niente di legato alla memoria.

**Domande e ricerche.**
- Domande rifatte a Mario: **0**. In 16 blocchi «❓ DOMANDE», nessun codice B già chiesto prima (`q1e.py`).
- Comandi rifatti identici: **0**, a parte `ReadNotifications`, che è giusto rifare.
- `cerca-chat.py` usato per un dettaglio perso: **1 volta** (#10, «tsc --noEmit»). Frasi «non risulta», «non ricordo»: 0 (`q1c.py`).

**L'unico guaio vero (#6, PROVA).**
- Alle 08:17 Mario scrive: «fai in modo che finisci questo lavoro in questi token di questa settimana non quelli dopo le 14».
- La frase è intera nei riassunti 5 e 6 (`q1d.py`: 4 e 3 volte), però dentro una lista di citazioni.
- Alle 09:30 Claude scrive: «va bene lo stesso: i temi mancanti passano alla settimana nuova».
- Alle 09:31 Mario: «non va per niente bene mi sono raccomandato dall'inizio».
- Quindi non è memoria persa: il vincolo c'era, ma non era in evidenza. Causa: **ipotesi** (poca evidenza nel testo, oppure un errore di ragionamento). Un caso solo.

**Riassunto e cache.**
- La riga «ULTIMA RICHIESTA» del riassunto sbaglia **3 volte su 11** (#2, #4, #9). La riga «ULTIMA RICHIESTA VERA» del ponte la corregge: dal #9 in poi c'era.
- Cache persa al primo passo dopo il riassunto: 3 volte su 11 (#2, #4, #7), con 81-103k token scritti. Dal 13/12 19:13 i casi buoni di fila sono 4 (già seguito da C8, spia `impronte`).

**Lo stato sul file c'è già.** Nei 25 strumenti prima di ogni riassunto il file del lavoro è stato scritto da 2 a 8 volte, in 11 casi su 11. Il preavviso a 270k (`handoff-check.py:294`) funziona.

### Quali parti del ponte servono (ponti veri: 5,2-14,1k caratteri, media 8,4k negli ultimi 5)
Come ho misurato (`q3b.py`, `q3c.py`, `q3d.py`):
- «nel riassunto» = sigle distintive della sezione (commit, codici C/B/E, percorsi, numeri) che compaiono anche nel riassunto;
- «usato» = le stesse sigle nei 30 strumenti o testi dopo.
È un indizio, non una misura del significato.

| sezione | caratteri medi | doppione | usata davvero | verdetto |
|-|-|-|-|-|
| ULTIMA RICHIESTA VERA | 234 | no | corregge il riassunto 3/11 | **tenere** |
| ULTIME PAROLE (Mario intero) | 980 | 43 % delle sigle; nel riassunto solo 17 parole intere su 38 (rapporto 13) | è la memoria di Mario | **tenere** |
| MIO ULTIMO MESSAGGIO | 862 | già nella coda tenuta dal motore 5/11 (`preservedMessages`) | 1 sigla su 4 | ridurre a ~300 |
| ALTRI MIEI MESSAGGI | 523 | — | **0** | **togliere** |
| CODA DI (2 file) | 2 × 950 | 70 % | il file del lavoro si rilegge lo stesso nei primi 15 strumenti 6/10; il 2° file 1/10 | sostituire con «PUNTO ESATTO» |
| INDICE DEL TRATTO | 551 (330 di testo fisso «USO») | 74 % | 26 % | togliere il testo fisso |
| SALVATAGGI | 589 | 38 % | `git log`/`status` rifatti comunque 8/11 | 3 commit + «HEAD = origin sì/no» |
| ERRORI NUOVI | 632 | 100 % (voce 4 del riassunto) | 44 % | solo errori di altre chat, una riga |
| TITOLO | 475 | — | `set_session_title` subito 9/11 | **tenere, in 1 riga** |
| DETTAGLI + «Se un altro hook» + CONTROLLO DA FARE | 378 + 148 + 499 | testo fisso | `cerca-chat` 1/11 | una riga sola |
| CAUSE (PROVATA/IPOTESI) | 140 | — | **«non contate» 5/5**: all'avvio il riassunto non è ancora nel registro | togliere, o farla con PostCompact (C9-3-4) |
| Aspettano te / Domande | 207 + 346 | 83-100 % | sì | tenere |

## 2. Costo per ciclo e soglia migliore

**Misure (`q2a.py`, `q2b.py`).**
- Base dopo il riassunto: **B ≈ 99k** in tutti i tratti dal 6 all'11 (98,3-103,0k):
  - 49.151 restano in cache (sistema e strumenti);
  - ~50k si riscrivono.
- Dei 50k riscritti: il riassunto vale circa 3k e il ponte circa 2,4k. Il resto sono allegati del motore. Il più grosso è `invoked_skills`, 50k caratteri (≈14k token): `domande` più `workflow-authoring`.
- Crescita media: 1.947 token a passo. Uscita: ~1.100 a passo. Da 45 a 150 passi per tratto.

**Listini usati.**
- P1 = prezzi ricavati e verificati sulle righe `cost-state` (rapporto 19): lettura 0,2 · scrittura 1 ora 8 · uscita 20 $/M.
- P2 = listino stimato del rapporto 06: 0,5 · 10 · 25.
- P3 = pesi del limite settimanale di una fonte esterna (19-2, **ipotesi**): 1 · 48 · 185.

**Modello del costo a passo con soglia S (`q2m.py`).** Ipotesi: nessuna pausa, solo Opus, perdita di qualità messa a 1,5 passi in più a riassunto (misura del §1). Formule:
- costo a passo = lettura × (B+S)/2 + costo del riassunto / passi del ciclo + scrittura × crescita + uscita;
- costo del riassunto = lettura × S + uscita × 3.200 + scrittura × 50k + lettura × 49k + 3/11 × cache persa (49k) + 1,5 passi × lettura × B.

| S | 150k | 175k | 200k | 225k | 250k | 275k | **300k (oggi)** | 367k (manuale) | 395k |
|-|-|-|-|-|-|-|-|-|-|
| passi a ciclo | 26 | 39 | 52 | 65 | 78 | 90 | 103 | 138 | 152 |
| P1, rispetto al minimo | +9 % | +2 % | **min** | 0 % | +1 % | +3 % | +5 % | +11 % | +14 % |
| P2 | +3 % | **min** | +1 % | +3 % | +6 % | +9 % | +13 % | +23 % | +28 % |
| P3 (ipotesi) | +10 % | +3 % | 0 % | **min** | 0 % | +1 % | +3 % | +7 % | +10 % |

Un riassunto costa circa 0,67 $ con P1:
- 0,06 per rileggere 301k;
- 0,06 di uscita (il ragionamento del riassunto non è misurabile);
- 0,40 per riscrivere 50k;
- 0,10 di media per la cache persa;
- 0,03 di ripresa.
Si ripaga in circa 17 passi, perché ogni passo a 300k invece che a 100k costa 0,04 $ in più.

**Conclusione sulla soglia.**
- La curva è piatta fra 200k e 250k. 300k costa dal 3 al 13 % in più a passo, secondo il listino.
- Su 600 passi (P1): 50,4 $ a 300k contro 48,6 $ a 250k, ma 5,8 riassunti contro 7,7 (+33 %).
- Il 367k del manuale costerebbe il 6 % in più di oggi. Il motore però riassume davvero a 300,2-302,0k (9 casi su 9) con `autoCompactWindow: 395000`: lo scarto non è spiegato (anche il rapporto 05 lo segnala).
- **Consiglio: non toccare `autoCompactWindow`.** Il guadagno (~3-5 %) si prende meglio facendo il riassunto a fine turno (C9-3-2), senza abbassare la soglia per tutti.
- Il rapporto 19 diceva «300k solo +3,7 %». Era un modello con B = 85k tutto riscritto. Con la cache di 49k misurata la curva si sposta un po' in basso, ma la scelta non cambia.
- La rete a 355k (`handoff-check.py:88`) non può mai scattare, perché il motore riassume a ~301k (vedi C9-2-4).

## 3. Trovate e idee

### C9-3-1 · difetto · Il taglio delle skill vecchie della mod Sforzo non toglie niente
- **PROVA:**
  - dopo 8 riassunti di fila, dalle 08:03 del 13/12 alle 08:44 del 14/12, il motore rimette `invoked_skills` con `domande` (31.765 caratteri) e `workflow-authoring` (18.480);
  - le due skill sono state chiamate una volta sola: 13/12 07:56 e 08:37 (`q2b.py` + elenco delle chiamate `Skill`);
  - il codice `sforzo/hooks/register.tsx:633-645` tiene ogni skill che la mod «non ha mai visto chiamare» (scelta prudente). La chiave `skill-usate` **non esiste** nell'archivio della mod (`/root/.claude/plugins/store/sforzo_inline-30376a4400aa.json`, chiavi lette il 14/12): la mod è arrivata dopo le due chiamate;
  - conferma: dopo la 0.9.9 la base non scende (99,4k → 98,3k → 99,0k nei riassunti 9-11). Se il taglio funzionasse, scenderebbe di circa 14k.
- **Rimedio:** quando la mod non ha l'ora della chiamata, la prende dal registro: ultima chiamata `Skill` per nome, cercata nel file della chat a `session.start` o al primo `invoked_skills`. Oppure: «mai vista» più chat con oltre 3 ore = vecchia.
- **Risparmio, conto P1** (14k token, ~105 passi a tratto):
  - 14k × 105 × 0,2 $/M = 0,29 $ di lettura;
  - 14k × 8 $/M = 0,11 $ di scrittura;
  - totale ≈ 0,40 $ a riassunto, ~2,2 $ al giorno (5,5 riassunti). Con P2 ≈ 4,8 $ al giorno;
  - la base scende del 14 %, e calano anche i battiti.
- **Memoria:** niente di perso. Il testo si richiama con lo strumento Skill, e le regole dicono già di aprire la skill prima del lavoro. Il malus: un richiamo da ~9k token quando serve di nuovo `domande` (**ipotesi**: meno di uno a tratto).
- **Serve:** mod Sforzo (copia viva + prova rossa nel banco).
- **Rischio:** la regola «domande» non riletta prima di una domanda. La rete c'è già: gli hook Stop sulle domande.
- **Prova in piccolo:**
  - `claude plugin test`: chiave assente e registro con la chiamata vecchia → testo tolto;
  - dal vivo: base del primo passo dopo il prossimo riassunto ≤ 86k.
- **V 5 · C 2 · R 2.**

### C9-3-2 · idea · Riassunto a fine turno da 260k (la soglia «morbida»), il motore resta la rete a 301k
- **PROVA del bisogno** (`q2` posizione, ultima tabella):
  - in 9 riassunti automatici su 9, alla fine del turno prima la chat era già fra 250,3k e 299,6k;
  - 6 su 9 sono partiti 0-2 passi dopo un messaggio di Mario: Mario ha aspettato 38-51 s prima di qualsiasi risposta;
  - 3 su 9 sono caduti a metà di un lavoro fatto da solo (10, 31 e 37 passi dentro). Lì le riletture medie sono 13,7 contro 9,3 dei riassunti a inizio turno: segnale debole, **ipotesi**.
- **Come:** la mod Sforzo, a fine turno, controlla tre condizioni:
  - contesto ≥ 260k;
  - nessun aiutante o comando in sottofondo aperto;
  - nessun riassunto già preparato dal motore.
  Se valgono tutte e tre: `$.command.run({ command: "compact" })` (in coda, parte a sessione ferma; rapporto C8). Prima, una scritta corta a Mario: «riassumo ora, ~40 s».
- **Conto:**
  - a 260-290k il costo a passo è uguale o un po' più basso di oggi (P1 da −1 a −4 %, tabella §2). Su 600 passi P1 da 0,5 a 1,8 $;
  - con P1, 15 passi in meno letti a ~285k invece che a ~110k: 15 × 175k × 0,2/M ≈ 0,5 $ a riassunto;
  - tempo: ~45 s di attesa di Mario risparmiati, ~3 volte al giorno.
- **Memoria:** il riassunto cade a un confine naturale, dopo il commit e il punto esatto chiesti dal 2° preavviso. Nessun lavoro a metà (**ipotesi**, da misurare con la tabella §1).
- **Serve:**
  - mod Sforzo (stessa strada del «fermo» 0.9.0, mai scattato dal vivo);
  - rivedere la nota «mai /compact a mano» (`handoff-check.py:80`);
  - **il sì di Mario**: cambia quando parte il riassunto (era già 13-4b).
- **Rischio:**
  - il comando potrebbe non partire in cloud (mai provato dal vivo);
  - Mario scrive durante i 40 s: aspetta come oggi;
  - un riassunto in più se il turno dopo sarebbe stato corto.
- **Prova in piccolo:** `claude plugin test` (contesto 265k a fine turno → 1 compact; 240k → 0; aiutante aperto → 0). Poi un caso vero: `compact_boundary` con `trigger: manual` e primo passo con letti ≥ 49k.
- **V 4 · C 3 · R 3.**

### C9-3-3 · idea · Ponte a metà: da ~8,4k a ~4,0k caratteri, senza togliere niente di usato
- **PROVA:** la tabella del §1. Senza danno si possono togliere:
  - ALTRI MIEI MESSAGGI (523 caratteri, mai usati);
  - CAUSE (sempre vuota, 5 su 5);
  - il testo fisso ripetuto a ogni ponte (USO, DETTAGLI, «Se un altro hook», CONTROLLO DA FARE, teste: ~1,3k);
  - la seconda CODA.
- **Al posto delle due code:**
  - l'ultimo paragrafo «PUNTO ESATTO» o «Prossimo» del file del lavoro più scritto, intero, con il numero di riga (`sed -n N,$p`);
  - il motivo: oggi quel file si rilegge comunque 6 volte su 10.
- **Bilancio stimato** in caratteri: testa 150 · ULTIMA RICHIESTA VERA 230 · ULTIME PAROLE ~980 · mio ultimo (inizio) 300 · PUNTO ESATTO 700 · indice 350 · salvataggi 250 · errori di altre chat 250 · Aspettano te 350 · titolo 150 · regola dettagli 250 = **~3.960**.
- **Risparmio:**
  - ~4,4k caratteri ≈ 1,3k token × ~105 passi × 5,5 ≈ 0,75M token letti al giorno;
  - P1 ≈ 0,15 $ al giorno, P2 ≈ 0,38 $: poco in dollari (lo diceva già 03-e);
  - il guadagno vero: meno doppioni e meno testo vecchio accanto al riassunto (**ipotesi** sulla lucidità).
- **Serve:** `ponte-riassunto.py` (file del kit: patch anche in `docs/per-il-kit/`) + prove in `tools/test-ponte-riassunto.py` («dato il tratto 11 → parte A+B ≤ 4.000 caratteri, con ULTIME PAROLE intere e PUNTO ESATTO»).
- **Rischio:** togliere una parte che serviva in un caso raro. Rimedio: `dopo --a-mano` resta per il testo lungo.
- **Prova in piccolo:** 3 riassunti veri, poi la stessa tabella del §1. Atteso: «persi» ≤ 3 a riassunto e 0 domande rifatte.
- **V 3 · C 2 · R 2.**

### C9-3-4 · idea · PostCompact: il riassunto vero su file, e solo «cosa manca» nella chat
- **PROVA:**
  - il manuale (`code.claude.com/docs/en/hooks`, letto il 14/12) dice che PostCompact riceve `compact_summary` (il testo del riassunto) e **non** può aggiungere contesto («Used for side effects»);
  - la sezione CAUSE del ponte non trova mai il riassunto (5 su 5);
  - PostCompact oggi non è configurato (`.claude/settings.json:91-101` ha solo PreCompact).
- **Come:**
  1. PostCompact scrive `compact_summary` in `~/.claude/registri-chat/<id>/riassunto-<n>.txt` (zero token);
  2. il primo `UserPromptSubmit` o `PostToolUse` dopo il riassunto lo confronta con la «verità» salvata dal PreCompact: ultime parole, vincoli, ultimo commit, domande aperte;
  3. nella chat va **solo** ciò che manca («MANCA NEL RIASSUNTO: …»), più il conto PROVATA/IPOTESI e il voto nel diario.
  Se PostCompact gira prima di SessionStart `compact`, il ponte può anche togliere i propri doppioni.
- **Risparmio:** piccolo in token, perché sostituisce testo fisso con righe solo quando servono. Il valore sta nella memoria: ogni buco viene trovato e riparato a macchina.
- **Serve:** un comando in più in `settings.json` e una funzione nel ponte.
- **Rischio:** l'ordine fra PostCompact e SessionStart non è scritto nel manuale (va provato).
- **Prova in piccolo:** `/compact` a mano in una chat di prova, poi guardare l'ora dei due hook nel registro.
- **V 3 · C 2 · R 2.**

### C9-3-5 · idea · «VINCOLI ATTIVI» di Mario in testa al riassunto e al ponte; via i doppioni dalle istruzioni
- **PROVA:**
  - il caso #6 del §1: vincolo presente nel riassunto, non applicato;
  - le parole dell'ultimo messaggio oggi stanno in 4-5 copie: voce 6 delle `ISTRUZIONI` («L'ULTIMO messaggio dell'utente intero»), riga «ULTIMA RICHIESTA», «ULTIMA RICHIESTA VERA», ULTIME PAROLE, a volte la coda del motore (`ponte-riassunto.py:39-54`).
- **Come:**
  - in `ISTRUZIONI`, dopo «PROSSIMO PASSO»: «VINCOLI ATTIVI: budget, orari, divieti, "da solo", con le parole dell'utente, uno per riga»;
  - la voce 6 diventa «le parole intere le rimette il programma: qui solo ora e 10 parole»;
  - nel ponte, un blocco «VINCOLI» con le frasi di Mario del tratto che contengono parole di vincolo (token, settimana, entro, alle \d, mai, non, prima di, da solo), fino a 600 caratteri.
- **Risparmio:** ~1k caratteri in meno nel riassunto. Il valore è la lucidità sul compito (**ipotesi**: un caso solo).
- **Serve:** `ponte-riassunto.py` (testo e funzione) + una prova.
- **Rischio:** basso; un vincolo superato potrebbe restare in testa. Rimedio: «VINCOLI» solo del tratto e dei due tratti prima.
- **Prova in piccolo:** rifare il caso #6 con `dopo --a-mano` sul registro del 13/12. Atteso: la frase «non quelli dopo le 14» nel blocco VINCOLI.
- **V 4 · C 1 · R 1.**

### C9-3-6 · idea · Aiutanti: il 12 % dei loro passi pesa il 24 % delle loro letture
- **PROVA** (`q2` aiutanti, 80 registri in `subagents/`):
  - 1.294 passi, 152M token letti;
  - 153 passi oltre 200k (12 %) leggono 36M (24 %);
  - contesto massimo: mediana 127k, 9 aiutanti oltre 200k, massimo 299.948;
  - riassunti fra gli aiutanti: 1.
- **Come:**
  - nel modello del brief (skill `chat-parallela` «Aiutanti»): «oltre ~150k scrivi il rapporto parziale su file e chiudi»;
  - oppure `autoCompactWindow` nel frontmatter di `cercatore` e `analista` (voce del changelog senza versione, rapporto 05: **da verificare**).
  - Meglio chiudere che riassumere: un riassunto a metà ricerca perde le note non ancora scritte.
- **Risparmio (stima):** se quei passi stessero sotto 150k, circa metà dei 36M (18M letti). P1 ~3,6 $ in due giorni, P2 ~18 $ (Fable a listino).
- **Rischio:** rapporti spezzati, più aiutanti in sequenza.
- **Prova:** un brief con la regola, poi il contesto massimo dell'aiutante ≤ 160k.
- **V 3 · C 2 · R 3.**

### C9-3-7 · scartate (con il conto)
- **Abbassare `autoCompactWindow` per tutti** (a 250k reali). Guadagno dal 3 al 6 % (tabella §2), ma il 33 % di riassunti in più, ognuno con ~40 s di attesa se parte a inizio turno. C9-3-2 prende lo stesso guadagno senza questi due costi.
- **Bloccare con PreCompact il riassunto a metà lavoro**, per farlo a fine turno. Il manuale dice che un blocco salta il riassunto «proattivo», ma il PreCompact girerebbe a ogni passo, e la chat rischia di arrivare al limite vero. **R 4.**
- **Riassunto prima della notte sotto i 200k.** Battito: 8 ore × 0,2 $/M × 175k ≈ 0,28 $. Riassunto: ≈ 0,5-0,6 $. Non conviene. Sopra 200k lo fa già il motore da fermo (misurato 2 volte, C8).
- **Rifare il ponte da capo o chiedere un quiz al modello.** Le misure del §1 non lo giustificano: 0 domande rifatte, errori come in un tratto normale.

## 4. Classifica

| ordine | trovata | valore/costo/rischio | perché prima |
|-|-|-|-|
| 1 | C9-3-1 skill vecchie davvero tolte | 5/2/2 | difetto provato; −14 % della base a ogni passo; ~2-5 $ al giorno |
| 2 | C9-3-5 VINCOLI ATTIVI | 4/1/1 | l'unico guaio di lucidità misurato; poche righe |
| 3 | C9-3-2 riassunto a fine turno da 260k | 4/3/3 | toglie a Mario ~45 s ~3 volte al giorno; riassunto a un confine naturale; serve il sì di Mario |
| 4 | C9-3-3 ponte a metà | 3/2/2 | meno doppioni; poco in dollari |
| 5 | C9-3-4 PostCompact | 3/2/2 | rende vivo il controllo PROVATA/IPOTESI e la copertura; prima va provato l'ordine |
| 6 | C9-3-6 aiutanti sotto 150k | 3/2/3 | grande sugli aiutanti con Fable, ma tocca i rapporti |
| — | soglia `autoCompactWindow` | — | lasciare com'è (§2) |

## 5. Cosa NON ho verificato
- **I prezzi.** P1 viene dal rapporto 19 (verificato da lui su 14 righe `cost-state`), P2 dal 06 (stima), P3 da una fonte esterna. Non li ho ricontrollati.
- **Il costo del ragionamento** del modello che scrive il riassunto: non è nel registro.
- **«Persi»** conta anche riletture legittime (file cambiato nel frattempo): è un tetto massimo. La finestra è di 30 strumenti: perdite che si vedono più tardi non le ho contate.
- **Le sezioni del ponte «usate»** le ho misurate con sigle distintive (commit, codici, percorsi, numeri), non con il significato.
- **La causa del caso #6**: ipotesi, un caso solo.
- **Il riassunto automatico a ~301k** con finestra 395k (il manuale dice ~367k): non spiegato.
- **Che `$.command.run({command:"compact"})` parta in cloud a fine turno**: mai visto dal vivo.
- **L'ordine fra PostCompact e SessionStart `compact`**.
- **Che `autoCompactWindow` nel frontmatter degli aiutanti valga** in questa versione.
- **Che togliere il testo della skill `domande` non peggiori le domande a Mario** (C9-3-1): da guardare con gli hook Stop sulle domande dopo il cambio.
- **I tratti dopo le 08:18 UTC del 14/12** non sono nell'istantanea.
