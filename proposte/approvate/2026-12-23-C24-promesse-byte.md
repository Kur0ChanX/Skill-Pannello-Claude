# C24 F1b: prima dell'uscita, corretto un difetto della correzione C21 (promesse tolte dall'ultimo commit) approvata con B446 (stesso Kit 125), trovato dalla rilettura indipendente.
# Con un carattere non UTF-8 nel Da fare (di adesso o di prima dell'ultimo commit) il controllo delle promesse cadeva zitto e usciva come «tutto in ordine»: ora legge lo stesso, e un guasto del controllo chiesto a mano si dice (uscita 3). Da hook un guasto continua a non fermare la chat. Mario, 23/12 16:12: correzioni dalla radice.
Sì di Mario 23/12/2026 15:47: «b 446 1»
- .claude/hooks/promesse.py
- tools/test-promesse.py
