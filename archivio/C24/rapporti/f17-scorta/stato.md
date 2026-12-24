C24-g · falso «SCORTA FERMA» · 24/12 05:33 UTC
Fatto: a (lucchetto .git/scorta-turno.lucchetto), b (unisci_gemella), c (niente_da_perdere), 16 controlli nuovi in tools/test-scorta.py.
Rosso: 11 dei 16 rossi col codice di oggi (rosso.txt; prova fatta con una copia del test che non si ferma alla prima rossa).
Verde: test-scorta 148 controlli; le 13 prove che nominano scorta.py uscita 0, una alla volta.
Un pezzo spento per volta: senza a 4 rosse, senza b 2, senza c 4.
Corsa vera col codice di oggi: 0 su 20 (partenza insieme), 0 su 20 (0,1 s), 0 su 20 (0,3 s). Con git rallentato di 2 s: riprodotta.
Non fatto: kit/hooks/scorta.py non esiste. Niente commit. Niente giro completo.
Non provato: GitHub vero, i dati veri di RVC, l'hook ucciso dal limite dentro il lucchetto, due contenitori veri, sistemi senza fcntl.
Scelta da guardare: il lucchetto nuovo arriva al LANCIO della spinta; la rete resta sotto quello vecchio di spingi().
Rischio: messaggio arrivato mentre un'altra copia tiene il lucchetto oltre 3 s: parte con la scorta dopo, non subito.
