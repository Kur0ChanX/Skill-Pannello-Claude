# C25 · Rapporto dell'aiutante «Inventario per l'autoesame» (Opus, 191 mila token) · dati fino al 24/12 00:39 UTC

Brief: `24-brief-inventario-autoesame.md` + quinto inventario chiesto per messaggio. Dati grezzi e programmi: `f8-autoesame/` qui accanto. Fonte REG = registro della chat, dal 18/12: 5,5 giorni, non 7. RILETTO DA ME solo in tre punti (in fondo); il resto è misura o stima dell'aiutante.

## 1 · Controlli e rumore
60 voci di hook in `.claude/settings.json`. Pagella: 288 fermate, 52,4 al giorno; rifare 52,71 $; rumore 1,2 % (conta solo i testi riscritti quasi uguali).
Criterio (STIMA): avviso → entro 3 chiamate c'è l'azione che chiede; strumento negato → rifatto uguale o cambiato; fine turno → almeno una chiamata prima della chiusura dopo (largo).

| I 10 più rumorosi | Volte | Risposta (stima) |
|---|---|---|
| «Da solo» acceso (stato a ogni messaggio) | 522 | non misurabile: è uno stato; 209 mila caratteri |
| Secondo sguardo (C333) | 208 | 41 % (basta una scrittura qualsiasi: il vero è forse meno) |
| Riassunto, 1° avviso | 76 | 46 % |
| Ora nel futuro | 26 | 50 % |
| Riassunto non ancora partito | 25 | 56 % (solo 21-22/12) |
| Copia vecchia (fermata) | 21 | 17 rifatti identici |
| File nuovo in docs/ (fermata) | 20 | 14 rifatti identici |
| Modifiche non salvate (piattaforma) | 20 | 12 con azione |
| Cose rimaste indietro | 17 | 8 con azione |
| Turno lungo | 16 | 56 % |

I 5 più utili: segno delle domande nel titolo 24 su 24 · notifica non letta 20 su 20 · immagine troppo grande 10 su 10 · guardia, stampa delle variabili 8 su 8 · promessa senza voce 13 su 15.
In mezzo: 2° avviso del riassunto 77 (90 %), titolo giallo 38 (81 %), 5 letture con Fable 94 (79 %), File snelli 76 (76 %), spreco token 91 (92 %, criterio debole). Controllo di chiusura: 1 volta.

## 2 · Limiti e chi li guarda
REG ha già `durationMs` di ogni hook dello Stop e di quelli che stampano, e ogni tempo scaduto. `registro.py:278` somma solo i secondi dello Stop; `spreco-token.py:433` conta i tempi scaduti; l'avvio avvisa solo da 4 volte uguali in 7 giorni.

| Limite | Numero scritto | Curva (mediana al giorno, 18→23/12) | Giorni al tetto (stima) |
|---|---|---|---|
| Ponte `prima`, 30 s | `riassunti.jsonl` | 0,8 · 2,4 · 4,7 · 9,2 · 18,1 · 23,7 s | 0: manca in 5 riassunti dal 23/12 15:05 |
| Ponte `dopo`, 30 s | sì, e REG | 0,6 · 0,9 · 3,8 · 5,8 · 8,7 · 9,9 s | 0: scaduto 2 volte |
| Ponte `dopo2`, 30 s | sì, e REG | 0,3 · 0,5 · 1,0 · 1,6 · 3,0 · 4,2 s | 0: scaduto 3 volte |
| `kit-check.py`, 30 s | REG, nessuno legge | 1,6 · 2,7 · 2,0 · 3,0 · 5,0 · 26,0 s (3 avvii) | margine 3,1 s; aspetta `avvio-check.py` fino a 25 s (riga 389) |
| `avvio-check.py`, 80 s interni | REG; avvisa se scade | 1,1 · 2,1 · 1,8 · 2,5 · 4,5 · 26,6 s | circa 14 |
| `da-solo.py`, 10 s | REG, nessuno legge | 2,1 · 3,3 · 4,2 (massimo 6,0) | circa 3-6 |
| Altri dello Stop, 10 s | REG, nessuno legge | 0,7-0,9 → 1,0-1,3 s | 22-29 |
| Hook prima e dopo gli strumenti | solo se stampano | – | nessuna traccia per i muti, guardia compresa |
| REGOLE 7320 token · CLAUDE 1000 | `kit-check.py`, `test-tetti.py` | 7320 su 7320 · 910 | 0: ogni parola nuova ne toglie una |
| ERRORI.md 10 KB · DA-FARE.md 40 KB | `file-snelli.py` | 10,6 → 12,3 KB · 10,2 → 33,4 KB | ERRORI già oltre · DA-FARE 1-2 |
| Peso del registro | nessun limite | +13,5 · 14,6 · 25,2 · 35,8 · 75,0 · 47,8 MB al giorno | – |
| Disco | nessuna traccia | 98 %, 1,6 GB liberi; `/tmp` 56 GB, di cui 20 in `/tmp/claude-0` | non stimabile |

## 3 · Condizioni mai provate
- Orologio vero: 34 file di prove e giri, 17 hook (`orologio.txt`). `altro_giorno()` (`tutte-le-prove.py:40`) sposta il giorno, non l'ora.
- Tempi legati alla macchina: `test-avvio-check.py:51,486,991` · `test-foto-chieste.py:303` · `test-guardia.py:394,401` · `test-kit-aggiorna.py:495` · `test-kit-push.py:163` · `test-lavoro.py:225` · `test-ponte-riassunto.py:680` · `test-registro.py:153` · `test-riquadro-sessioni.py:312` · `test-scorta.py:720,725,729` · `test-tutte-le-prove.py:91` (`tempi.txt`).
- Copie del repo vero: `giro-notte.py:157` · `giro-momento-nascita.py:37` · `test-prove-nel-finto.py:113`.
- Rete vera: nessuna nelle prove; negli hook `avvio-check`, `scorta`, `guardia`, `ponte-riassunto:1048`, `riquadro-sessioni`, `spreco-token:809`.
- Peso: l'unica prova grande è `test-registro.py:153` (50 MB); il registro vero è 222 MB, RVC 366 MB.

| Condizione cattiva (una per notte) | Come si finge | Difetto vero |
|---|---|---|
| Ora tarda, 23:20-24:00 | fuso scelto perché «adesso» sia le 23:40 | C24-c |
| Macchina carica | 4 processi a vuoto durante il giro | tempi scaduti; C24-d |
| Repo con oltre 6.700 oggetti sciolti | file sciolti finti, riordino acceso | C24-d |
| Chat pesante | registro finto da 250-400 MB | C24-f |
| Rete assente | origine che non risponde | nessuno questa settimana |
| Disco quasi pieno | cartella con quota piccola | il disco è al 98 % |

## 4 · Classi degli ultimi 30 errori (E75-E100 + 4 del 24/12; lettura dell'aiutante, `classi.txt`)
| Classe | Quanti | Regola già c'era? | Tornata |
|---|---|---|---|
| Numero o fatto detto senza la fonte vera | 8 | 6 su 8 (testo o skill) | sì |
| Programma che legge male un testo o uno stato | 6 | no | sì |
| Condizione mai provata | 5 | in parte | sì: mezzanotte 3 volte |
| Due regole o meccanismi che si scontrano | 5 | E83 sì | non visto |
| Non guardato prima cosa c'era o cosa si chiedeva | 4 | 2 su 4 | non visto |
| Limite che nessuno guardava | 2 | sì, solo testo (E224) | sì |

## 5 · Miglioriamo o facciamo caos? (kit qui dal 12/12; W52 = 21-23/12)
| | W50 (7-13/12) | W51 (14-20/12) | W52 (3 giorni) |
|---|---|---|---|
| REGOLE, righe / caratteri | 85 / 15.037 | 84 / 15.345 | 84 / 15.371 |
| Skill: file, caratteri | 12, 128 mila | 13, 146 mila | 15, 164 mila |
| Voci di hook · programmi, righe | 57 · 37, 10.337 | 64 · 42, 12.717 | 61 · 44, 14.517 |
| `tools/` senza prove, righe | 16, 5.062 | 30, 10.974 | 44, 14.794 |
| Prove, righe | 53, 11.842 | 82, 21.086 | 113, 24.279 |
| Uscite (numero del kit) | arriva col 76 | fino a circa l'82 | fino al 125: circa 43 |
| Commit sul kit · ritocco in 7 / 2 giorni | 25 · 23 / 23 | 100 · 92 / 82 | 172 · 163 / 160 |
| Stessa funzione ritoccata in 48 ore | 1 su 19 (5 %) | 24 su 83 (29 %) | 65 su 127 (51 %) |
| Correzione di una correzione (stima) | 0 | 2 | 10 |
| Errori nuovi · righe «tornato» | 17 · 0 | 41 · 18 | 40 · 7 |
| ATTENZIONE con errore mio / guasto (stima) | nessun dato | 5 / 19 (3 giorni) | 22 / 9 |
| Kit annullati o fermi | – | – | almeno 5 |

Fermate a fine turno, 18→23/12: 19 · 13 · 21 · 37 · 19 · 7 % dei turni.
Riga onesta dell'aiutante: non si può dire che gli esiti migliorino. Il peso cresce e il rilavoro di più. Errori al giorno da circa 6 a circa 13; per commit sul kit da 0,41 a 0,23. Migliorano solo le fermate, da un giorno. Mancano: 3-4 settimane intere, la gravità degli errori, un esito visto da Mario, i dati degli altri progetti.

Non misurato: altre chat e progetti; minuti GitHub; durata degli hook muti; se una «risposta» era giusta; REG prima del 18/12.

## Giudizio dell'aiutante
1. I tempi degli hook sono già nel registro: manca chi li legge. 2. `kit-check.py` è il prossimo a rischio. 3. Primi candidati a uscire: Secondo sguardo, «File nuovo in docs/», lo stato «da solo» ripetuto. 4. La classe più grande aveva quasi sempre già la regola: altro testo non serve. 5. Il segnale di caos più netto è la stessa funzione ritoccata entro 48 ore: si calcola da git, senza modello.

## Riletto da me (24/12)
- Tempo scaduto del ponte: nel registro, `SessionStart:compact`, due righe del 24/12 00:34:49 UTC con `durationMs` 30016 e 30024, `timedOut` vero, `timeoutMs` 30000; una anche il 23/12 16:44 UTC. È misura: i pezzi del ponte li ferma il tetto di 30 s.
- Disco: `df` 252 GB, 1,9 GB liberi, 98 %. In `/tmp` 33.758 voci, 29.811 cartelle `tmp*` di Python: le prove le lasciano lì.
- Numero del kit: 76 il 20/12 (storia di `VERSIONE`), 125 fuori il 24/12 00:56.
