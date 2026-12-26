# C29 · Quattro guasti del kit visti da RVC
Mario, 26/12 16:05, ha incollato un messaggio di RVC Main e ha scritto «in coda». Sono dati di RVC, da verificare qui prima di correggere.

1. **Progetto rimasto indietro in silenzio.** RVC era al Kit 129 col 135 già uscito: l'installatore si ferma su `guardia.py` e `settings.json` e aspetta il sì di Mario. Serve un avviso a Mario. (Col kit unico, C26, il caso sparisce dove è acceso.)
2. **Il pannello ha 4 copie, il 135 ne toglie una** (quella del contenitore, `via_pannello`). Restano: la cartella `.claude/skills/sessioni` nel progetto (non è fra i «tolti» del manifesto); il plugin «sessioni» 0.7.1 dell'account, negozio `strumenti-claude`, che arriva in tutte le chat; lo script d'avvio degli ambienti che lo rimette nelle chat nuove.
3. **Gli altri progetti.** RVC ha già tolto cartella, programma e riga del motore. Chi è sotto il 130 riscarica il pannello a ogni fine turno.
4. **Memoria.** Misurato il 25/12 in RVC: a fine turno 5 controlli caricano tutto il registro della chat (639 MB), fino a 6 GB l'uno, 11 processi uccisi dal sistema. Cura proposta: leggere solo la coda del file.

## Diario
