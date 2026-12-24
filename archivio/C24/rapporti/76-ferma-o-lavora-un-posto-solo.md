# Un posto solo dice se la chat è ferma o lavora · 24/12/2026, 15:00

Patch: `radice.patch` (`git diff 4700065e`), si applica pulita su 4700065e e su 74d09583 (`git apply --check`).
«Provato» = esito di un comando. Il resto è scritto «ipotesi» o «dubbio».

## In testa
1. **`fermo_con_domanda` è una pezza.** Insegna allo Stop una parola in più da riconoscere; `fine-turno.py`, che gira prima del messaggio, continuava a dire «sveglia» e «domanda intera» insieme (N1).
2. **Causa di fondo:** cinque pezzi rispondevano ognuno per conto suo alla stessa domanda, «la chat riparte da sola?». E lo Stop ricavava la risposta dalle parole scritte a Mario.
3. **Correzione:** risponde solo `decidi` in `da-solo.py`; gli altri chiedono a lui. Codice (senza prove): 174 righe messe, 216 tolte.
4. **«Cercato», «LAVORO FINITO», «Niente sveglia», «Piano finito»: via dal messaggio.** Al loro posto un'opzione di un comando che c'è già: `fine-turno.py --cercato "…"`.
5. **Le due toppe del giudice per N1 e N2 non servono.** N0 invece serve, e non è nella mia patch.

## Chi decideva, e dove si contraddicevano (codice 4700065e)
| Posto | Criterio di prima |
|---|---|
| `da-solo.py:783` `decidi` (Stop) | parole del messaggio (❓, 🔁, «LAVORO FINITO», «Cercato:»), poi sveglia, poi qualunque lavoro in sottofondo |
| `da-solo.py:762` `lavora_ancora` | aiutanti, sveglia entro 1 ora, piano; non conta la ripartenza, non accende il modo dal piano |
| `da-solo.py:411` e note di inizio turno | «metti la sveglia» senza guardare il piano |
| `fine-turno.py:216-225`, `:245`, `:258` | legge con una regex il testo dello Stop, POI chiede `lavora_ancora`, POI guarda il registro: tre risposte |
| `titolo-giallo.py:189` | qualunque `send_later` nel turno, anche fra 2 giorni |
`domande-chiare.py` e `nota-turno.py` chiedevano già a `lavora_ancora`; `titolo-forma.py` non decide.

## Gli stessi casi, prima e dopo (provato: `radice-matrice.py`, uscite in `radice-matrice-prima-dopo.txt`)
| Caso | Prima: `fine-turno` · Stop · `lavora_ancora` · titolo | Dopo (tutti uguali) |
|---|---|---|
| A, D: 🔁 in fondo, piano senza voci | **sveglia + domanda intera** · zitto · ferma · giallo | prima «cerca altro», poi ferma, giallo, Stop zitto |
| B: solo «📮» | sveglia · **chiede ancora** · ferma · giallo | come sopra |
| C: domanda nuova | ferma dappertutto | uguale |
| E: niente domande | sveglia · chiede · **ferma** · verde | cerca, poi ferma, con una riga in parole normali |
| H: aiutante, modo spento | «quando mi fermo» · zitto · lavora · **giallo** | lavora, verde |
| I: aiutante + domanda nuova | sveglia · **chiede la sveglia** · lavora | lavora, Stop zitto (lo risveglia l'aiutante) |
| J: promemoria fra 2 giorni | ferma · zitto · ferma · **verde** | ferma, giallo |
| K: sveglia messa nel turno prima | lavora · zitto · lavora · **giallo** | lavora, verde |
| N: voce libera, nessun ordine | **sveglia + domanda intera** · chiede · **ferma** | lavora, sveglia, «📮» |
| 30ª ripartenza; memoria persa | Stop al tetto · **lavora**; Stop riparte · **ferma** | uguali per tutti (`test-da-solo.py`, gruppo 15) |

## La correzione
- `da-solo.py:730` `stato`: quattro risposte, dai fatti (aiutanti, sveglia, piano, domanda NUOVA). LAVORA · RIPARTE (manca la sveglia) · CERCA (piano vuoto, si cerca prima di fermarsi) · FERMA.
- `da-solo.py:752` `decidi(dati, segna)`: lo Stop scrive la memoria, gli altri guardano. Da lì vengono sveglia, titolo, domande, perché.
- `fine-turno.py:220` la usa direttamente. In CERCA dà solo quella domanda: titolo e fondo dopo la risposta.
- La ricerca vale finché Mario non chiede altro (una domanda o un «grazie» no) o nel piano entra una voce libera.
- **Tolti:** `fermo_con_domanda`, `lavoro_finito`, `cercato`, `CERCATO`, `RIGA_SFORZO`, `PIANO_FINITO` col suo blocco, i tre blocchi «LAVORO FINITO», il giro a vuoto (`GIRO_VUOTO_OK`, `finito` in memoria), `sveglia_nel_turno`, `DA_SOLO_GUARDA`, la regex e il secondo «DOPO» di `fine-turno.py`.

## N1 e N2 (giudice del video)
- **N1**: risolto dal posto unico, senza la toppa. Scena «da solo e finito» del giro: rossa prima («chiede la sveglia insieme alla domanda intera»), verde dopo.
- **N2**: il posto unico rende giusto il fondo rilanciato, ma non può sapere che la sveglia verrà tolta dopo. Serve una frase, senza la funzione nuova `solo_sveglia`: l'intestazione del FONDO dice «vale finché riparti da sola: se togli la sveglia … rilancia». Scena nuova «sveglia tolta»: rossa prima, verde dopo. Se la chat non rilancia, lo Stop chiede ancora la domanda dopo.
- «📮» non è accettata come fermata: d'accordo col giudice.

## «L'app nasconde il testo fra gli strumenti»: falso, almeno sul telefono di Mario
- **Provato** nei fotogrammi p01 e p02 del 24/12: turni chiusi, testo prima dello strumento ancora leggibile, anche il finale fermato dallo Stop.
- **Origine**: entra col Kit 76 (commit 3ef5fae8, 12/12) da un altro progetto. Nei messaggi di Mario di dicembre non c'è. Mai provata: lo dicono `archivio/C9/rapporti/01-conflitti.md:256` e `archivio/C6/rapporti/controllo-17-18-19-21.md:25`; `archivio/C24/rapporti/74` la smentisce con 4 foto.
- **Stessa famiglia** (un fatto creduto e non guardato), seconda fonte del doppione: `domande-chiare.py:592` faceva riscrivere il messaggio, `nota-turno.py:118` non lo contava come letto e la domanda tornava intera.
- **Nella patch** (piccola, prove rosse poi verdi): un finale fermato dallo Stop conta come letto; via «riscrivilo in breve». Il testo a metà turno continua a non contare come fermata (B457).
- **Solo qui, decidi tu**: `REGOLE.md:20`. La regola resta (è di Mario), cade il motivo. Proposta: «(fra gli strumenti si vede, ma resta in mezzo: lì solo cosa sto facendo, mai il risultato)».
- **Dubbio**: versione vecchia dell'app, web e computer non guardati.

## Prove (rosse su 4700065e con le prove nuove, poi verdi)
| Prova | Prima | Dopo |
|---|---|---|
| `test-da-solo.py` | 30 casi rossi | tutto verde |
| `test-fine-turno.py` · `test-titolo-giallo.py` | rosse | 62 · 140 |
| `test-nota-turno.py` · `test-domande-chiare.py` | rosse | 36 · 151 |
| `test-giro-da-solo.py` | 5 rossi (3 scene, 2 guasti finti che cercano righe nuove) | 31 verdi |
| `test-giro-domande.py` | 9 rossi (5 scene, 3 guasti finti che cercano righe nuove, N0) | **1 rosso: N0** |
Verdi anche: aperte, domanda, domanda-codice, riproponi, prevolo, spreco-token, titolo, nome-main, promesse, controlli-rotti, nastro-check, kit-check, allineamenti. Giro completo NON fatto (tuo limite).
- **`test-prove-nel-finto.py`: rosso, 1 errore**: `test-avvio-check.py` oltre il suo tetto di 170 s. Lanciata da sola è verde in 168 s col mio codice e in 171 s su 74d09583 senza la patch: sta già sul filo, non è la patch. Può far diventare rosso il giro completo: tocca a te decidere se alzare il tetto o accorciarla.
- Il rosso rimasto nel giro domande è **N0** («due in fondo»), già rosso in 4700065e. Con la riga 52 del giudice in `domande-chiare.py`: 40 su 40 (provato in un albero a parte).

## Rischi
- **Chat aperta col kit vecchio**: ha in testa «LAVORO FINITO». Lo Stop le chiede una volta sola di cercare e le dà il comando nuovo: un ultimo doppione, poi basta. Memoria vecchia letta senza guasti (provato).
- **Chat che non lancia `fine-turno.py`**: una coda dallo Stop resta possibile. Se il modo era acceso dal piano, si ferma senza dire perché.
- **`--cercato` detto senza cercare**: possibile, come prima con «Cercato:». Resta scritto nel registro.
- **Server acceso + voce libera** (caso L): nessuno risveglia la chat, e adesso resta verde (prima gialla). La regola è vecchia (C19 P8: con lavori in sottofondo niente sveglia). Non l'ho cambiata: dimmi se vuoi la sveglia quando nel piano c'è lavoro.
- **Registro enorme** (274 MB, il tuo): la risposta costa 4,2 s, prima 4,0 (una misura per parte). `titolo-giallo.py` adesso la chiede (tetto 10 s), solo quando il titolo andrebbe messo giallo. A macchina carica può scadere: non provato.
- **Tetto**: lo Stop riconosce ancora «mi fermo» nel messaggio (`FERMO_DETTO`): unica parola rimasta, serve a non ripeterlo.

## Da fare a te (righe tue o decisioni)
- `domande/SKILL.md:21`: al posto di «con «LAVORO FINITO» e sopra la riga «Cercato: …» (dove ho guardato; resta solo lavoro di Mario o di Fable)» → «dopo aver cercato altro lavoro (`tools/fine-turno.py --cercato "<dove e perché>"`: al programma, mai a Mario)».
- `domande/SKILL.md:22`: «solo in fondo la riga «📮 …»» → «in fondo il FONDO di `fine-turno.py`, lanciato dopo aver messo o tolto le sveglie».
- La sigla C24-zj l'ho scelta io: cambiala se è presa. Ho toccato l'intestazione «FONDO (…)» di `fine-turno.py`, vicino alle tue righe.
- **Per Mario, una scelta**: con una domanda già aperta la chat cerca ancora altro lavoro prima di fermarsi (20/12, B380)? Così è adesso, in silenzio. L'alternativa è fermarsi subito: meno token, ma perde i lavori che si potevano trovare.
