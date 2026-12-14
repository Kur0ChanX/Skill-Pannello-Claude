# 25 - Base più leggera e aiutanti magri (giudice Fable, 14/12/2026 ore 19:54)

Fonte dei numeri: registro `65300bd8…jsonl` e i registri degli aiutanti in `subagents/` (89, di cui 83 con almeno 2 passi), letti con gli script in `/tmp/claude-0/s/232122482971/scratchpad/c9/giudice25/` (a1-a7, sola lettura). Prezzi: `tools/gemello-token.py:31-37` (fonte scritta lì: `archivio/C9/rapporti/05-mondo.md` riga 51, pagina acquisita il 12/12/2026). «Passo» = una chiamata, contata una volta per `message.id`. «Meccanica» = chiamata con soli Bash, Read, Grep, Glob. Dove scrivo «stima» il numero non è misurato.

## In una riga
La leva più grossa del mio tema non è nelle 4 proposte: sono i passi meccanici fatti dalla chat su Fable a «max» (54 chiamate = 24,36 $, il 14 % della chat per il 3 % delle chiamate); la dieta della base vale circa il 4 % ma quasi tutto è già fatto o arriva con una chat nuova; per gli aiutanti il tetto va nel brief (rispettato 7 volte su 7) e `maxTurns` è solo una rete, perché oggi l'analista scrive il rapporto al passo 63 su 69: un taglio prima perde tutto.

## Numeri tuoi controllati
| Tuo numero | Cosa ho trovato | Prova |
|---|---|---|
| ~0,105 $ a chiamata nella chat | Media vera, ma nasconde 2,8 volte: Opus 0,084 $ (1.327 chiamate, 111,82 $), Fable 0,237 $ (263 chiamate, 62,41 $). Fable «max» meccanica: 0,451 $ | a3.py, a7.py |
| 76 chiamate oltre 4.000 token = 29 % dell'uscita | Ora 79 = 30 % dei token ma 38 % dei soldi dell'uscita (18,82 $): il 64 % di quei token è di Fable. NON sono file scritti: nei due gruppi più grossi (59 chiamate) il testo che si vede è il 3 % e il 21 % (stima, 3 caratteri a token); il resto è pensiero | a3.py parte (ii), a4.py |
| Uscita | In tutta la chat il testo che si vede è circa il 29 % dell'uscita (stima); il pensiero non è scritto nel registro (2.891 caratteri in 1.077 blocchi) | a3.py, a4.py |
| Somma di `m3.py` (125.743 caratteri) | Conta due volte: `hook_success` (10.120) ha `content` vuoto e il testo solo in `stdout`, cioè è la ricevuta del ponte, non un secondo ponte; `prompt_snapshot` (25.589) è la copia del prompt di sistema (ipotesi: sta già nella «parte fissa 43-49k») | a1.py |
| Skill rimesse intere ~20k | Fino alle 16:12 il registro le mostra piene: `domande` 27.993 + `workflow-authoring` 18.040 caratteri a 10 riassunti di fila, chiamate UNA volta sola il 13/12. Dalle 18:16 il registro scrive `content: ''` per tutte: non si può più leggere lì. I conti dei token tornano con «`domande` e `workflow-authoring` ancora intere» (ipotesi) | a5.py, a6.py |
| Cercatore mediana 10 passi | Su 9 cercatori: mediana 13, massimo 18, sforzo «medium» in tutte le 193 righe | a5.py, a6.py |
| Lavoro meccanico a un cercatore «da 8 passi» | Regge per Opus. Il pareggio vero è a circa 5 passi (Opus) e 3 (Fable «max»): 8 è il pareggio con un margine di 1,7 volte. Su Fable la soglia giusta è 5 | conto sotto |
| «Sopra i 200k conviene l'aiutante» | Non regge come regola a parte: fra 100k e 250k di contesto una chiamata costa solo 0,03 $ in più di lettura. E l'hook a 200k non parla di aiutanti, a 270k li vieta | `.claude/hooks/handoff-check.py:292-299`, `.claude/riassunto.json` |

## Tabella delle proposte
| Proposta | Verdetto | Effetto (stima, su ~100 $ al giorno) | Rischio | Prova |
|---|---|---|---|---|
| 1a Dopo il riassunto solo la skill in uso | fare cambiata: non «in uso» (non si può sapere: `domande` si usa senza richiamarla); dopo C1 chiudere il buco «mai vista = tenuta per sempre» | 0,7-2 $/giorno | basso | T2 |
| 1b Skill `domande` più corta | fare cambiata: non da sola, nasce da `tools/kit.py domanda` (leva dei riti); le «Lezioni dal diario» restano dentro | ~0,8 $/giorno | medio (caso raro non aperto) | T3 |
| 1c Ponte senza doppioni | non fare | 0,1 $/giorno | perde la rete che il rapporto 19 ha provato | - |
| 1d Doppioni REGOLE, CLAUDE.md, Preferenze | non fare (per i token) | meno di 0,4 $/giorno | tocca regole 🔒 e le chat senza kit | - |
| 1e Strumenti differiti in chat nuova | fare, senza forzare una chat nuova | 2,6-3,1 $/giorno | basso (un passo in più quando servono) | T4 |
| 1f Elenco skill corto (già fatto) | fatto: manca solo la prova nella chat principale | ~0,7 $/giorno | basso | T1 |
| 2a `maxTurns` e `effort` | fare cambiata: tetto nel brief + `maxTurns` come rete + «rapporto a strati» | analisti: fino a −24 % (tetto) | alto senza il rapporto a strati | T5, T6 |
| 2b Brief con una domanda sola | fare | meno passi (indizio, n=3) | basso | bolletta |
| 2c `tools/registro.py` | fare cambiata: facciata sopra `cerca-chat.py` e `gemello-token.py`, non un terzo lettore | vale negli studi sul registro (15 % dei passi degli aiutanti) e per la bolletta | basso | T7 |
| 2d Regola dei passi | fare: 8 su Opus, 5 su Fable, una soglia sola fino a 270k | tetto ~5 $/giorno, realistico la metà | medio (brief sbagliato) | T8 |
| 3 Uscita: file da script, rapporti fuori dalla chat | non fare come leve: valgono meno dell'1 % | - | - | - |
| 3bis Uscita: pensiero nei passi meccanici | fare: subito «mai meccanica su Fable»; lo scalino dello sforzo solo dopo C1 | fino a ~6,5 $/giorno | medio: da misurare con la bolletta | T9 |
| 4 Misura unica e bolletta | fare per prima: senza, nessuna delle altre si può giudicare | 0 diretto | basso | T10 |

## Disegni

### 1. Base
Quanto vale un taglio (stima): 1.000 token di base costano 0,028-0,036 $ a ciclo (100 riletture a 0,20 $/M più la riscrittura dopo il riassunto a 8 o 16 $/M), cioè 0,15-0,20 $ al giorno con 5-6 riassunti.
- **Skill rimesse.** La mod toglie già le skill usate più di 3 ore fa (`sforzo/hooks/register.tsx:631-646`), ma tiene per sempre quelle che non ha mai visto chiamare (commento alla riga 625, condizione alla riga 640). In questa chat `domande` e `workflow-authoring` sono state chiamate prima che la funzione esistesse. Disegno, dopo C1: una skill sconosciuta trovata al riassunto si segna «vista adesso»; al riassunto dopo, se sono passate 3 ore, si toglie. Niente regola «solo la skill in uso»: `domande` serve a ogni domanda e nel contesto si usa senza richiamarla; toglierla e richiamarla costa quanto tenerla (un passo più ~9k token riscritti contro 0,25-0,32 $ a ciclo).
- **Prova gratis, subito, senza toccare la mod:** richiamare una volta `workflow-authoring` con lo strumento Skill. La mod la vede (righe 1344-1345). Dopo 3 ore, al riassunto, deve comparire la riga «testo tolto: workflow-authoring». Se compare, l'ipotesi del buco è provata e si risparmiano ~5k token a ciclo.
- **`domande`** (29.745 caratteri, la skill più grossa): cuore che serve sempre = «Come la scrivo» 3.937 + «Conferme» 1.074 + «Decisive e normali» 1.750 + «Quando mi fermo» 268 + «Scheda Da fare» 5.557 + «Lezioni» 3.389 = ~16k. Fuori, in file accanto letti quando servono: passi a mano, controlli 🔎, «Aspetta Mario», domande scadute, struttura di `DA-FARE.md`, lavori aperti, Drive = ~13k caratteri. Farlo insieme a `kit.py domanda`: quando la scheda la scrive il codice, anche i 5.557 caratteri della scheda escono. Nessun test o hook cita il testo della skill (`grep "skills/domande" tools .claude/hooks`: niente); il giudice del formato resta `domande-chiare.py`. È un cambio del kit: passa dalla skill `nuova-regola`.
- **Strumenti differiti.** In questa chat, in 3 giorni, `Artifact` (~17k token, stima scritta nella mod) è stato usato 0 volte, come `ReportFindings` e i 3 strumenti remoti rari; `Workflow` 17 volte, `ArtifactData` 24. In una chat nuova il taglio di `Artifact` è quindi guadagno pieno; quello di `Workflow` dura fino al primo uso. Non aprire una chat apposta: arriva alla prossima chat nuova naturale.
- **Altre voci grosse cercate:** `deferred_tools_record` 17.328 caratteri rimessi a ogni riassunto (`ArtifactData` 12.549, serve; `TaskList` e `TaskStop` caricati una volta e portati dietro: poco). Istruzioni dei 4 connettori 5.935. Preferenze dell'utente 2.653 caratteri nel prompt di sistema. Nessuna voce nostra oltre l'1 %.

### 2. Aiutanti
**Campi** (i campi sbagliati sono ignorati in silenzio, 22 §2: la prova va fatta sul registro, che scrive `effort` a ogni riga).
| File | Oggi (misurato) | Da scrivere | Perché |
|---|---|---|---|
| `cercatore.md` | passi 13 mediana, 18 massimo; sforzo «medium» sempre; 0,035 $ a passo | `effort: medium`, `maxTurns: 30`; nel brief «al massimo 15-20 passi» | fissa quello che già succede; la rete scatta solo su chi scappa |
| `analista.md` | passi 69 mediana, 88 al 75 %, 117 al 90 %, 175 massimo; sforzo ereditato: «high» 13 aiutanti (58 passi, 3,86 $), «xhigh» 7 (91 passi, 5,32 $) | `effort: high`, `maxTurns: 100`; nel brief «al massimo 60 passi» | i passi oltre 60 sono 350 su 1.428 (24 %, ~22 $ su 90,6); oltre 100 sono 96 (3 aiutanti, i più cari) |
`tools/test-aiutanti.py:59-61` pretende solo `omitClaudeMd: true` e le regole nel testo: i campi nuovi non lo toccano (da rilanciare dopo la modifica). Attenzione: «xhigh» contro «high» è confuso col compito (i brief più tardi erano più grossi). I giudici Fable del giro 3 girano con `analista` più `model: fable` a «xhigh» ereditato: con `effort: high` scenderebbero anche loro. Se servono ancora, un file a parte (`giudice.md`: fable, xhigh, `maxTurns: 50`).

**Rapporto a strati** (va nei due file degli aiutanti, prima di `maxTurns`): «entro il passo 5 crea il file del rapporto con i titoli e "In una riga: da riempire"; ogni fatto provato lo aggiungi subito». Oggi l'analista scrive il rapporto la prima volta al passo 63 (mediana) e dopo fa solo il 4 % dei passi: con un taglio secco il lavoro è perso.

**Modello di brief** (va nella skill `chat-parallela` «Aiutanti», non in un hook che blocca: ogni blocco costa ~0,5 $, rapporto 20):
1. DOMANDA: una sola, con il punto di domanda, e a quale decisione serve. Al massimo 3 sotto-domande; di più = due aiutanti.
2. GIÀ NOTO: i fatti da non rimisurare, con `file:riga`.
3. DOVE GUARDARE: file e comandi pronti (`tools/registro.py …`).
4. FERMATI QUANDO: hai la risposta con la prova; oppure al tetto di N passi; oppure a un terzo del tetto senza una pista: scrivi cosa manca e fermati.
5. CONSEGNA: percorso del rapporto, forma (righe massime), risposta alla chat in 3 righe.
Dati: in nessuno dei 58 brief trovo una regola per fermarsi (ricerca per parole: stima); 7 hanno un tetto di passi scritto in numero e 7 su 7 l'hanno rispettato (16-33 su 40; 7-17 su 30-35); nessun brief per analista Opus aveva il tetto. I 3 brief con 12 o più punti elenco: 71, 104 e 175 passi (indizio debole).

**Regola dei passi** (conto, stima): un passo meccanico nella chat costa 0,074 $ su Opus «xhigh» più ~0,03 $ nascosti (crescita riletta e riassunto più vicino); su Fable «max» 0,451 $. Un passo di cercatore 0,035 $, ma ne servono ~1,4 volte tanti (non conosce il contesto: stima). Delegare costa 2 chiamate della chat più il brief: ~0,26 $ su Opus, ~1,1 $ su Fable «max». Pareggio: ~5 passi su Opus, ~3 su Fable «max».
- Regola: prevedo 8 o più chiamate di sola ricerca o misura (5 se la chat è su Fable), il risultato sta in 40 righe, nessuna decisione a metà → cercatore. Sotto, lo faccio io.
- Oltre 270k: nessun lancio (lo dice già `handoff-check.py:298`). Fra 200k e 270k: solo cercatori corti.
- Quanto c'è da prendere: serie meccaniche da 8 in su = 26 serie, 375 chiamate, 29,97 $ in 3 giorni (17 % della chat); da 5 in su = 58 serie, 43,05 $. Delegando tutte quelle da 8: ~16 $ in meno in 3 giorni (tetto; molte serie sono prove su codice appena toccato e non si delegano).
- Filo d'inciampo, solo se la bolletta dopo 3 giorni non si muove: in `spreco-token.py tool` (esiste già, riga 713) una riga all'ottava chiamata meccanica di fila senza Write o Edit, una volta per turno.
- Conflitto da sistemare: `REGOLE.md` «Token, file e aiutanti» dice aiutanti «prima per fare meglio il lavoro… poi per il tempo» e «a Mario una riga: quanti e per cosa». Delegare la meccanica è un terzo motivo (costo e contesto pulito): la riga va aggiornata con `nuova-regola`.

**`tools/registro.py`**: una facciata con riga di comando; riusa `tools/cerca-chat.py` (`righe`, `ora`, `confini`, `fine_turno`, `pezzi`) e `tools/gemello-token.py` (`carica`, `costo`, `PREZZI`). Ordine ricavato da quello che gli aiutanti hanno riscritto (passi, aiutanti diversi; a5.py):
| Funzione e comando | Ingresso | Uscita | Riscritta in |
|---|---|---|---|
| `righe()` | percorso (di serie: la chat di ora), `aiutanti=False` | righe già lette, quelle rotte contate | tutte |
| `tempi()` · `tempi` | righe | durata dei turni, attese di Mario, ore italiane | 212 passi, 47 aiutanti |
| `allegati()` · `allegati` | righe, `tipo=None` | tipo, quante volte, caratteri (cosa torna dopo ogni riassunto) | 189, 41 |
| `blocchi()` · `blocchi` | righe | hook, motivo, turno, chiamate fatte dopo | 133, 44 |
| `aiutanti()` · `aiutanti` | cartella `subagents` | per aiutante: tipo, motore, sforzo, brief, tetto scritto, passi, F, $, passo del primo rapporto | 129, 37 |
| `strumenti()` · `strumenti` | chiamate | nome, ingresso, risultato (caratteri, errore) | 109 e 90, 41 |
| `confini()` · `confini` | righe | ora, token prima, F dopo, letti e scritti alla prima chiamata, fermo prima | 104, 33 |
| `messaggi_mario()` · `mario` | righe | solo i messaggi veri (via risultati, avvisi, notifiche, riassunti), ora italiana | 104, 34 |
| `turni()` · `turni` | righe | da un messaggio di Mario al successivo: chiamate, $, fine | 100, 43 |
| `chiamate()` · `chiamate` | righe | una per `message.id`: motore, sforzo, contesto, letti, scritti 5 minuti e 1 ora, uscita, $, strumenti, meccanica sì o no | 79 e 76, 32 |
| `costo()` · `costo --per giorno,motore,sforzo,tratto` | chiamate | $ con l'unica tabella `PREZZI` | 41, 15 |
| `serie_meccaniche()` · `serie --da 8` | chiamate | serie, chiamate, $ | (gemello: `corse_meccaniche`) |
| `bolletta()` · `bolletta --giorno` | tutto | vedi punto 4 | - |
Ogni comando stampa una tabella corta e accetta `--json`, `--da`, `--a`. Nei due file degli aiutanti una riga: «Registro delle chat: usa `python3 -I tools/registro.py`; non scrivere un lettore nuovo».

### 3. Uscita
- I file scritti a mano dentro i comandi pesano 160.755 caratteri in 34 chiamate grosse: ~54k token, 1-2 $ in 3 giorni. I rapporti riletti dalla chat: 123 letture, 197.901 caratteri; le notifiche degli aiutanti: 45, 93.834 caratteri. Non sono leve.
- La leva è il pensiero nei passi meccanici: Opus «xhigh» 967 chiamate, 71,95 $, uscita mediana 614 (a «medium» 335); Fable «max» 54 chiamate, 24,36 $, uscita mediana 2.590 (Fable «medium» 326, 0,076 $ a chiamata). Il confronto fra livelli è confuso col tipo di turno: è un indizio, non una prova.
- Subito, senza toccare la mod: quando la chat è su Fable, le misure e le letture vanno a un cercatore dalla quinta chiamata prevista; Fable pensa, decide e collauda (è già lo spirito della skill `fable-opus`).
- Dopo C1, nella mod: «scalino» dentro il turno. La prima chiamata dopo un messaggio di Mario, dopo il rapporto di un aiutante e dopo un errore resta al livello scelto; le chiamate che seguono un risultato meccanico riuscito scendono di un livello. Cambiare sforzo non rompe la memoria veloce su questi motori (22 §9).

### 4. Misura unica e bolletta
- Una fonte: `tools/registro.py` tiene `PREZZI` e `chiamate()`; `gemello-token.py` e `spreco-token.py` li importano. Oggi i contatori sono almeno 3: il gemello, `spreco-token.py` (formula sua e conta solo la chat: gli aiutanti, il 46 %, restano fuori) e gli script volanti (anche i miei a3, a6, a7 hanno copiato la tabella dei prezzi: è proprio il difetto).
- Correggere `tools/gemello-token.py:276`: togliere `e['miss'] is not None or` (rapporto 17, righe 66-79: 36 «ricostruzioni» su 42 avevano riscritto meno del 10 %).
- La bolletta del giorno (giorno italiano), una riga per leva con prima, dopo, quanti casi e verdetto:
| Leva | Numero che la prova | Prima (12-14/12) |
|---|---|---|
| Base | F dopo il riassunto; letti e scritti alla prima chiamata; caratteri di `skill_listing` | 98.997 mediana; 42,8-49,2k letti; 18.997 |
| Skill rimesse | nomi e caratteri (dal file della skill: il registro ora scrive vuoto) | `domande` + `workflow-authoring` a 10 riassunti |
| Aiutanti | per tipo: passi mediana e 90 %, $ a testa, sforzo, tetto nel brief sì o no, oltre il tetto, tagliati dalla rete, passi con lettori del registro | analista 69 e 117, 4,25 $; cercatore 13; 272 passi su 1.823 |
| Delega | serie meccaniche da 8 in su nella chat: serie, chiamate, $ | 26, 375, 29,97 $ in 3 giorni |
| Fable | chiamate meccaniche su Fable per livello e $ | «max»: 54 e 24,36 $ |
| Uscita | mediana per motore e sforzo; chiamate oltre 4.000; quota che si vede (stima) | 653; 79 = 18,82 $; 29 % |
| Freddo | ripartenze dopo 55 minuti e token riscritti | 8; 1.518.344 |
| Totale | $ per chiamata per motore, $ per turno, chat e aiutanti | Opus 0,084; Fable 0,237 |
- Regole di onestà: ogni numero dice «misurato» o «stima»; il totale si confronta con le righe `cost-state` del registro e si scrive lo scarto; una leva è «riuscita» solo se il suo numero si muove E il costo per turno non sale altrove; sotto 3 giorni o pochi casi il verdetto è «troppo presto»; sempre divisa per motore (un giorno con più Fable sembra peggiore per forza).

## Casi di prova (dato → atteso, e la controprova rossa)
- T1 elenco skill: al prossimo riassunto `skill_listing` ≤ 8.000 caratteri (era 18.997; le 16 skill dell'account pesavano 12.358). Rossa: chiedere a un cercatore di aprire `anthropic-skills:pdf`: se non la trova, quella torna «on».
- T2 buco della mod (dopo C1): skill mai vista presente a due riassunti a 4 ore di distanza → tenuta al primo, tolta al secondo con la riga «testo tolto». Rossa: skill chiamata 10 minuti prima → resta intera; con `strumenti-spento` → non si toglie niente.
- T3 `domande` snella: 10 domande vere del registro ripassate in `domande-chiare.py` → stessi esiti di prima; cuore ≤ 16k caratteri. Rossa: uno scenario di «domanda scaduta» senza aprire il file accanto: se la risposta sbaglia, il rimando nel cuore è troppo debole.
- T4 strumenti differiti: prima chiamata di una chat nuova con la mod accesa → parte fissa ~25-30k (oggi 42,8-49,2k). Rossa: con `strumenti-spento` torna a ~45k.
- T5 rete dei passi: aiutante di prova con `maxTurns: 3` e un brief da 6 passi → la chat riceve l'uscita segnata «parziale» e il file del rapporto esiste con dentro i primi fatti; nel registro l'aiutante ha 3 passi. Rossa: stessa prova senza la regola del rapporto a strati → file assente (è il lavoro perso che la regola evita). Sul passato: con rete a 100 si tagliano 3 analisti su 20 (104, 117, 175).
- T6 sforzo: stesso brief con risposta nota (per esempio «quante chiamate oltre 4.000 token») a due cercatori, «medium» e «low» → stesso numero; «low» si adotta solo con 3 giusti su 3. Rossa: brief con la trappola dei doppioni di `message.id`: se «low» ci cade, resta «medium». Nel registro `effort` dell'analista deve essere «high» in tutte le righe.
- T7 `registro.py`: su una copia ferma del registro, `costo` uguale al centesimo a `costo_chat` del gemello; 15 confini. Rossa: due righe con lo stesso `message.id` → contata una; una riga rotta → saltata e contata.
- T8 regola dei passi: sul passato, filo a 8 → al più 26 avvisi in 3 giorni. Rossa: 8 comandi di fila che sono `git`, riti del kit o prove dopo un Edit → nessun avviso.
- T9 Fable: chiamate meccaniche a «max» da 54 in 3 giorni a non più di 10 per giorno di Fable. Rossa: nei turni Fable le correzioni di Mario non salgono (metro dei rapporti 19 e 23).
- T10 bolletta: somma dei giorni = totale; chat + aiutanti = gemello entro lo 0,1 %. Rossa: cambio un prezzo in `PREZZI` → bolletta, gemello e `spreco-token.py` cambiano insieme; se uno resta fermo c'è ancora una seconda tabella.

## Idee mie (3)
1. **Mai meccanica su Fable** (punto 3): vale più di tutte le voci della base messe insieme.
2. **Rapporto a strati** (punto 2): rende sicuri `maxTurns`, i guasti e le pause; costa poche righe.
3. **Una riga nel ponte «strumenti già caricati»**: la chat ha fatto `ToolSearch` 15 volte, 8 con `ArtifactData` e 7 con `PushNotification`, che dopo il riassunto risultano ancora caricati (`loadedBeforeSummaryNames`, 6 nomi): dopo la prima volta sono probabilmente passi a vuoto. Poco (circa 1 $ in 3 giorni), ma costa 60 caratteri e zero rischio.

## Cosa NON farei
- Accorciare il ponte o togliere «doppioni» col riassunto: uguali sono solo 300 caratteri su 9.482; il riassunto rimanda già al ponte.
- Limare REGOLE, CLAUDE.md e Preferenze per i token: sono parafrasi (58 % delle parole lunghe in comune, 80 caratteri identici), valgono meno dello 0,5 % e toccano le regole 🔒.
- `maxTurns` vicino alla mediana: taglierebbe metà degli analisti prima del rapporto.
- `effort: low` ai cercatori senza T6. Un terzo lettore del registro scritto da zero. Una regola a parte «sopra 200k». Una chat nuova aperta apposta. Spegnere connettori per lo 0,1 %.
- Far scrivere i file a uno script «per risparmiare uscita»: l'uscita grossa è pensiero, non testo.

## Dubbi che restano
- Se oggi `domande` e `workflow-authoring` tornano intere: coerente coi conti, non provato (il registro scrive `content: ''` dalle 18:16). La prova gratis è al punto 1.
- Se `maxTurns` conta i passi come li conto io: lo dice T5.
- Quota di pensiero: stima a 3 caratteri per token.
- F dell'analista dopo la modifica di oggi: non misurata (ho solo il 15.213 del cercatore, tuo).
- Gli allegati `queued_command` (105, 1,85 milioni di caratteri in tutto il registro) non li ho aperti: forse le foto di Mario; il loro costo in token non è nei miei conti.

## Cosa chiedere a Mario
1. Aiutanti di sola ricerca: oggi la regola vuole una riga a ogni lancio. Con la delega diventano 5-9 al giorno. Consiglio: una riga sola a fine turno («usati 3 cercatori, 1,20 $»). Va bene?
2. Bolletta: la vuoi vedere ogni sera in una riga (in % della settimana e in $), oppure solo quando la chiedi o quando c'è un'anomalia? Consiglio: solo su richiesta e con le anomalie; il dettaglio resta in un file.

## Come rifare
`python3 -I /tmp/claude-0/s/232122482971/scratchpad/c9/giudice25/aN.py` con N da 1 a 7: a1 allegati dopo il riassunto · a2 ponte contro riassunto, skill e ToolSearch · a3 motori, uscite grosse, serie meccaniche, lanci · a4 pensiero, sforzo, posizione delle uscite grosse · a5 skill rimesse, preferenze, aiutanti, idiomi dei lettori · a6 sforzo e tetti degli aiutanti · a7 motore per sforzo per tipo di chiamata.
