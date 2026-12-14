# 28 · Il piano «I riti li fa il codice» vale fuori da qui?
Data: 14/12/2026 21:36-21:38 (ora da `TZ=Europe/Rome date`). Aiutante di ricerca, C9. Nessun commit.

**Letto**: piano `docs/lavori-in-corso/C9-ricerca-kit-intero.md:222-386` (passi interi, casi scorsi); `tools/per-il-kit.py`; `tools/scarica-kit.py`; `tools/estrai-kit.py:1-40, 205-280`; `.claude/hooks/kit-check.py:1-60`; `docs/per-il-kit/LEGGIMI.md` (titoli 1-40, testo 1-80); `docs/kit-progetto/PROPOSTE.md`, `INSTALLATO.txt`, `VERSIONE`; `docs/DA-FARE.md:16` (B12); `docs/PREFERENZE-CLAUDE.md`; `ambiente/avvio.sh`; `archivio/C9/misura/misura-progetto.py`; `pagina.json` della scratchpad; skill `pr` (righe 11-57); `REGOLE.md:68-71`; `tools/numero-scheda.py:1-30`; `.claude/progetto.json`.
**Comandi**: `python3 -I tools/scarica-kit.py --versione` → «Kit 76 · 11/12/2026 · Preferenze v43» (uscita 0, 14/12 21:4x) · `python3 -I tools/per-il-kit.py --controlla` → «TUTTO-dal-kit-76.patch da rifare … 77 file del kit cambiati» · `git diff --diff-filter=A <installazione> HEAD` sulle cartelle del kit.
**Non letto**: nessun file degli altri progetti (non si vedono da qui); `sforzo/` e `sessioni/` solo elencati; i workflow di RVC e Pronti in Tavola (li conosco solo dalla skill `pr`); il testo intero delle note 15-40.

## In una riga
Il piano regge come IDEA ovunque, ma quasi tutti i passi poggiano su file che esistono solo qui (`da-solo.py`, `gemello-token.py`, `.claude/agents/`, la mod Sforzo) e la strada verso gli altri progetti è ferma dal 12/12: oggi nessun cambio di C9 arriva a RVC, Pronti in Tavola o Strumenti.

## 1 · Passo per passo
Legenda casi: **A** app+PR+giri · **C** 3+ chat sullo stesso ramo · **S** 50 schede aperte · **O** solo Opus · **H** passaggi di consegne · **P** hook propri · **V** kit più vecchio. Livelli: 1 Preferenze · 2 ambiente · 3 kit · 4 pagina.

| Passo | Dà per scontato (di qui) | Dove si rompe fuori | Liv. | Da rimisurare altrove (campo) |
|---|---|---|---|---|
| P0 da-solo legge Mario | `da-solo.py` c'è; 128 messaggi di UNA chat | **V**: `da-solo.py` NON è nel Kit 76 (file nuovo dopo l'installazione, `git diff --diff-filter=A`): altrove non c'è niente da correggere. Il resto regge (stesso Mario) | 3 | `messaggi.spinte.da_solo`, `vai_avanti`, `con_domanda`, `fino_a_5_parole` |
| P1 lucchetto + git senza lucchetti | gare fra hook dello stesso contenitore | Regge. Ma **C**: le chat diverse stanno in contenitori diversi (ognuna ha il suo `.git/`): il lucchetto non le tocca, la loro gara è il push. Non è un difetto, è un limite da scrivere | 3 | `registro.fine_turno.secondi_di_hook_*` |
| P2a registro.py | registro della chat viva in `~/.claude/projects/` | Regge come codice; ma il registro è del contenitore: storia di mesi NON leggibile, solo la chat che gira. **O**: le colonne Fable vuote, ok. Prezzi `PREZZI` cambiano: da tenere con fonte e data | 3 | `registro.per_motore`, `ultimo_conto` |
| P2b bolletta | numeri «prima» del 12-14/12 di qui | I «prima» (98.997 base, 64 blocchi/33 turni, 54 chiamate a max) sono di QUESTA chat: altrove servono i loro «prima» | 3 | `registro.fine_turno.fermate`, `riassunti`, `chiamate_degli_aiutanti` |
| P2c limiti.py | file `~/.claude/plugins/store/sforzo_*.json` | Lo scrive la mod Sforzo **in prova solo qui** (`progetto.json › mod_in_prova`). Altrove file assente → nessuna riga. Inoltre 3 account (Max e due Pro, `PREFERENZE-CLAUDE.md:3`): percentuali di piani diversi | 2 | nessun campo: `kit.interruttori` + presenza del file |
| P3 salva-doc | niente CI sul push (qui solo `pulisci-scorte.yml`, a orario); una chat; guardie chiamate a mano | **A**: `git push origin HEAD:<ramo>` (piano :303) manda anche i commit di CODICE locali non ancora mandati → anteprima pubblicata (skill `pr:14` «ogni push del ramo che tocca l'app la pubblica») senza le prove locali. **C**: push rifiutati spesso → riga «unisci tu» a ogni salvataggio. **P**: il push parte da un hook, quindi `guardia.py` e le `difese` di `progetto.json` NON lo vedono; chiama solo 3 guardie scelte qui | 3 (interruttore per progetto) | `git.solo_documenti`, `git.unioni`, `git.di_scorta`, `github.giri_di_prove.per_mese` |
| P4 promesse | `.git/promesse-sentite.jsonl` del contenitore | **H**: chat nuova = contenitore nuovo, il registro sparisce (resta solo la copia in `docs/PROMESSE-SENTITE.md` se P3 è acceso). **C**: tre chat scrivono lo stesso `PROMESSE-SENTITE.md` → conflitti di unione | 3 | `documenti.promesse_aperte`, avvisi di `promesse.py` in `fine_turno.avvisi_per_numero_di_hook` |
| P5 kit.py domanda/risposta | numeri B dai file locali (`numero-scheda.py:3-6`); una chat | **C**: due chat scelgono lo stesso B<n> prima del push (c'è `--rinumera`, ma a mano). **S**: 52 aperte in RVC: il problema non è scriverne una, è chiuderle (P5 non le guarda) | 3 + 4 | `documenti.aspetta_mario.righe`, `eta_giorni_mediana`; pagina: `aperte.oltre_7_giorni` |
| P6 skill domande a fogli | hash `c090053b…` della skill di qui; campo `r` del ponte | **V**: altrove la skill è quella del Kit 76: l'hash non torna → «❓ Per Fable» per costruzione. Il taglio è buono ovunque | 3 | `registro.skill_richiamate.domande`, `kit.skill_byte` |
| P7 semaforo + notifiche | riga in `CLAUDE.md`; `da-solo.py` | **V**: senza `da-solo.py`. `CLAUDE.md` è del progetto e l'installatore non lo scrive mai (`estrai-kit.py:6`): la riga va messa a mano in 9 progetti. Notifiche: strumento del cloud, uguale ovunque (ipotesi) | 3 (la regola) · 1 (il «perché» per Mario) | `messaggi.spinte.hai_finito`, `messaggi.per_ora` |
| P8 tetti e riserva | `limiti.py` (mod Sforzo); una chat lunga | Senza mod → vale solo l'ora. Con un piano Pro la riserva del 10 % delle 5 ore è un altro numero (ipotesi: non misurato) | 3 | `messaggi.spinte.limiti`, `da_solo` |
| P9 passi a mano | catene e Da fare di qui | Regge; in **S** il «vale ancora?» su 44 righe vecchie di 15 giorni diventa 44 righe di rumore | 3 | `documenti.aspetta_mario.passi_a_mano`, `eta_giorni_massima` |
| P10 telefono | stile di Mario | Regge ovunque (stesso Mario). Il richiamo è in `spreco-token.py` del kit | 1 + 3 | `messaggi.caratteri_mediana` (solo quelli di Mario) |
| P11 aiutanti | `.claude/agents/` (nuovi qui, non nel Kit 76) | **V**: la cartella non esiste altrove. `maxTurns`/`effort` nelle intestazioni: campi da verificare per versione di Claude Code | 3 | `registro.chiamate_degli_aiutanti`, `strumenti.Agent` |
| P12 mai meccanica su Fable | Fable acceso | **O**: riga inutile ma innocua. Fable negli altri account: non verificato | 3 (skill) | `registro.per_motore`, `impegno` |
| P13 timer 12 min | turni di questa chat (mediana 0,6 min) | **A**: un giro di prove o una build supera 12 minuti per natura: avviso falso (ipotesi) | 3 | `registro.turni.minuti_mediana`, `oltre_10_minuti` |
| P14 ponte | sessione lunga col riassunto | Regge; in **H** non serve (chat nuova) | 3 | `registro.riassunti` |
| P15 prove 4 alla volta | 293 s di prove del kit qui | Regge; nelle app le prove pesanti sono altre (npm, browser): lì non cambia niente | 3 | `github.giri_di_prove.ultimi_minuti_mediana` |
| P16 dentro Sforzo | mod in prova solo qui, C1 | Livello sbagliato per «ogni progetto»: la mod vive per ambiente e per account; finché C1 non è pubblicata e installata negli ambienti dell'altro account, non esiste là | 2 | `kit.interruttori`, presenza del file in `~/.claude/plugins/store/` |

**Nota su tutti i passi**: ogni funzione nasce spenta in `.claude/progetto.json` (deciso 4). Quel file è del progetto, non del kit (non è in `INSTALLATO.txt`): anche se il kit arriva, in 9 progetti resta spento finché qualcuno non lo accende a mano, uno per uno.
**Nota sulle misure**: `misura-progetto.py` legge il registro solo del contenitore dove gira (`:286-288`) e i messaggi da `archivio/messaggi-mario/` (`:254`). Quindi altrove la si deve lanciare da una chat DI QUEL PROGETTO, nell'altro account; da qui non si può.

## 2 · La strada vera di un cambio verso gli altri progetti
| # | Chi | Cosa | Prova |
|---|---|---|---|
| 1 | chat di qui | cambia un file del kit, prova, commit; nota numerata in `docs/per-il-kit/LEGGIMI.md` | note 1-40, dal 12/12 09:48 UTC (`git log --reverse`) al 14/12 19:16 |
| 2 | codice (a richiesta) | `per-il-kit.py` fa la patch unica dal Kit 76 | oggi è VECCHIA: «da rifare … 77 file» |
| 3 | **Mario a mano** | collega GitHub dell'altro account a questo repo, o porta il testo alla chat del kit | `DA-FARE.md:16` B12, aperta dal 12/12 |
| 4 | chat del kit (RVC, altro account) | legge note e patch, decide, scrive esito in `PROPOSTE.md`, fa il Kit N+1 | `PROPOSTE.md`: ultimo esito 04/12, nessuna riga di Mod Claude |
| 5 | chat di ogni progetto, all'avvio | `kit-check.py` → `scarica-kit.py --versione` → «KIT NUOVO» | solo se una chat parte; la fonte è ferma a Kit 76 (comando sopra) |
| 6 | chat + **Mario** | scarica, `estrai-kit.py`; i file di `.claude/` solo con l'ok scritto di Mario (`estrai-kit.py:6`, E69); `CLAUDE.md` a mano | |
| 7 | chat | file cambiati in entrambi → «DA UNIRE», unione a mano (`--diff`, `--unito`); `VERSIONE` solo a zero da unire (`:26`) | |

**Aspettano**: 40 note, la più vecchia dal 12/12 (2 giorni e mezzo); 77 file del kit diversi dal Kit 76, 5 file nuovi in `.claude/hooks|agents`.
**Cosa succede ai cambi locali qui al prossimo kit**: non si perdono in silenzio. Un file uguale al kit viene riscritto; un file con righe nostre e NON cambiato dal kit resta («tuo»); un file cambiato da tutti e due è «DA UNIRE» (`estrai-kit.py:214-222`). La frase in testa a `LEGGIMI.md:3` («il prossimo aggiornamento le cancella») è vecchia: dal Kit 73 non è più vero.
**Dove si può perdere un cambio**: (a) nell'unione a mano di fino a 77 file «DA UNIRE», fatta da una chat che non conosce C9; (b) la chat del kit accoglie la nota «a parole» e la riscrive diversa: al giro dopo qui il file è «DA UNIRE» contro la propria versione; (c) note che restano solo qui se B12 non si chiude; (d) progetti dove nessuna chat parte (Parigi, BDS, Jona, Spa, Edilcannas: schede ferme dal 04/12 o dal 12/12, `pagina.json`) non aggiornano mai, perché `kit-check.py` gira solo all'avvio di una chat; (e) `progetto.json` e `CLAUDE.md` non viaggiano.

**Strade per renderla sicura e senza Mario**
| Strada | Come | Pro | Contro |
|---|---|---|---|
| A · cassetta pubblica | come `ambiente/avvio.sh`, che già arriva da un repo PUBBLICO (`avvio.sh:1-3`): un repo pubblico piccolo «kit-proposte» dove le chat scrivono la patch unica (senza dati di Mario); la chat del kit la legge con `scarica-kit.py --leggi`-like, senza chiave | niente connessione fra account; leggibile da tutti | serve qualcuno che possa SCRIVERE lì da questo account (un repo di questo account, collegato qui): è la «vetrina» di D1; filtro privacy obbligatorio (nota 38) |
| B · il kit nasce qui | la fonte del kit diventa un repo collegato a TUTTI e due gli account (o due fonti con la stessa chiave di lettura); `scarica-kit.py` legge `RVC_KIT_URL` (già variabile, `:21`) | un passo in meno: niente chat del kit che riscrive | cambia chi decide il kit (scelta di Mario); due account che scrivono la stessa fonte = conflitti |
| C · solo lettura incrociata | la chat del kit, all'avvio, scarica la patch di qui con una chiave di sola lettura come «Kit RVC lettura» al contrario (modulo sicuro, `scarica-kit.py:3-5`) | nessun repo nuovo; Mario la crea una volta | una chiave in più da gestire; resta il passo umano della chat del kit che accoglie; il repo di qui ha i dati di Mario |
In tutte: il codice rifà `per-il-kit.py` a ogni commit di un file del kit (oggi è a richiesta e infatti è vecchio) e la chat del kit risponde in `PROPOSTE.md`, così il giro si chiude da solo.

## 3 · Cosa manca del tutto per «ogni progetto e sessione»
1. **Più chat insieme**: il piano assume B311 «una chat sola» (piano, Domande, «Già deciso da Mario»); in RVC 31 chat tengono schede e 55 ne hanno scritte. Mancano: chi possiede `DA-FARE.md`, numeri B senza scontri, push dei documenti di 3 chat.
2. **Arretrato**: 44 aperte da 15,5 giorni (Pronti in Tavola), 52 in RVC (19 oltre 7 giorni), 10 BDS tutte oltre 7 giorni. Nessun passo chiude, accorpa o scade le schede vecchie.
3. **Progetti fermi**: tutte le regole girano dentro una chat. Dove nessuna chat parte (5 progetti senza tocchi dopo il 12/12) nessun kit si aggiorna e nessuna promessa si controlla. Manca un giro notturno fuori dalla chat (come `pulisci-scorte.yml`).
4. **Differenze fra account e piani**: 3 account (Max e due Pro). Limiti, Fable, mod installate, connessione GitHub: diversi e mai misurati per account.
5. **Il ponte fra account**: il piano lo lascia a D1 come «lavoro a parte», ma è la condizione perché P0-P16 escano da qui.
6. **Accensione per progetto**: interruttori in un file che non viaggia; nessun passo dice chi li accende altrove e con quale prova.
7. **Progetti con app**: niente su anteprima, PR, ramo-copia `versione-vNN`, minuti. P3 e P13 li toccano senza dirlo.
8. **Misura fuori da qui**: nessun passo prevede di lanciare `misura-progetto.py` in RVC o Pronti in Tavola prima di accendere; tutti i «prima/dopo» sono di una chat.

## 4 · Cinque cose che valgono ovunque senza cambi
1. **Principio (deciso 2-3)**: un rito senza giudizio lo fa il codice dentro un passo che c'è già; niente blocchi nuovi, avviso una volta al turno dopo. Non dipende da file, app o account.
2. **P1 lucchetto + `GIT_OPTIONAL_LOCKS=0`**: è Linux e git, uguale in ogni contenitore; se `stato.py` manca vale il codice di oggi.
3. **Interruttore spento di serie (deciso 4)**: è proprio ciò che rende sicuro portare il kit nei progetti con app; manca solo chi lo accende (sez. 3, punto 6).
4. **P10 e deciso 9** (risposte da telefono, punti e non dollari): parlano di Mario, non del progetto; sono anche candidati per le Preferenze (livello 1).
5. **P15 e P2a come facciata unica**: prove in parallelo e una sola tabella dei prezzi non assumono nulla del progetto; P2a degrada bene (registro vuoto → tabella vuota).

## Dubbi rimasti
- Non so se i workflow di RVC partono sul push del ramo comune: lo dice la skill `pr:14` per l'anteprima, non l'ho visto nei loro file.
- Fable e `maxTurns` negli altri account: non verificati.
- `pagina.json` mostra schede di Mod Claude: la nota 4 («pagina su un altro account, 404») forse non vale più; non controllato.
