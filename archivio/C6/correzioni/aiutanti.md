# C6 04-4 · aiutanti un gradino sotto la chat · 13/12/2026
Stato: FINITO nella copia (repo vero non toccato, niente commit). Patch: `archivio/C6/correzioni/aiutanti.patch` (4 file, +153 −21). `git apply --check archivio/C6/correzioni/aiutanti.patch` dalla radice del repo: esito 0 (controlla soltanto, non applica).

## Cosa cambia (mod Sforzo 0.8.1 → 0.8.2)
- `register.tsx` · `turn.step`: per un aiutante al passo 0, con livello a parole e copia attiva, scelta «sotto» (di serie) → chiede un gradino sotto (`livelloAiutante`: Max→Extra, Extra→Alto; Alto o meno non si tocca). Passi dopo il primo, o «pieno»: come oggi. Nessuna riga 🧠, nessun numero nuovo.
- «Livello suo»: variabile nuova `livChat` = ultimo `e.effort` VISTO a un passo della chat (non quello chiesto dalla mod). Aiutante con livello diverso → scelto apposta, non toccato. `livChat` ignoto (nessun passo della chat) → tetto applicato.
- Comando: `/sforzo aiutanti sotto|pieno` salva in `$.store` chiave `aiutanti`; `/sforzo aiutanti` dice lo stato; assente o valore strano = «sotto». Aggiornati `description` e la frase «Non conosco…».
- Scatola nera: riga del passo 0 di ogni aiutante (anche con «pieno») con campo `agente`; salvata SUBITO (`salvaNera`, in cima al file, un salvataggio alla volta) e ancora a `turn.complete` per la chat. `types/index.d.ts`: `Nera.agente?`, tipo `Aiutanti`.

## Prove (`claude plugin test .` nella copia)
| Prova | Rosso prima del cambio | Verde dopo |
|---|---|---|
| a | Expected ["xhigh"] · Received ["max"] | pass |
| b | Expected «un gradino sotto» · Received «Non conosco «aiutanti»…» | pass |
| c | Expected […, "xhigh", "xhigh"] · Received […, "xhigh", "max"] | pass |
| d | già verde (è una guardia: i passi dopo il primo non cambiano) | pass |
| e | Expected [["agente-1", 0, "max", "xhigh"]] · Received [] | pass |
Prima: 48 pass, 4 fail (52). Dopo: **52 pass, 0 fail**. `claude plugin validate .`: «Validation passed with warnings» (solo icona mancante, c'era già).

## Dubbi
1. **Una prova vecchia è cambiata** (non potevano restare uguali tutte e 47): «grazie va su basso; sotto-agenti…» voleva l'aiutante a Extra con chat a Extra; col nuovo «di serie» va ad Alto. Cambiati titolo e attesa (`'xhigh'` → `'high'`).
2. `turn.complete` per gli aiutanti: NON provato se scatta (il gestore esce se c'è `agentId`, quindi il tipo lo prevede). Per questo la riga si salva subito, con get+set dentro un try.
3. «Livello suo» è una deduzione: confronto col livello VISTO della chat. Se il motore desse all'aiutante il livello CHIESTO dalla mod (es. chat Alto, «pensaci bene» → Extra), lo scambierei per «suo» e non lo abbasserei. Lo dirà la scatola nera.
4. Ipotesi, non provate dal vivo: che il motore obbedisca al livello chiesto al passo 0 di un aiutante e lo tenga nei passi dopo (prove solo col motore finto).
5. Primo errore mio: `salvaNera` dentro `register` → «hooks module did not load» (`$` si passa solo a funzioni in cima al file). Spostata in cima.
