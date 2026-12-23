# C24 F4 · Brief per l'esecutore: ritocchi alla chiusura del turno, e la sveglia che non serve

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f4-turno2/`

## Da dove parti
Un altro esecutore ha fatto i 5 pezzi del brief `archivio/C24/rapporti/06-brief-fine-turno.md` (leggilo: dice cosa sono A…E e riporta le parole di Mario). La sua patch intera: `/tmp/claude-0/s/221577547265/scratchpad/f4-turno/tutto.patch`. Si applica su `0a4f308`; l'ho riletta e rifatta: 7 prove rosse prima, verdi dopo. Nella tua copia: `git apply` di quella patch e un commit «A-E». Il tuo lavoro sono commit DOPO, uno per pezzo.

## Pezzo 1 · La chat ferma ad aspettare Mario (difetto trovato da lui, provato)
`.claude/hooks/domande-chiare.py` › `lavoro_libero`: oggi vale «modo da solo acceso E una voce libera nel piano». Ma se la chat è FERMA ad aspettare Mario (lo stato `in_attesa` di `da-solo.py`) e nel piano si libera una voce, il modo risulta acceso: la domanda sparisce dal fondo e non c'è nemmeno la sveglia. Mario 23/12: quando si ferma «mi lascia la domanda in fondo». Correzione: con `in_attesa` vero, `lavoro_libero` è falso. Lo stato si legge come lo legge già `da_solo(dati)` lì accanto (stesso file di stato; niente copia della logica di `da-solo.py`). Prove in `tools/test-fine-turno.py` e `tools/test-nota-turno.py`: modo acceso + voce libera + in attesa → «ANCORA APERTA» c'è, e la nota scatta se manca.

## Pezzo 2 · Le parole della ricevuta (`tools/richieste.py` › `RICEVUTA`, `esiti_di`)
La ricevuta «📥» la legge Mario: nessuna parola del programma deve arrivargli grezza.
- Esito `niente`: oggi esce la parola «niente» accanto alle sue parole. Diventa «Risposto» se il motivo scritto nella riga dice che era una domanda, sennò «Letto». Prima guarda come sono scritti i motivi veri in `docs/richieste/*.md` (conta le forme) e scegli la regola su quelli.
- `passata` → «Passata a <nome della chat>»: il nome è nel dettaglio della riga, prima di « · session_»; mai il numero della sessione. `ritirata` → «Ritirata da te».
- «registrato» → «Registrato».
- `unita`: «È la stessa delle HH:MM» solo se l'altra voce è dello stesso giorno del messaggio; sennò «È la stessa del GG/MM HH:MM».
- Una prova che passa TUTTI gli esiti possibili (chiusi e aperti): nessuno esce col nome grezzo.
Prove in `tools/test-richieste.py`.

## Pezzo 3 · La sveglia chiesta con gli aiutanti aperti (prima i FATTI)
Visto il 23/12 sera in questa chat: `tools/fine-turno.py` stampa «SVEGLIA (send_later, delay_minutes 1): …» mentre 3 aiutanti in sottofondo sono aperti; `da-solo.py` in quel caso dice di non metterla (cerca «lavori in sottofondo ancora aperti»). E prima, fra le 21:24 e le 21:26, lo Stop di `da-solo.py` ha chiesto la sveglia («la domanda va PER ULTIMA…») con un aiutante aperto, lanciato alle 21:17, prima di un riassunto della chat (21:25).
1. Rifai i due casi su una COPIA del registro vero (`cp /root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl` nella tua cartella; mai stamparlo) e su una copia dello stato: in quei due momenti `in_sottofondo` e `in_volo` quanti lavori aperti contavano? Perché l'aiutante delle 21:17 non contava: il riassunto, lo stato, il lancio fuori dalla fetta letta, altro?
2. Solo con la causa provata: `fine-turno.py` non stampa «SVEGLIA» quando `da-solo.py` conta lavori aperti (la stessa funzione, non una copia) e al suo posto dice una riga; la causa del caso delle 21:25 corretta in `da-solo.py`, col caso nella sua prova. Causa non provata → niente codice: scrivimi cosa hai visto.

## Cosa NON si tocca
Lo Stop «Cose rimaste indietro» di `domande-chiare.py` (M4), `tools/cerca-chat.py`, `.claude/hooks/ponte-riassunto.py`, `.claude/hooks/promesse.py`, `.claude/hooks/cancello-fatto.py`, `.claude/hooks/foto-check.py`, `.claude/hooks/scorta.py`.

## Cosa mi riporti (al massimo 35 righe)
Per pezzo: file:riga, rossa-poi-verde, ogni scelta diversa dal brief col fatto. La ricevuta di un caso vero (incollala). Patch nella CARTELLA: `1.patch`, `2.patch`, `3.patch` (solo i tuoi pezzi) e `turno-tutto.patch` (da `0a4f308` alla fine: A-E più i tuoi). Le prove che nominano i file toccati: N verdi su M. Cosa NON hai provato.

## Vincoli duri (uguali per tutti gli esecutori di C24)
- Scrivi in italiano. Non dare niente per scontato: ogni «funziona» col comando che lo prova; una causa la dici solo se un esperimento la conferma. Se un fatto del codice dà torto a questo brief, fermati su quel pezzo, scrivimi il fatto (file:riga) e vai avanti con gli altri: non adattare il brief di testa tua.
- NON toccare il repo vero `/home/user/Skill-Pannello-Claude` né il suo `.git/` (sola lettura). Lavora in una copia dentro la tua CARTELLA: `git clone -q /home/user/Skill-Pannello-Claude <CARTELLA>/copia`, poi lì `git checkout -q 0a4f308`. `CLAUDE_PROJECT_DIR` sempre sulla copia; se un programma cerca registri sotto `~/.claude`, HOME finta con COPIE. Il registro vero della chat non si stampa mai (mai `cat`).
- Commit normali nella copia (`git -c user.name=x -c user.email=x@x.invalid commit`). Le patch finali nella CARTELLA (`git diff <prima> <dopo> > nome.patch`).
- Vietati: `git push`, `rm -rf`, `kill`/`pkill`/`killall`, `git reset --hard`, `git clean`, rete, add_repo, altri aiutanti. Niente chiavi o password nei file né nel rapporto. Python sempre con `-I`. Comandi raggruppati, uscite corte.
- Non si toccano: `.claude/hooks/guardia.py`, `kit/hooks/guardia.py`, `tools/test-guardia.py`, `.claude/settings.json`, `CLAUDE.md`, `docs/kit-progetto/`, `casa/`, `proposte/`. Niente file nuovi del kit (servirebbe la riga in `casa/elenco.txt`: se te ne serve uno, fermati e dimmelo). Se un hook ha la copia uguale in `kit/hooks/` (`cmp`), la copia cambia insieme.
- Stile: cambia solo il blocco che serve; niente riscritture, niente `# TODO`; commenti corti in italiano col motivo e la sigla del pezzo, come quelli che trovi.
- Prove: per ogni correzione la prova ROSSA sul codice di prima e VERDE dopo (le due uscite, una riga ciascuna), nel file di prova che c'è già. Alla fine rilancia tutte le `tools/test-*.py` che nominano un file toccato (`grep -l`), al massimo 2 alla volta: la macchina ha 4 processori e lavorano altri esecutori; un tempo scaduto si rifà da solo prima di chiamarlo rosso. Nel commit di partenza `tools/test-copia-pubblico.py` è rossa di suo (5 punti noti nelle prove della scorta): non è tua.
