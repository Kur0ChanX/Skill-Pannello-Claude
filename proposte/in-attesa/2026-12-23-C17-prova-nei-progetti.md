# C17 · La prova della pagina che accende il kit deve girare anche nei progetti (E97)

**Cosa è successo** (23/12/2026 10:12): il robot pubblico ha fermato il Kit 124. `tools/test-primo-messaggio.py` legge `casa/tolti.txt`, che esiste solo nella casa del kit: nel progetto finto si rompe.
**Correzione**: una riga. Il controllo su `casa/tolti.txt` vale solo dove quel file esiste. Gli altri 7 controlli restano uguali.
**Prove**: prima rossa nel progetto finto (FileNotFoundError), dopo 81 prove su 81 verdi nel progetto finto fatto dalla copia pubblica; nella casa resta verde e controlla ancora `casa/tolti.txt`.

File: `tools/test-primo-messaggio.py`.
