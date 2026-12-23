# C24 F3 · Brief per l'esecutore: i programmi che leggono il testo «alla lettera»

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f3-testo/`

## Da dove parti
`archivio/C24/rapporti/04-lettura-del-testo.md`: 52 chiamate con `text=True` e senza `errors=` nei programmi del kit (`casa/elenco.txt`, prove escluse). Un byte non UTF-8 in ciò che leggono (un file, un nome di file, un messaggio di commit, l'uscita di `node` o `gh`) le fa cadere, e quasi sempre il programma tace: è già successo in `promesse.py` (difetto D8, corretto). Rifai il conto con `ast` sul commit di partenza: il codice è cambiato dopo quella misura.

## Il lavoro: una per una, MAI a tappeto
Per ogni chiamata una riga di tabella con la classe:
- **A · non può arrivare un byte strano** (uscita in esadecimale di `rev-parse`, uno script nostro che stampa solo ASCII…): resta com'è, tre parole di motivo.
- **B · il testo si legge, si cerca o si mostra soltanto**: `errors="replace"`.
- **C · il testo torna su disco, o è un nome di file o di ramo che ripassa a git**: il «�» rovinerebbe il file o punterebbe a un altro nome. Si legge a byte (o `surrogateescape`, se quel nome ripassa a un comando), oppure si lascia cadere MA con un errore che si vede. Dimmi quale e perché. Esempio di C: `tools/pulisci-scorte.py:223` («il file deve restare uguale byte per byte»).
Prima delle 52: gli aiuti comuni (le funzioni tipo `git(…)` da cui passano tante chiamate; il rapporto ne conta 8). Corretto l'aiuto, sono corretti i suoi chiamanti: ma guarda TUTTI i chiamanti, perché uno stesso aiuto può servire un caso B e un caso C.

## Un dubbio in più, da provare per primo (può essere serio)
`.claude/hooks/scorta.py` › `file_pericolosi` e `lascia_fuori`: un file NUOVO col nome non UTF-8 (per esempio `b"caff\xe8.env"`) che contiene una chiave finta viene controllato, o saltato, e allora finisce nel salvataggio automatico su GitHub? Costruisci il caso come fa `tools/test-scorta-chiavi.py` (repo finto, mai la rete; la chiave finta scrivila A PEZZI, come fa quella prova, mai intera in un file). Saltato → correzione in un commit a parte (`scorta-nome.patch`) con la prova rossa-poi-verde. Di `scorta.py` tocchi SOLO questo.

## File da fare per ULTIMI
Altri esecutori li stanno cambiando: `tools/fine-turno.py`, `tools/richieste.py`, `tools/riproponi.py`, `tools/cerca-chat.py`, `.claude/hooks/nota-turno.py`, `.claude/hooks/workflow-mario.py`, `.claude/hooks/domanda_codice.py`, `.claude/hooks/ponte-riassunto.py`, `.claude/hooks/fermo-fable.py`, `.claude/hooks/promesse.py`, `.claude/hooks/cancello-fatto.py`, `.claude/hooks/foto-check.py`, `.claude/hooks/domande-chiare.py`, `.claude/hooks/aperte.py`, `.claude/hooks/da-solo.py`. Per tutti i file vale: UN COMMIT PER FILE (con la sua prova), così ogni patch si applica da sola. Le 3 chiamate di `guardia.py` (86, 100, 112): solo la classe nella tabella, niente codice.

## Prove
Dove un byte strano può arrivare davvero, un caso rosso-poi-verde nella prova che c'è già (`b"caff\xe8"` nel contenuto, nel nome o nel messaggio di commit). Per un aiuto comune basta un caso sull'aiuto. Dove il caso non si può costruire, dillo.

## In più, solo fatti (niente codice)
Tre copie di `del_kit()` nelle prove (`tools/test-controlli-rotti.py:57`, `tools/test-quotepath.py:28`, `tools/test-guardia.py:311`): sono uguali? Fanno la stessa cosa? C'è già un modulo comune delle prove dove starebbe una volta sola?

## Cosa mi riporti (al massimo 60 righe)
La tabella (file:riga · classe · cosa hai fatto), raggruppata per aiuto comune. Il dubbio della scorta: saltato sì o no, con la prova. Patch nella CARTELLA: `per-file/<nome>.patch`, `scorta-nome.patch`, `tutto.patch`. Le prove rilanciate: N verdi su M. Cosa NON hai provato e i rischi.

## Vincoli duri (uguali per tutti gli esecutori di C24)
- Scrivi in italiano. Non dare niente per scontato: ogni «funziona» col comando che lo prova; una causa la dici solo se un esperimento la conferma. Se un fatto del codice dà torto a questo brief, fermati su quel pezzo, scrivimi il fatto (file:riga) e vai avanti con gli altri: non adattare il brief di testa tua.
- NON toccare il repo vero `/home/user/Skill-Pannello-Claude` né il suo `.git/` (sola lettura). Lavora in una copia dentro la tua CARTELLA: `git clone -q /home/user/Skill-Pannello-Claude <CARTELLA>/copia`, poi lì `git checkout -q 0a4f308`. `CLAUDE_PROJECT_DIR` sempre sulla copia; se un programma cerca registri sotto `~/.claude`, HOME finta con COPIE. Il registro vero della chat non si stampa mai (mai `cat`).
- Commit normali nella copia (`git -c user.name=x -c user.email=x@x.invalid commit`). Le patch finali nella CARTELLA (`git diff <prima> <dopo> > nome.patch`).
- Vietati: `git push`, `rm -rf`, `kill`/`pkill`/`killall`, `git reset --hard`, `git clean`, rete, add_repo, altri aiutanti. Niente chiavi o password nei file né nel rapporto. Python sempre con `-I`. Comandi raggruppati, uscite corte.
- Non si toccano: `.claude/hooks/guardia.py`, `kit/hooks/guardia.py`, `tools/test-guardia.py`, `.claude/settings.json`, `CLAUDE.md`, `docs/kit-progetto/`, `casa/`, `proposte/`. Niente file nuovi del kit (servirebbe la riga in `casa/elenco.txt`: se te ne serve uno, fermati e dimmelo). Se un hook ha la copia uguale in `kit/hooks/` (`cmp`), la copia cambia insieme.
- Stile: cambia solo il blocco che serve; niente riscritture, niente `# TODO`; commenti corti in italiano col motivo e la sigla del pezzo, come quelli che trovi.
- Prove: per ogni correzione la prova ROSSA sul codice di prima e VERDE dopo (le due uscite, una riga ciascuna), nel file di prova che c'è già. Alla fine rilancia tutte le `tools/test-*.py` che nominano un file toccato (`grep -l`), al massimo 2 alla volta: la macchina ha 4 processori e lavorano altri esecutori; un tempo scaduto si rifà da solo prima di chiamarlo rosso. Nel commit di partenza `tools/test-copia-pubblico.py` è rossa di suo (5 punti noti nelle prove della scorta): non è tua.
