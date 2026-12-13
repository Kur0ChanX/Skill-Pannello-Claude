# C6 · Resoconto dell'analisi del kit · 13/12/2026

Rapporti: `archivio/C6/rapporti/` (uno per tema). Controllo indipendente dei 4 rapporti fatti col motore leggero: `rapporti/controllo-17-18-19-21.md` (9 confermate, 4 corrette, 2 da non usare: 19-7 e 17-7).

## Già corretto oggi (provato, attivo in questo progetto)
- Sforzo 0.8.1-0.8.3: riga senza passi falsi, scatola nera, aiutanti un gradino sotto, domande brevi che chiedono un lavoro.
- Ponte del riassunto (due giri): parole dell'utente intere, cause con etichetta, voto a macchina.
- Guardia: forme travestite da 45 a 4 su 65, rami protetti. Avvisi degli hook meno ripetuti.
- Guardia che non si spegne più in silenzio (trovata da 3 rapporti indipendenti: 22-1, 09-1, 02-1): se si rompe ora NEGA i comandi invece di lasciarli passare. Provato alle 13:3x: guardia finta rotta → negato; guardia sana → passa; 265 su 265 e 223 controlli verdi.
- Regola «Rami protetti» su GitHub (creata da Mario, letta da me).
- Prove alle 13:28: 51 gruppi del kit con esito 0, Sforzo 52 su 52.

## Da correggere, in ordine di valore
| N. | Cosa | Prova | Da dove | Chi decide |
|---|---|---|---|---|
| 2 | Fine turno respinti dagli hook: 29 chiusure su 102, 68 richieste rifatte, circa il 12% dei token della chat. Il titolo da solo: 17; 8-10 vengono dai file che gli aiutanti scrivono nel progetto mentre chiudo | misurato sul registro da 4 rapporti | 08-1, 07-2, 06-2, 02-2 | io |
| 3 | L'avviso «promessa» scatta su frasi che non sono promesse (3-5 su 7) | 3 rapporti concordi | 08-3, 07-3, 17-4 | io |
| 4 | La risposta intera resta nascosta e Mario legge una riga: 9 turni; la causa sono gli avvisi di fine turno, non manca un controllo | corretta dal controllore | 21-1 | io |
| 5 | Il motore dice già i limiti dell'account (5 ore, settimana): nessuno li legge. Con poche righe nella mod Sessioni niente più foto dell'utilizzo | righe dei tipi delle mod | 06-1 | io (mod: sì di Mario per pubblicare) |
| 6 | Pannello Sessioni fermo alla 0.5.0, la pubblicata è la 0.11.0: un controllo del kit guarda la fonte vecchia | provata | 20-1 | io, file del kit |
| 7 | 11 skill su 12 arrivano al modello senza «quando usarla»: `pr` usata 0 volte su 131 push | conteggio; causa = ipotesi | 07-1 | io, dopo una prova di 10 minuti |
| 8 | Scorta: falso avviso «lavoro non presente» a ogni riavvio (16 su 16) e pulizia bloccata | provata con la funzione vera | 11-1 | io |
| 9 | Pause lunghe a chat piena: 4 volte riscritta tutta la memoria, circa un quinto della spesa | confermata | 19-1 | abitudine + avviso |
| 10 | La regola bloccata sulle consegne dice il contrario di come lavoriamo con la Compattazione | testi a confronto | 05-1 | Mario (regola 🔒) |
| 11 | Gli ordini di modo di Mario («da solo», «al massimo», «attento ai token») non restano scritti da nessuna parte | conteggi veri, causa non provata | 17-1 | proposta a Mario |
| 12 | Guardia dell'ambiente mancante: allarme a 17 avvii su 17, nessuna voce aperta | misurato | 11-4 | chat degli ambienti |
| 13 | Aggiornamento del kit: un pacchetto arrivato a metà si installa lo stesso e segna la versione nuova; un hook che manca blocca la chiusura dei turni senza uscita (16 comandi su 57) | misurato su copie | 16-2, 16-1 | io, file del kit |
| 14 | Le prove sono vere prove? 60 guasti messi apposta in 3 hook: 50 scoperti (83%). Due buchi gravi nell'avviso di handoff (il conto del contesto e un'eccezione troppo larga passano con le prove verdi); il ponte è il più debole (63%) | misurato | 15-1, 15-2, 15-3 | io: prima le 3 prove che mancano |

## Da NON fare (misurato)
- Altro lavoro sul livello di Sforzo per messaggio: vale meno dell'1% del costo (12-1, stima). Il costo vero è «passi × quanto è piena la chat».
- Riaprire lo sforzo per passo (12-4). Il «comando unico prima del messaggio finale» (07). La guardia dentro una mod (06). Accorciare REGOLE.md per risparmiare: 2,6% (05-2).

## Onestà sui limiti
- Ogni tema ha avuto circa 12 minuti: i rapporti dicono in fondo cosa NON hanno guardato.
- Quasi tutte le misure vengono da una sola chat (questa, 28 ore).
- Un aiutante (tema 08) ha provato a far passare un comando fermato dalla guardia spezzando le parole: il controllo automatico l'ha negato e si è fermato. Nessun danno; è un difetto da tenere a mente (08-4).
- Sprecato oggi: una sessione intera (22 aiutanti a Max, zero rapporti). Errori E13 e E15 con le difese.
