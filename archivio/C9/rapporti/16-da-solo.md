# C9 · 16 · «Da solo» resta acceso, corretto (14/12/2026, 16:00)

Aiutante (Opus 5.5). Niente file del progetto toccati, niente commit. Hook mai lanciato da Claude Code vero: solo con entrate finte e col registro rigiocato.

## In breve
1. **I 5 difetti sono corretti.** Prova: 81 casi. Il nuovo hook esce **TUTTO VERDE**. Il prototipo vecchio esce **ROSSO**, con 26 casi sbagliati.
2. **Registro vero** (13-14/12): evita **7 fermate su 19** (56 dei 156 min di lavoro fermo). Il vecchio ne evitava 10 (75 min).
   - Le 3 in meno sono volute. Una aveva una sveglia già messa. Due venivano dopo un messaggio di Mario che non era un ordine: il brief chiede che lo spenga.
3. **Turni in più: 4** su 72 fine turno (il vecchio: 11). Nessuna domanda ❓ fatta ripartire: 0 su 15.
4. **Costo stimato:** circa **7 $** in 2,2 giorni (intervallo 2-19 $), ~2 % della spesa di quei giorni.
5. **Tetto:** 10 ripartenze di fila senza un messaggio di Mario. Scadenza: 4 ore dall'ordine, oppure l'ora che dice lui, mai oltre 8 ore. Si ferma anche se dopo una ripartenza non usa nessuno strumento.

## File (tutti in `/tmp/claude-0/s/232122482971/scratchpad/c9/`)
- Hook: `rapporti/16-da-solo.py`. Prova: `rapporti/16-prova-da-solo.py`. Si lancia con `python3 -I 16-prova-da-solo.py [HOOK]`.
- Lavoro: `p1/` (`misura.py`, `esito-*.txt`, i `mutanti/`, `diag.py`).
- Collegamento proposto, non applicato: UserPromptSubmit `python3 -I .claude/hooks/da-solo.py prompt`; Stop `… stop`.

## I 5 difetti: prova rossa prima, verde dopo (`p1/esito-vecchio.txt`, `p1/esito-nuovo.txt`)
| # | Difetto | Correzione (riga di `16-da-solo.py`) | Vecchio | Nuovo |
|---|---|---|---|---|
| 1 | Si accende con le domande | Conta solo un ordine (righe 32-42) e mai dentro una domanda: frase con «?» o che inizia con «cosa», «dove», «pensi che»… (49). Vale l'**ultimo** comando: «pausa pranzo, continua da solo» la accende | accende 20/23, non accende 16/21 | 23/23 e 21/21 |
| 2 | «ferma» non spegne | Spengono «ferma», «fermati», «pausa», «aspetta», «basta», «stop», «non continuare» (43-47). Spengono anche una domanda nuova o una richiesta nuova, pure se arrivano in coda a metà turno (268). Restano accesi: «1», «grazie» e le aggiunte (inizia con «e…», «poi…», «in generale…», oppure è corta con «anche»: 55-56) | 4/14 | 14/14 e 5/5 |
| 3 | Memoria mescolata fra chat | Un file per sessione `.git/da-solo/<session_id>.json` (130), scritto con `os.replace` (149). Ignora gli aiutanti (`agent_id`, 177 e 255) | 1/3 | 3/3 |
| 4 | Si fermava con 🔎 e ⚠️ | Toglie la sezione «⚠️ Aspettano te» prima di cercare la 🛑 (218). Si ferma per ❓ DOMANDE, 👉, una 🛑 nuova o una domanda nelle ultime 3 righe (232) | 5/8 | 8/8 |
| 5 | Tetto debole | Massimo 8 ore (26) e 10 giri (27); giro a vuoto (290) | 4/7 | 7/7 |

- Difetto 4, la causa vera: nel registro la riga «⚠️ Aspettano te» c'è in 105 messaggi, e porta spesso una 🛑 vecchia («- 🛑 Principale r3 · B2 …»). Il vecchio la scambiava per una domanda nuova e si fermava.
- Difetto 5, esempio: col vecchio, «fino alle 9» detto alle 11 valeva fino alle 9 del giorno dopo, cioè 22 ore. Il vecchio ripartiva anche a vuoto, 5 volte.
- Le prove controllano sé stesse: rompo apposta il nuovo hook in 5 punti (`p1/mutanti/m1…m5`). Esce ROSSO tutte e 5 le volte (`p1/esito-mutanti.txt`).
- Le frasi vere vengono da `archivio/messaggi-mario/2026-12.md`, con la riga accanto a ogni caso: 21 che lo accendono, 17 che non devono accenderlo, 7 che lo spengono. Si aggiungono 6 frasi delle critiche 12 e 4 inventate (segnate «nuova»).
- Entrate rotte (vuota, non JSON, senza sessione, registro mancante): uscita 0 e silenzio. Sul registro vero (36 MB) uno Stop dura 0,45 s.

## Il tetto: perché 10 giri, 4 ore e al massimo 8
- **10 ripartenze.** REGOLE:22 «Turni brevi»: un turno dura al massimo ~20 min. Quindi 10 giri fanno circa 3 ore, cioè restano dentro le 4 ore.
- **4 ore senza ora detta.** È il valore di C9-13. Mario non l'ha ancora scelto: è la domanda aperta in 12-giudizio-mario:141.
- **8 ore al massimo.** La finestra più lunga detta da Mario: «ti fermi alle 14», detto il 13/12 alle 07:54, cioè ~6 ore. Con 8 ore ci sta, e nessun errore di orario arriva a un giorno intero.
- **Giro a vuoto.** Se dopo una ripartenza Claude non usa nessuno strumento, non c'è altro da fare: si ferma subito.
- **Caso peggiore per un ordine:** 10 giri × 1,83 $ ≈ 18 $ (con un turno caro, al 75° percentile: ~49 $). È una stima.

## Misura sul registro vero (`p1/misura.py`, `p1/esito-misura.txt`; ore italiane)
- Rigioco: a ogni messaggio vero di Mario, prima il fine turno di prima (con l'ora vera), poi il messaggio. Registro tagliato al 14/12 15:40.
- **Fermate evitate: 7 su 19.** 13/12 16:22, 16:37, 20:05; 14/12 07:49, 07:54, 08:12, 08:41. In tutto 56 min (8 min l'una, 29 min la più lunga).
- **Le 12 non evitate, con il motivo:**
  - 3 avevano una sveglia `send_later` già messa: va bene così (`p1/diag.py`).
  - 7 venivano dopo un messaggio nuovo che spegne: «cambia metodo», «ho paura che ho buttato…», «No No nessuna consegna…», «Vai una ricerca lunga…» e altri.
  - 2 venivano dopo una domanda: «va bene un punto e basta… no?», «hai altro da fare?».
- **Ripartenze:** 11 su 72 fine turno. 7 prendono il posto di un «vai avanti». 4 sono **turni in più**: 13/12 09:39, 09:41, 17:33 (prima di «hai altro da fare?»: forse Mario la voleva), 20:35.
- **Confronto** (`p1/esito-varianti.txt`):
  - Se una richiesta nuova lasciasse il modo acceso: 8 fermate evitate (73 min), 7 turni in più.
  - Il vecchio: 10 evitate (75 min), 11 turni in più.
- **Costo** (prezzi del gemello, `tools/gemello-token.py`, da 05-mondo.md:51, pagina dei prezzi letta il 12/12/2026):
  - Un turno dopo «vai avanti» costa (solo la chat principale, 19 turni): mediana 1,83 $, metà dei turni tra 0,46 e 4,87 $.
  - 4 turni in più ≈ **7,3 $** (1,9-19,5 $) in 2,2 giorni. Il gemello misura 329,76 $ in tutto (08-gemello): quindi ~2 % (0,6-6 %).
  - I 7 turni che prendono il posto di un «vai avanti» costano quanto prima: è lavoro che Mario chiedeva comunque.

## Cosa vedrebbe Mario sul telefono
- **Prima:** Claude scrive un resoconto e si ferma. Tu scrivi «vai avanti»: 19 volte in 2 giorni, 156 min di lavoro fermo.
- **Dopo:** dici «continua da solo» una volta e il lavoro va avanti: fino a 4 ore, o fino all'ora che dici, e al massimo 10 giri. Ti arrivano resoconti uno dopo l'altro.
- **Per fermarlo:** si ferma solo per una sua domanda ❓/🛑, un 👉 o una sveglia. Oppure quando scrivi «ferma», «pausa», una domanda o una richiesta nuova; per riaccenderlo riscrivi «continua da solo».

## Provato e ipotesi
- **Provato** (comandi sopra): classificazione delle frasi, memoria per sessione, blocchi finali, tetto, registro rigiocato, 5 guasti presi.
- **Ipotesi o non provato:**
  - Non so se UserPromptSubmit parte anche per i messaggi in coda. Lo Stop li legge comunque, una volta sola ciascuno.
  - Che gli aiutanti abbiano `agent_id`: lo dice 02-hook-a-fondo:93, io non l'ho rivisto. Il controllo Context7 non è partito (quota del mese finita). I nomi dei campi li ho presi dagli hook del progetto (`cancello-fatto.py:211,300`).
  - Il rigioco vede un solo fine turno per ogni messaggio vero. Le catene di ripartenze di fila non si possono misurare dal registro.
  - Il costo conta solo la chat principale, senza gli aiutanti: è un minimo.

## Dubbi per la chat principale
- **🔎 e ⚠️ fanno ripartire**, come chiede il brief. Il giudizio 12-giudizio-mario:63 chiedeva il contrario. Qui serve la scelta di Mario.
- **Una richiesta nuova spegne** (brief). Costa 1 fermata evitata e 17 min, ma risparmia 3 turni in più. Anche un commento senza ordine spegne, per esempio «ho paura che ho buttato…» il 13/12 alle 09:35.
- **«Fanne un altro super accurato che dura ore»** (14/12 14:16) oggi spegne, come ogni richiesta lunga nuova. Forse per Mario voleva dire «da solo».
- **Un'aggiunta lunga spegne**: «prendi anche tutto il KiT RVC…» ha più di 8 parole e conta come richiesta nuova.
- **Le frasi le ho tarate sugli stessi messaggi della prova**: non ho tenuto da parte frasi nuove per controllare. Una frase mai vista finisce quasi sempre in «spegne» (il lato sicuro).
- **I resoconti di mezzo potrebbero restare nascosti** fra gli strumenti, dopo ogni ripartenza (C9-1-1). Serve ancora la foto 🔎.
- **Il 13/12 alle 09:38-09:42 Mario aveva il 4 % di limite.** Due ripartenze lì avrebbero consumato il resto. Il tetto non guarda il limite: P1 non sostituisce le regole sullo spreco.
