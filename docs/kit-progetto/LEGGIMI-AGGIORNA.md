# Il kit si aggiorna da solo: cosa fa, come si ferma

- **Cosa fa**: alla fine di un turno, al massimo ogni 2 ore, l'hook `.claude/hooks/kit-aggiorna.py` chiede alla casa del kit se c'è un kit nuovo. Se c'è lo installa (`tools/installa-kit.py`), lancia le prove del kit e salva i file in UN commit locale, che parte col prossimo push della chat. Lavora in sottofondo (al massimo 9 minuti), non fa mai push e non tocca i file della chat. Al messaggio dopo lo dice alla chat in una riga.
- **File con righe del progetto, modelli, guardia e permessi**: non li tocca. Scrive l'elenco in `docs/kit-progetto/DA-UNIRE.txt` e la chat chiede a Mario. Uniti i file e tolto quel file, il resto si installa al turno dopo.
- **`.gitattributes`**: aggiunge in coda le righe del kit che mancano; le regole del progetto restano. **File che il kit non porta più**: li toglie se sono copie esatte dei suoi; un avanzo ritoccato resta lì e la chat lo dice.
- **Se il computer è lento** (prove non finite in tempo): non è una prova rossa. Rimette i file com'erano e riprova da solo dopo circa 2 ore; alla terza volta si ferma, come qui sotto.
- **Se il computer si spegne a metà** (la chat è ferma e il contenitore si addormenta): al turno dopo rimette i file com'erano e riprova subito, senza dirlo; alla terza volta si ferma, come qui sotto.
- **Se va storto** (prove rosse): rimette da solo i file com'erano e scrive una riga in `docs/kit-progetto/ESITO-KIT.txt` (prova e controllo rosso). Quel kit qui non si riprova: si aspetta il kit dopo. Per riprovarlo prima: togli la sua riga da `ESITO-KIT.txt`.
- **Se il difetto è in un file del progetto** (una promessa scritta male, un workflow senza il suo passo, il `CLAUDE.md` oltre il tetto): il kit resta. Il messaggio «KIT N installato» lo dice con «DA SISTEMARE in questo progetto»: la chat lo corregge e scrive una riga a Mario. Si rivede quando vuoi con `python3 -I tools/tutte-le-prove.py` (righe «AVVISO (file del progetto, non del kit)»).
- **Fermarlo in questo progetto**: crea `docs/kit-progetto/KIT-FERMO.txt` (dentro: perché, e fino a quando), col sì di Mario. Per farlo ripartire: toglilo.
- **Tornare al kit di prima**: `git revert` del commit «Kit N installato dall'hook kit-aggiorna» (un commit normale, niente forzature), e in `docs/kit-progetto/ESITO-KIT.txt` la riga `Kit N · impronta x · fermato a mano: perché` (N e impronta: quelli della VERSIONE tolta). Senza quella riga l'hook lo reinstalla entro 2 ore; il kit dopo arriva lo stesso.
- **I suoi appunti** stanno in `.git/kit-aggiorna/`: mai nel repo, spariscono col contenitore.
- **Nella casa del kit** (dove c'è `casa/elenco.txt`) non fa niente.
- Prova: `python3 -I tools/test-kit-aggiorna.py`.
