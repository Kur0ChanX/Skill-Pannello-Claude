# C24 F4 · Il ponte riparte dal suo stato (strada A): rapporto dell'esecutore (Opus, notte 23-24/12, 236 mila token)

Brief: `18-brief-ponte-a-pezzi.md`. Patch copiate in `archivio/C24/rapporti/f4-pezzi/`: `pezzi.patch` (sopra ponte-tutto) e `ponte-tutto.patch` (da `0a4f308`, 891 righe; applicata in un clone pulito dà lo stesso albero). **NON ancora rilette da me**: prima di metterle in `proposte/in-attesa/` le rileggo per intero e rifaccio io uguaglianza e una misura.
**Esito detto dall'esecutore: pezzi 1, 2 e 3 fatti. Rigiocati tutti i 72 confini del registro vero: uscite identiche alla lettura intera. `prima` e `dopo` non crescono più col registro.**

## Pezzo 1 · `prima` a pezzi
- `ponte-riassunto.py`: nel pronto la voce «ripresa» (`:368`): formato, cartella, `da`, byte, impronta (64 KB prima del punto più la riga che comincia lì), somme (`somma` `:348`: scritti, letti, codici di `lavoro.py`, voci B, ultimi 3 messaggi, ultimo titolo) e confini. Pronto vero: circa 60 kB.
- `riparti` (`:389`) controlla tutto; se una cosa non torna, `prepara` (`:451`) legge tutto e riscrive lo stato. Scrittura con file temporaneo e `os.replace`, com'era già.
- `cerca-chat.py`: `dal_punto` (`:89`), `leggi` da un byte (`:100`), `visti_mario` in `pezzi` (`:447`), `voci_prima` in `indice` (`:676`).
- Nessuna parte del registro resta a lettura intera, se lo stato torna.

## Pezzo 2 · `dopo` e `dopo2`
`pronto_per` (`:478`) e `rifatto` (`:493`, `--a-mano`) leggono dalla ripresa in poi. Tratto diverso da quello del pronto, o pronto che manca: come oggi.

## Pezzo 3 · Prove
1. **Uguaglianza** (`banco/rigioca.py`, codice finale contro «ponte-tutto»): `prima` 72/72, `prima` ripetuto a metà tratto 72/72, `dopo` 72/72, `dopo2` 72/72, `dopo --a-mano` 72/72, `dopo2 --a-mano` 72/72, `erede` 72/72. Per `prima` uguali anche pronto (senza «ripresa»), diario (senza `ms`) e storia. Ripartito dallo stato 71 volte su 72 (a metà tratto 70): il primo tratto non ha un confine prima.
   - Un giro precedente aveva dato una differenza al confine 56 (`dopo2`): era il banco, che riscriveva il file d'ingresso mentre il codice VECCHIO lo leggeva. Riprodotto, corretto, rigiocato tutto da capo: zero differenze.
   - Nel banco sono fissati ora, fetch, contatore delle versioni, `porta`, limite `OLTRE`, date dei file del lavoro e ordine dei pari punti.
2. **Casi brutti** (`test-ponte-riassunto.py:869` e seguenti): i 7 chiesti, più registro ripartito, campi sbagliati, diario perso, messaggio riscritto in fondo. Su «ponte-tutto» ERRORI: 18, adesso ERRORI: 0. «Due `prima` di fila» era verde anche prima.
3. **Misura** (3 lanci; tra parentesi il vecchio, 1 lancio, stessa macchina):

| registro | `prima` quieta | `dopo` quieta | `prima` carica | `dopo` carica | memoria `prima` / `dopo` |
|---|---|---|---|---|---|
| ×1 211 MB | 0,2 s (4,6) | 0,1-0,2 (2,7) | 0,3 (9,5) | 0,2-0,3 (8,1) | 29 / 26 MB (460 / 448) |
| ×2 423 MB | 0,2 (9,8) | 0,1 (7,2) | 0,3-0,4 (19,4) | 0,2-0,3 (11,0) | 29 / 26 (893 / 873) |
| ×3 635 MB | 0,2 (13,8) | 0,1 (10,6) | 0,4 (24,0) | 0,3 (17,3) | 29 / 26 (1.326 / 1.302) |

   `dopo2`: 0,2 s quieta, 0,4-0,5 carica. Il `git fetch` qui va su un repo locale: dal vivo si aggiunge la rete.
4. `cerca-chat.py` a mano cerca ancora in tutta la chat (provato con una parola del primo tratto).
- Le 9 prove che nominano i file toccati: 9 su 9.

## Fatti che correggono il brief
- **Il punto salvato è l'inizio del tratto**, non dove si è finito di leggere: con la fine, un secondo `prima` sullo stesso tratto dava per vecchie le voci B nuove. Costo: ogni giro rilegge anche il tratto prima (4 MB).
- I file di `lavoro.py` si cercano sul disco di adesso: nello stato vanno i codici, non i file.
- **Il ponte vecchio non è ripetibile byte per byte**: nell'indice le voci a pari punti escono a caso (4 lanci, 4 uscite diverse); anche i file del lavoro con la stessa data. Non corretto.

## Rischi aperti (detti dall'esecutore)
- **La lettura intera serve ancora al primo giro dopo l'installazione** e quando lo stato non torna: oltre circa 800 MB (stima) può passare i 30 s, l'hook verrebbe fermato, lo stato non si scriverebbe e il giro dopo sarebbe uguale. Conviene installarla presto; una difesa per quel caso non c'è.
- Chi cambia le regole che riempiono le somme deve alzare `FORMATO` (`:325`): nessun controllo lo impone.

## Non provato
L'hook in un riassunto vero; il registro di RVC; la ripresa con righe rimaste solo nella storia; l'interruzione vera a metà scrittura (solo il JSON rotto); il giro completo delle prove del kit.
