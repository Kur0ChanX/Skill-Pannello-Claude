# 04 · Mod Sforzo 0.8.0 · revisione a freddo, misure, idee

Solo studio: nel repo ho scritto solo questo file. Misure e copia di prova in `S=/tmp/claude-0/s/232122482971/scratchpad/c6/04-sforzo` (la copia della mod è `$S/sforzo`, gli originali sono i file `.orig`).
Prima di rifare le misure: `python3 -I $S/passi.py` (rifà `passi.json` dal registro della chat).

**In una riga**: lo «sforzo per passo» della 0.8.0 non arriva al motore. Il motore manda un livello nuovo solo quando nella richiesta entra un testo nuovo, mai sui soli esiti dei comandi. Quindi il risparmio per passo è zero, la riga e il conto dicono cose non vere, e l'unico effetto vero è sbagliato: abbassa il passo che porta un messaggio nuovo di Mario.

## 1. Misure

| # | Cosa | Numero | Comando |
|---|---|---|---|
| M1 | Registro (chat principale) | 456 passi, 56 turni, uscita 607.294 token | `python3 -I $S/m9_tutto.py` righe [A][D] |
| M2 | Il registro HA il livello di ogni passo | campo `effort`: Extra 404, Medio 34, Max 15, **Alto 0** | `m9` [A] · `python3 -I $S/m1_campi.py` |
| M3 | Cambi di livello dentro un turno, passi con **soli esiti** | **0 su 370** (0 su 32 con la 0.8.0 accesa) | `m9` [C] |
| M4 | Cambi di livello, passi con un **ingresso nuovo** (messaggio in coda, skill, avviso) | 8 su 45 (7 su 10 con la 0.8.0) | `m9` [C] |
| M5 | Cosa dice la mod di sé | «21 passi alleggeriti su 37», rotture 0 | `m9` [C] |
| M6 | Regola scritta nei tipi delle mod | «a level on tool results alone is not sent if another is in force, and one on a step with input stays for later tool steps» | `sed -n 22062,22070p <claude-code.d.ts>` |
| M7 | Dopo un messaggio di Mario a metà turno (chat a Max) | 07:06:05 e 07:24:49: Max → Extra, e resta Extra per 4-5 passi | `m9` [B][M] · `python3 -I $S/m6_cambi.py` |
| M8 | La memoria si è rotta per un cambio di livello? | No: 18 cambi, 1 sola riscrittura, ed era dopo una pausa di 8.572 s. 4 pause oltre 1 ora su 4 riscrivono tutto, con o senza cambio | `python3 -I $S/m7_memoria.py` · ultimo comando della sezione |
| M9 | Dove sta l'uscita | routine (dopo un comando riuscito) 74% · primo passo 13% · ingresso a metà turno 11% · dopo un errore 1% (9 passi) | `m9` [D] |
| M10 | Routine che pensa molto (oltre 2.000 token) | 18%; esito corto (<500 caratteri) 9%, esito lungo (>3.000) 29%; ultimo passo (risposta a Mario) 2%, media 619 | `m9` [G] |
| M11 | Quanto costa un passo | rilettura della memoria 3,70 cent · uscita 2,66 cent. Un passo in più = 1.849 token di uscita | `m9` [I] (prezzi presi dalla mod) |
| M12 | Quanto tocca oggi la mod | Medio in 34 passi su 456 = 4,0% dell'uscita; 8 turni su 41 | ultimo comando della sezione |
| M13 | Aiutanti (46 registri) | Fable a **Max**: 521 passi, uscita 719.878, letti 68,5 milioni. Più di tutta la chat principale in un giorno e mezzo | `python3 -I $S/m10_extra.py` (b) |
| M14 | Haiku per i saluti | usato 0 volte; solo 3 inizi di turno su 41 sotto gli 80.000 token | `m10` (c) · archivio della mod |
| M15 | `SEGNI_ERRORE` sugli esiti veri | 28 esiti riusciti su 485 presi per errore (6%); 21 per la parola «(fail)» | `m9` [L] |
| M16 | Prove | 0.8.0: 43 verdi. Con le 2 prove nuove: 2 rosse. Col rimedio (2 righe): le 2 nuove verdi, 2 vecchie da aggiornare | `cd $S/sforzo && timeout 300 claude plugin test .` · `$S/test-rosse.txt`, `$S/test-dopo.txt` |

Ultimo comando (M8, M12): vedi in fondo a `$S/ripresa.txt`? No: è questo, da incollare:
`python3 -I -c "import json;P=[p for p in json.load(open('$S/passi.json')) if not p.get('side')];m=[p for p in P if p['effort']=='medium'];print(len(m),sum(p['out'] for p in m),sum(1 for p in P if (p['pausa'] or 0)>3600),sum(1 for p in P if (p['pausa'] or 0)>3600 and p['cr']>100000))"` → `34 24256 4 4`

Non fatto: `tsc` (nella copia manca `tsconfig.json`); nessuna prova col motore vero (costerebbe token veri).

## 2. Trovate

### 04-1 · difetto · Lo sforzo per passo non parte mai (valore 5 · costo 2 · rischio 1)
- **Prova**: M3, M5, M2. La mod dice di aver abbassato 21 passi; nel registro nessun passo con soli esiti ha mai cambiato livello, e «Alto» non compare mai. La riga «7 passi su 17 ad Extra» delle 06:52 è falsa: in quel turno i passi dopo erano a Max.
- **Causa**: M6. Fable e Opus prendono il livello «per messaggio»: senza testo nuovo il motore tiene il livello in vigore. Le prove erano verdi perché guardano cosa la mod *chiede*, non cosa il motore *manda*.
- **Rimedio**: `sforzo/hooks/register.tsx`: nuova costante `export const PER_PASSO = false` (sopra `PASSI_PIENI`, riga 388) e riga 722 `if (PER_PASSO && e.index > 0 && m === 'auto' && rottureSessione < 2) {`. Poi, confermato con la scatola nera (04-3), togliere il blocco, `livelloPasso`, `testoPassi`, `conto.passi`, l'autodifesa (`ROTTURA`, `livPrima`, `mediaCrea`, `rotture*`) e `classeEsito`/`firmaErrore` (M15 sparisce con loro).
- **Prova «dato → atteso»** (`sforzo.test.tsx`, testo esatto in `$S/metti_prove.py`): chat Extra, «sistema il pannello e prova tutto», 3 passi con 2 comandi riusciti → livelli chiesti `['xhigh','xhigh','xhigh']` e riga senza «passi su». Oggi: `['xhigh','high','high']` (rossa). Da aggiornare le due prove vecchie «per passo: dopo un comando riuscito Alto…» e «messaggio alleggerito che diventa un lavoro lungo…».

### 04-2 · difetto · Un messaggio di Mario a metà turno parte un gradino sotto (valore 5 · costo 1 · rischio 1)
- **Prova**: M7 nel registro; prova rossa nella copia: atteso `['max','max']`, ricevuto `['max','xhigh']`.
- **Causa**: nel codice (provata dalla prova rossa) quel passo è «routine» perché il comando prima è riuscito. Che sia stata la mod ad abbassare i due passi del registro è un'**ipotesi forte**: la chat era a Max e solo la regola «routine» chiede Extra sotto Max; e lì il livello resta (M6).
- **Rimedio**: sparisce con 04-1. Se si tiene il per passo: in `prompt.submit`, ramo `inCorso`, aggiungere `pienoPassi = Math.max(pienoPassi, 1)`.
- **Prova**: dato chat Max, un comando riuscito, poi `prompt.submit('alle 14 voglio che hai finito')` nello stesso turno → il passo dopo chiede `max`.

### 04-3 · idea · Scatola nera (valore 4 · costo 2 · rischio 1)
- **Perché**: il livello mandato è nel registro (M2); manca cosa la mod ha *visto* e *chiesto*. Senza, ogni causa resta dedotta (lezione E10).
- **Rimedio**: in `turn.step` una riga per passo in memoria `{ora, turno, passo, visto: e.effort, chiesto, messaggi: e.messageCount, uscita, scritti}`; a `turn.complete` `$.store.set('nera', ultime 300)`. Zero token. Uno script `tools/` le unisce al registro per ora.
- **Prova**: dato un turno di 3 passi → `archivio.get('nera')` ha 3 righe con `visto` e `chiesto`.

### 04-4 · spreco · Gli aiutanti ereditano Max (valore 4 · costo 3 · rischio 3 · **serve il sì di Mario**)
- **Prova**: M13. La mod esce subito se `e.agentId` c'è (riga 711).
- **Rimedio**: nel primo passo di un aiutante (`e.agentId` e `e.index === 0`: ha un ingresso, quindi il livello parte e resta) un tetto «un gradino sotto la chat, mai sotto Alto», salvo livello suo. Comando `/sforzo aiutanti pieno|sotto`. «Sotto-agenti mai toccati» è una scelta di C1, e oggi Mario ha chiesto il massimo: decide lui. Che la qualità non scenda è un'**ipotesi**.
- **Prova**: dato `/sforzo aiutanti sotto`, `passo($,'max','agente-1',true,0)` → chiesto `xhigh`; oggi `max`.

### 04-5 · spreco · Codice rimasto dalle teorie sbagliate (valore 2 · costo 2 · rischio 2)
- **Prova**: nell'archivio restano 3 chiavi `DEBUG-e10b-*`, e ognuna dice che la copia attiva era lei: mai viste due copie insieme (`m9` [C]). M14: Haiku mai usato.
- **Rimedio**: togliere `prenotaRiga` e `RIGA` (righe 315-327, uso a 802: bastano `scritta` e il filtro); cancellare le chiavi DEBUG; togliere la strada Haiku (`motoreDa`, `PREZZI`, `stimaRisparmio`, la ripartenza). `copiaAttiva` resta finché la scatola nera non mostra che una copia vecchia non lavora più (ipotesi non provata).
- **Prova**: dato un turno con risposta → una riga sola e nessuna chiave `riga-del-turno` nell'archivio.

### 04-6 · idea · Il conto guardi i passi, non solo il pensiero (valore 3 · costo 1 · rischio 1)
- **Prova**: M11. Un livello più basso che fa fare un passo in più perde. Oggi il confronto ha 1 messaggio contro 0: non dirà niente per settimane.
- **Rimedio**: in `turn.complete`, `piu()` somma anche `passi: g.passi + passiTurno`; `testoConto` mostra «passi per messaggio» dei due gruppi.
- **Prova**: dato «grazie» con 3 passi → `conto.misura.bassi.passi === 3`.

## 3. Idee nuove valutate

| Idea | Esito | Perché |
|---|---|---|
| Livello degli aiutanti | Valida (04-4) | Lì sta il grosso (M13) e lì il livello parte davvero |
| Segnali migliori per il passo (strumento, grandezza, parole) | Bocciata | Il motore non manda il livello (M3). E qui 272 passi di routine su 361 vengono dopo `Bash`: il tipo di strumento non distingue niente |
| Salire a Max dopo un giro a vuoto | Bocciata | Sui soli esiti non parte (M6); errori 9 passi su 456; C1 dice «mai Max da sola» |
| Regola nel contesto solo quando serve | Bocciata | La regola costa ~37 token già in memoria; toglierla e rimetterla cambia l'inizio della richiesta (ipotesi: riscrive ~185.000 token) |
| Imparare le soglie dai dati | Rimandata | Campione: 1 contro 0. Prima 04-3 e 04-6 |
| Provare la lucidità | Valida con 04-3 | Segnali: errore al passo dopo (oggi Medio 0 su 23, Extra 8 su 335: troppo pochi), passi per turno, blocchi dei controlli del kit, «pensaci bene» |
| Livello «per tratto» | Già così | È il livello per messaggio: l'unica leva vera, vale il 4% (M12) |

## 4. Ordine consigliato

1. **04-1 + 04-2**: due righe, tolgono un guasto vero e due numeri falsi.
2. **04-3** scatola nera: da qui in poi ogni scelta sulla mod si misura.
3. **04-6** passi nel conto.
4. **04-5** pulizia, dopo un giorno di scatola nera.
5. **04-4** aiutanti: prima la domanda a Mario.
