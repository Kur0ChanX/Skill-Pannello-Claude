# C24 F1 · Brief per l'analista: 17 promesse chiuse senza la prova

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f1-promesse/`

## Il fatto
Regola del kit (`docs/kit-progetto/REGOLE.md`, «Promesse»): una cosa detta a Mario al futuro è una voce con «👁 Lo vedi»; la chiude la chat, con la prova vista nell'app (giro di prova, foto), nella forma `👁 Visto da Claude: <data> · <foto in archivio/, giro o commit>` (o «Visto da Mario»). Lo controlla `.claude/hooks/promesse.py`.
Un esecutore ha trovato che in `docs/DA-FARE-FATTE.md`, su 21 righe «- » con «👁 Lo vedi», **15 non hanno «Visto»** e **2 hanno «👁 Visto da Claude» senza foto, collegamento o commit**. Sono state chiuse fra il 22/12 00:02 e il 23/12 07:46, in 8 commit. L'elenco, coi commit: `/tmp/claude-0/s/221577547265/scratchpad/f1-dubbi/episodi.txt`.
Sono cose dette a Mario come fatte. Non so quali sono vere: per questo non le firmo io a memoria.

## Parte 1 · Una per una: è vera OGGI?
Per ognuna delle 17, nella tua copia:
1. Leggi la riga intera: cosa era promesso, il «Lo vedi» (dove lo vede Mario), la «prova» chiesta.
2. Cerca di vedere l'effetto OGGI: il comando o la prova del kit che lo mostra (lancialo: dimmi il comando e la sua ultima riga), o la foto in `archivio/` se c'è, o il punto del codice che lo fa PIÙ un caso che lo fa scattare. Un commit che «dice» di averlo fatto non è una prova: l'effetto si deve vedere.
3. Classe: **PROVATA OGGI** (e la riga da scrivere: `👁 Visto da Claude: 23/12 · <comando e esito, o foto, o commit più caso>`) · **DA QUI NON SI VEDE** (si vede solo in un altro progetto, sul telefono di Mario, su un sito: dimmi dove e chi lo può vedere) · **NON VERA o A METÀ** (cosa manca, con la prova).
Parti dall'idea di trovare quelle che NON sono vere: una promessa data per buona senza averla vista è l'errore che stiamo riparando.

## Parte 2 · Perché nessuno se n'è accorto
Per ognuno degli 8 commit: col programma di ALLORA (`git show <commit>:.claude/hooks/promesse.py`, in una copia ferma a quel commit) `--controlla` dava rosso? E il cancello (`cancello-fatto.py` di allora) lo lanciava per quel commit, o il commit stava in un comando con due commit, o in una forma che il cancello non riconosce? Mi serve sapere, coi numeri: quante volte l'avviso È USCITO ed è stato ignorato, e quante NON È USCITO. Se ti serve il registro della chat per vedere il comando: `cp` del file `/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl` nella tua cartella, mai stamparlo; cerca i commit per il loro messaggio.

## Cosa NON fai
Non scrivi le righe «Visto» nei file e non riapri le voci: lo faccio io, col tuo rapporto. Niente patch.

## Cosa mi riporti (al massimo 45 righe)
Una tabella di 17 righe: prime 45 lettere della voce · classe · la prova (comando e ultima riga) o cosa manca. Poi la parte 2 in 5 righe coi numeri. Poi cosa NON hai potuto guardare.

## Vincoli duri (uguali per tutti gli esecutori di C24)
- Scrivi in italiano. Non dare niente per scontato: ogni «funziona» col comando che lo prova; una causa la dici solo se un esperimento la conferma. Se un fatto del codice dà torto a questo brief, fermati su quel pezzo, scrivimi il fatto (file:riga) e vai avanti con gli altri: non adattare il brief di testa tua.
- NON toccare il repo vero `/home/user/Skill-Pannello-Claude` né il suo `.git/` (sola lettura). Lavora in una copia dentro la tua CARTELLA: `git clone -q /home/user/Skill-Pannello-Claude <CARTELLA>/copia`, poi lì `git checkout -q 0a4f308`. `CLAUDE_PROJECT_DIR` sempre sulla copia; se un programma cerca registri sotto `~/.claude`, HOME finta con COPIE. Il registro vero della chat non si stampa mai (mai `cat`).
- Commit normali nella copia (`git -c user.name=x -c user.email=x@x.invalid commit`). Le patch finali nella CARTELLA (`git diff <prima> <dopo> > nome.patch`).
- Vietati: `git push`, `rm -rf`, `kill`/`pkill`/`killall`, `git reset --hard`, `git clean`, rete, add_repo, altri aiutanti. Niente chiavi o password nei file né nel rapporto. Python sempre con `-I`. Comandi raggruppati, uscite corte.
- Non si toccano: `.claude/hooks/guardia.py`, `kit/hooks/guardia.py`, `tools/test-guardia.py`, `.claude/settings.json`, `CLAUDE.md`, `docs/kit-progetto/`, `casa/`, `proposte/`. Niente file nuovi del kit (servirebbe la riga in `casa/elenco.txt`: se te ne serve uno, fermati e dimmelo). Se un hook ha la copia uguale in `kit/hooks/` (`cmp`), la copia cambia insieme.
- Stile: cambia solo il blocco che serve; niente riscritture, niente `# TODO`; commenti corti in italiano col motivo e la sigla del pezzo, come quelli che trovi.
- Prove: per ogni correzione la prova ROSSA sul codice di prima e VERDE dopo (le due uscite, una riga ciascuna), nel file di prova che c'è già. Alla fine rilancia tutte le `tools/test-*.py` che nominano un file toccato (`grep -l`), al massimo 2 alla volta: la macchina ha 4 processori e lavorano altri esecutori; un tempo scaduto si rifà da solo prima di chiamarlo rosso. Nel commit di partenza `tools/test-copia-pubblico.py` è rossa di suo (5 punti noti nelle prove della scorta): non è tua.
