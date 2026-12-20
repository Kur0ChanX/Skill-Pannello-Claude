# 20 · Collaudo K5, K7, K8, K11 (analista, 20/12/2026)

In una riga: da riempire

Legenda: PROVATO = c'è l'uscita di un comando · SOSPETTO = letto, non provato.
Gravità: ferma l'apertura · da correggere · nota.

## K5 · manifesto-kit.py
- K5.1 PROVATO · da correggere · Un file con uno spazio nel nome dentro una cartella guardata non può stare in nessuno dei due elenchi: `--controlla` esce 2 per sempre (e quindi `stato` dice «ferma: manifesto»). piano: «un percorso per riga», «tipo, due spazi, percorso» (riga 221) e «ogni file di quelle cartelle è, per scritto, del kit o del progetto»; non dice cosa fare con gli spazi. codice: `RIGA_ELENCO` `[^\s#]+` (`tools/manifesto-kit.py:50`), `' ' in riga` → scritta male (`:139`). prova (repo finto `collaudo/k5a`): `tools/con spazio.py` in fuori-dal-kit → «riga 1 scritta male … uscita 2»; in elenco → «riga 2 scritta male … uscita 2». Basta un file così (anche non tracciato, vedi K5.2) per fermare il robot. Correzione possibile: rifiutare il nome con un motivo chiaro («rinomina il file») o accettarlo.
- K5.2 SOSPETTO · nota · `tracciati()` usa `git ls-files -co --exclude-standard` (`:172`): anche i file NON ancora aggiunti a git contano. Nel robot (copia pulita) non cambia niente; in una chat un file di prova lasciato in `tools/` fa uscire 2 (e la riga «CASA:» di K11). Il piano (riga 221) non dice se «file della cartella» vuol dire tracciato.

## K7 · test-kit-pulito.py
- K7.1 PROVATO · da correggere · Elenco mancante o rotto → `--giro` non lo dice e dà verde. piano: «per ogni file dell'elenco» (riga 237). codice: `da_guardare` crea `Kit(radice)` e ignora `kit.problemi` (`tools/test-kit-pulito.py:38-39`); una riga scritta male toglie quel file dal giro in silenzio. prova (`collaudo/k7b`, senza `casa/elenco.txt`, file con una posta finta): «0 punti · 0 fuori eccezione», esce 0. Oggi lo copre l'ordine del robot (`stato` ferma prima su «manifesto»), ma `--giro` da solo è «aperto se rotto». Nessun caso lo tiene.
- K7.2 PROVATO · nota (buco del piano) · Solo `https://` è guardato: `http://` e altri schemi passano. piano: «ogni nome di sito dopo `https://`» (riga 237). codice: `SITO` (`:18`). prova (`collaudo/k7a`): riga `http://sito-privato-hotel.example/admin` → «0 punti», esce 0.
- K7.3 SOSPETTO · nota · L'eccezione si scrive col percorso `da` (es. `casa/modelli/docs/DA-FARE.md`), non col percorso dell'elenco: `(p, t)` con `p` = file letto (`:54-62`). Il piano dice «percorso · testo esatto» (riga 237) senza dire quale: chi scrive le eccezioni in K27 può sbagliare. Vale per tutte le righe del file (nessun numero di riga).
- K7.4 PROVATO · nota · Sul repo vero `--giro` dà «180 punti · 180 fuori eccezione» (atteso sopra zero prima di K27, riga 237): K9/K18 restano fermi finché K27 non li scioglie.

## K8 · pubblica-kit.py

## K11 · kit-check.py

## Controllato e trovato giusto
