# Controllo indipendente dei rapporti 17 · 18 · 19 · 21

13/12 · Solo lettura: nessun file toccato tranne questo. Registro: `65300bd8-….jsonl`, prime 4400-4421 righe (come i rapporti). Orari del registro in UTC (Italia = +1).
Script miei (rifanno tutto da zero, non usano quelli dei rapporti): `/tmp/claude-0/s/232122482971/scratchpad/ctl/a2.py 4400`, `a3.py 4421`, `a4.py`, `a5.py`.

| Trovata | Verdetto | Prova mia (una riga) |
|---|---|---|
| **17-1** ordini di modo senza casa (v5) | **CORRETTA** | Conteggi veri: 48 messaggi (36 diretti + 12 in coda), «da solo» 5, «massimo/200%/ultracode» 7 (8 col mio regex, 1 non è un ordine), «luccidità» 4 (+2 senza la parola = 6). `grep "vai avanti"` in `.claude/hooks` e `sforzo/` = 0 (ma `sforzo/src` non esiste: il comando citato dà errore). **La causa non regge**: 3 «da solo» su 5 stanno in 5 minuti (00:42, 00:45, 00:47 UTC), gli altri 2 sono lavori nuovi; niente prova che li ripeta perché «spariscono dopo un riassunto». |
| **17-2** «pochi token» contro «smaltisci» (v4) | **CORRETTA** | Fatti veri: risparmia 6 (12/12 12:17 → 13/12 00:42), spendi 4 (13/12 06:52-07:05); E13 c'è in `docs/ERRORI.md:45`. Ma sono in fila nel tempo: è un **cambio d'ordine**, non una contraddizione. «Il kit sceglie sempre il primo» NON regge: E13 (22 aiutanti) dice il contrario. |
| **17-3** richiesta ripetuta non fa scattare niente (v4) | **CONFERMATA** | Coppia 00:33:51 → 00:36:16 (2 min 25 s, somiglianza mia 0,88); coppia 23:26:50 → 00:31:11 (64 min, 0,93); «cambia metodo» 00:39; E12 in `ERRORI.md:44`; `grep -l tentativ .claude/hooks/*.py` = 4. Limite: solo 2 coppie; la soglia 0,6 prende anche «1» / «risposta 1» (0,67), che è un falso allarme. |
| 17-7 domande che si chiudono da sole (v4, pari) | NON VERIFICABILE | Il rapporto stesso dice «prova parziale»: il confronto risposta/consiglio non c'è. Non rifatto. |
| **18-1** ragionamento voce più grossa (v4) | **CONFERMATA** | 25% · 28% · 39% · 37% della crescita (il rapporto dice 35 nel tratto 3: io 77,7k su 210k). Opus xhigh 383 richieste = 238.871 (623), medium 34 = 9.102, Fable xhigh 14 = 20.700, max 10 = 22.266: uguali. Totale 290.939. Blocchi vuoti 299 su 303. Il risparmio «82k» resta una stima: le 34 richieste medium non sono un campione uguale alle xhigh. |
| **18-5** strumenti non usati = 23% (v4) | **CONFERMATA** | Riga 31 del registro: 33 strumenti, 191.737 caratteri, `Artifact` 60.153; primo contesto 71.795; usi nelle 4400 righe: Artifact 0, ArtifactData 2, Workflow 10, Read 2. Il rimedio (`permissions.deny`) non è provato da nessuno. |
| **18-2** Read non usato, file riletti (v3) | **CORRETTA** | Read 2 volte: vero. Letture via Bash: io 60 esiti = 55,9k token (34% dei 163k) con regex stretto «comando che inizia con cat/sed/head/tail»; il rapporto 98 = 69,8k (43%). Ordine di grandezza giusto, il numero dipende dal regex. Conteggi per file non rifatti. |
| 18-3 tetto agli esiti Bash (v3, pari) | **CONFERMATA** | 351 esiti = 138.221 token; >4.000: 29 esiti, 217.366 caratteri, risparmio 28.961; >2.000: 73 / 56.866; >8.000: 12 / 7.813; massimo 16.516; `uscite-corte.py:16-18` ha una voce sola. |
| **19-1** pause lunghe e «da fermo» (v4) | **CONFERMATA** | 4 rotture: pause 142,9 / 136,9 / 374,5 / 346,7 min, scritto 293.194 + 278.302 + 286.328 + 214.005, letto 0. Costo mio 10,3 $ (rapporto 10,4). 4 riassunti tutti `auto` a 300.700-302.013. `da_fermo: true` nel repo dal 12/12 07:36 (commit 3ef5fae), cioè prima delle pause. Prezzi rifatti dal `cost-state` (riga 3790): 4 / 20 / 8 / 0,20 tornano. Da correggere: le righe citate `handoff-check.py:120-122` oggi sono 144-147. |
| **19-7** costo degli aiutanti (v3) | **NON REGGE come trovata** | «PROVA: nessuna» lo scrive il rapporto. Vero solo che il registro non ha righe di aiutanti (`isSidechain` = 0). 0,3 $ contro 0,9 $ è una formula, non una misura. |
| **19-5** 2 riassunti su 4 senza memoria (v2) | **CONFERMATA** | Dopo i riassunti: letto 42.745 · 0 · 49.151 · 0; scritto 34.619 · 81.468 · 39.705 · 89.401. La causa (elenco strumenti che cambia) resta ipotesi. |
| 19-3 cambio di impegno non costa (v2, pari) | **CONFERMATA** | 15 cambi (14 + il cambio di modello): dentro Opus letto 181k-299k, scritto 52-9.780. Su Fable scritto 4.739-14.428: può essere crescita normale, «su Fable costa» è debole. |
| **21-1** risposta nascosta, finale di una riga (v5) | **CORRETTA (causa diversa)** | Numeri veri: 9 turni su 36 con finale <150 e testo prima >800 (esempi 00:39:22 = 64/1.671 e 12:47:35 = 35/2.675 uguali). Ma in **9 casi su 9** fra il testo lungo e la riga finale c'è un avviso «Stop hook feedback» (hook 8 titolo: 5 · hook 7 domande/link: 2 · hook 10 promesse: 2). Claude la risposta l'aveva messa in fondo: è l'hook che blocca la chiusura a farla diventare «testo fra gli strumenti». L'ipotesi del rapporto («scrive la parte lunga prima dell'ultimo strumento») non regge. |
| **21-2** il titolo costa troppi giri (v4) | **CONFERMATA** | 66 `set_session_title` su 480 strumenti; 19 «Stop hook feedback», 11 sul titolo (6 «finisce con una domanda» + 5 «segno delle domande»); 23 turni su 39 con 2-3 titoli; letto medio 186.445. Con 21-1 pesa di più: 5 risposte nascoste su 9 nascono dall'hook 8. |
| **21-5** conflitto sulla prima riga (v3) | **CONFERMATA** (un dettaglio sbagliato) | «Ho capito» prima riga del primo testo 21 su 34 (62%); testo prima del primo strumento 2 turni; finale con «Ho capito» 18, solo nascosto 15. Caso 08:47 UTC: primo testo «Ho trovato la causa…», «Ho capito» al 4° testo **su 11**, non «su 4». |

## Cosa non ho provato
- Che l'app nasconda davvero il testo fra gli strumenti (lo dice `REGOLE.md`; dal registro non si vede).
- Che la chiave `idleCompaction` esista nel motore (visto solo il codice di `handoff-check.py:144-147`).
- I conteggi delle domande (17-7), i blocchi hook del 17 (37 blocchi contro i 19 «Stop» del 21: finestre e conteggi diversi, non riconciliati), i file riletti uno per uno (18-2).
- Un errore mio possibile: i turni li divido sui messaggi umani diretti (`origin.kind = human`), i messaggi in coda non aprono un turno.

## Si possono usare
- **Così come sono**: 17-3, 18-1 (numeri; il risparmio è stima), 18-3, 18-5 (misura; rimedio da provare), 19-1, 19-3, 19-5, 21-2, 21-5.
- **Solo con la correzione**: 
  - 21-1: il rimedio giusto non è un hook in più che fa ripetere, ma togliere la causa: gli hook Stop 7, 8 e 10 chiudano il loro avviso con «poi riscrivi la risposta intera nell'ultimo messaggio», oppure controllino titolo e voci prima della chiusura. Prova: rifare `a3.py`, attesi 0 casi su N.
  - 17-1: i numeri sì, la causa no. Il file `modo.json` resta un'idea senza prova che serva.
  - 17-2: usare come «serve un interruttore risparmia/spendi con scadenza», non come «due regole che si contraddicono».
  - 18-2: citare 56-70k token (34-43%), non un numero solo.
- **Da non usare**: 19-7 (nessuna prova), 17-7 (ipotesi), la frase «il kit sceglie sempre il primo» (17-2), le righe `handoff-check.py:120-122` (19-1).
