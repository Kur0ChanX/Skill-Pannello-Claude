# 14 · Sforzo: banco di prova sui messaggi veri di Mario

Misure del 13/12 (~08:30 it). Il registro è vivo: i conti possono crescere di qualche unità.
Cartella: `B=/tmp/claude-0/s/232122482971/scratchpad/c6/14-sforzo-banco` · insieme d'oro: `$B/oro.json` (53 voci: testo, conFoto, giusto, perché, forza).
Niente è stato cambiato nel repo: i cambi sono provati solo nella copia `$B/sforzo` (rimessa uguale all'originale).

## 1. Misure

| Cosa | Numero | Comando |
|---|---|---|
| Messaggi di Mario nel registro | 50 (14 arrivati a lavoro in corso) → 45 unici | `python3 -I $B/06_raccogli.py` |
| Solo negli archivi (altra chat) | 8 → **53 unici in tutto** (8 con foto) | idem |
| Etichette «giusto» | low 2 · medium 7 · high 18 · xhigh 18 · max 8 | `python3 -I $B/07_etichetta.py` |
| Livello vero della chat | xhigh in 749 passi su 839 (89%) | idem |
| `scegli` dà un livello | 14 su 53 (26%); zitta 39 (74%) | `python3 -I $B/09_gira.py scelte.json && python3 -I $B/08_matrice.py scelte.json xhigh` |
| Segnali nel verso giusto | 10 su 14 (71%) | idem |
| Chat a xhigh: giusti / entro 1 gradino | 20 su 53 (38%) / 47 su 53 (89%) | idem |
| Chat a xhigh: sbagli gravi | 0 troppo bassi, 6 troppo alti | idem |
| Chat a high: sbagli gravi | 7 troppo bassi, 0 troppo alti | idem |
| Messaggi a cui la mod cambia davvero livello (chat a xhigh) | 5 su 53, tutti verso il basso | `python3 -I $B/10_varianti.py` |
| Token in uscita nei turni «low/medium» | 7.441 su 540.407 (**1,4%**); xhigh+max 84,5% | idem, riga (a) |
| Prove della mod nella copia | 43 verdi | `cd $B/sforzo && timeout 300 claude plugin test .` |

**Regola di etichettatura** (fissata prima di far girare `scegli`, in `07_etichetta.py`). Guardo il turno seguito: S strumenti, E errori, R righe scritte, T token in uscita.
- max: S ≥ 40 o T ≥ 50.000 · xhigh: S > 12 o R > 80 o E ≥ 2 o T ≥ 12.000 · high: S > 3 o R > 15 o E ≥ 1 o T ≥ 3.000 · medium: S ≥ 1 o T ≥ 1.000 · low: il resto.
- Catena: se il messaggio dopo arriva a lavoro in corso, le sue misure si sommano.
- Mario dopo corregge o ripete (4 casi, letti a mano): un gradino in più.
- Gli 8 senza registro: giudizio dal solo testo («deboli»).

Limite onesto: la regola misura **quanto lavoro** è servito, non quanto era difficile pensare. Un turno tagliato presto da un nuovo messaggio risulta più leggero del vero (es. n. 33).

**Matrice** (righe = scelta di `scegli`, colonne = giusto):

| scelta | low | medium | high | xhigh | max |
|---|---|---|---|---|---|
| zitta (livello della chat) | 0 | 5 | 13 | 14 | 7 |
| low ↓ | 1 | 0 | 0 | 0 | 0 |
| medium ↓ | 1 | 1 | **2** | 0 | 0 |
| high ↑ | 0 | 1 | 2 | 1 | 0 |
| xhigh ↑ | 0 | 0 | 1 | 3 | 1 |

## 2. Trovate

**14-1 · difetto · «domanda breve» abbassa domande che chiedono un lavoro.**
- Prova: n. 15 «se è meglio prendi tutto automode e miglioralo no?» e n. 51 «si può migliorare questa skill?» → `medium ↓`, giusto high. Dal vivo il n. 15 ha fatto 9 passi a Medio e 30 righe di codice; la mod ha scritto «Medio invece di Extra · domanda breve» (`python3 -I $B/12_riga_sforzo.py`). La regola è giusta 2 volte su 4.
- Causa (misurata): `register.tsx`, `scegliBase`, riga `if (s.length <= 60 && s.endsWith('?'))`: guarda solo lunghezza e «?».
- Rimedio: prima di `const conta =` aggiungere
  `const CHIEDE_LAVORO = parole('miglior\\w*|corregg\\w*|sistem\\w*|aggiung\\w*|togli\\w*|cambi\\w*|rifa\\w*|prendi\\w*|metti\\w*|crea\\w*|fai|fare|fallo|si puo|possiamo|puoi|riesci')`
  e nella riga sopra: `... && s.endsWith('?') && conta(CHIEDE_LAVORO, s).length === 0`.
- Provato nella copia: abbassati sotto il giusto 2 → 0; verso giusto 10/14 → 10/12; con chat a high i giusti 20 → 22; nessun altro messaggio cambia; 43 prove verdi.
- Prova «dato → atteso» (in `sforzo.test.tsx`, oggi rossa): `scegli('si può migliorare questa skill?').livello` → `null`; `scegli('se è meglio prendi tutto automode e miglioralo no?').livello` → `null`. Restano: `scegli('hai altro da finire?').livello` → `'medium'`; `scegli('ok cosa ci manca?').livello` → `'medium'`; `scegli('quanto costa?').livello` → `'medium'`.
- Valore 4 · costo 1 · rischio 1.

**14-2 · idea · l'insieme d'oro come prova stabile.**
- Prova: un modulo di hook non può leggere file (`cannot import "node:fs"`, misurato). Serve un file dati: `sforzo/hooks/oro-dati.ts` (fatto da `oro.json`) e `sforzo/hooks/oro.test.tsx` (modello: `$B/sforzo/hooks/banco.test.tsx`).
- Soglie (chat a xhigh): (a) abbassati sotto il giusto = 0 (oggi 2: rossa; con 14-1 verde); (b) verso giusto ≥ 75% (oggi 71%: rossa; con 14-1 83%); (c) entro 1 gradino ≥ 85% (oggi 89%); (d) mai `max`.
- Attenzione: i messaggi di Mario finirebbero dentro una mod pubblica. **Serve il sì di Mario**, oppure si tengono solo i 14 con segnale, accorciati.
- Valore 4 · costo 2 · rischio 2.

**14-3 · spreco · le regole «verso l'alto» non fanno niente nella chat di Mario.**
- Prova: con chat a xhigh i 9 segnali ↑ non cambiano livello (cambiati 5 su 53, tutti ↓). E il tetto di risparmio delle regole ↓ è l'1,4% dei token in uscita.
- Causa (misurata): `decidi` prende il massimo fra chat e scelta; la chat è già Extra.
- Rimedio: non aggiungere altre parole a `A_FONDO` e `DIFFICILE`; il lavoro va sullo sforzo per passo (84,5% dei token sta nei turni lunghi). Provato: V4 (aggiungere «al massimo», «al meglio», «200%») a xhigh non cambia niente, a high peggiora (giusti 20 → 17).
- Valore 3 · costo 1 · rischio 1.

**14-4 · difetto (causa: ipotesi) · 4 turni di fila a Medio, uno era un lavoro grosso.**
- Prova: 12/12 14:09Z → 22:47Z, n. 20-23, 39 passi a Medio (`python3 -I $B/11_cambi_livello.py`). Il n. 20 («2») ha usato 14 strumenti: giusto xhigh. La mod ha scritto «Opus · Medio · nessun cambio» (`12_riga_sforzo.py`). `scegli('2')` dava già «livello della chat» in quella versione (`git log -S SCELTA_NUMERO -- sforzo/hooks/register.tsx`).
- Quindi non è `scegli`. Ipotesi: livello messo a mano dal selettore; non provata.
- Rimedio proposto: se la chat è sotto Alto e il turno passa `PASSI_LUNGO` (10) passi, la riga sotto la risposta lo dice («chat a Medio, lavoro lungo»). Alzare da sola: serve il sì di Mario.
- Prova: nelle prove «nella chat», chat `medium`, messaggio «2», 10 passi → la riga contiene l'avviso; oggi no.
- Valore 3 · costo 2 · rischio 2.

**14-5 · limite · il testo non dice quanto lavoro seguirà.**
- Prova: 39 zitte su 53; «1» è costato 3 strumenti, «2» 14. Con chat a high i 7 sbagli gravi sono tutti lavori grossi su cui la mod tace.
- I 6 «troppo alti» a xhigh (foto sola, «1», due frasi informative, un testo incollato con «errori», un titolo) non si correggono con una regola sul testo senza rompere «2».
- Rimedio: nessuna regola nuova in `scegli`. Valore 2 · costo 1 · rischio 1.

**14-6 · ipotesi · «genialità» conta come correzione.** `A_FONDO` mette `correzione: true`: se il messaggio prima era stato abbassato, la mod lo «impara» (righe 662-663). Nell'insieme c'è un caso (n. 16 dopo il n. 15). Effetto non misurato.

## 3. Idee valutate

| Idea | Esito | Perché (misura) |
|---|---|---|
| V1 domanda che chiede un lavoro: zitta | promossa | 14-1 |
| V4 parole «al massimo» di Mario | bocciata | a xhigh zero effetto; a high giusti 20 → 17; «al massimo» vuol dire anche «al più» |
| V5 togliere «domanda breve» | bocciata | troppo alti 6 → 8; 2 prove rosse |
| Abbassare le risposte con un numero o la foto sola | bocciata | «1» leggero, «2» grosso: 1 su 2 sbagliata |
| Citazioni «Rispondeva a» che ingannano le regole | smontata | 0 su 50 messaggi nel registro le contengono |

## 4. Ordine consigliato

1. 14-1 (cambio di una riga, prova già scritta).
2. 14-2 (l'insieme d'oro come prova; prima il sì di Mario sui testi).
3. 14-3 (fermare le liste di parole: zero codice).
4. 14-4 (avviso nella riga; prima capire chi ha messo Medio).
5. 14-5 (nessuna regola nuova sul testo).
