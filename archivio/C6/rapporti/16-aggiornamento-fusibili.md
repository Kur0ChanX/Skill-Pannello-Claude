# 16 · Aggiornamento del kit e fusibili: kit a metà, fonte guasta, hook impazzito

Stesura 13/12. Solo studio: nessun file del repo toccato, tranne questo. Niente rete vera: fonte finta su disco.

**Come rifare le prove.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/16-aggiornamento-fusibili; python3 -I $S/prove.py` (copie di `estrai-kit.py`, `scarica-kit.py`, `unisci-json.py` e degli hook in `$S/copie` e `$S/hooks`; progetti finti `$S/prog-*`). Le sigle A1…D3 e C sono i casi di quello script.

**In una riga.** Il kit protegge bene le righe del progetto (impronte, «DA UNIRE», VERSIONE per ultima), ma non sa accorgersi di un pacchetto arrivato a metà, e gli hook non hanno un fusibile: un file mancante blocca per sempre, una guardia rotta si spegne zitta.

## 1. Cosa c'è oggi (misurato)

| Domanda | Oggi | Prova |
|---|---|---|
| Scrittura atomica (file temporaneo + rename) | No: `open(p, "w")` diretto | `estrai-kit.py:314`, `scarica-kit.py:119` |
| Impronta del pacchetto scaricato | No. `IMPRONTE.txt` sta dentro il pacchetto stesso: serve a non toccare le righe del progetto, non a dire «è arrivato tutto» | `estrai-kit.py:185-190`; A1 |
| Ritorno alla versione di prima | Solo `<file>.prima-del-kit` dei file riscritti, e solo la prima volta; i file nuovi non hanno traccia | `estrai-kit.py:307-316` |
| Fonte ammessa | Un indirizzo fisso, ma `RVC_KIT_URL` lo cambia e la chiave vecchia parte verso quell'indirizzo | `scarica-kit.py:20,35` |
| Percorsi «../» | Rifiutati (`sicuro()`); `.git/…` invece passa | `estrai-kit.py:105-108`; A4 |
| Hook che blocca in eccezione | Quasi mai: eccezione = uscita 1 o 0 = passa. Blocca solo l'uscita 2 | elenco di `settings.json`; C |
| Tetto «dopo N blocchi uguali passa» | Non c'è. Gli Stop hook hanno solo `stop_hook_active` (un giro solo), che vale se il file gira | `grep stop_hook_active .claude/hooks/*.py` |
| Modo scritto per spegnere UN hook | Non c'è (cercato «spegn», «hook guasto», «fusibil» in `.claude/`, `docs/kit-progetto/`, `tools/`) | grep, zero righe |
| Kit vecchio | `kit-check.py` a ogni avvio e ripresa: 1 processo + 1 richiesta, senza memoria fra un avvio e l'altro | `kit-check.py:78-98` |

## 2. Trovate

**16-1 · difetto · un hook che manca blocca per sempre (Stop: giro infinito).**
PROVA: C «Stop con cancello-fatto.py mancante e stop_hook_active=true: uscita=2». `python3` esce con 2 quando non riesce ad aprire il file, e 2 per Claude Code vuol dire «blocca». I comandi senza `|| true` in `settings.json` sono CONTA_SENZA su CONTA_TUTTI (CONTA_STOP sono Stop).
Causa: il comando è `python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/x.py"`; se `x.py` non c'è (kit a metà, merge che toglie il file ma non la voce: vedi 16-6 D3) il fusibile `stop_hook_active` non può scattare perché sta dentro il file che manca. Su Stop la chat riparte a ogni fine turno e brucia token; su PreToolUse `Bash` ferma ogni comando, anche quello che ripara. Il giro infinito dal vivo non l'ho provato: è un'ipotesi, l'uscita 2 è misurata.
Rimedio: nei comandi senza `|| true`, davanti: `f="$CLAUDE_PROJECT_DIR/.claude/hooks/x.py"; [ -f "$f" ] || exit 1; python3 -I "$f"` (uscita 1 = non blocca, e Mario vede l'errore). Prova in `test-hook-vivi.py`: dato un progetto finto senza quel file → atteso uscita 1, mai 2.
Valore 5 · costo 2 · rischio 1.

**16-2 · difetto · un pacchetto arrivato a metà si installa e si dichiara finito.**
PROVA: A2 (parte 2 = pagina HTML) e A3 (parte 2 tagliata fra un file e l'altro): uscita 0, «Scritto per ultimo: VERSIONE», ma `tools/b.py` e `tools/c.py` (A2) o `tools/c.py` (A3) non ci sono. Da lì `kit-check.py` dice che il kit è a posto.
Causa: `leggi_file` (`estrai-kit.py:72-102`) pretende solo «almeno un file in tutto»; non c'è un conto dei file né un'impronta delle parti. `scarica-kit.py:119-120` scrive qualunque risposta 200.
Rimedio: subito, in `leggi_file`: una parte con zero file → `ValueError` («FERMO… Non ho scritto niente», uscita 2). Poi, alla fonte (`fai-pacchetto.py` su RVC): in testa alla parte 1 una riga «FILE n · impronta di ogni parte»; `estrai-kit.py` la confronta e si ferma se non torna. Dato A2 e A3 → atteso uscita 2 e VERSIONE ferma al Kit 75.
Valore 5 · costo 2 (1 qui, 1 alla fonte) · rischio 1.

**16-3 · difetto · la guardia rotta o mancante si spegne in silenzio, anche dal vivo.**
PROVA: C «guardia troncata a metà: uscita=0 · nessun blocco», «guardia mancante: uscita=0 · nessun blocco» con il comando vero (`… guardia.py 2>/dev/null || true`); intera: DENY. Restano attivi i 44 `permissions.deny`.
Causa: `2>/dev/null || true` inghiotte tutto. `test-hook-vivi.py` lo vede solo quando qualcuno lancia le prove, non nella chat che ha appena scritto il file a metà (`estrai-kit.py:314` non è atomico).
Rimedio: in `kit-check.py` una funzione `hook_rotti(base)`: per ogni comando di `settings.json` il file c'è e `compile()` riesce; sennò «ATTENZIONE hook rotto: <nome>» (resta anche al riavvio, come gli altri ATTENZIONE). Zero token quando va bene. Dato una guardia troncata → atteso la riga ATTENZIONE all'avvio.
Valore 5 · costo 2 · rischio 1.

**16-4 · difetto · `unisci-json.py` sbaglia sulle liste di hook e non avvisa.**
PROVA (base → noi / loro → esito, sempre uscita 0 e zero avvisi):
D1 `[A,B]` → `[B,C]` / `[A,B con tempo 30]` → `[B tempo 10, C tempo 30]`: il tempo nuovo di B finisce su C. Atteso `[B 30, C]`.
D2 `[A]` → `[A,X]` / `[A,X tempo 30]` → `[A, X, X tempo 30]`: X gira due volte. Atteso un solo X e un avviso.
D3 `[A,X]` → `[A]` / `[A,X tempo 30]` → `[A, X tempo 30]`: X torna anche se noi l'avevamo tolto (e git ha cancellato il file → 16-1). Atteso uscita 1.
Causa: `unisci-json.py:44-48`: liste di dizionari lunghe uguali = posto per posto (lo stesso errore tolto alle liste di testi con C511 p.18); le altre = elemento intero, quindi lo stesso hook con un campo diverso sembra un hook nuovo.
Rimedio: se gli elementi sono dizionari con `command` (o gruppi con `matcher` + `hooks`), l'identità è quel campo: stesso `command` dai due lati → unisco i campi; tolto da un lato e cambiato dall'altro → avviso e uscita 1. Tre casi nuovi in `test-unisci-json.py` (D1, D2, D3).
Valore 4 · costo 2 · rischio 2.

**16-5 · difetto · il recinto «solo `.claude/` vuole l'ok di Mario» si aggira per costruzione.**
PROVA: A4: `.git/hooks/pre-push`, `.git/info/attributes` e `ambiente/avvio.sh` scritti da `--scrivi` senza `--anche-claude`. E gli hook lanciano da soli file di `tools/` che il pacchetto riscrive senza ok: `kit-check.py:84` lancia `tools/scarica-kit.py` a ogni avvio, `avvio-check.py` registra `tools/unisci-json.py` come driver di git, più `consegne.py`, `giri-fermi.py`, `cerca-regola.py`. Non provato: se git lancia un `pre-push` senza permesso di esecuzione (ipotesi: no).
Causa: `PROTETTI` (`estrai-kit.py:35`) elenca cartelle, non «codice che gira da solo»; `sicuro()` non conosce `.git`.
Rimedio: in `sicuro()` rifiuta un percorso il cui primo pezzo è `.git`; aggiungi `ambiente/` a `PROTETTI`; nel resoconto una riga «codice che gira da solo: N file di tools/ cambiati» col loro elenco, da mettere nella domanda dell'ok a Mario. Dato A4 → atteso «percorso non ammesso», uscita 2.
Valore 4 · costo 1 · rischio 1.

**16-6 · difetto · un hook tolto dal kit resta nel progetto e nessuno lo dice.**
PROVA (lettura): `settings.json` è sempre «a mano» (`estrai-kit.py:263-264`); `nuovo_installato` (`:287-304`) riscrive `INSTALLATO.txt` solo coi file del pacchetto nuovo, quindi la riga del file tolto sparisce senza una parola; `pulizia-kit.py:10` salta `settings.json`; `test-hook-vivi.py` guarda solo «file collegato» e «comando col suo file».
Rimedio: in fondo a `estrai-kit.py`: (a) file con una riga nel vecchio `INSTALLATO.txt` e assenti dal pacchetto → «TOLTI DAL KIT: … (`git rm` e via la voce da settings.json)»; (b) comandi hook del `settings.json` del pacchetto contro quelli del progetto → «solo nel tuo» / «solo nel kit». Dato un pacchetto senza `tools/c.py` dopo A1 → atteso la riga «TOLTI DAL KIT: tools/c.py».
Valore 4 · costo 2 · rischio 1.

**16-7 · difetto · errore a metà scrittura: stessa uscita del «riuscito con DA UNIRE», file troncabili.**
PROVA: A5 (una cartella che non si può creare): `Traceback`, uscita 1, `tools/a.py` già scritto, VERSIONE ferma (bene: rilanciare ripara, i file già scritti risultano «uguale»). Ma l'uscita 1 è la stessa di «riuscito ma con file DA UNIRE» (`estrai-kit.py:27`).
Rimedio: in `scrivi()` scrivo su `p + ".tmp"` e poi `os.replace` (mai un hook mezzo vuoto); `try/except OSError` attorno al giro di scrittura → «FERMO A METÀ: scritti N di M, rilancia lo stesso comando», uscita 3. Dato A5 → atteso uscita 3 e nessun Traceback.
Valore 3 · costo 1 · rischio 1.

**16-8 · difetto · la fonte guasta si legge come «kit aggiornato».**
PROVA: B2: VERSIONE = pagina HTML → `scarica-kit.py --versione` uscita 0 e stampa l'HTML; `kit-check.py:92-94`: se la riga non si riconosce → `""` (silenzio). DA_AGGIORNARE_HTTP
Rimedio: `scarica-kit.py`: con `--versione`, riga che non contiene «Preferenze vN» → uscita 3; `kit-check.py:93`: `if not m: return "Kit della fonte: risposta non letta"`. Dato B2 → atteso quella riga.
Valore 3 · costo 1 · rischio 1.

**16-9 · idea · il fusibile più semplice.** DA_AGGIORNARE_FUSIBILE

**16-10 · idea · ritorno alla versione di prima con git.** `--scrivi` parte solo con `git status --porcelain` vuoto (sennò FERMO) e alla fine stampa i file nuovi: tornare indietro diventa `git restore .` più quell'elenco. Valore 3 · costo 1 · rischio 1.

## 3. Ordine consigliato

DA_AGGIORNARE_ORDINE
