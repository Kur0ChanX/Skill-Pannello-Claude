# C24 · Riallineare due proposte e provare il Kit 126 tutto insieme: rapporto dell'esecutore (Opus, 23/12 notte, base `0a4f308`)

Brief: `16-brief-riallinea-proposte.md`. Patch riallineate copiate in `archivio/C24/rapporti/f5-riallinea/` (`C21-pr.patch`, `chiavi-al-commit.patch`). NON ancora rilette da me: toccano la guardia, vanno lette riga per riga prima di metterle al posto di quelle in attesa.
**Esito: le nove patch entrano in fila; il giro completo è 109 verdi su 113, 4 rosse.**

## Ordine provato (clone nuovo da `0a4f308`, 9 su 9)
prove-pulite, ponte-ordine, dubbi, fine-turno, scorta-chiavi, lettura-testo, C21-pr, chiavi-al-commit, C19-spreco-foto. `guardia.py` uguale nelle due copie (`cmp`).

## Uguaglianza (righe + e −, senza contesto)
- chiavi-al-commit: 111 e 111, identiche.
- C21-pr: 347 e 347; diversa solo la riga `totale = …` di `test-guardia.py`: oggi finisce con `+ (len(SUE) if SEVERA else 0)`, tenuto, con `len(GH) +` dove dice la patch.

## Prove, senza il programma → con
- C21-pr: `test-guardia` 16 rosse su 308 → 308/308; `test-nastro-check` rossa → 18 verdi.
- chiavi-al-commit: `test-scorta-chiavi` 8 rosse → 87 verdi.

## Giro completo (`tutte-le-prove.py --insieme 2`, 843 s): 4 rosse, rimaste rosse rilanciate da sole
1. `test-prove-nel-finto.py`: **difetto vero, nasce con C21-pr** (sul commit prima è verde). Nel progetto finto il caso `gh api -X PUT …/contents/a.md -f message=nota` finisce in «a» e lo ferma la difesa finta «lenta» `(a+)+$` del progetto ospite. Gli altri elenchi di `test-guardia.py` mandano questi casi in `MANCATE`, che li giudica «AVVISO»; il ciclo nuovo `for … in GH` conta subito l'errore.
2. `test-giro-pr.py` (5 fallite): verde prima di C21-pr. La riga `APERTI` elenca i guasti che C21-pr corregge («quando entra, questa riga si svuota»). Con `APERTI = ()`: 41 verdi.
3. `test-giro-salvataggio.py` (1 fallita): lo stesso con chiavi-al-commit. Con `APERTI = ()`: 19 verdi.
4. `test-giro-lavoro.py`: **rossa anche su `0a4f308`, non è delle patch. Dipende dall'ora**: il caso scrive «adesso + 40 minuti» e dopo le 23:20 italiane cade a domani, quindi non si controlla. Con 7 minuti al posto di 40, alle 23:40: 24 verdi.

## Detto dall'esecutore, da decidere
- Punto 1: far passare GH da `MANCATE` come BASH (vale per ogni difesa di un progetto), oppure cambiare la parola «nota» (copre solo questo caso).
- Punti 2 e 3: svuotare le due righe `APERTI` insieme alle patch.
- Il `.md` di chiavi-al-commit chiede correzioni prima di riproporla: D1 ancora aperto (`file_in_partenza` usa `--diff-filter=AMT` senza `--no-renames`); D5: `file_pericolosi` ora restituisce anche «non ancora controllato» e la guardia, letta nel codice, lo fermerebbe col messaggio delle chiavi (non provato).

## Non provato
Le nove patch sulla punta di oggi del ramo (solo su `0a4f308`); il giro completo con le correzioni qui sopra; i comandi veri del registro passati dalla guardia nuova; `gh` vero e la rete.
