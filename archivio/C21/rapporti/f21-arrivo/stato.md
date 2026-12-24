# Stato momento 18 «arrivo nei progetti» · avviato 24/12 08:48
- copia pronta in w-arrivo/copia, partenza fc0c03c8; letti kit-aggiorna, installa, scarica, nascita, uscita, giro-notte.
- 08:52 scritto tools/giro-momento-arrivo.py (17 scene), aggancio in giro-notte.py. Tutte girano (~40 s con la base rifatta ogni volta).
- difetti veri trovati finora: mezzo kit se la chat salva dopo una morte a metà · riga persa in docs/ERRORI.md con kit rosso · kit rosso che resta nell'ultimo commit se la chat salva durante le prove.
- 08:55 test-giro-arrivo.py scritto (17 scene + 22 guasti finti), righe in casa/fuori-dal-kit.txt, commit locale; classe-cambio: niente del kit. Quarto difetto: file del progetto cancellato se muore mentre butta le copie.
- 08:59 momento intero 26 s da solo, 28-38 s con la macchina carica; test-giro-arrivo 63 controlli verdi in 58 s; test-giro-notte, test-kit-pulito, test-file-snelli verdi.
- 24/12 09:02 FINITO: arrivo.patch rifatto e applicato su una copia pulita; 18 scene (13 verdi, 5 aperte = 4 difetti veri), 23 guasti finti tutti visti.
