# C21 momento 19 «pulizia dei rami» (📋 Mario 23/12 08:48 «prova se si possono aggiungere tutte quelle prove nei giri»): brief per l'esecutore · 24/12

Sei un esecutore (motore Opus · impegno Extra, chiesto da Mario il 24/12). Il giudizio finale è della chat che ti lancia: tu costruisci, provi e dici dove il disegno non regge.

- Lavori SOLO in una copia: `git clone -q /tmp/claude-0/s/221577547265/scratchpad/pac-ritocchi /tmp/claude-0/s/221577547265/scratchpad/w-rami/copia`. Il repo vero si legge soltanto.
- Tetto RIGIDO: 45 chiamate di strumenti. Alla 38 ti fermi e consegni, dicendo cosa manca.

## Obiettivo
Un pezzo nuovo del giro del kit che rifà a macchina, senza rete, la notte su GitHub: il robot «Pulisci le scorte» raccoglie i messaggi di Mario dai rami di scorta (`scorta-…`), li porta nell'archivio del ramo di lavoro e solo dopo cancella i rami. È l'unico punto del kit che cancella rami da solo: un errore qui perde lavoro o messaggi per sempre.

## Da leggere prima (a pezzi, con `grep -n`)
- La strada vera: `.github/workflows/pulisci-scorte.yml` (l'ORDINE dei passi e cosa succede se uno fallisce), `tools/archivio-messaggi.py` (`--scrivi`), `tools/pulisci-scorte.py` (`--unite`, `--elenco`, `--cancella`, `--consumo`), `lavoro_della_scorta` e `sessioni_attive` in `.claude/hooks/scorta.py`.
- Cosa PROMETTE: `docs/kit-progetto/REGOLE.md` «Rami e PR», l'eccezione C450/C469. Ogni promessa è un caso.
- Cosa provano già `tools/test-pulisci-scorte.py` e `tools/test-archivio-messaggi.py`: NON rifarlo. Il momento prova la notte INTERA, coi passi in fila, e più notti di seguito.
- La forma di un momento: `tools/giro-momento-uscita.py`, `tools/test-giro-uscita.py`; le scorte vere fatte dall'hook in un progetto finto: `tools/giro-momento-salvataggio.py`.
- L'aggancio: `tools/giro-notte.py`, `momento_a_parte(`, voce «pulizia dei rami» di `MOMENTI` (oggi scoperta).

## I casi (lista di partenza: vale il codice, non questa lista)
1. Una chat chiusa, scorta già tutta nel ramo → i messaggi sono nell'archivio, poi la scorta sparisce.
2. Una chat aperta (registro delle sessioni) → la sua scorta resta, anche se è già nel ramo.
3. Una scorta con lavoro che nel ramo non c'è → resta, ed è nell'elenco che una persona legge.
4. Una scorta col solo commit automatico e un messaggio di Mario mai arrivato nell'archivio → prima il messaggio arriva, poi si cancella; se l'archivio fallisce quella notte, la scorta resta.
5. Un commit nuovo arriva sulla scorta fra lo sguardo e la cancellazione → resta.
6. Il ramo di lavoro si muove mentre il robot scrive l'archivio (una chat fa push) → niente si perde, da una parte e dall'altra.
7. Due notti di fila → la seconda non raddoppia messaggi e non tocca altro.
8. Il ramo di lavoro, `main`, i `versione-vNN` e i rami di altri nomi non si toccano mai.
9. Un testo che pare una chiave dentro un messaggio → nell'archivio arriva coperto.
10. Una scorta di oltre 30 giorni: cosa promette la regola e cosa fa il codice.

## Regole del pezzo
- Se il codice vero fa diversamente dalla lista, vale il codice: adatta il caso e scrivilo.
- Un caso scopre un difetto vero? NON correggerlo: guasto aperto (nel modello cerca `APERTI`), con comando e uscita nel rapporto.
- Nessun caso «verde per forza». Per almeno 4 casi (fra cui 2, 3 e 5) rompi una riga del codice vero nella copia, guarda che il momento se ne accorge, poi rimetti il file com'era.
- Il momento dura meno di 60 secondi. Solo cartelle temporanee, pulite alla fine dal programma stesso.
- Occhio alla macchina carica (C21-f): una scena non dipende mai da «quanto ci mette»; dove c'è un'attesa si aspetta il FATTO, con un tetto.
- Da consegnare: `tools/giro-momento-rami.py`, `tools/test-giro-rami.py`, l'aggancio in `tools/giro-notte.py`, le due righe in `casa/fuori-dal-kit.txt` in ordine alfabetico. Dopo il commit locale `python3 -I tools/classe-cambio.py HEAD~1 HEAD` deve dire «niente del kit».
- Prove, al massimo due insieme: `test-giro-rami.py`, `test-giro-notte.py`, `test-kit-pulito.py`, `test-file-snelli.py`.

## Vincoli
- Mai sul repo vero: né comandi di git che scrivono, né hook lanciati lì. Mai rete vera, niente push, niente messaggi ad altre chat, niente altri aiutanti.
- MAI un giro completo (`tutte-le-prove.py`, `giro-notte.py`). Prove al massimo due insieme: la macchina ha 4 processori e ci lavoriamo in quattro.
- `docs/kit-progetto/VERSIONE`, `MANIFESTO.json`, `IMPRONTE.txt`, `casa/pulito-eccezioni.txt`, `.claude/hooks/guardia.py` non si toccano.
- I comandi vietati (`docs/kit-progetto/REGOLE.md` «Divieti»: forzature di git, cancellazioni ricorsive, processi fermati a mano) non si usano né si ottengono per un'altra strada (nemmeno `shutil.rmtree` fuori dalle cartelle temporanee delle prove). Un controllo ti ferma: lo scrivi e vai avanti col resto.
- Repo pubblico: niente nomi di persone, indirizzi, telefoni, chiavi. Ore nei file mai a stima: `date`.
- Per cancellare un ramo nelle scene si usa SOLO il programma del kit contro un'origine finta (`file://`) dentro la cartella temporanea della scena: mai contro GitHub.

## Consegna, in `/tmp/claude-0/s/221577547265/scratchpad/w-rami/`
`rami.patch` (`git diff` dal commit di partenza della copia), `stato.md` scritto dall'inizio e aggiornato a ogni caso. Rapporto finale corto: tabella dei casi (cosa prova · esito), scostamenti dalla lista col perché, difetti veri trovati, i casi rotti apposta, cosa NON hai provato, quanto dura.
