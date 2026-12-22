# C14 · Scorte del ramo di prima mai pulite · in attesa del sì di Mario
Segnalato da RVC Main r81 il 22/12 alle 20:14 (255 rami `scorta-*`, ~210 mai elencati). Causa letta nel codice: `scorte()` tiene solo quelle del ramo di lavoro attuale; cambiato il ramo, quelle di prima non le guarda più nessuno. Qui: 5 su 6 sono di altri rami (ls-remote del 22/12). In RVC è la stessa causa: IPOTESI, da confermare col primo giro.
Cambio: con `--unite` guarda le scorte di tutti i rami. Le condizioni per togliere restano le stesse: chat chiusa, e tutto già nel ramo di lavoro (o solo il commit automatico coi messaggi già arrivati). Le altre restano e si elencano.
Prova: `tools/test-pulisci-scorte.py` rossa senza, 26 controlli verdi con. Cambio rosso (cancella rami): serve il sì di Mario.
Sì di Mario 22/12 21:45 (B428): «Per i rami seguiamo il tuo consiglio. Facciamoli in coda però.» Da applicare dopo il controllo del kit (C19 giro 2), col file del sì.
