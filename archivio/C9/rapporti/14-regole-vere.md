# C9 · 14 · Ogni frase delle regole dice il vero?

Studio del 14/12 (analista, Opus), sul ramo a `f6b1f54`. Nessun file del progetto toccato (`git status` pulito), niente commit, nessun hook lanciato.
Letti: `CLAUDE.md`, `REGOLE.md`, `PREFERENZE-CHAT.txt`, `docs/PREFERENZE-CLAUDE.md`, le 12 skill (le parti citate dalle regole), i 2 aiutanti, `settings.json`, `progetto.json`, `riassunto.json`, i testi degli hook (cercati con uno script), i messaggi di Mario dal 12/12 al 14/12 (anche quelli rimasti nella scorta).
Qui solo cose nuove: i 13 conflitti di `archivio/C9/rapporti/01-conflitti.md` non li ripeto.

## In breve (dal più grave)

| # | Dove | Cosa dice | Cosa è vero | Classe |
|---|---|---|---|---|
| 1 | `REGOLE.md` (tutto) | tetto ~7.160 token (`kit-check.py:27`) | dopo `dec875f` è a **7.221**: al prossimo avvio «ATTENZIONE kit», e la chat si ferma (`REGOLE:65`) | ✅ patch 01 |
| 2 | `REGOLE.md:65`, `:69`; `pr:46` | pulizia delle scorte «ogni notte su GitHub» | su `main` non c'è nessun workflow: **0 giri, mai** | ✅ testo (patch 07) + ⚖️ rimedio |
| 3 | registro `docs/MESSAGGI-MARIO.md` nel ramo | «arriva nel ramo unendo la scorta» | è fermo al 13/12 16:05. Le parole di Mario del 14/12 (regola Aiutanti, questo lavoro) stanno solo nella scorta | ⚖️ |
| 4 | `REGOLE.md:46` | «il registro `MESSAGGI-MARIO*.md` resta la copia intera» | il registro tiene gli ultimi 40; la copia intera è `archivio/messaggi-mario/` | ✅ patch 01 |
| 5 | `REGOLE.md:58` | «Mai `add_repo` di un altro repo» | la guardia lo permette in lettura col sì di Mario (`guardia.py:404`), la skill lo spiega | ✅ patch 01 |
| 6 | `.claude/riassunto.json` › `nota` | «quiz di memoria uno al giorno» | `tools/quiz-riassunto.py` non c'è: il quiz non parte mai | ✅ patch 06 |
| 7 | `ricerca-aggiornata:11`, `:27` | «Context7: gratis» | oggi risponde «Monthly quota exceeded»; la skill non dice cosa fare | ✅ patch 05 |
| 8 | `.claude/agents/analista.md` | «mai commit», «mai `send_message`» | carica anche CLAUDE.md e REGOLE, che gli dicono il contrario | ✅ patch 04 |
| 9 | `cercatore.md` + `aiutanti.py` | ricerca sui siti con Sonnet | Mario ne dubitava (13/12) e il 14/12 ha messo la qualità prima | ⚖️ |
| 10 | `pr/SKILL.md:46` | pulizia «ogni notte e all'avvio» | all'avvio no (`avvio-check.py:702`) | ✅ patch 02 |
| 11 | `chat-parallela:45` | «(E13, E15)» | sono numeri di Mod Claude dentro una skill del kit: in RVC E13 è un'altra cosa | ✅ patch 03 |
| 12 | `docs/ACCOUNT.md:3` | chiavi «nelle impostazioni dell'ambiente» | contro `REGOLE:47` («mai variabili d'ambiente»): stesso caso di C9-1-6, ma in un posto in più | ✅ patch 08 |
| 13 | `REGOLE.md:35` | chiedo «cose rischiose sui dati veri» | le Preferenze dicono di più: «cose rischiose» e, per le 🛑, «cose irreversibili» | ⚖️ |
| 14 | il brief di questo lavoro | tetto di REGOLE «~6.740» | il tetto vero è 7.160 (`kit-check.py:27`). 6.740 è scritto ancora in `nuova-regola:35` (già in C9-1-8) | info |

Patch in `/tmp/claude-0/s/232122482971/scratchpad/c9/regole/`. `git apply --check` dà ok per ognuna e per tutte insieme. Lo script che le rifà è `fai.py`.

## I problemi, uno per uno

### 1 · REGOLE.md è sopra il tetto da oggi alle 14:07 (✅)
- **Prova.** `kit-check.py:153` fa `round(caratteri / 2,1) > 7160`. REGOLE.md ha 15.165 caratteri, quindi 7.221 token. Il commit `dec875f` (regola Aiutanti) l'ha fatto crescere, prima stava a margine zero (C9-1-8).
- Nel registro della chat non c'è ancora l'avviso, perché da allora la chat non è ripartita. Al prossimo avvio o ripresa partirà «ATTENZIONE kit: …REGOLE.md ha ~7221 token stimati (tetto 7160)». E `REGOLE:65` dice «ATTENZIONE → mi fermo e avviso Mario».
- **Correzione (patch 01).** Si tolgono solo doppioni e sigle già presenti nelle skill, più due frasi rese vere (n. 4 e 5). Il risultato è **7.131 token** (29 di margine).
  - `:18`: via «(«A cosa serve», poi passi numerati)». È già in `:23` e nella skill `domande` «Passi a mano».
  - `:21`, `:23`, `:36`: via «E255, E393;», «(E314)», «(C572)», «(Mario 04/12)». Restano in `domande` e `foto`.
  - `:30` → `:42`: «la provo come la usa una persona vera (azione → risultato…)» passa nella definizione di «Fatto davvero». Era detto due volte.
  - `:54`: via «all'handoff un controllo è falso». È già in `:64`.
  - «mai aggirare la guardia» passa in `:57` (Divieti): «se non so come, mi fermo: mai aggirarla».
  - Nessuna riga 🔒 toccata. Nessuna parola di una regola tolta (rispetta E236 di `nuova-regola:37`).

### 2 · La pulizia notturna e l'archivio dei messaggi non girano mai (✅ testo, ⚖️ rimedio)
- **Prova.**
  - `gh api …/actions/workflows` → `total_count` 0; `…/actions/runs` → 0.
  - `git ls-tree -r origin/main` dà 8 file e nessuna `.github/`.
  - Il ramo predefinito è `main` (`git ls-remote --symref`).
  - La guida di GitHub (docs.github.com, «Events that trigger workflows › schedule», letta il 14/12/2026) dice: «This event will only trigger a workflow run if the workflow file exists on the default branch».
  - `pulisci-scorte.yml` esiste solo sul ramo di lavoro. Quindi «ogni notte» qui non è mai successo: niente pulizia delle scorte (`REGOLE:65`, `:69`, `pr:46`) e niente archivio notturno dei messaggi (passo «Messaggi di Mario… → archivio»).
- **Testo (patch 07, ✅).** Una riga in CLAUDE.md che lo dice. Lo spazio si prende togliendo i due rimandi rotti (`tools/fai-kit.py`, `.claude/rules/`, già C9-1-9). CLAUDE.md passa da 973 a 989 token.
- **Rimedio (⚖️).**
  - a) Mettere `.github/workflows/pulisci-scorte.yml` su `main`. Prezzo: tocca il negozio, serve il sì di Mario; ~1 minuto di GitHub al giorno (stima del file).
  - b) Oppure togliere «ogni notte» dalla pratica di questo progetto e fare la pulizia a mano quando serve. Prezzo: le scorte si accumulano. Oggi ce ne sono 2.

### 3 · Le parole di Mario del 14/12 non sono nel ramo (⚖️)
- **Prova.**
  - Nel ramo, `docs/MESSAGGI-MARIO.md` e `archivio/messaggi-mario/2026-12.md` hanno l'ultimo commit `a276481`, del 13/12 16:05. L'ultima voce è «hai finito tutto?».
  - Nella scorta (`origin/scorta-principale-20261212-01Rwcxc48Y5h/…`) ci sono 15 messaggi in più, fino al 14/12 15:05. Fra questi la regola Aiutanti e «verifica tutto claude.md preferenze».
- **Causa (ipotesi, non provata con un esperimento).** Senza consegne (B9) la scorta della chat si unisce solo all'avvio. Il ponte del riassunto la segnala solo a una chat erede (`ponte-riassunto.py:822-845`). Il giro notturno non c'è (n. 2).
- **Effetto.** Leggono il registro del ramo, quindi vecchio di un giorno:
  - `domande` «Domande scadute» (prova 1: «risposta già data … registro»);
  - le consegne;
  - chi cerca le parole di Mario con `git grep`.
- **Rimedio (⚖️).** Il ponte del riassunto (`dopo`) chiede «unisci la tua scorta» quando ha messaggi di Mario non nel ramo. Prezzo: un merge in più a ogni riassunto, ~10 al giorno (stima).

### 4 · «copia intera» (✅, in patch 01)
- `REGOLE:46` dice «il registro `docs/MESSAGGI-MARIO*.md` resta la copia intera».
- È falso: `scorta.py:41` ha `REGISTRO_MAX = 40` e la testata dice «ultimi 40». La copia senza tetto è `archivio/messaggi-mario/` (`scorta.py:61-64`).
- Nuovo testo: «(copia intera: `archivio/messaggi-mario/`)».

### 5 · `add_repo`: «mai» contro «sì in lettura» (✅, in patch 01)
- `REGOLE:58` dice «Mai `add_repo` di un altro repo».
- Invece `guardia.py:404-407` risponde «ask» in lettura e «deny» solo con `push`. `chat-parallela` «Ponte tra progetti» lo usa con l'ok scritto di Mario.
- Nuovo testo: «Mai `add_repo` di un altro repo, salvo il ponte in lettura chiesto da Mario (→ skill `chat-parallela`): spegne gli hook, guardia compresa.»
- Che un secondo repo spenga gli hook (RVC E28) qui non l'ho provato.

### 6 · Il quiz della Compattazione non esiste (✅)
- `riassunto.json` › `nota` promette «quiz di memoria uno al giorno per catena (se la memoria cala si torna alle consegne)».
- `tools/quiz-riassunto.py` non c'è. `ponte-riassunto.py:410` allora tace e non chiede il quiz. Quindi la difesa della memoria che Mario voleva «monitorata» (10/12, citato in `ponte-riassunto.py:545`) oggi non c'è.
- La nota per il kit esiste (LEGGIMI punti 3 e 7), ma il file delle regole dice ancora il contrario.
- Patch 06 aggiunge nella nota «SPENTO finché manca…». Il JSON resta valido (provato con `json.load`).

### 7 · Context7 senza quota (✅)
- Oggi `resolve-library-id` risponde «Monthly quota exceeded. Create a free API key…». Era già senza quota per il rapporto 01.
- La skill `ricerca-aggiornata` dice «Context7: gratis» e al passo 1 non dà nessuna strada se non risponde.
- Patch 05 dice di passare a Parallel Search sulla guida ufficiale (come ho fatto qui, con code.claude.com e docs.github.com) e corregge la riga del costo.
- La chiave gratuita è ⚖️: un account in più per Mario.

### 8 · L'analista riceve regole che non sono per lui (✅)
- Secondo la guida (code.claude.com «sub-agents», letta il 14/12), un aiutante senza `omitClaudeMd` carica i CLAUDE.md. Il cercatore lo esclude, l'analista no.
- Così l'analista riceve `REGOLE:77` («commit e push dopo ogni pezzo»), `:19` («Ho capito»), `:51` («Aspettano te»), `:38` (`send_message`). Il suo file dice «mai commit», «mai `send_message` a `@parent`». L'ho visto io stesso in questo lavoro: tre ordini opposti nello stesso contesto.
- Patch 04 aggiunge una frase: per lui valgono il suo file e il brief.
- L'alternativa ⚖️ è `omitClaudeMd: true`. Prezzo: perde anche «prova o non è successo», che il suo file ripete solo in parte.

### 9 · Sonnet per la ricerca sui siti (⚖️)
- **Parole di Mario.**
  - 13/12 09:39: «anche la ricerca con sonnet secondo me non sarà ottimale per niente da Fable a sonnet fa' ridere».
  - 14/12 07:57: «valutare bene anche sonnet … solo pro … pensiero non compromesso».
  - 14/12 15:05: «priorità a migliorare il lavoro non solo a velocità».
- **Regole.** `cercatore.md` (Sonnet) dice «cercare in file, registri e **siti**, leggere pagine». Il motivo di `aiutanti.py` parla solo di costo («un terzo della spesa»). `ERRORI.md:47` (E15) dice «ricerca su Sonnet».
- **Rimedio.** Al cercatore il lavoro meccanico nel repo e le misure. Le ricerche sul web, dove bisogna scegliere e pesare le fonti, all'analista. Nel motivo di `aiutanti.py`, «per un lavoro di giudizio: `analista`» va prima del costo.
- **Prezzo:** ricerche più care (quanto, da misurare col metro di E13: non lo stimo a memoria).

### 10-12 · Rimandi da allineare (✅)
- `pr/SKILL.md:46` dice «ogni notte **e all'avvio** con `--unite`». Ma `avvio-check.py:702` dice: «niente pulizia delle scorte all'avvio (dal contenitore GitHub la rifiuta)». Patch 02.
- `chat-parallela:45` cita «(E13, E15)». Sono righe di `docs/ERRORI.md:45,47` di Mod Claude, ma la skill va in 7 progetti. Patch 03: «(Mod Claude E13, E15)».
- `docs/ACCOUNT.md:3` dice che le chiavi «stanno nelle impostazioni dell'ambiente». È contro `REGOLE:47`. Patch 08.

### 13 · Cosa chiedere a Mario: le regole dicono meno delle Preferenze (⚖️)
- `PREFERENZE:10` dice «cose rischiose»; `:11` mette fra le 🛑 «cose irreversibili». `REGOLE:35` dice solo «cose rischiose sui dati veri».
- Correzione: «cose rischiose o irreversibili». Prezzo: qualche domanda in più. In questo progetto il caso vero (unire su `main`) è già coperto da CLAUDE.md.

## Controllato e vero (con la prova)
- **Le Preferenze arrivano alla chat.** Nel registro c'è `<user_preferences>` 52 volte, col testo di `PREFERENZE-CHAT.txt` v43 parola per parola. Agli aiutanti non arrivano: io non le ho.
- **Tetti.** PREFERENZE-CHAT.txt: 2.506 caratteri su 2.520. CLAUDE.md: 973 token su 1.000.
- **`docs/PREFERENZE-CLAUDE.md`.** È diverso da PREFERENZE-CHAT, ma è la fonte del kit e dice di incollare l'altro file: non è un errore.
- **Sessioni.** `get_session` dà `lineage.limit` 8 (`REGOLE:62`) e `autocompact_state.threshold` 300000 (il «~300k» di `riassunto.json`).
- **Strumenti citati.**
  - `claude plugin validate` e `test` esistono (CLI 2.1.346). Esiste anche `~/.claude/dev-mods/`.
  - `omitClaudeMd` è un campo vero degli aiutanti (code.claude.com, 14/12).
  - `create_file` di Drive accetta `sha256:<hash>:<percorso>` (schema dello strumento).
- **Divieti di `REGOLE:57`.** Ci sono tutti in `permissions.deny` (44 voci) e in `guardia.py:31-35`, `:164-169`.
- **Hook.** Tutti i file degli hook sono agganciati in `settings.json`, tranne `fable_segno.py`, che è un modulo importato da `fermo-fable.py:19`. Nessun aggancio punta a un file che manca.
- **Rimandi alle skill.** Ogni sezione citata da REGOLE esiste: «File su Drive», «Come la scrivo», «Passi a mano», «Controlli 🔎», «Domande scadute», «0. Aspetta Mario», «Quando mi fermo», «Carico», «Altri rami», «Aiutanti», «Avvio della sessione nuova», «Senza Claude», «Mai fuori», le «8 fasi».
- **Regola Aiutanti nuova.** È uguale in REGOLE:84, `chat-parallela:45` e STORIA-REGOLE, e fedele alle parole di Mario del 14/12 15:03 e 15:05. Nessun testo dice ancora «solo per guadagnare tempo».
- **`turno-breve.py`.** Chiede `sleep 60` in sottofondo, che è permesso (vietato è solo in primo piano). `ScheduleWakeup` è vietato, ma nessuna regola lo usa.

## Cose che restano un dubbio
- I numeri RVC citati in REGOLE (E255, E393, E314, C572, B48, C544, C450, C469, C474) qui non si possono controllare: la loro storia sta in RVC.
- Le parole di Mario in questo repo partono dal 12/12. Le regole più vecchie le ho controllate solo con le citazioni scritte nelle skill.
- `docs/CHI-FA-COSA.md` «## Catene» dice «Principale · Numero 1 · Sessione —». Ma la chat vera è `01Rwcxc48Y5h` «r15», con `lineage.depth` 1. Sono dati vecchi, non una regola: lo segnalo e non preparo una patch.
- Le icone in `consegne:23` comprendono «Magic Cross 🃏», che CLAUDE.md non elenca fra gli altri progetti: non so quale delle due liste sia giusta.

## Una nota su di me
Per rifare le patch ho usato una volta `rm -f` sui miei file `0*.patch` nello scratchpad, poi rifatti subito dallo script. Il mio file vieta i comandi che cancellano: era fuori dal progetto, ma lo dico lo stesso.
