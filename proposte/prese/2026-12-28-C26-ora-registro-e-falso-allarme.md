# Registro del kit con l'ora sbagliata, e un controllo che si ferma sul testo (C26)

## Cosa è successo
Detto da SPA Main il 28/12 alle 05:59, primo giorno col Kit 142 arrivato da solo.
1. `~/.kit-ynoy/registro.txt` segna «28/12 03:34:43 kit 142 acceso»: erano le 04:34 italiane. Le macchine del cloud vanno in UTC e il registro non lo dice.
2. «Regole delle prove» ha fermato un comando che non lanciava prove: scriveva un file di testo con dentro «playwright test».

## Causa
1. `.claude/kit/guscio.py`, `nota()`: usa l'ora della macchina.
2. `.claude/hooks/regole-prove.py`: cerca il nome del comando in tutto il testo, anche in quello scritto dentro un file.

## Correzione proposta
1. Ora italiana; se la macchina non conosce i fusi, UTC con scritto «UTC».
2. Il testo scritto in un file non conta. Conta ancora se lo esegue una shell o un programma che lancia comandi.

## Prova
In una copia: due prove nuove, rosse sul codice di oggi («28/12 05:02:49», «dentro un testo scritto in un file») e verdi con la correzione. Quattro casi veri restano fermati (giro dopo il testo, testo dato a bash, passato a sh, python che lancia).

Rossa (codice del kit): aspetta il sì di Mario.

PRONTA dal 28/12 (C34), non applicata: `archivio/C34/4-ora-registro-e-falso-allarme.patch`.

Giro intero in una copia con le patch 1, 3 e 4 insieme, sopra bfb0f635: 119 verdi su 119 (28/12 06:48). Domanda a Mario: B520.
