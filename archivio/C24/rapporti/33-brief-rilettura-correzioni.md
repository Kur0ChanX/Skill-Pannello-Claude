# C24 · Brief per l'analista: rilettura AVVERSARIA delle correzioni per il kit dopo (sola lettura, nessun cambio)

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f11-rilettura-correzioni/`
Perché: un esecutore ha scritto quattro correzioni del kit (lettere A-E del brief 20). Una tocca la guardia, l'hook che ferma i comandi pericolosi e le chiavi prima di un commit: se sbaglia, o lascia passare una chiave o blocca il lavoro di tutte le chat. Tu NON le hai scritte e non devi fidarti di lui: cerca dove si rompono. Io rileggo la guardia per conto mio: non ti dico cosa penso.

## Cosa leggere
- Cosa era chiesto: `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/20-brief-correzioni-126.md`.
- Le quattro patch: `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/f6-correzioni/` (`chiavi-al-commit.patch`, `ora-futura-mezzanotte.patch`, `C21-pr.patch`, `giro-copie-senza-riordino.patch`). Due hanno una versione più vecchia in `proposte/in-attesa/` (`2026-12-23-C21-pr.patch`, `2026-12-23-C24-chiavi-al-commit.patch`): di' cosa è cambiato fra le due.
- Per leggere il codice intero dopo le correzioni: nella CARTELLA `git clone -q /home/user/Skill-Pannello-Claude copia`, poi le patch nell'ordine che dà il rapporto. Il rapporto dell'esecutore (`…/rapporti/30-correzioni-kit-dopo-rapporto.md`) leggilo per l'ordine delle patch e, per il resto, solo DOPO aver finito la tua lista: poi dimmi dove non combacia con quello che hai visto.

## Cosa cercare (ogni difetto: file e riga, come si rifà, quanto è grave)
1. **La guardia, per prima** (`chiavi-al-commit.patch`, le due copie dell'hook devono restare uguali).
   - Un comando normale che prima passava e ora viene fermato a torto (ogni `git add`, `git commit`, `git push` scritto in chat passa di qui): percorsi con spazi o virgolette, `git -C`, comandi composti, repo senza commit, cartella fuori da un repo, worktree, file tolti o rinominati.
   - Una chiave che ora passa e prima no, o che continua a passare: file col nome non UTF-8 (l'esecutore dice che è un buco provato e non corretto), file rinominato, file aggiunto e poi tolto dall'indice, primo push di un ramo senza upstream.
   - Il tempo: il tetto di 8 secondi in tutto. Cosa succede su un repo grande o lento? Ferma o lascia passare? Il messaggio dice il vero?
   - La memoria in `.git/guardia-guardati` («riprova» va avanti): si può usare per far passare una chiave vera al secondo tentativo?
   - I quattro punti che l'esecutore lascia a me da decidere: `scorta.py` rotto ferma tutto, anche il commit che lo ripara; la copia della guardia nel plugin non ha `scorta.py` accanto e non controlla; il primo push senza upstream non guarda i commit già fatti; il nome non UTF-8. Per ognuno: quanto è grave davvero e cosa consigli, con pro e contro.
2. `ora-futura-mezzanotte.patch`: l'hook delle ore nei file. Un'ora giusta che ora viene presa per futura, o una futura che passa, intorno a mezzanotte e al cambio dell'ora legale.
3. `C21-pr.patch`: le prove nel progetto finto e il giro delle PR. Una prova che passerebbe anche col codice rotto?
4. `giro-copie-senza-riordino.patch`: spegne il riordino automatico di git nelle copie delle prove. Può nascondere un guasto vero, o lasciare un repo di prova che cresce senza limite? ATTENZIONE: `tools/tutte-le-prove.py` è cambiato oggi nel ramo (commit `0606b692`, cartella temporanea unica del giro): la patch entra ancora? Se no, dove si scontra e come si sistema senza cambiare il senso di nessuna delle due.
5. Le prove di tutte e quattro: cosa NON coprono di quello che hai trovato ai punti 1-4?
6. Entrano tutte, nell'ordine dato, sulla punta di oggi del ramo? (`git apply --check` nella tua copia.)

## Consegna
Rapporto di al massimo 45 righe: prima i difetti in ordine di gravità (🔴 lascia passare una chiave, blocca il lavoro o dà un esito falso · 🟠 si rompe in un caso raro · 🟡 da sistemare dopo), ognuno con file e riga e come rifarlo; poi i quattro punti da decidere col tuo consiglio; poi cosa hai controllato e trovato a posto (una riga l'uno); poi cosa NON hai potuto controllare. Un difetto 🔴 che puoi dimostrare con un comando breve nella tua copia: fallo, e scrivi comando e uscita. Scrivi solo fatti visti in un'uscita di comando, e distingui «provato» da «letto».

## Vincoli duri
Leggili PER INTERO nella sezione «Vincoli duri» di `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/08-brief-ponte-memoria.md`: valgono tutti. In più: sola lettura sul repo vero; niente rete, niente push, niente altri aiutanti; un altro esecutore lavora sulla stessa macchina a prove che misurano tempi: un processo alla volta, niente giro completo delle prove, al massimo le prove dei file toccati, una per volta; per provare una chiave usa solo chiavi finte scritte a pezzi (mai una chiave intera in un file o in un comando); `TMPDIR` lascialo com'è; niente nomi di persone né chiavi nel rapporto; oltre 150 mila token fermati e consegna quello che c'è.
