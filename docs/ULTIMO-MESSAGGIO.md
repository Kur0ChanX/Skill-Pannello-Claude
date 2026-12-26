# Ultimo messaggio di Mario (26/12/2026 16:05 ora italiana)

in coda  Da RVC Main, per ordine di Mario: vede ancora il pannello Sessioni, il plugin e la riga del motore a fine chat, e non va bene.
1. RVC era al Kit 129 col 135 già uscito: l'installatore si ferma su guardia.py e settings.json e aspetta il sì di Mario. Nessuno se n'è accorto per 6 versioni: serve un avviso a Mario quando un progetto resta indietro.
2. Il pannello ha 4 copie e il 135 ne toglie una sola (quella del contenitore, via_pannello). Restano: la cartella .claude/skills/sessioni nel progetto (non è fra i «tolti» del manifesto); il plugin «sessioni» 0.7.1 dell'account, negozio strumenti-claude, che arriva in tutte le chat; lo script di avvio degli ambienti che lo rimette nelle chat nuove.
3. In RVC ho tolto io cartella, programma e riga del motore. Controllate gli altri progetti: chi è sotto il 130 lo riscarica a ogni fine turno.
4. Difetto misurato il 25/12: a fine turno 5 controlli caricano in memoria tutto il registro della chat (639 MB): fino a 6 GB l'uno, 11 processi uccisi dal sistema. Cura: leggere solo la coda del file.
