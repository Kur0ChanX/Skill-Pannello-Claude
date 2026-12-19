# C19 T1 D5 · F39 (E710): coprire, non togliere · rapporto dell'aiutante

Base: `9f3681c`. Lavoro in una copia (`/tmp/claude-0/s/221577547265/scratchpad/copia-d5`). Consegna: `d5.patch` (`git apply --check` riuscito su 9f3681c), `rossa-prima.txt`, questo file.

## Dove agiva E710 (verificato)
- Solo in `leggi_voci` di `.claude/hooks/scorta.py`. Ma `leggi_voci` legge e poi riscrive **registro** (`docs/MESSAGGI-MARIO*.md`, al messaggio dopo), **archivio** (`archivio/messaggi-mario/AAAA-MM.md` e la copia locale `.git/scorta-archivio.md`): le righe sparivano da tutti e tre.
- `docs/ULTIMO-MESSAGGIO*.md` e `docs/ULTIMA-RISPOSTA*.md` le tenevano in chiaro: lì E708 scattava comunque (provato: rossa, «in 2 file»).
- `tools/cerca-chat.py` non legge l'archivio (legge le trascrizioni). `tools/archivio-messaggi.py` usa `leggi_voci`/`unisci_voci` di `scorta.py`: non serve cambiarlo.

## Strada scelta: (a), uno spazio davanti
- La riga di Mario che ha la forma di un segno di conflitto prende **uno spazio davanti**. Così E708 (`^(<{7}|>{7})( |$)`) e git non la prendono più per un segno. La parola resta: tolto lo spazio, è identica.
- Perché lo spazio:
  - c'è già nello stesso file: `senza_testate` copre così le righe uguali a una testata;
  - con un `git merge` è testo normale;
  - `piatto()` di `archivio-messaggi.py` toglie gli spazi di ogni riga, quindi il confronto con l'ultimo messaggio vede lo stesso testo.
- Perché non le altre:
  - «\» cambia di più la riga e `piatto()` non lo toglie;
  - un carattere di larghezza zero non si vede (un `grep` confonde chi legge) e `strip()` non lo toglie.
- (b) no: se E708 saltasse l'archivio, un conflitto **vero** lì dentro passerebbe muto. Il controllo d'avvio resta com'è (non toccato).
- I segni di un conflitto **vero** (in quest'ordine: «<<<<<<<», «|||||||» se c'è, «=======», «>>>>>>>») restano fuori dalle voci, come con E710. Il testo dei due lati resta. Nel file grezzo E708 li vede ancora (provato).

## File e funzioni toccati
- `.claude/hooks/scorta.py`:
  - `senza_testate`: copre anche le righe-segno. Taglia i bordi PRIMA di coprire: prima la prima riga perdeva lo spazio. Coprire due volte = coprire una volta.
  - `segni_veri` (nuova): trova i segni di un conflitto vero.
  - `leggi_voci`: toglie solo quelli. Il testo passa da `senza_testate`, quindi le righe scritte in chiaro dal codice di prima vengono coperte.
  - `testo_chiave` (nuova): usata da `chiave` e da `senza_doppi_ignoti`. Confronta il testo senza le righe-segno (in chiaro o coperte). Una voce con le righe tolte da E710 e la stessa con le righe coperte = una voce sola, e resta la più lunga.
  - `salva_msg`: copre anche `docs/ULTIMO-MESSAGGIO*.md`.
  - `salva_risposta`: copre anche `docs/ULTIMA-RISPOSTA*.md`.
- `tools/test-archivio-messaggi.py`: casi nuovi e riscritti (`import re` in più).

## Casi
Riscritti (prima dicevano «la riga si toglie»):
1. «E710: le righe-segno di un conflitto non entrano nel testo delle voci» → «D5 (era E710): righe-segno fuori ordine restano nel testo, coperte da uno spazio». Attese: `["1\n =======\n >>>>>>> origin/main", " <<<<<<< HEAD\ndue"]` (prima: `["1", "due"]`).
2. «E710: voce pulita + la stessa coi segni = una voce sola» → «D5 (era E710): … una voce sola, la più lunga». Atteso: il risultato del caso 1, cioè la voce con le righe (prima: la voce pulita senza righe).

Nuovi (7 rossi col codice vecchio, 2 già verdi):
3. Le righe-segno di Mario (in un blocco di codice, anche come prima riga, anche «|||||||» e «=======») restano parola per parola, coperte. Nessuna riga per E708. 🔴 prima.
4. Coprire due volte = coprire una volta. Verde anche prima (prima non copriva niente).
5. Archivio scritto, riletto e riscritto = identico, senza segni per E708. 🔴 prima.
6. Archivio + registro + archivio della stessa voce = una voce. 🔴 prima.
7. Voce con la riga già tolta da E710 + la stessa in chiaro in un registro = una voce, e la riga torna (coperta). 🔴 prima.
8. Conflitto vero fra le voci (segni in ordine, con «|||||||»): segni fuori, tutto il testo resta, E708 lo vede nel file grezzo, nessun doppione. Verde anche prima (E710 lo faceva già): ora protegge dal tornare indietro.
9. L'hook vero («msg» e «stop») su un repo finto: ultimo messaggio, registro, archivio locale e ultima risposta con le righe coperte e intere. 🔴 prima.
10. La scorta unita nel ramo → `segni_conflitto()` di `avvio-check.py` zitto. 🔴 prima («in 2 file»).
11. Un conflitto vero scritto nell'archivio del ramo → `segni_conflitto()` lo vede e nomina il file. Verde anche prima.

## Prove
- Rossa prima: `rossa-prima.txt`.
  - Prova intera: si ferma al caso 1, esce 1.
  - Copia temporanea senza l'uscita alla prima rossa: 7 FALLITA (casi 1, 3, 5, 6, 7, 9, 10).
- Dopo:
  - `test-archivio-messaggi.py` «55 controlli riusciti»;
  - `test-scorta.py` «135 controlli riusciti»;
  - `test-scorta-registro.py`, `test-consegne.py`, `test-pulisci-scorte.py` verdi.
- Dati veri (le voci dell'archivio 2026-12 e del registro di oggi):
  - `leggi_voci` vecchio e nuovo danno voci identiche;
  - `tools/archivio-messaggi.py` (a secco) dà la stessa uscita col codice vecchio e col nuovo: «200 → 200 (+0)».
- `timeout 280 python3 -I tools/tutte-le-prove.py`, ultima riga: **«68 prove · 68 verdi · 0 rosse · 88 s (4 alla volta)»**.
  - Questo con l'`origin` della copia messo all'indirizzo GitHub vero.
  - Con l'`origin` della copia locale (un percorso): «68 prove · 66 verdi · 2 rosse». Le rosse sono `test-guardia.py` e `test-kit-guardia.py`: `add_repo` del proprio repo «atteso passa, avuto ask».
  - È la copia, non il cambio: la copia SENZA il mio cambio dà la stessa rossa, e diventa «266/266 prove della guardia verdi» con l'`origin` giusto.

## Dubbi
1. Le righe già tolte da E710 non si recuperano. C'è un'eccezione: se un registro ancora in chiaro ha la stessa voce (stessa ora e sessione), torna la versione più lunga (caso 7). Oggi nell'archivio vero le righe così sono 0.
2. Dati scritti in chiaro dal codice di prima (scorte vecchie, chat non aggiornate) con un conflitto COMPLETO e in ordine incollato da Mario: si legge come conflitto vero e i 3-4 segni si tolgono, come con E710. Dal codice nuovo non succede più: copre già quando scrive.
3. Frammenti fuori ordine di un conflitto vero rotto (come il caso di RVC del 16/12) restano nel testo, coperti: non si distinguono dalle parole di Mario. Niente perso e niente doppione, ma qualche riga di troppo nella voce.
4. `testo_chiave` ignora le righe-segno: due messaggi nella stessa ora e sessione che differiscono SOLO per quelle righe diventano una voce (resta la più lunga). Lo ritengo trascurabile.
5. Ho coperto anche `ULTIMA-RISPOSTA` (testo di Claude, fuori da F39): stesso falso allarme di E708 quando Claude cita un conflitto. È una riga, si toglie se non la vuoi.
6. Effetto in più di `senza_testate`: un messaggio che cominciava con una riga uguale a una testata («## AAAA-MM-GG HH:MM · x») perdeva lo spazio e spezzava la voce. Ora no (difetto vecchio, corretto dallo stesso taglio prima di coprire). Anche `ULTIMO-MESSAGGIO` ora copre le righe-testata.
7. Non provato: un `git merge` col driver «archivio» configurato su righe coperte (la prova del caso 10 unisce senza driver); l'aspetto in Markdown (« >>>>>>>» resta una citazione, come prima).
8. Lo stesso E710 vive nel kit degli altri progetti (RVC): questa patch corregge solo questo repo.
