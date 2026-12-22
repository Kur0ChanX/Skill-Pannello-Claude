# C16 · Lista «aperte» e controllo di chiusura · in attesa del sì di Mario
B426 = 1 (Mario 22/12 21:21): costruirle tutte e due. Il sì che manca è a pubblicarle, col limite della guardia nominato.
Come: `aperte.py`, chiamato da `da-solo.py prompt`. «aperte» → la chat legge le chat ferme (list_sessions, 25 per volta) e aggiunge le cose di questo progetto; prima volta del giorno, nella chat capo: la lista di questo progetto da sola; controllo `buchi`: lavori senza voce, proposte senza domanda, voci che aspettano Mario fuori da «Aspetta Mario».
Guardia: `list_sessions` da 4 a 25 righe (E23: allora le righe erano enormi; il 22/12 circa 650 caratteri l'una).
Prova: `tools/test-aperte.py` verde; sui dati veri 6 buchi trovati in 0,04 s. Non provato: «aperte» dal vivo con 25 righe (la guardia di oggi lo ferma).
File: .claude/hooks/aperte.py · .claude/hooks/da-solo.py · .claude/hooks/guardia.py · kit/hooks/guardia.py · casa/elenco.txt · tools/test-aperte.py · tools/test-guardia.py
Mario 22/12 21:38: B427 = 2, «Ogni progetto ha il suo aperte» → dalla patch si tolgono `list_sessions` in `risposta()` e il cambio della guardia (restano aperte.py, da-solo.py, casa/elenco.txt, test-aperte.py). In coda dopo il controllo del kit (C19 giro 2).
