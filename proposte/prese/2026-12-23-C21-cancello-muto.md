# C21 · Il controllo del «fatto» non si accorge delle prove messe accanto al codice

**Cosa è successo** (23/12/2026, trovato dal giro del kit, momento «fine turno»): il controllo che ferma un «fatto» senza prova cerca le prove solo in `tests/`, `test/` o `package.json`. Dove stanno accanto al codice (`x.test.ts` dentro una zona di `.claude/zone-codice.txt`) tace sempre: qui, nella casa del kit, non ha mai lavorato.
**Esperimento**: stessa chat finta, 4 copie. Com'è: tace. Con una cartella `tests/`: ferma. Con la correzione: ferma il «fatto» senza prova e lascia passare quello giusto.
**Correzione**: guarda anche i file di prova dentro le zone del codice, e conta `claude plugin test` come prova. In più due rimandi della skill `nuova-funzione` a skill che non viaggiano col kit dicono «del progetto, se c'è».
**Prove**: `tools/test-cancello-fatto.py` 62 controlli verdi; senza la correzione «prove accanto al codice» è rossa.

File: `.claude/hooks/cancello-fatto.py`, `tools/test-cancello-fatto.py`, `.claude/skills/nuova-funzione/SKILL.md`.
