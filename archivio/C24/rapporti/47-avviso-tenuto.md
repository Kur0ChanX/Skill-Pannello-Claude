# 47 · C24-h: l'avviso «finito → piani-finiti» contro un file tenuto apposta (24/12)

Fatto da me, senza aiutante (9 righe). Copia: `scratchpad/mio-scorta/copia` (ha dentro anche la patch di C24-g, che non tocca questi due file: uguali alla punta prima del cambio).

## Da dove nasce
- `aperte.py › buchi()` (controllo B426, «cose che nessun elenco tiene»): un file in `docs/lavori-in-corso/` il cui numero C non compare in `docs/DA-FARE.md` → «Finito → docs/piani-finiti/; non finito → la sua voce».
- In RVC `tools/chiudi-problema.py --sposta` (programma loro, nel kit non c'è) tiene il file finché lo cita la consegna di una chat aperta. Il lavoro è finito, la voce è chiusa, il file non si può spostare: nessuna delle due uscite vale, l'avviso torna a ogni turno.
- Non è un difetto del controllo: quel file davvero non sta in nessun elenco. Mancava l'uscita giusta nel testo. Sono due regole che si scontrano, non un buco: si corregge il testo, nessun controllo nuovo.

## La strada
Un lavoro finito che aspetta di essere spostato è una cosa in sospeso: vuole la sua riga in Da fare. Il controllo la accetta già (cerca il numero C in tutto il Da fare). Cambia solo il testo dell'avviso, che ora nomina la terza uscita. Strade scartate e perché: nella proposta.

## Prove (nella copia)
- Prima del cambio, con i 2 controlli nuovi: «Cose aperte: 1 ROSSI» (rosso: «l'avviso dice anche la terza uscita»; verde già prima: «la riga di Da fare col numero C del lavoro tenuto spegne l'avviso, gli altri restano»).
- Dopo: `test-aperte.py` «TUTTO VERDE»; le altre 19 prove che nominano `aperte` o `da-solo.py` verdi (le più lunghe: `test-avvio-check.py` 87 s, `test-giro-da-solo.py` 49 s).
- Nessun altro file legge il testo dell'avviso (`grep` in `.claude`, `tools`, `docs/kit-progetto`, `casa`).

- Giro completo in una copia con tutte e otto le proposte insieme (24/12 07:04-07:14): «113 prove · 113 verdi · 0 rosse · 592 s (4 alla volta)», uscita 0.

## Non fatto
Niente a RVC Main: avevano scritto «non serve risposta»; la riga nel loro Da fare la possono scrivere già oggi.
