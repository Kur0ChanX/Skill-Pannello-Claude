# C21 momento 18 «arrivo nei progetti» (📋 Mario 23/12 08:48 «prova se si possono aggiungere tutte quelle prove nei giri»): brief per l'esecutore · 24/12 09:45

Sei un esecutore (motore Opus · impegno Extra, chiesto da Mario il 24/12). Il giudizio finale è della chat che ti lancia: tu costruisci, provi e dici dove il disegno non regge.

- Lavori SOLO in una copia: `git clone -q /tmp/claude-0/s/221577547265/scratchpad/pacchetto /tmp/claude-0/s/221577547265/scratchpad/w-arrivo/copia`. Il repo vero si legge soltanto.
- Tetto RIGIDO: 45 chiamate di strumenti. Alla 38 ti fermi e consegni, dicendo cosa manca.

## Obiettivo
Un pezzo nuovo del giro del kit che rifà a macchina, senza rete, quello che succede quando un kit nuovo arriva in un progetto di Mario (RVC, Jona Ordini…). È il momento in cui un errore costa di più: tocca i file di un progetto vero mentre lui lavora.

## Da leggere prima (a pezzi, con `grep -n`)
- La strada vera: `.claude/hooks/kit-aggiorna.py` (allo Stop, `--lavora`, `lavora()`, `prove()`, `fallito()`, `dire()`, `voce()`), `tools/installa-kit.py`, `tools/scarica-kit.py`, `docs/kit-progetto/LEGGIMI-AGGIORNA.md` (cosa PROMETTE a chi usa il kit: ogni promessa è un caso).
- La forma di un momento: `tools/giro-momento-uscita.py` e `tools/test-giro-uscita.py`; un kit VERO messo in un progetto finto con fonte `file://`: `tools/giro-momento-nascita.py`. Un banco dell'arrivo già fatto: `archivio/C24/rapporti/f18-ospite/banco.py` nel repo vero.
- L'aggancio: `tools/giro-notte.py`, `momento_a_parte(`, voce «arrivo nei progetti» di `MOMENTI` (oggi scoperta).

## I casi (lista di partenza: vale il codice, non questa lista)
1. Kit uguale a quello di casa → silenzio, nessun file toccato.
2. Kit nuovo, tutto verde → file scritti, UN commit locale, la chat lo sa al messaggio dopo; i file del progetto non cambiano.
3. Una prova del kit nuovo è rossa → i file tornano come prima, byte per byte; `ESITO-KIT.txt` lo dice; quel kit non si riprova.
4. Il lavoro muore a metà (dopo aver scritto alcuni file) → la volta dopo il progetto torna intero, mai mezzo kit.
5. Un file del kit che il progetto ha cambiato a mano → non si perde: finisce dove il codice promette (`DA-UNIRE.txt`).
6. Lavoro non salvato nel progetto (file sporchi, un commit a metà) → non finisce nel commit del kit e non si perde.
7. Fonte che dà un file rovinato o manca la rete → niente cambia, e dopo si riprova.
8. Progetto molto indietro (salta più kit) con file che il kit ha tolto (`casa/tolti.txt`) → aggiornato in un colpo, avanzi trattati come promette il codice.
9. Due chat dello stesso progetto insieme → un arrivo solo.
10. Un difetto in un file del progetto (B455) → il kit resta e l'avviso esce una volta.

## Regole del pezzo
- Se il codice vero fa diversamente dalla lista, vale il codice: adatta il caso e scrivilo.
- Un caso scopre un difetto vero? NON correggerlo: guasto aperto (nel modello cerca `APERTI`), con comando e uscita nel rapporto.
- Nessun caso «verde per forza». Per almeno 4 casi (fra cui 3, 4 e 5) rompi una riga del codice vero nella copia, guarda che il momento se ne accorge, poi rimetti il file com'era.
- Il momento dura meno di 60 secondi: il kit finto porta poche prove, non tutte. Solo cartelle temporanee, pulite alla fine dal programma stesso.
- Occhio alla macchina carica (C21-f): una scena non dipende mai da «quanto ci mette»; dove c'è un'attesa si aspetta il FATTO, con un tetto.
- Da consegnare: `tools/giro-momento-arrivo.py`, `tools/test-giro-arrivo.py`, l'aggancio in `tools/giro-notte.py`, le due righe in `casa/fuori-dal-kit.txt` in ordine alfabetico. Dopo il commit locale `python3 -I tools/classe-cambio.py HEAD~1 HEAD` deve dire «niente del kit».
- Prove, al massimo due insieme: `test-giro-arrivo.py`, `test-giro-notte.py`, `test-kit-pulito.py`, `test-file-snelli.py`.

## Vincoli
- Mai sul repo vero: né comandi di git che scrivono, né hook lanciati lì. Mai rete vera, niente push, niente messaggi ad altre chat, niente altri aiutanti.
- MAI un giro completo (`tutte-le-prove.py`, `giro-notte.py`). Prove al massimo due insieme: la macchina ha 4 processori e ci lavoriamo in quattro.
- `docs/kit-progetto/VERSIONE`, `MANIFESTO.json`, `IMPRONTE.txt`, `casa/pulito-eccezioni.txt`, `.claude/hooks/guardia.py` non si toccano.
- I comandi vietati (`docs/kit-progetto/REGOLE.md` «Divieti»: forzature di git, cancellazioni ricorsive, processi fermati a mano) non si usano né si ottengono per un'altra strada (nemmeno `shutil.rmtree` fuori dalle cartelle temporanee delle prove). Un controllo ti ferma: lo scrivi e vai avanti col resto.
- Repo pubblico: niente nomi di persone, indirizzi, telefoni, chiavi. Ore nei file mai a stima: `date`.

## Consegna, in `/tmp/claude-0/s/221577547265/scratchpad/w-arrivo/`
`arrivo.patch` (`git diff` dal commit di partenza della copia), `stato.md` scritto dall'inizio e aggiornato a ogni caso. Rapporto finale corto: tabella dei casi (cosa prova · esito), scostamenti dalla lista col perché, difetti veri trovati, i casi rotti apposta, cosa NON hai provato, quanto dura.
