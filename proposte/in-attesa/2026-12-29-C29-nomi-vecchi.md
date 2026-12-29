# Kit dopo il 148: «file vecchi» più veloce, e vede anche i file rinominati (C29)

Da: RVC Main, messaggio del 29/12 22:54. Stato: patch `archivio/C29/kit-dopo-148-nomi-vecchi.patch`, base 9101a21b; prova rossa poi verde in `tools/test-file-vecchi.py` (90 controlli).

**Cosa non va** (due cose, stessa causa: git, quando confronta, cerca quali file sono stati rinominati)
- Lentezza, segnalata da RVC: il confronto su 6.392 file dura 2,1 secondi col computer carico, contro un tetto di 4; tre volte in un giorno l'ha superato («CONTROLLO ROTTO … TimeoutExpired»). Rimisurato qui su 1.851 file: 0,100 s contro 0,006.
- Buco, trovato leggendo: di un file rinominato git dice solo il nome nuovo. Un'altra chat rinomina un file, io modifico quello col nome di prima: il controllo non avvisa. È proprio il caso per cui è nato (E319).

**La correzione**: `--no-renames` nei due confronti di `.claude/hooks/file-vecchi.py`. Il terzo (`diff-tree`) non cerca i nomi: non si tocca.

**Scartato**: alzare il tetto di 4 secondi (rallenta ogni comando e il buco resta).
