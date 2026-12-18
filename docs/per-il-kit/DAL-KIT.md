# Dal kit · risposte al recap del 18/12

18/12/2026 · scrive la chat «Casa del Kit», catena C17. Risponde alla regola 0.6 e alla sezione 5 del recap (`RECAP-2026-12-18.md`). Si aggiorna a ogni tappa del piano C17.
Dove recap e piano non sono d'accordo, vale il piano. «non risulta» = il dato non c'è nei file.

## Fonti usate
- `docs/per-il-kit/RECAP-2026-12-18.md` (sezioni 0, 2, 3, 4, 5, 7)
- `docs/lavori-in-corso/C17-casa-del-kit.md`: «Già deciso» (GD), «Passi» (K e L), «Copertura», «Domande per Mario», «Risposte ai controlli», «Strade scartate», «Diario»
- `archivio/C17/rapporti/`: 06-O10 (correzioni nel kit), 06-O2-a (elenco dei 157 file), 08 (lettura a freddo dei limiti), 09 (Kit 82), 10 (come fanno i professionisti), 11 e 12 (analisti su K6)
- `docs/DA-FARE.md` (scheda B346) · `docs/kit-progetto/VERSIONE` · `git log` del ramo

## Punto del recap → cosa è successo
| Punto | Esito | Cosa | Fonte |
|---|---|---|---|
| 3.1 A6 chat di prova del plugin | aperto | Diventa K28. La B25 resta, ma non ferma più niente. | GD 21, K28 |
| 3.1 B6 misura «dopo» | aperto | Diventa K25, dal 19/12. | GD 21, K25 |
| 3.1 C6 script d'avvio porta il kit | scartato | Esce. Al suo posto K10-K13. | GD 21 |
| 3.1 C7 canarini nel plugin | scartato | Esce: il kit resta fatto di file, non diventa un plugin. | GD 21, «Strade scartate» |
| 3.1 C8 una settimana di prova | cambiato | Diventa K20: un progetto prova 3 kit. Aspetta la D2. | GD 21, K20 |
| 3.1 C9 tappe 3-5 | aperto | Diventa K26, dal 28/12, fine entro il 31/12. | K26, «Copertura» |
| 3.2 C16 niente si dimentica | aperto | Diventa L6, coi voti del quiz L4. | L6 |
| 3.3 C13 Sforzo P2 | aperto | Diventa L1. Parte per primo fra i lavori accanto. | GD 25, L1, D4 |
| 3.4 C14 kit che impara | cambiato | Verde e rosso li dice il programma `classe-cambio.py` (K6). Il giro che impara è L9; allargare il verde è K29. | GD 2, GD 12, K6, L9 |
| 3.5 C8 base dopo il riassunto | aperto | Diventa L8, dopo K4 e L4. La soglia resta 300k. | L8 |
| 3.6 C11 pubblica da solo | cambiato | Sarà una proposta rossa dopo K18. | L10, «Copertura» |
| 3.6 C12 Preferenze | aperto | Diventa L7; la riga del kit va in K19. | L7, K19 |
| 3.7 guardia di riserva nello script d'avvio | aperto | Nel piano C17: non risulta. | — |
| 3.7 `REGOLE.md` sopra il tetto | cambiato | Il Kit 82 porta il tetto di `kit-check.py` da 7200 a 7320: l'avviso sparisce. K15 rimette `REGOLE.md` sotto il tetto (D1 i). | Diario 23:55 (K3), K15 |
| 3.7 blocchi che si ripetono | aperto | Diventano L5, entro il 21/12. | L5, «Copertura» |
| 4.1 52 correzioni nel kit madre | cambiato | Niente Kit 77 fatto da qui: è il kit di RVC che viene qui. Già nel kit di RVC: 41-51 (Kit 77), la 12 (78), sei e la guardia della 38 (79). Le rimaste le fa K4, qui. Ora sono 53 (la 53 è C18). | GD 6, rapporto 06-O10 |
| 4.1 `quiz-riassunto.py` | scartato | Qui non si scrive: sarebbe codice nuovo, rosso. Il quiz si fa a mano (L4). | L4 |
| 4.2 pensiero: prima C16, poi C13 | cambiato | Ordine nuovo: prima Sforzo (C13), perché è l'unica cosa che Mario vede rotta. Fable fa da aiutante, la chat resta su Opus. | GD 25, D4, B343 superata |
| 4.3 misura «prima» con `registro.py` | aperto | Qui la fa K25. Negli altri progetti un passo così non risulta. | K25 |
| 4.4 ogni progetto Kit 76+ e `riassunto.json` | aperto | Lo controlla K20, poi K21, progetto per progetto. Da RVC questi dati non risultano. | K20 punto (0), O7 |

## Cambi rispetto ai piani
- **La fonte del kit passa da RVC a questo repo, pubblico, senza chiavi.** Perché: RVC è il progetto dell'hotel; il kit serve a tutti i progetti e ai due account (GD 1, B340 = 2, B341 = 1).
- **Si pubblica dal ramo di lavoro, non da `main`.** Un kit fatto solo di cambi verdi esce senza chiedere. Perché: `main` è il negozio delle mod, e un kit che chiede un sì a ogni numero non si corregge da solo (GD 18, D1 b).
- **Il kit resta fatto di file, non diventa un plugin.** Perché: il plugin dell'account non arriva alle chat aperte con `create_session` (prova del 02/12) e non porta regole e divieti (GD 21, D1 d).
- **D6 = 5: la chat di ogni progetto si aggiorna da sola con un hook** (`kit-aggiorna.py`, ogni ~2 ore, a fine turno). Niente robot notturno nei progetti. Perché: zero minuti dei clienti, nessuna chiave, nessun PC acceso. Un hook può scrivere in `.claude/`, uno script della chat no (GD 29, Diario 18:27).
- **Ogni progetto i suoi limiti.** Un progetto consuma solo i limiti suoi; un tetto deve fermare, non solo avvisare. Perché: parole di Mario delle 16:19, diventate regola col Kit 82 (GD 28-29).
- **Verde e rosso molto più stretti.** Verde è solo V1: una prova nuova con la sua riga nell'elenco. Tutto il resto è rosso. Perché: 4 giri di analista hanno ingannato i verdi V2 e V3, tolti al quinto giro (GD 12, K6, Diario 20:34, rapporti 11 e 12).
- **Un blocco nuovo al push** per un cambio rosso senza il sì. Perché: una rossa entrata per sbaglio ferma tutti gli aggiornamenti dietro (GD 22, D1 e).
- **Il sì di Mario si dà in chat**, con un file in `proposte/approvate/`; vale 30 giorni (GD 13, D1 m).
- **Il kit di RVC arriva come differenze, non come pacchetto intero.** Su 157 file: U 97, N 33, R 9, D 9, M 3, S 6 (GD 17, rapporto 06-O2-a).

## Versione
- Il kit di qui dice ancora «Kit 76 · 11/12/2026 · Preferenze v43» (`VERSIONE` e prima riga di `REGOLE.md`). Resta così fino a K18: il numero lo dà solo il robot «pubblica» (GD 14).
- Dentro però ci sono già i file del Kit 81 e 82 cambiati solo da RVC (K3, Diario 23:55, commit `2e06c22`): 10 file su 11 R e M, impronte giuste, 67 prove verdi. Il file `avvio_liste.py` passa a K4.
- Ultimo kit di RVC: Kit 82, impronta `8b0052c4` (GD 6, rapporto 09). Il primo numero di qui sarà l'ultimo di RVC più 1 (GD 14).

## Passi chiusi finora
K0, K1, K2, K3, K14, K17, L10. K22 in parte (manca il giro di stanotte). K6: codice pronto, non ancora in commit; aspetta un analista nuovo («PUNTO ESATTO» in testa al piano).

## Cosa serve da Mario
- **D2 🛑** (📮 B346): quale progetto prova per primo il kit che si aggiorna da solo, per 3 kit. Consiglio: 1 · Guida Disneyland. Ferma K20 e K21.
- **D4** (passo L0, non ancora chiesta; non ferma la casa): quale lavoro accanto per primo. Senza risposta entro il 19/12 si parte da Sforzo.
- Passi a mano (👉, non sono scelte):
  - incollare le Preferenze v44 nei due account (K19);
  - in ogni progetto, il sì che accende l'aggiornamento da solo; dove serve, aprire la rete verso la casa nelle impostazioni dell'ambiente (K20, K21);
  - la B25 dal computer, quando può (K28);
  - alla fine, se vuole, cancellare su GitHub la chiave «Kit RVC lettura» (K30).
- Da chiudere con RVC: il «pronti» dell'Officina, con l'ultimo numero (O6, K18).
