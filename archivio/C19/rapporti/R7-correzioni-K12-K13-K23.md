# R7 · Correzioni ai passi K12, K13 e K23 del piano C17 (gruppo 6 di C19, punti 1-4 di R4b)

Fable, in chat, 19/12 02:15. Stato: **PROGETTATE, NON ancora applicate** al piano `docs/lavori-in-corso/C17-casa-del-kit.md`.
Righe del piano al 19/12 02:15: K12 = 268-280 · K13 = 281-290 · K23 = 310 (R4b le dà spostate di 2).
Come si applicano: modifiche mirate al testo dei passi, un punto per commit; i passi restano 🧠 (K12, K23) e 💎 (K13).

## Punto 1 · `installa-kit.py` sta in piedi da solo
Perché: nei progetti `estrai-kit.py` può mancare o essere vecchio (K20 porta solo alcuni file); caricarlo per percorso fino a K23 rompe l'installazione proprio dove serve.
- K12, riga 268: al posto di «si prendono da `tools/estrai-kit.py` caricandolo per percorso (in K23 passano qui dentro)» → «si COPIANO dentro `tools/installa-kit.py` da `tools/estrai-kit.py`, coi loro casi presi da `test-estrai-kit.py` (il programma sta in piedi da solo: nei progetti `estrai-kit.py` può mancare o essere vecchio); finché `tools/estrai-kit.py` esiste, il caso 34 «gemelle» dà gli stessi ingressi alle due copie e vuole lo stesso risultato (file tolto → il caso salta)».
- K12, riga 275: «(NON carica `estrai-kit.py`, non scrive NIENTE)» → «(non scrive NIENTE)».
- K23, riga 310: dai «file» escono `tools/installa-kit.py` e `tools/test-installa-kit.py`; nel «fatto quando» i casi di `intatto`, `impronte_storiche` e `con_ereditate` «restano verdi dentro `test-installa-kit.py` (ci sono da K12)».
- Rischio: due copie delle 5 funzioni fino a K23. Lo copre il caso 34.

## Punto 2 · K13, l'ordine dei controlli (riga 284)
Difetto: il punto (4) scrive l'ora prima del (6); un «fine» al (6) fa aspettare 2 ore, non «il turno dopo».
Spostare il (6) prima del (4) non basta: nei 30 secondi di attesa un altro hook può prendere git. Quindi DUE controlli uguali, senza rete.
- Nuovo (4) «Controllo del repo»: ramo diverso da `.claude/ramo-di-lavoro.txt`, oppure unione, `rebase` o `cherry-pick` a metà, oppure `.git/index.lock` → fine SENZA scrivere l'ora, `riprove` più 1 nello stato; alla quinta riprova di fila scrive l'ora (si riprova fra 2 ore) e azzera `riprove`. Passato il controllo, `riprove` = 0.
- (5) = il vecchio (4): ora in `controllo`, lucchetto, 30 secondi.
- (6) = il vecchio (5): `--serve`.
- (7): PRIMA di `git fetch` rifà il controllo del (4); se non passa toglie l'ora da `controllo`, `riprove` più 1, via il lucchetto, fine.
- (8)-(12) invariati. Riga 286: `stato.json` prende il campo `riprove`.
- Casi nuovi di K13 (dopo il 16): (17) ramo sbagliato → nessuna ora scritta, `riprove` 1, fonte letta 0 volte; al turno dopo col ramo giusto → fonte letta 1 volta, `riprove` 0. (18) `index.lock` per 5 turni → al quinto l'ora è scritta e `riprove` 0; sesto turno entro 2 ore → nessun controllo. (19) `index.lock` che nasce durante l'attesa (la prova lo crea dopo il punto 5) → ora tolta, `riprove` 1, lucchetto tolto, nessun `git fetch`.
- Controprova rossa: 17 e 19.

## Punto 3 · K13, il tempo (righe 282, 284 e 285)
Difetto: l'hook ha `"timeout": 600`. Oggi: attesa 30 + rete + prove 300 + rilancio delle rosse sul kit di prima (riga 285, senza tetto) + 3 tentativi di commit. Può passare i 600: l'hook verrebbe ucciso a metà e lo recupererebbe solo il punto (2) al turno dopo.
- Testo nuovo nella riga 284, prima di «MAI:»: «TEMPO: il LAVORO si dà 540 secondi dall'inizio e ogni pezzo ha il suo tetto: attesa 30, `--serve` 20, `git fetch` 30, `installa-kit.py` 120, prove 300 in tutto, rilancio delle rosse sul kit di prima 60 in tutto (parte solo se restano almeno 60 secondi; sennò la riga dice «non rilanciate: tempo»), commit 3 tentativi da 5. Scaduto un tetto o i 540: se ha già scritto file → `installa-kit.py --annulla --perche tempo`; un tentativo in più; riga dell'ANNULLO col motivo «tempo»; via segno e lucchetto; fine.»
- La somma dei tetti fa 575, sotto i 600 ma sopra i 540: comanda il tetto totale.
- Casi nuovi di K13: (20) prove finte più lunghe del tetto (la prova accorcia i tetti con `--tetti`, opzione solo di prova) → annullo col motivo «tempo», file uguali a prima, un tentativo in più. (21) tempo totale finito prima del rilancio delle rosse → riga dell'ANNULLO con «non rilanciate: tempo».
- Controprova rossa: 20.
- I numeri dei tetti sono scelte del piano (stime): le prove dal vivo (d), (e), (f) dicono se 120 secondi bastano a `installa-kit.py` con la rete vera; se no si alza quello e si abbassa il tetto delle prove.

## Punto 4 · Cosa si dicono K12 e K13 (riga 276 e riga 284 punti 9 e 11)
Difetto: K13 deve sapere QUALI file ha scritto o tolto K12 (per `git add`), cosa fare con «0 senza file», e un errore di Python esce con 1 come «installato con DA UNIRE».
- K12, riga 276, uscite: 0 a posto o installato · 1 installato con «DA UNIRE» · **2 guasto del programma** (ogni errore non previsto: prima `--annulla` se aveva già scritto, poi esce 2; mai 1) · 3, 5 e 6 come adesso.
- K12, formato: l'ultima riga dell'uscita, una sola: `ESITO <a-posto|installato|da-unire|guasto|fonte|impronta|casa> kit=<N> impronta=<x> scritti=<n> tolti=<n> da-unire=<n>`. L'elenco dei file in `.git/kit-prima/SCRITTI.txt`, una riga per file: `S <percorso>` scritto, `T <percorso>` tolto (lo stesso elenco che usa `--annulla`).
- K13, punto (9), una riga per uscita: 0 con `scritti=0 tolti=0` → via segno e lucchetto, fine in silenzio · 0 con file → (10) · 1 → commit locale di `DA-UNIRE.txt` e `INSTALLATO.txt`, riga della DOMANDA, stato `aspetta: da unire` · 2, ogni altro numero, o riga `ESITO` che manca → `--annulla` (se c'è `.git/kit-prima/`), un tentativo in più, riga «KIT: guasto del programma installa (<prima riga dell'errore>). Dillo a Mario», fine · 3 → un tentativo in più, fine in silenzio · 5 → un tentativo in più, riga «KIT ROTTO nella casa…» · 6 → fine.
- K13, punto (11): `git add` e `git commit --only` SOLO dei percorsi di `SCRITTI.txt`.
- Casi nuovi di K12 (dopo il 33): (34) gemelle (punto 1). (35) errore finto dentro la scrittura del terzo file → uscita 2, i primi due file tornati uguali al byte, riga `ESITO guasto`. (36) installazione con 2 file scritti e 1 tolto → riga `ESITO installato … scritti=2 tolti=1 da-unire=0` e `SCRITTI.txt` con le 3 righe giuste. (37) kit uguale → `ESITO a-posto … scritti=0 tolti=0`, `SCRITTI.txt` non toccato.
- Casi nuovi di K13: (22) `installa-kit.py` finto che esce 2 → annullo, tentativo in più, riga del guasto, nessun commit. (23) uscita 0 con `scritti=0` → nessuna prova lanciata, nessun commit, segno e lucchetto tolti. (24) `SCRITTI.txt` con 2 file e nel progetto un terzo file modificato dalla chat → il commit ha solo i 2.
- Controprova rossa: K12 35 e 36; K13 22 e 24.
- «Fatto quando»: K12 passa da 31 a 35 casi (1-28 e 31-37), più quelli delle 5 funzioni; K13 passa da 16 a 24 casi.

## Da aggiungere al piano, fuori dai 4 punti (visto il 19/12)
- La chiave «Kit RVC lettura» legge TUTTO il repo di RVC, non solo il kit, da ogni ambiente dove è salvata. Dopo il trasloco (K30, K32) serve un passo di Mario: toglierla dagli ambienti e revocarla su GitHub. Da controllare se K30 o K32 lo dicono già.
