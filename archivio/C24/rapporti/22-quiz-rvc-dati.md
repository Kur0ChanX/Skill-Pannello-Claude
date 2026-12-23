# C24-e · Quiz di memoria annullati in RVC: i dati di RVC Main (r135, risposta del 24/12, letti dalle tabelle `docs/misure/c575-serie-*.md` di RVC)

Domanda di Mario (23/12 23:56, con la foto di «Accessi r5»): «i quiz di memoria mi danno sempre errore è normale?». Il programma del quiz (`tools/quiz-riassunto.py`) vive solo in RVC.

## Dal 17/12 al 23/12
48 quiz in tabella · 29 con voto (tutti fra 8 e 10, «valido») · 19 annullati.

| motivo scritto | quanti | cosa vuol dire |
|---|---|---|
| «lettura vietata» | 16 | lo scrive il programma stesso quando vede una chiamata che non è la sua |
| · `prepara` non era DA SOLO nel comando (`prepara 2>&1 \| head`, `\| cut`, `date && prepara`) | 6 | Concierge 18/12 · Accessi 19/12 · v3 21/12 · Principale 22/12 · Main 23/12 · v3 23/12 |
| · il salvataggio delle risposte (`cat > docs/misure/quiz-…-risposte.md <<EOF`) | 2 | Principale 18/12 · Main 23/12 |
| · altre chiamate di lavoro in mezzo (git status, sed, vitest, ReadNotifications, ponte) | 8 | v3 ×4 · Main ×2 · Officina · Concierge |
| «non lanciato come prima azione» | 1 | v3 18/12 |
| «non finito: è arrivato il riassunto 92» | 1 | Main 23/12 |
| «commit delle risposte fermato dal controllo automatico della sessione» | 1 | è quello della foto (Accessi r5, 23/12, commit delle 07:52): una volta sola |

«Lettura vietata» è in tabella dal 10/12.

## Fuori dalle tabelle
In RVC Main dal riassunto 98 al 134 il quiz non parte proprio: «NIENTE QUIZ: il tratto in stato.json finisce prima del riassunto N (la parte A del riassunto N+1 non è passata)»; il ponte dice «`prima` non era partito». RVC Main non sa ancora perché.

## Cosa NON so
- Il testo esatto del rifiuto della foto: sta nel registro di Accessi (session_01WTjqUxWiYxStdd9VJMLXgm), che il 24/12 alle 01:00 circa non riceve messaggi (sessione ferma).
- Perché in Main `prima` non parte. Ipotesi mia: fermato per tempo (il muro misurato qui il 23/12, `17-registro-che-cresce-rapporto.md`). Chiesti a RVC Main il 24/12: peso del registro, durate nel diario del ponte, tempo massimo dell'hook.

## Lettura mia (da provare dove dice «ipotesi»)
- Fatto: 16 annullati su 19 li decide il programma del quiz, non i permessi.
- Ipotesi: 6 nascono da due regole che si scontrano: il quiz vuole `prepara` da solo, le regole dei token e l'abitudine accorciano ogni uscita con una coda (`| cut`, `| head`).
- Il quiz è un termometro: annullato = quel riassunto resta senza voto. La memoria la tengono il ponte e il file del lavoro. Ma ogni quiz annullato ha già speso l'aiutante che lo prepara.
