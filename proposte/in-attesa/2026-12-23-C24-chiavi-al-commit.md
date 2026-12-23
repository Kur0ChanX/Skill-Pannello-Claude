# C24 · Chiavi fermate anche al commit e al push (pezzo tolto dal Kit 125)

**Cosa è**: il controllo della guardia che ferma `git add`, `git commit` e `git push` quando portano un file di chiavi, un file con una chiave dentro o un file oltre 95 MB. Usa lo stesso riconoscitore della scorta (`scorta.py` › `file_pericolosi`).
**Perché è qui e non nel Kit 125**: cambia `guardia.py`, e un kit che cambia la guardia chiede un sì in ognuno dei progetti. Mario il 23/12 20:32 («b448 1») ha scelto: il 125 esce senza, così arriva da solo dappertutto. Nel 125 resta la metà che non chiede niente: la scorta lascia fuori gli stessi file e lo dice alla chat.
**Da decidere insieme a**: `2026-12-23-C21-pr.md` (anche quella cambia la guardia: un sì solo per le due, nel kit dopo il 125, B447 = 1).

**Da correggere prima di riproporla** (trovato dal giro di lettura C24, `archivio/C24/rapporti/03-lettura.md`):
1. D1, lato guardia: `file_in_partenza` usa `git diff --diff-filter=AMT` senza `--no-renames`. Un file rinominato (`git mv .env.example .env`, poi la chiave dentro) git lo chiama «rinominato» e il filtro lo salta: il commit passa. Lato scorta è corretto nel 125.
2. D5: `file_pericolosi` dal 125 dice anche i file «non ancora controllati» (tempo finito). La guardia deve decidere cosa farne: consiglio fermare e dirlo, mai passare in silenzio.
3. Il controllo guarda solo il comando scritto: un commit fatto da un programma (`lavoro.py`, uno script) non passa da qui. Da misurare quanti sono.
4. `tools/test-guardia.py` ha già il pezzo che non fa uscire rossa la prova del kit per un file del solo progetto (`di_un_file_suo`, C24 F1k): è rimasto nel 125, senza effetto finché questo controllo non c'è.

**La patch** (`…-chiavi-al-commit.patch`) rimette il codice com'era prima di toglierlo: `.claude/hooks/guardia.py`, la copia uguale `kit/hooks/guardia.py`, i 16 casi `ferma(…)` di `tools/test-scorta-chiavi.py`. È fatta sul commit del 23/12 sera: la prova intanto cambia, i casi si rimettono a mano dopo «la chat lo sa».
