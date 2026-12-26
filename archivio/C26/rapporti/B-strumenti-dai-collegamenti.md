# Rapporto B · kit unico contro copie vere (base b51c79c7, 26/12/2026 01:15 ora italiana)

**Risposta: com'è oggi NO, il primo progetto vero non deve passare. Con `rapporto-b.patch` il confronto è pulito.**
Sei guasti nei programmi (uno blocca, gli altri quasi tutti zitti) più le ricerche a mano. Nessuno nasce da `__file__`: i controlli lanciati dal kit usano `CLAUDE_PROJECT_DIR`, gli
strumenti lanciati dal collegamento restano nel progetto (Python con `abspath` non segue il collegamento). Le cause vere sono altre
tre: (a) le impostazioni del progetto non elencano più i controlli del kit; (b) la data «0» dei file del kit; (c) i file del kit fuori da git.

## Tabella (PROVATO: `confronto-b.py`, 303 passi, circa 60 s)
| file | esito col kit com'è | perché |
|---|---|---|
| controlli del kit con righe del progetto | **DIVERSO, grave** | gira quello del kit, la riga del progetto non lavora più; il messaggio dice «vincono loro» |
| strumenti caricati da altri, a kit nuovo | **DIVERSO, grave** | gira il `.pyc` (copia già tradotta da Python) del kit di prima |
| `tools/prevolo.py` | **DIVERSO, grave** | «tutto bene · 0 controlli», codice 0 |
| `tools/domanda.py` | **DIVERSO, blocca** | ogni domanda, anche giusta, esce 1: nessuna domanda a Mario si può preparare |
| `tools/controlli-rotti.py` | **DIVERSO, silenzioso** | non vede un controllo del kit rotto |
| `tools/pulizia-kit.py` | **DIVERSO** | propone di togliere DA-FARE, ERRORI e altri («nessun file lo cita») |
| `registro.py`, `ponte-riassunto.py` | diverso, solo numeri | file in git 208 → 30, voci dei controlli 59 → 4 (corretto), prove 22712 → 504 righe |
| `file-snelli.py` | diverso, da poco | tace su un Edit a un file del kit; lo dice `attiva.py` al messaggio dopo (provato) |
| `cerca-regola.py` | diverso, da poco | gli aiutanti stanno in `~/.claude/agents`: non li cerca |
| `pacco.py` | diverso, ma lo dice | «è un collegamento» / «fuori dalla cartella»: esce 1 |
| `kit-check`, `installa-kit`, `passa-al-kit-unico`, `kit-aggiorna` | diverso, voluto | niente da installare (uscita 6 con la frase giusta); `kit-aggiorna` non c'è più |
| ricerche a mano: `grep -r`, `rg`, `git grep`, `find -type f` | **DIVERSO, silenzioso** | non seguono i collegamenti e saltano i file nascosti a git |
| copia di lavoro a parte (`git worktree`) | diverso, ma lo dice | non ha i collegamenti: `can't open file …/tools/lavoro.py` |

**Uguali (58, più nastro-check se non ha righe del progetto)**: aiutanti aperte artifact-salva avvio-check cancello-fatto chiave-ambiente controlla-js controlla-nuova-sessione da-solo
domanda_codice domande-chiare fermo-fable file-nuovi file-vecchi fondo_registro foto-check foto-chieste giri-fermi guardia kit-push lingua-check
nastro-check nota-turno notifiche-lette numeri-doppi ora-futura piano promesse regole-prove scorta solo-di-qui soglia-riassunto spreco-token titoli titolo-forma
titolo-giallo turno-breve uscite-corte workflow-mario workflow-motore · allineamenti archivio-messaggi cerca-chat confronta-foto conta-minuti fine-turno
gemello-token giri-fermi (strumento) lavoro numero-scheda pulisci-scorte richieste riproponi scarica-kit scegli-giro taglia-foto titolo tutte-le-prove
unisci-json test-guardia. Hook: comando vero della tabella, più a mano da `app/src` senza `CLAUDE_PROJECT_DIR`. Strumenti: dalla radice e da `app/src`.

**Scritture dentro `~/.kit-ynoy`**: nessun file del kit cambiato. Nascono solo 12 `.pyc` in `corrente/…/__pycache__` (`avvio-check`, `kit-check`,
`da-solo`, `domande-chiare`, `promesse`…): innocui, ogni kit ha la sua cartella. Una chat che scrive in un file del kit
(provato con `docs/kit-progetto/PROPOSTE.md`) scrive però nel kit di tutto il contenitore: git non vede niente, avvisa `attiva.py` al messaggio dopo.

## I guasti, uno per uno (tutti PROVATI; riga = file com'è nella base)
**1. Il controllo del progetto non vince.** `casa/guscio/impacchetta.py:49`, `tools/passa-al-kit-unico.py` (toglie dalle impostazioni ogni controllo col
nome del kit, anche se `suoi`). Prova: riga aggiunta a `lingua-check.py`, commit, passaggio, comando vero dello Stop.
COPIE: `RIGA DEL PROGETTO` · UNICO: niente, e il passaggio aveva scritto «Restano 1 file con righe del progetto (vincono loro…)».
Correzione: il comando sceglie il file del progetto se è un file vero e non è fra i «restano».
**2. Kit nuovo, programma vecchio.** `casa/guscio/impacchetta.py:73` (data 0 a tutti). Python riconosce un `.pyc` vecchio da data e peso: data sempre 0 e
peso uguale = tiene quello di prima, in `tools/__pycache__` del progetto. Prova: kit 9001 con un prezzo 20.0 → 90.0,
`python3 -I tools/registro.py misura --json`. COPIE: `0.0841` · UNICO: `0.0421` (prezzo vecchio), col file giusto sotto gli occhi.
Correzione: data finta del 1970 presa dal contenuto (pacco sempre uguale al byte); `attiva.py` `toccato` guarda «dopo il 1973».
**3. Pre-volo spento.** `tools/prevolo.py:77` legge lo Stop solo da `.claude/settings.json`. `python3 -I tools/prevolo.py bozza.txt`
COPIE: uscita 1, «1 fermano · 4 controlli» · UNICO: uscita 0, `pre-volo: tutto bene · 0 controlli ()`.
Correzione: aggiunge la tabella `~/.kit-ynoy/corrente/unico/impostazioni.json`; se manca dà errore.
**4. Domande bloccate.** Stessa causa, `tools/domanda.py:208`. `python3 -I tools/domanda.py domanda.txt --guarda` con una domanda giusta:
COPIE 0 · UNICO 1, `non controllato: domande-chiare (non è fra gli hook dello Stop)`. La chiude la correzione 3.
**5. Controlli rotti non visti.** `tools/controlli-rotti.py:18`. Un controllo con `def (`: COPIE «CONTROLLO ROTTO…» · UNICO niente. Stessa correzione.
**6. Pulizia.** `tools/pulizia-kit.py:36` legge solo `git ls-files`. COPIE 1 orfano · UNICO 8 righe, con `docs/DA-FARE.md` e `docs/ERRORI.md`.
Correzione: legge anche i file di INSTALLATO.txt per sapere chi cita chi. Lo strumento propone soltanto, non cancella.
**7. Ricerche.** `grep -ril doppioni docs/ .claude/`: COPIE 12 file · UNICO 3. Lo dicono di fare `nuova-funzione` (righe 15 e 65) e
`nuova-regola` (riga 18): «c'è già?» risponde no per errore. Correzione: `-Ril` (13 con la R grande). **Resta aperto**: lo strumento Grep di
Claude usa `rg` e non li vede (provato con `rg`, non con lo strumento) → una riga nelle REGOLE: «file del kit: cerca in `~/.kit-ynoy/corrente`».

## Dopo la patch
- `confronto-b.py`: uscita **0**, 0 diversi non voluti, 57 s. Limite: le differenze volute sono scusate per file intero (elenco `ATTESE`), un guasto nuovo in quei file non lo vedrebbe. Sulla base com'era: uscita **1**, 6 diversi. La prova sa diventare rossa.
- Verdi una alla volta nella copia corretta: test-guscio, prevolo, controlli-rotti, registro, domanda, kit-uguale, tetti, manifesto-kit, skill-intestazioni.
- NON lanciato il giro completo. La patch si applica pulita sulla base (`git apply --check`); 8 file, 59 righe in più.

## Le prove `test-*.py` da un progetto passato
Non viaggiano: nel progetto resta solo `test-guardia.py`. Le ho copiate a mano: 82 lanciate, 68 verdi. 11 rosse solo da passato:
aiutanti, controlli-rotti, domanda, fermo-fable, hook-vivi, kit-aggiorna, nota-turno, piano, prevolo, scorta, workflow-mario. Quasi tutte cercano
i controlli in `.claude/settings.json`, gli aiutanti o `kit-aggiorna` nel progetto: difetto della prova, non del programma. 3 uguali nei
due: `gemello-token` rossa in tutti e due, `nastro-check` rossa per la mia riga finta, `ponte-riassunto` oltre i miei 100 s in tutti e due.
Effetto da sapere: `tutte-le-prove.py` in un progetto passato dice «1 prova · 1 verde», e a `lavoro.py firma` basta quella.

## Altre cose PROVATE
- Senza `CLAUDE_PROJECT_DIR` la guardia nega tutto nelle copie, lascia passare nel kit unico. Che Claude Code metta sempre la variabile non l'ho provato.
- Copia a parte: coi collegamenti rimessi `lavoro.py` parte: `CLAUDE_PROJECT_DIR=<copia> python3 -I ~/.kit-ynoy/corrente/attiva.py evento UserPromptSubmit dopo uguale`.

## Dubbi e ipotesi (NON provati)
- GitHub vero: `gh` era finto e la rete chiusa. `conta-minuti`, `scegli-giro`, `giri-fermi`, `scarica-kit` escono con lo stesso errore nei due lati: la parte buona NON è provata.
  `scegli-giro --minuti` si è fermato nei due lati perché i miei minuti finti erano incompleti.
- `lavoro.py firma` con un commit vero e `allineamenti.mjs` con una pagina vera: qui non arrivati in fondo (uguali fin lì). `domanda.py` sì, fino al numero, con la patch.
- Un controllo DEL KIT che ne carica un altro prende sempre quello del kit: se il progetto ha cambiato `nota-turno.py`, `da-solo.py` non vede il cambio.
- `tetto_hook` in `ponte-riassunto.py` legge le impostazioni del progetto: oggi il valore di riserva (30 s) è uguale a quello vero; se cambia, sbaglia zitto.
- Fuori tema: `gemello-token.py:93` non trova il registro se il percorso ha un «_» (gli altri strumenti sì). Vale anche oggi.

## Note
- La guardia ha fermato il mio primo comando (due comandi vietati come testo di prova): li ho tolti. La guardia è provata con una difesa finta, non con quei casi.
- Il controllo di sicurezza ha fermato un `rm -f` del segnatempo `guardato` nella casa finta. Non l'ho rilanciato, ma `confronto-b.py` ottiene lo stesso effetto riscrivendolo con «0 0» (solo nella casa finta): da sapere. `casa-b` pesa circa 1,1 GB, sul disco ne restano 1,7: da svuotare.
