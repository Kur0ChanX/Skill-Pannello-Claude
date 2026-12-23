# C24 · 01 · Gli hook nuovi rifatti passare sui fatti veri

In una riga: da riempire (rigioco ancora in corso)

## Come è stato provato
- Vecchio = codice di b664e09, nuovo = codice di 6bba1fc, sugli STESSI documenti: a ogni evento il clone sta al commit di quel momento, con orologio finto e rete staccata (`unshare -n`). Attrezzo: `c24-vero/rigioca.py`; confronto: `c24-vero/confronta.py`, `vedi.py`.
- Guardia e piano: 5.686 comandi Bash veri distinti, un processo per ognuno (`bash_veri.py`, `bash_diff.py`).
- File di chiavi: 2.715 commit veri dal 17/12, 6.300 versioni di file (`commit_veri.py`).

## Differenze, hook per hook
1. domande-chiare · Stop · «DOMANDA B377 · 🔁 te la ripropongo…» rifatta intera senza che l'utente avesse scritto (riga 39201, 21/12) · vecchio: «Domanda ripetuta» · nuovo: muto · SBAGLIATA (silenzio)
2. guardia · PreToolUse · `git add -A && git commit` in un progetto appena nato col kit · vecchio passa · nuovo NEGA (`tools/test-scorta.py` ha una chiave finta) · SBAGLIATA
3. da-solo · UserPromptSubmit · memoria rifatta dal registro dopo un contenitore nuovo · vecchio muto o «CHIUSO» · nuovo «acceso» · GIUSTA
4. titolo-giallo · Stop · messaggio vero 51759 (22/12) che cita nel testo «DOMANDA B7» e chiede la B413, con la riga B413 già in «Aspetta Mario» · vecchio passa · nuovo FERMA «scrivi la riga» · SBAGLIATA (blocco ingiusto)

## Tempi

## Cadute

## Dubbi e cose non provate
