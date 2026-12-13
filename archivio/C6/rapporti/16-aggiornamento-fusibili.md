# 16 · Aggiornamento del kit e fusibili: kit a metà, fonte guasta, hook impazzito

Stesura finale · 13/12. Solo studio: nessun file del repo toccato, tranne questo. Niente rete vera: fonte finta su disco e su `127.0.0.1`.

**Come rifare le prove.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/16-aggiornamento-fusibili; python3 -I $S/prove.py; python3 -I $S/prove2.py` (copie di `estrai-kit.py`, `scarica-kit.py`, `unisci-json.py` in `$S/copie`, degli hook in `$S/hooks`; progetti finti `$S/prog-*`). Le sigle A1…A5, B1…B3, C, D1…D3, K, K2 sono i casi di quei due script.

**In una riga.** Il kit protegge bene le righe del progetto (impronte, «DA UNIRE», VERSIONE per ultima), ma non si accorge di un pacchetto arrivato a metà; e gli hook non hanno un fusibile comune: un file che manca blocca per sempre, una guardia rotta si spegne zitta.

## 1. Cosa c'è oggi (misurato)

| Domanda | Oggi | Prova |
|---|---|---|
| Scrittura atomica (file temporaneo + rename) | No: `open(p, "w")` diretto, nei due script | `estrai-kit.py:314`, `scarica-kit.py:119` |
| Impronta di ciò che arriva | No. `IMPRONTE.txt` viaggia dentro il pacchetto: serve a non toccare le righe del progetto, non a dire «è arrivato tutto» | `estrai-kit.py:185-190`; A1 |
| Ritorno alla versione di prima | Solo `<file>.prima-del-kit` dei file riscritti, la prima volta; i file nuovi non lasciano traccia | `estrai-kit.py:307-316` |
| Fonte ammessa | Un indirizzo fisso; ma `RVC_KIT_URL` lo cambia e la chiave vecchia `RVC_KIT_TOKEN` parte verso quell'indirizzo | `scarica-kit.py:20,35` (lettura) |
| Percorsi «../» e assoluti | Rifiutati; `.git/…` invece passa | `estrai-kit.py:105-108`; A4 |
| Hook in eccezione | 41 comandi su 57 hanno `|| true` (errore = silenzio, passa); negli altri 16 un'eccezione è uscita 0 o 1 (passa). Blocca solo l'uscita 2 | `settings.json`; C |
| Tetto «dopo N blocchi passa» | Solo in `consegne-push.py` (`MAX_BLOCCHI = 3`, riga 29). Degli 11 Stop che bloccano, 9 leggono `stop_hook_active` (un giro), `handoff-check.py` blocca una volta per sessione | `grep -n stop_hook_active .claude/hooks/*.py` |
| Modo scritto per spegnere UN hook | Non c'è (cercato «spegn… hook», «hook rotto/guasto», «fusibil» in `docs/`, `.claude/`, `tools/`: zero righe) | grep |
| Kit vecchio | `kit-check.py` a ogni avvio e ripresa: 2 processi + 1 richiesta, nessuna memoria fra gli avvii. 0,10 s con la fonte finta (K); la rete vera non è misurata | `kit-check.py:78-98` |

## 2. Trovate

**16-1 · difetto · un hook che manca blocca per sempre (su Stop: giro senza fine).**
PROVA: C «Stop con cancello-fatto.py mancante e stop_hook_active=true: uscita=2». `python3` esce con 2 se non apre il file, e 2 per Claude Code vuol dire «blocca». Succede ai 16 comandi senza `|| true`: 11 Stop, 4 PreToolUse (`workflow-mario`, `titolo-forma`, `controlla-nuova-sessione`, `foto-check`), 1 PostToolUse.
Causa: il fusibile `stop_hook_active` sta dentro il file che manca. Il file manca dopo un kit a metà (16-2) o un merge che toglie il file ma non la voce (16-4, D3). Il giro senza fine dal vivo è un'ipotesi (non provato in una chat vera); l'uscita 2 è misurata.
Rimedio: in quei 16 comandi: `f="$CLAUDE_PROJECT_DIR/.claude/hooks/x.py"; [ -f "$f" ] || exit 1; python3 -I "$f"` (uscita 1 = non blocca e l'errore si vede). In `test-hook-vivi.py`: dato un progetto finto senza quel file → atteso uscita 1, mai 2.
Valore 5 · costo 2 · rischio 1.

**16-2 · difetto · un pacchetto arrivato a metà si installa e si dichiara finito.**
PROVA: B1: la parte 3 di 3 risponde 404 → resta su disco `…-3di3.md` di 0 byte (`wc -c $S/scaricati2/*`), perché `open(…, "w")` parte prima dello scarico (`scarica-kit.py:119-120`); poi `estrai-kit.py --scrivi`: uscita 0, VERSIONE = Kit 77, `tools/c.py` non c'è. B3: la parte 2 torna 200 con una pagina HTML → «Scaricato… 3 parti», uscita 0; estrai: uscita 0, VERSIONE nuova, `b.py` non c'è. A2 e A3 (parte tagliata fra un file e l'altro): uguale. In B1 il messaggio è pure sbagliato: «CHIAVE DEL KIT mancante» (404 sta in `RIFIUTI`, riga 23) con VERSIONE appena letta con la stessa chiave.
Causa: `leggi_file` (`estrai-kit.py:72-102`) pretende solo «almeno un file in tutto»; nessun conto dei file, nessuna impronta delle parti.
Rimedio: (a) `scarica-kit.py`: prima scarico tutte le parti in memoria, poi le scrivo (tutto o niente); 404 su una parte dopo VERSIONE letta → «pacchetto incompleto alla fonte», uscita 3. (b) `estrai-kit.py`: una parte con zero file → «FERMO… Non ho scritto niente», uscita 2. (c) alla fonte (`fai-pacchetto.py`, su RVC): in testa alla parte 1 «FILE n» e l'impronta di ogni parte; estrai confronta. Dato B1, B3, A2, A3 → atteso uscita 2 o 3 e VERSIONE ferma.
Valore 5 · costo 2 · rischio 1.

**16-3 · difetto · la guardia rotta o mancante si spegne in silenzio, anche nella chat viva.**
PROVA: C con il comando vero (`python3 … guardia.py 2>/dev/null || true`): intera → DENY; troncata a metà → uscita 0, nessun blocco; mancante → uscita 0, nessun blocco. Restano i 44 `permissions.deny`.
Causa: `|| true` inghiotte tutto; `test-hook-vivi.py` lo vede solo quando si lanciano le prove, non nella chat che ha appena scritto il file a metà.
Rimedio: in `kit-check.py` una funzione `hook_rotti(base)`: per ogni comando di `settings.json` il file c'è e `compile()` riesce; sennò «ATTENZIONE hook rotto: <nome>» (resta anche al riavvio). Zero token quando va bene. Dato una guardia troncata → atteso quella riga all'avvio.
Valore 5 · costo 2 · rischio 1.

**16-4 · difetto · `unisci-json.py` sbaglia sulle liste di hook e non avvisa.**
PROVA (base → noi / loro → esito; sempre uscita 0, zero avvisi):
D1 `[A,B]` → `[B,C]` / `[A, B tempo 30]` → `[B tempo 10, C tempo 30]`: il tempo nuovo di B finisce su C. Atteso `[B 30, C]`.
D2 `[A]` → `[A,X]` / `[A, X tempo 30]` → `[A, X, X tempo 30]`: X gira due volte. Atteso un solo X e un avviso.
D3 `[A,X]` → `[A]` / `[A, X tempo 30]` → `[A, X tempo 30]`: X torna anche se noi l'avevamo tolto; se git ha cancellato il file si cade in 16-1. Atteso uscita 1.
Causa: `unisci-json.py:44-48`: liste di dizionari lunghe uguali = posto per posto (l'errore già tolto alle liste di testi con C511 p.18); le altre = elemento intero, così lo stesso hook con un campo diverso sembra un hook nuovo.
Rimedio: elementi con `command` (o gruppi con `matcher`): l'identità è quel campo. Stesso `command` dai due lati → unisco i campi; tolto da un lato e cambiato dall'altro → avviso e uscita 1. Tre casi nuovi in `test-unisci-json.py`.
Valore 4 · costo 2 · rischio 2.

**16-5 · difetto · il recinto «solo `.claude/` vuole l'ok di Mario» si aggira per costruzione.**
PROVA: A4: `.git/hooks/pre-push`, `.git/info/attributes`, `ambiente/avvio.sh` scritti da `--scrivi` senza `--anche-claude`. E gli hook lanciano da soli file di `tools/` che il pacchetto riscrive senza ok: `kit-check.py:84` lancia `tools/scarica-kit.py` a ogni avvio, `avvio-check.py` registra `tools/unisci-json.py` come driver di git, più `consegne.py`, `giri-fermi.py`, `cerca-regola.py`. Ipotesi non provata: git non lancia un `pre-push` scritto senza permesso di esecuzione.
Causa: `PROTETTI` (`estrai-kit.py:35`) elenca cartelle, non «codice che gira da solo»; `sicuro()` non conosce `.git`.
Rimedio: `sicuro()` rifiuta un percorso che comincia con `.git/`; `ambiente/` in `PROTETTI`; nel resoconto la riga «codice che gira da solo: N file di tools/ cambiati» con l'elenco, da mettere nella domanda dell'ok. In `scarica-kit.py` la chiave vecchia si manda solo all'indirizzo di fabbrica. Dato A4 → atteso «percorso non ammesso», uscita 2.
Valore 4 · costo 1 · rischio 1.

**16-6 · difetto · un hook tolto dal kit resta nel progetto e nessuno lo dice.**
PROVA (lettura, non lanciata): `settings.json` è sempre «a mano» (`estrai-kit.py:263-264`); `nuovo_installato` (`:287-304`) riscrive `INSTALLATO.txt` coi soli file del pacchetto nuovo, quindi la riga del file tolto sparisce senza una parola; `pulizia-kit.py:11` salta `settings.json`; `test-hook-vivi.py` guarda solo «file collegato» e «comando col suo file».
Rimedio: in fondo a `estrai-kit.py`: (a) righe del vecchio `INSTALLATO.txt` assenti dal pacchetto → «TOLTI DAL KIT: … (`git rm`, e via la voce da settings.json)»; (b) comandi hook del `settings.json` del pacchetto contro quelli del progetto → «solo nel tuo» / «solo nel kit». Dato A1 e poi un pacchetto senza `tools/c.py` → atteso «TOLTI DAL KIT: tools/c.py».
Valore 4 · costo 2 · rischio 1.

**16-7 · difetto · errore a metà scrittura: stessa uscita del «riuscito con DA UNIRE», e file troncabili.**
PROVA: A5 (una cartella che non si può creare): `Traceback`, uscita 1, `tools/a.py` già scritto, VERSIONE ferma al Kit 75 (bene: rilanciare ripara). Ma 1 è anche «riuscito, con file DA UNIRE» (`estrai-kit.py:27`), e nel frattempo hook vecchi e nuovi sono mischiati e già attivi.
Rimedio: in `scrivi()` scrivo `p + ".tmp"` e poi `os.replace` (mai un hook mezzo vuoto); `try/except OSError` attorno al giro → «FERMO A METÀ: scritti N di M, rilancia lo stesso comando», uscita 3. Dato A5 → atteso uscita 3, nessun Traceback.
Valore 3 · costo 1 · rischio 1.

**16-8 · difetto · la fonte guasta sembra «kit aggiornato», e l'avviso può sparire del tutto.**
PROVA: B2 e K: con VERSIONE della fonte = pagina HTML, `scarica-kit.py --versione` esce 0 e `kit-check.py` dà lo stesso testo di «fonte uguale» (709 caratteri in tutti e due i casi): nessuna riga sulla fonte (`kit-check.py:92-94`). K2: segno di `avvio-check.py` ancora fresco + fonte lenta 6 s → tagliato a 30 s, zero uscita: `aspetta_avvio` aspetta fino a 25 s (`:274`) e il tempo dell'hook in `settings.json` è 30. Quanto dura davvero `avvio-check.py` non l'ho misurato.
Rimedio: `kit-check.py:93`: riga non riconosciuta → «Kit della fonte: risposta non letta»; `--versione` senza «Preferenze vN» → uscita 3; `attesa=15` (15 + 8 di rete stanno nei 30). Dato B2 → atteso quella riga; dato K2 → atteso il «KIT NUOVO» entro 30 s.
Valore 3 · costo 1 · rischio 1.

**16-9 · idea · il fusibile più semplice (da decidere con Mario: tocca regole che bloccano).**
Oggi il rischio vero su PreToolUse: `regole-prove.py` e `file-vecchi.py` coprono insieme `Bash` e `Edit|Write`: un difetto «nega sempre» lì chiude tutte le strade per riparare (matcher in `settings.json`; lettura, non provato).
Dove vive: un file solo, `.claude/hooks/fusibile.py`, importato dagli hook che bloccano (come `fable_segno.py`); il conto in `.git/fusibile-<sessione>.json` (fuori da git). Il modello c'è già: `consegne-push.py:29,64` («blocco n/3»).
Cosa conta: i blocchi di fila con lo stesso (hook, motivo); un passaggio senza blocco azzera. Al terzo uguale lascia passare e scrive «⚠️ FUSIBILE: <hook> ha bloccato 3 volte uguale, lasciato passare: dillo a Mario».
Mai sul fusibile: `guardia.py`, `permissions.deny` e le regole 🔒 (consegne, rami): lì un guasto si avvisa (16-3), non si lascia passare.
Interruttore: `.git/hook-spenti` (un nome per riga, vale solo in quel contenitore), letto da `fusibile.py` e mai dalla guardia; `kit-check.py` lo ripete a ogni avvio («ATTENZIONE hook spenti: …»). Rischio: la chat potrebbe spegnersi un cancello da sola → solo col sì di Mario scritto in chat.
Come si prova: `test-fusibile.py`: dato lo stesso ingresso 3 volte a un hook finto che blocca sempre → atteso uscite 2, 2, 0 e la riga FUSIBILE; dato alla guardia il comando vietato 5 volte → atteso DENY 5 volte.
Valore 4 · costo 3 · rischio 3.

**16-10 · idea · tornare indietro con git.** `--scrivi` parte solo con `git status --porcelain` vuoto (sennò FERMO) e in fondo stampa i file nuovi: tornare indietro diventa `git restore .` più quell'elenco. Valore 3 · costo 1 · rischio 1.

## 3. Ordine consigliato

1. 16-1 e 16-3 insieme (comandi di `settings.json` + `hook_rotti` all'avvio): chiudono il giro senza fine e la guardia muta.
2. 16-2 (a) e (b), poi (c) alla fonte.
3. 16-5 e 16-7 (poche righe in `estrai-kit.py`), 16-8.
4. 16-4 e 16-6.
5. 16-9 (col sì di Mario) e 16-10.

`settings.json`, `kit-check.py`, `estrai-kit.py`, `scarica-kit.py`, `unisci-json.py` sono file del kit: le correzioni vanno anche alla fonte (RVC); `settings.json` vuole l'ok scritto di Mario (E69).

Non provato: il giro senza fine in una chat vera; i tempi della rete vera e di `avvio-check.py`; il pacchetto vero di RVC (non scaricato: non so se ha già un elenco dei file) e `fai-pacchetto.py` (non è in questo repo); le prove `tools/test-*.py` (letta solo la testa di `test-hook-vivi.py`); il costo in token del testo fisso di `kit-check.py`.
