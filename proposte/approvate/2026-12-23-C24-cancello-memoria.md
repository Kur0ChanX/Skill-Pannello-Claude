# C24 F1h: prima dell'uscita, corretto un difetto della correzione C21-cancello-muto approvata con B446 (stesso Kit 125, stessi file).
# Il cancello del «fatto» rileggeva tutto il registro a ogni fine turno (1,9 s a 205 MB, in crescita): ora legge solo il pezzo nuovo. Mario, 23/12 16:12: correzioni dalla radice.
Sì di Mario 23/12/2026 15:47: «b 446 1»
- .claude/hooks/cancello-fatto.py
- tools/test-cancello-fatto.py
