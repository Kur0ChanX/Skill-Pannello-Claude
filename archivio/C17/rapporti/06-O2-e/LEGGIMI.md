# C17 · O2 parte (e) dall'Officina r3 (18/12, 16:05-16:10): i file interi del Kit 81

File interi, nella loro cartella vera, per i passi del trasloco (K4) che non si possono rifare con le patch di `06-O2-b` e `06-O2-c`.
Controllo: sha256 di ogni file uguale a quella scritta dall'Officina nell'intestazione del messaggio.

- 16 file arrivati su 17, tutti con la sha256 giusta. Manca `tools/test-da-solo.py` (messaggio 5 di 5).
- Il viaggio con `send_message` cambia il file: toglie gli spazi in fondo, mette `&gt;` `&lt;` `&amp;` al posto di `>` `<` `&`, e cambia `›` in `&gt;`. Rimedio: rientro di 4 spazi tolto, `html.unescape`, poi `›` rimesso dove l'impronta lo chiede (`PROPOSTE.md` 7 volte, `avvio_liste.py` 1 volta, riga 121).
- Programma: `estrai-o2e.py` nella scratchpad della chat Casa del Kit r3 (fuori dal repo).
