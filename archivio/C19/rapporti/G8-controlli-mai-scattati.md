# G8 · Ci sono controlli inutili? (22/12, registro di questa chat dal 18 al 22/12; programma: `G8-conta-controlli.py`)
**In una riga:** 41 controlli accesi; da togliere adesso nessuno. Quelli che fermavano per niente erano 2, già corretti il 22/12.
Limite: conta solo questa chat. Un controllo mai scattato qui può servire nelle app (versioni, foto, JavaScript).

| Gruppo | Controlli | Cosa dicono i numeri | Decisione |
|---|---|---|---|
| Fermano spesso e servono | titolo-giallo 33, domande-chiare 27, notifiche-lette 20, guardia 20, promesse 15, da-solo 14 | le cause principali sono fra i conflitti corretti il 22/12 | restano; si rimisura il 23/12 sera |
| Fermavano per niente | file-nuovi 24 (21 rifatte quasi uguali, 18 per `docs/domande/`), file-vecchi 21 (17 rifatte quasi uguali) | il passo dopo era lo stesso | già corretti: il primo con un'eccezione, il secondo ora avvisa e basta |
| Fermano di rado | foto-check 8, aiutanti 7, titolo-forma 7, piano 6, giri-fermi 5, foto-chieste 4, lingua-check 2, chiave-ambiente 1 | poche; lette solo a campione | restano |
| Mai scattati, cinture di sicurezza | controlla-nuova-sessione, artifact-salva, workflow-mario, workflow-motore, kit-push, numeri-doppi, regole-prove, nastro-check, controlla-js | nati da un danno vero (105 $ in un giorno, chat vuote, risposte perse); finché non scattano non costano token | restano |
| Lavorano in silenzio | scorta, uscite-corte, riquadro-sessioni, fermo-fable, kit-aggiorna, nota-turno | non devono fermare | restano |
| Addormentato | kit-sentinella (60 righe) | aspetta che un progetto tolga i controlli perché li porta il plugin `kit/`: elenco vuoto | resta finché c'è `kit/` (`tools/test-kit-uguale.py` lo usa); esce insieme a quello |

Note in chat (non fermano, ma si pagano a ogni passo), migliaia di caratteri in 5 giorni: ponte del riassunto 477 (51 riassunti), «da solo» 206 (accorciato il 22/12), riavvii e avvio 75, spreco 37 (soglia cambiata il 22/12), forma del messaggio 31, «secondo sguardo» 16.
Il numero del controllo nel registro non basta: 15 fermate che il primo conto dava a controlla-nuova-sessione sono della piattaforma (modifiche non salvate, commit non spediti: 35 in tutto col testo).
Trovato per strada: la guardia scambia `defaultdict(set)` di Python per un comando → `proposte/in-attesa/2026-12-22-C19-guardia-python.md`.
