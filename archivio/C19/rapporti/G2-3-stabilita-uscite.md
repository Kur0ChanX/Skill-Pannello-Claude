# G2-3 · Stabilità delle uscite del kit

In una riga: dal Kit 85 al 120, 17 uscite su 36 (47%) hanno cambiato almeno un file già cambiato nell'uscita prima, 27 su 36 (75%) un file già cambiato in una delle 3 prima; mediana fra due uscite 33 minuti.

## Fonti e metodo

- Kit 83-108: commit «Kit N» di questo repo (`git log --all`); 109-120: `github.com/Kur0ChanX/kit-ynoy`, ramo `claude/kit-ramo-definitivo` (punta 8249187, letta il 22/12).
- File cambiati = impronte sha256 diverse (o file aggiunto/tolto) in `docs/kit-progetto/MANIFESTO.json` fra un kit e il precedente. Scartati VERSIONE, MANIFESTO, IMPRONTE, pubblicata.json e REGOLE.md se cambia solo la riga 1.
- «Già cambiato» = stesso file nei due kit: non dice se la modifica è davvero una correzione.
- Kit 77-82 (18-19/12): commit «Kit N» non trovati (in `git log` il kit 82 compare solo come arrivo da altri repo). Contati i kit 83-120, tutti presenti.
- Con questo metodo: 21/12 = 16 kit (83-98), 22/12 = 22 kit (99-120); il brief ne dava 18 e 26. La differenza non è spiegata.
- Script: /tmp/claude-0/s/221577547265/scratchpad/g2-3/t.py

## Tabella dei kit

Due kit per riga. File = file cambiati; Min = minuti dal precedente; Prima / 3 prima = quanti di quei file erano già cambiati.

| Kit | Ora | File | Min | Prima | 3 prima | Kit | Ora | File | Min | Prima | 3 prima |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 83 | 21/12, 09:48 | - | - | - | - | 102 | 22/12, 01:17 | 5 | 11 | 0 | 2 |
| 84 | 21/12, 10:21 | 3 | 33 | - | - | 103 | 22/12, 01:50 | 52 | 33 | 3 | 7 |
| 85 | 21/12, 12:38 | 2 | 136 | 0 | 0 | 104 | 22/12, 02:01 | 6 | 10 | 1 | 1 |
| 86 | 21/12, 15:16 | 5 | 158 | 0 | 0 | 105 | 22/12, 02:09 | 4 | 8 | 0 | 1 |
| 87 | 21/12, 15:57 | 70 | 41 | 3 | 6 | 106 | 22/12, 08:08 | 8 | 359 | 0 | 3 |
| 88 | 21/12, 18:20 | 11 | 143 | 10 | 10 | 107 | 22/12, 08:24 | 4 | 16 | 0 | 1 |
| 89 | 21/12, 18:40 | 10 | 19 | 0 | 5 | 108 | 22/12, 08:44 | 18 | 20 | 0 | 0 |
| 90 | 21/12, 19:03 | 1 | 24 | 1 | 1 | 109 | 22/12, 09:26 | 0 | 43 | 0 | 0 |
| 91 | 21/12, 19:20 | 6 | 16 | 0 | 2 | 110 | 22/12, 09:42 | 7 | 15 | 0 | 6 |
| 92 | 21/12, 20:19 | 6 | 60 | 2 | 2 | 111 | 22/12, 09:54 | 3 | 13 | 0 | 0 |
| 93 | 21/12, 21:10 | 28 | 51 | 1 | 3 | 112 | 22/12, 10:04 | 2 | 10 | 0 | 2 |
| 94 | 21/12, 21:50 | 16 | 40 | 6 | 7 | 113 | 22/12, 10:31 | 1 | 27 | 0 | 0 |
| 95 | 21/12, 22:23 | 5 | 33 | 0 | 1 | 114 | 22/12, 15:46 | 4 | 315 | 0 | 0 |
| 96 | 21/12, 22:39 | 1 | 16 | 1 | 1 | 115 | 22/12, 16:52 | 3 | 65 | 0 | 0 |
| 97 | 21/12, 23:26 | 12 | 47 | 0 | 4 | 116 | 22/12, 17:23 | 3 | 31 | 3 | 3 |
| 98 | 21/12, 23:46 | 11 | 20 | 3 | 3 | 117 | 22/12, 17:49 | 6 | 27 | 1 | 1 |
| 99 | 22/12, 00:06 | 8 | 19 | 3 | 3 | 118 | 22/12, 18:24 | 8 | 35 | 0 | 0 |
| 100 | 22/12, 00:42 | 10 | 36 | 1 | 2 | 119 | 22/12, 19:43 | 3 | 78 | 2 | 3 |
| 101 | 22/12, 01:06 | 6 | 24 | 1 | 4 | 120 | 22/12, 20:21 | 4 | 39 | 1 | 1 |

## Conteggi

| Giorno | Kit | Con un file del kit prima | Con un file di uno dei 3 prima | Mediana minuti | Mediana file |
|---|---|---|---|---|---|
| 21/12 (83-98) | 16 | 8 su 14 | 12 su 14 | 40 | 6 |
| 22/12 (99-120) | 22 | 9 su 22 | 15 su 22 | 27 | 4,5 |
| Tutti | 38 | 17 su 36 | 27 su 36 | 33 | 6 |

- Kit 83 non ha un precedente disponibile; il Kit 84 ha il confronto col 83 ma nessun elenco di file precedente. Per i Kit 85 e 86 i «3 prima» sono meno di 3; dal Kit 87 in poi: 17 su 34 e 27 su 34.
- Kit 109 (primo dal repo pubblico): 0 file cambiati rispetto al 108.

## I 15 file cambiati in più kit

(hooks e skills stanno sotto `.claude/`; skills/<nome> = il suo SKILL.md; a pari merito elencati tutti)

- in 16 kit: skills/domande
- in 9 kit: hooks/ponte-riassunto.py
- in 8 kit: docs/kit-progetto/REGOLE.md
- in 7 kit: hooks/avvio-check.py, hooks/da-solo.py, hooks/domande-chiare.py, skills/fable-opus
- in 6 kit: hooks/titolo-giallo.py, skills/compattazione, skills/nuova-funzione, tools/test-da-solo.py, tools/test-domande-chiare.py, tools/test-ponte-riassunto.py
- in 5 kit: skills/cambio-account, skills/chat-parallela, skills/pr, tools/fine-turno.py, tools/test-avvio-check.py, tools/test-fine-turno.py

Non guardato: contenuto delle modifiche (correzione o funzione nuova); messaggi dei commit di lavoro; Kit 77-82; installazioni nei progetti.
