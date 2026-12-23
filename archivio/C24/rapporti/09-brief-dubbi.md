# C24 F1 · Brief per l'esecutore: i tre dubbi rimasti dalla rilettura

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f1-dubbi/`

## Da dove parti
Un analista ha riletto riga per riga i cambi fra il Kit 124 (commit `b664e09`) e il Kit 125: `archivio/C24/rapporti/03-lettura.md`. I 9 difetti provati sono già corretti. Restano i 3 «Dubbi» del suo § 3: lui non ha saputo dire se sono difetti. I suoi script (`motore.py`, `vero_motore.py`, `prom.sh`, `fg.sh`) forse sono ancora sotto `/tmp/claude-0/s/221577547265/scratchpad/` (`find`, sola lettura); se non ci sono, rifalli.

## Il metodo, uguale per i tre (un commit per dubbio)
1. Rifai il caso su un progetto finto: cosa fa il programma oggi, cosa faceva nel Kit 124 (`git show b664e09:<file>`).
2. È un difetto o una scelta? Lo decide lo SCOPO del programma, non il gusto: leggi la testa del file, i commenti lì accanto, la sua prova (`tools/test-<nome>.py`: c'è un caso che vuole proprio quel comportamento?), il messaggio del commit che ha scritto quelle righe (`git log -S`), `docs/ERRORI.md`.
3. Scelta voluta → niente codice: dimmelo con la prova (file:riga, commit). Difetto → la correzione più piccola che toglie la causa, prova rossa-poi-verde nel suo file di prova, e cosa costa (tempo dell'hook, casi che cambiano).

## I tre dubbi
1. `.claude/hooks/fermo-fable.py:87-93`. Motore cambiato a metà risposta, poi oltre 300 KB di registro o un avviso di sistema ancora col motore vecchio → l'hook dice il motore vecchio; il 124 diceva quello scelto. Nei fatti veri non è mai successo (13 cambi, 48 messaggi dopo, 0 sbagliati). Domande: quale dei due ha ragione quando non sono d'accordo? È una regressione del 125? Un errore qui cosa fa a Mario (un fermo sbagliato, o un fermo che manca)?
2. `.claude/hooks/promesse.py:141`. `perse` confronta solo con l'ultimo commit: una promessa tolta e salvata dà rosso; un commit dopo dà «in ordine». Domanda decisiva: chi lancia `--controlla` e QUANDO (quale evento in `.claude/settings.json`, sola lettura)? Fra un commit e il controllo può infilarsi un altro commit? Guarda quello automatico della scorta (`.claude/hooks/scorta.py` fa un commit a ogni messaggio di Mario: sul ramo o su una scorta?) e i commit doppi nello stesso turno. Costruisci il caso: promessa tolta, commit, un secondo commit qualunque, poi `--controlla`. Se la promessa si perde in silenzio, è un difetto: il confronto va fatto con un punto fermo (l'ultimo stato controllato, o il ramo su GitHub), non con «il commit prima». Scegli il punto fermo che non dà falsi rossi dopo una promessa chiusa davvero.
3. `.claude/hooks/foto-check.py`, voce «grafica» della configurazione del progetto scritta come testo (`"web"`) e non come elenco (`["web"]`): ignorata senza dirlo. Chi scrive quella voce è una persona: un testo solo va letto come elenco di una voce; un valore che non è né testo né elenco va detto (una riga di avviso), non ingoiato.

## Cosa mi riporti (al massimo 40 righe)
Per dubbio: DIFETTO o SCELTA con la prova; se difetto, file:riga cambiate, rossa-poi-verde, il costo. Patch nella CARTELLA: `dubbio-1.patch`, `dubbio-2.patch`, `dubbio-3.patch` (solo quelli corretti) e `tutto.patch`. Le prove rilanciate: N verdi su M. Cosa NON hai provato.
