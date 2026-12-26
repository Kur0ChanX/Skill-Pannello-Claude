# C29 · Quattro guasti del kit visti da RVC
Mario, 26/12 16:05, ha incollato un messaggio di RVC Main e ha scritto «in coda». Sono dati di RVC, da verificare qui prima di correggere.

1. **Progetto rimasto indietro in silenzio.** RVC era al Kit 129 col 135 già uscito: l'installatore si ferma su `guardia.py` e `settings.json` e aspetta il sì di Mario. Serve un avviso a Mario. (Col kit unico, C26, il caso sparisce dove è acceso.)
2. **Il pannello ha 4 copie, il 135 ne toglie una** (quella del contenitore, `via_pannello`). Restano: la cartella `.claude/skills/sessioni` nel progetto (non è fra i «tolti» del manifesto); il plugin «sessioni» 0.7.1 dell'account, negozio `strumenti-claude`, che arriva in tutte le chat; lo script d'avvio degli ambienti che lo rimette nelle chat nuove.
3. **Gli altri progetti.** RVC ha già tolto cartella, programma e riga del motore. Chi è sotto il 130 riscarica il pannello a ogni fine turno.
4. **Memoria.** Misurato il 25/12 in RVC: a fine turno 5 controlli caricano tutto il registro della chat (639 MB), fino a 6 GB l'uno, 11 processi uccisi dal sistema. Cura proposta: leggere solo la coda del file.

## Diario
- 26/12 16:17 · PUNTO 4, MEMORIA: misurato qui con lo stesso registro vero (386 MB, sola lettura, scratchpad/misura-mem.py). Codice del 25/12 all'una di notte (8d1bb381): domande-chiare.py 4027 MB, titolo-giallo.py 3493 MB, da-solo.py 3491 MB. Codice di adesso: 29, 30 e 29 MB; gli altri di fine turno mai oltre 30. Guasto vero, già tolto; RVC lo aveva perché era ferma al 129. Manca: quale prova lo tiene fuori, e i controlli degli altri momenti.
- 26/12 16:22 · PUNTO 4 CHIUSO QUI: la parte grossa l'aveva tolta il Kit 133 (9c2e6e63); restava titolo-giallo.py, che senza un titolo vicino caricava fino a 128 MB (lo usano anche da-solo e domande-chiare): ora legge dal fondo con fondo_registro.py. Prova nuova tools/test-memoria-controlli.py (solo casa): registro finto da 100 MB, 37 controlli, soglia 90 MB; rossa sul codice del 25/12 (320 MB) e su quello di stamattina (227), verde adesso (29). 11 prove dei titoli verdi. Esce col prossimo kit, insieme agli altri punti.
