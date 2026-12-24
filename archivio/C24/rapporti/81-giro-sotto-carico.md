# Giro completo sotto carico, 24/12 23:18:48 → 25/12 00:37 (C24-d, C24-c)

Copia k130g (f6352aa5): Kit 129 più i pezzi del 130. Accanto, quattro processi che tengono occupati tutti e quattro i processori.

```
pulizia: 581 cartelle temporanee vecchie tolte
ROSSA test-giro-arrivo.py · tempo scaduto dopo 240 s, e da sola dopo 480 s
ROSSA test-giro-da-solo.py · tempo scaduto dopo 240 s, non rifatta da sola: prima è scaduta di nuovo test-giro-arrivo.py
ROSSA test-giro-domande.py · tempo scaduto dopo 240 s, non rifatta da sola: prima è scaduta di nuovo test-giro-arrivo.py
ROSSA test-giro-nascita.py · tempo scaduto dopo 240 s, non rifatta da sola: prima è scaduta di nuovo test-giro-arrivo.py
ROSSA test-giro-pr.py · tempo scaduto dopo 240 s, non rifatta da sola: prima è scaduta di nuovo test-giro-arrivo.py
ROSSA test-giro-rami.py · tempo scaduto dopo 240 s, non rifatta da sola: prima è scaduta di nuovo test-giro-arrivo.py
ROSSA test-giro-uscita.py · tempo scaduto dopo 240 s, non rifatta da sola: prima è scaduta di nuovo test-giro-arrivo.py
LENTA test-giro-account.py · oltre 240 s nel giro, verde da sola in 265 s
118 prove · 111 verdi · 7 rosse · 4681 s (4 alla volta)
più lente: test-giro-arrivo.py 480 s · test-prove-nel-finto.py 446 s · test-giro-account.py 265 s
uscita 1 in 4750 s
```

**C24-c** (rossa ogni sera dalle 23:20 a mezzanotte): `test-giro-lavoro.py` è verde e ha girato dentro quella fascia. Conto: le `test-giro-*` vanno in fila, una alla volta, in ordine di nome; lei è la settima. Prima di lei quattro si sono fermate a 240 s giusti (account, arrivo, da-solo, domande) e due sotto i 240 (arrivi, foto): partita fra le 23:34:48 e le 23:42:48, finita entro le 23:46:48.

**C24-d**: rosse solo per tempo. Terza forma provata (tetto più largo; rifare con 900 s in tutto; rifare tutte e fermarsi alla prima): nessuna basta. Con la macchina piena una prova lenta e una bloccata, viste dall'orologio, sono uguali.
