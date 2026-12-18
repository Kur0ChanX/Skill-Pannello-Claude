# C17 · O2 parte (f) dall'Officina r3 (18/12): `tools/test-kit-check.py` intero del Kit 82

- Arrivato con un messaggio solo, compresso con gzip e poi in base64 (così il trasporto non cambia `›`, `<`, `>`, `&`).
- Controllo: 25.095 byte, sha256 `6368180ea20713fafc396794f5598c9a329825a6ccdf405b36469d45a48f3aa9`, uguale a quella del messaggio e a quella in `../09-kit82-differenze.md` (riga 12).
- Chiocciole: 3, tutte nella riga d'import `@docs/kit-progetto/REGOLE.md` (le stesse del file di questo repo); nessun indirizzo di posta.
- Programma: `estrai-k82.py` nella scratchpad della chat Casa del Kit r4 (fuori dal repo): prende il messaggio dal registro, toglie gli spazi, decodifica e controlla la sha256.
