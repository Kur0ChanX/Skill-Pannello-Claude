# C24 · Brief per l'esecutore: le quattro correzioni che mancano al Kit 126 (dopo il giro 109 su 113)

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f6-correzioni/`
Rapporto di partenza (leggilo per intero, è corto): `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/19-riallinea-rapporto.md`.

## Copia di lavoro
1. `git clone -q /home/user/Skill-Pannello-Claude copia` nella CARTELLA, poi `git checkout -q ebe42b6` (la patch `C24-prove-pulite` lì è GIÀ dentro: non applicarla).
2. Applica, un commit per patch, in quest'ordine: da `proposte/in-attesa/` le `2026-12-23-C24-ponte-ordine`, `-C24-dubbi`, `-C24-fine-turno`, `-C24-scorta-chiavi`, `-C24-lettura-testo`; poi da `archivio/C24/rapporti/f5-riallinea/` le due riallineate `C21-pr.patch` e `chiavi-al-commit.patch`; poi da `proposte/in-attesa/` la `2026-12-23-C19-spreco-foto`. Se una non entra su `ebe42b6`, fermati e dimmi quale e dove.
3. Le correzioni qui sotto: un commit ciascuna, SOPRA quel punto, nell'ordine A, B, C, D.

## A · L'ora scritta a cavallo della mezzanotte (causa trovata da me, leggendo il codice; rifalla tu con una prova)
- Fatto 1: `.claude/hooks/ora-futura.py`, funzione `sospette`: un'ora con la data davanti si guarda SOLO se la data è di oggi (`if (giorno, mese) != oggi … continue`). Quindi «24/12 00:20» scritta alle 23:40 del 23/12 non dà nessun avviso; la stessa ora senza data («00:20») invece sì (ramo senza data, finestra di 120 minuti).
- Fatto 2: `tools/giro-momento-lavoro.py`, funzione `ora_futura`: scrive «adesso + 40 minuti» CON la data, e salta il controllo quando la data è di domani (`if quando.date() == adesso.date() and …`). Era una pezza al buco del fatto 1. Risultato: dalle 23:20 alle 24:00 il giro non controlla l'hook, e `tools/test-giro-lavoro.py` (caso «ora futura non guardata») è rossa.
- Decisione mia (dalla radice, non accorciare i 40 minuti): 
  - nell'hook, una data di DOMANI (calcolata da adesso + 1 giorno, così vale anche il 31/12 → 01/01 e la fine del mese) conta come futura quando i minuti in avanti (`t + 1440 − minuti`) sono oltre `MARGINE` e dentro `FINESTRA`; oltre la finestra resta com'è (è un programma, non un'ora a stima). Data di oggi e altre date: come oggi. Le parole che scusano (`FUTURO`, `DOPO`, le virgolette «…») valgono uguale.
  - nel momento del giro, via la condizione sulla data: il controllo vale a ogni ora. L'orologio del momento passa da una funzioncina che legge `ORA_FUTURA_ADESSO` dall'ambiente del caso se c'è (la stessa variabile che l'hook legge già «solo per la prova»), sennò l'orologio vero come oggi. Guarda che la variabile arrivi anche all'hook lanciato dal momento.
- Prove, ROSSE prima e VERDI dopo: in `tools/test-ora-futura.py` i casi con l'ora finta alle 23:40 («domani 00:20» → avviso; «domani 03:00» → niente; ieri → niente; con una parola che scusa → niente; il 31/12 alle 23:40 con «01/01 00:20» → avviso; l'ultimo giorno di un mese di 30 giorni); in `tools/test-giro-lavoro.py` il caso «ora futura non guardata» anche con l'ora finta alle 23:40 e alle 00:02 (lì «adesso − 3 minuti» cade a ieri: niente avviso, giusto).
- Misura del rumore (obbligatoria, lezione E414): rigioca il `sospette` vecchio e quello nuovo sui commit veri di dicembre che toccano file `.md` (dal repo vero, sola lettura: per ogni commit le righe aggiunte e l'ora del commit come «adesso»). Riportami: quanti avvisi col vecchio, quanti col nuovo, e OGNI avviso in più scritto per intero (file, riga accorciata, ora del commit), con il tuo giudizio «ora a stima» o «programma». Se gli avvisi in più sono falsi, fermati e dimmelo prima di consegnare.
- Guarda anche gli altri posti che usano la stessa regola (copia in `kit/hooks/` se c'è, `tools/test-kit-uguale.py`): le due copie devono restare uguali.

## B · C21-pr: i casi «gh» giudicati come gli altri
- Fatto: nel pezzo di `tools/test-guardia.py` aggiunto da `C21-pr.patch`, il ciclo `for comando, messaggio, corpo, atteso in GH:` conta subito l'errore. Gli altri elenchi (`BASH`, `ALTRI`, `A_META`) mettono il caso in `MANCATE`, che più sotto lo giudica: se a fermarlo è una difesa del progetto ospite è un «AVVISO», non un errore. Per questo `tools/test-prove-nel-finto.py` è rossa (rapporto 19, punto 1).
- Decisione mia: `GH` passa dallo stesso giudizio di `MANCATE`. NON cambiare la parola «nota» del caso (coprirebbe solo quello).
- Attento a due cose, da provare e non da supporre: (1) il ciclo che giudica `MANCATE` oggi sta PRIMA del punto dove la patch mette `GH`: un caso aggiunto dopo non verrebbe mai giudicato; (2) `di_una_difesa_sua` rifà la decisione: deve rifarla con gli stessi dati in più dei casi `GH` (`corpo`, `MESSAGGIO_HEAD_PROVA`, `RAMO_PR_PROVA`), sennò giudica un altro comando.
- Prove: `test-prove-nel-finto.py` verde; `test-guardia.py` verde nella casa; e la prova che non ho allargato troppo: con UNA regola dei casi `GH` rotta apposta nella guardia (in una copia), `test-guardia.py` nella casa resta ROSSA con «✗», non «AVVISO».
- In questo commit anche `tools/test-giro-pr.py`: `APERTI = ()` (era previsto: «quando entra, questa riga si svuota»), col commento aggiornato; il ramo `if 'unione' not in APERTI` ora gira: deve essere verde (rapporto 19: 41 verdi).

## C · chiavi-al-commit: la riga dei guasti noti
- `tools/test-giro-salvataggio.py`: `APERTI = ()` e commento aggiornato (rapporto 19: 19 verdi).

## D · chiavi-al-commit: i due difetti scritti nel suo foglio (`proposte/in-attesa/2026-12-23-C24-chiavi-al-commit.md`, righe 8 e 9)
- D1: `file_in_partenza` usa `git diff --diff-filter=AMT` SENZA `--no-renames`: un file rinominato (`git mv .env.example .env`, poi la chiave dentro) sfugge. Prima la prova rossa (il commit passa), poi `--no-renames` nelle due chiamate, poi verde. Guarda se lo stesso buco c'è nel ramo del push (`@{upstream}...HEAD`).
- D5: `file_pericolosi` (dopo `C24-scorta-chiavi`) dice anche i file «non ancora controllati» e risponde in modo diverso quando git fallisce (`git_nomi` dà None, `lascia_fuori` scrive «CONTROLLO DELLE CHIAVI NON RIUSCITO»). Prima RIFAI il caso: cosa fa oggi la guardia al commit quando il controllo non finisce (tempo finito, git finto che fallisce)? Decisione mia, la stessa della scorta: controllo non riuscito = il commit NON passa, ma col SUO messaggio, che dice la verità («il controllo delle chiavi non è riuscito: riprova; se si ripete dillo a Mario») e mai «c'è una chiave». Mai passare in silenzio. Prove rosse prima e verdi dopo per i due casi (tempo finito, git che fallisce), più il caso buono (niente chiavi: il commit passa, e in quanto tempo).
- La guardia: `.claude/hooks/guardia.py`, la copia in `kit/hooks/` e `tools/test-guardia.py` si toccano SOLO per A-niente, B (solo `test-guardia.py`), D (le righe del controllo delle chiavi). Ogni riga cambiata della guardia me la elenchi nel rapporto: la rileggo io una per una.

## Alla fine
- Giro completo sull'albero finale: `python3 -I tools/tutte-le-prove.py --insieme 2`. Deve dare tutte verdi. Una rossa la rilanci da sola una volta; se resta rossa mi dici se lo era anche prima della tua correzione.
- Consegna nella CARTELLA, ognuna = `git diff` fra i commit giusti, e ognuna deve entrare in fila nell'ordine del punto 2 (ora-futura per ultima): `C21-pr.patch` (la riallineata + B), `chiavi-al-commit.patch` (la riallineata + C + D), `ora-futura-mezzanotte.patch` (A, nuova). Prova tu l'ordine in un clone nuovo.

## Cosa mi riporti (al massimo 40 righe)
Per ogni lettera: la prova rossa prima e verde dopo (una riga), le righe della guardia cambiate, la misura del rumore di A con gli avvisi in più per intero, l'esito del giro completo (quante su quante), i percorsi delle tre patch. Cosa NON hai provato. Dove ti sei fermato e perché. Niente «funziona» senza l'uscita del comando.

## Vincoli duri
Gli stessi di tutti gli esecutori di C24: leggili PER INTERO nella sezione «Vincoli duri» di `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/08-brief-ponte-memoria.md` e rispettali alla lettera (repo vero in sola lettura, niente push, niente rete, niente altri aiutanti, comandi vietati, Python con `-I`, niente chiavi nei file né nel rapporto: le chiavi finte delle prove si scrivono a pezzi, come fa già `tools/test-scorta-chiavi.py`), con la sola eccezione scritta sopra per i file della guardia. In più:
- Un altro esecutore sta misurando tempi sulla stessa macchina: prove al massimo 2 alla volta.
- I testi di comandi che contengono parole vietate non si scrivono nemmeno dentro un comando Bash (la guardia ferma il comando per il suo testo): per i file usa lo strumento Write o Edit.
- `VERSIONE`, `MANIFESTO.json`, `IMPRONTE.txt` e `casa/pulito-eccezioni.txt` non si toccano.
- Se superi i 200 mila token fermati e consegna quello che c'è, con lo stato scritto.
