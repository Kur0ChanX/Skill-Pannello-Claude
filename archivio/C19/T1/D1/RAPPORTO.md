# C19 · T1 · D1 — `da-solo.py` sulla regola del 19/12

Stato: in corso (scritto man mano).

## Base
- Copia: `/tmp/claude-0/s/221577547265/scratchpad/t1-d1/repo`, HEAD `39d343a`, origin = GitHub, niente push.
- Prova di oggi sul codice di oggi: TUTTO VERDE (comando: `python3 -I tools/test-da-solo.py`).

## Passo 1 · prova rossa (fatta)
- Casi nuovi e vecchi riscritti in `tools/test-da-solo.py`, girati sul `da-solo.py` di oggi: ROSSO, uscita 1, 22 casi sbagliati. Uscita intera in `rossa-prima.txt`.
- I 4 casi nuovi verdi anche sul codice di oggi (giusto: la regola vecchia faceva già così): 🛑 nuova → niente sveglia; «LAVORO FINITO» → niente sveglia; giro a vuoto dopo «LAVORO FINITO» → spento; «ferma» → spento.
