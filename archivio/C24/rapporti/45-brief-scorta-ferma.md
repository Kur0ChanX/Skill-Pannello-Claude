# C24-g · Falso «SCORTA FERMA» da due scorte insieme: brief per l'esecutore · 24/12

Sei un esecutore (motore Opus). Il pensiero e la verifica sono della chat che ti lancia: tu esegui, misuri e dici dove una scelta non regge.

- Lavori SOLO in una copia: `git clone /home/user/Skill-Pannello-Claude /tmp/claude-0/s/221577547265/scratchpad/f17-scorta/copia` (ramo `claude/kit-ramo-definitivo`). Il repo vero si legge soltanto.
- Tetto RIGIDO: 120 mila token. A 100 mila ti fermi e consegni quello che hai, dicendo cosa manca.

## Il difetto (dati di RVC, qui NON ancora rifatti)
Fonte: `archivio/C24/rapporti/25-da-rvc-scorta-ferma-aperte.md` §1.
- Due `scorta.py` della STESSA sessione partiti a 5 secondi uno dall'altro fanno due commit di scorta con gli stessi due padri e lo stesso albero (`git diff` fra i due vuoto).
- La seconda spinta è rifiutata; `spingi()` vede che l'altro commit non è antenato né discendente e chiama `segna_ferma`: lo prende per un altro contenitore.
- Da lì l'avviso «SCORTA FERMA» esce a ogni messaggio e non si spegne più; ogni scorta va su un ramo `-ferma-`. In RVC: 5 volte dal 21/12.
- In `scorta.py` un lucchetto c'è già (vicino alla riga 1064, non bloccante) e non basta.

## Cosa devi fare, in quest'ordine
1. **Prova rossa prima.** In `tools/test-scorta.py`, con lo stile e il banco del file (progetto finto, origine finta), un caso nuovo: due `scorta.py` della stessa sessione che partono insieme sullo stesso stato. Col codice di oggi deve fallire su: segno `.git/scorta-ferma` creato, oppure ramo `-ferma-` sull'origine. Prova la corsa vera 20 volte e dimmi quante volte riproduce il difetto. Se non è ripetibile, costruisci lo stato a mano, in modo deterministico: due commit di scorta con gli stessi padri e lo stesso albero, il primo già sull'origine, poi la spinta del secondo.
2. **Perché il lucchetto che c'è già non basta.** Leggi e dimmi il meccanismo con file e riga: cosa copre, cosa fa chi non lo prende.
3. **Correzione dalla radice, tre pezzi, niente altro.**
   - a. Il lucchetto copre tutto il tratto «leggo il padre → creo il commit → `update-ref` → spinta». Chi non lo prende ASPETTA un tempo corto e finito, calcolato sul limite del suo evento (in `.claude/settings.json` `scorta.py` ha 10 s a UserPromptSubmit, 60 s a Stop e PostToolUse): al massimo un terzo del limite. Se non lo ottiene esce in silenzio con uscita 0, SENZA segnare «ferma» e senza avvisi: chi tiene il lucchetto sta salvando. Se il programma non sa il suo evento, usa l'attesa più corta.
   - b. In `spingi()`: spinta rifiutata e l'altro commit né antenato né discendente → se il suo albero è UGUALE a quello del commit nuovo non è un altro contenitore: commit con genitori «nuovo» e «altro» e l'albero del nuovo, `update-ref`, UNA sola nuova spinta. Alberi diversi → resta tutto com'è oggi («ferma»). NON usare la regola «stessa sessione e stessi padri» proposta da RVC: due contenitori della stessa sessione hanno gli stessi padri, e con alberi diversi il lavoro di uno perderebbe la precedenza in silenzio.
   - c. Segno già acceso: a ogni scorta, se `.git/scorta-ferma` c'è e si può PROVARE che non c'è niente da perdere (il commit che nomina ha lo stesso albero di una nostra scorta, oppure è ormai antenato del ramo di lavoro o della nostra scorta), il segno si toglie. Leggi prima cosa c'è scritto nel segno: se non basta a provarlo, NON inventare, dimmelo e lascia il segno com'è.
4. Se esiste `kit/hooks/scorta.py`, resta identica all'hook (`cmp`).
5. Prove: `python3 -I tools/test-scorta.py` e TUTTE le `tools/test-*.py` che nominano `scorta.py` (`grep -l "scorta.py" tools/test-*.py`), una alla volta. Ogni pezzo (a, b, c) ha il suo controllo rosso col codice di oggi e verde dopo. NIENTE giro completo (`tutte-le-prove.py`): lo faccio io.

## Vincoli
- `scorta.py` è la rete di sicurezza del lavoro di Mario: cambi minimi, nessun riordino, nessun cambio ai testi degli avvisi, nessun file nuovo fuori dalle prove.
- Mai sul repo vero: né comandi di git che scrivono, né hook lanciati lì. Mai rete vera. Niente commit né push sul repo vero; nella copia i commit locali vanno bene.
- Disco (E101): prima di creare copie stima lo spazio; mai due giri completi insieme.
- I comandi vietati dal progetto (forzature di git, cancellazioni ricorsive, processi fermati a mano coi segnali: elenco in `docs/kit-progetto/REGOLE.md` «Divieti») non si usano e non si aggirano. Se un controllo ti ferma, dimmelo: non cercare un'altra strada.
- Ore nei file mai a stima: `date`.

## Consegna, in `/tmp/claude-0/s/221577547265/scratchpad/f17-scorta/`
- `scorta-ferma.patch` (`git diff` dalla punta della copia), `rosso.txt` (uscita della prova rossa col codice di oggi), `stato.md` (10 righe: fatto, non fatto, non provato).
- Rapporto finale corto: tabella «pezzo · prova · rosso · verde»; il meccanismo del punto 2; quante volte su 20 la corsa vera; cosa NON hai provato; dove una mia scelta non regge.
