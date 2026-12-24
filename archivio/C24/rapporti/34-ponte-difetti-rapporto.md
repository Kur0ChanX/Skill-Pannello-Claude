# C24-f · Rapporto dell'esecutore Opus «Difetti del ponte nuovo» (brief 31) · tornato il 24/12

Patch e dati: `f10-ponte3/` qui accanto (`ponte-tutto-3.patch` da `555bf4d9`, `difetti.patch`, `stato.md`, `misura-d1.txt`, `t-rosso.txt`). NON ancora riletto né rimisurato da me.

**In testa.** Chiusi e provati: D1 parte a), D2-D8 e le tre prove che mordono. **D1 b) non regge alla misura: fermato lì, serve la mia decisione.** Repo vero non toccato.

## D1 b): la misura sul registro vero (`misura-d1.txt`)
- 77 confini, 72 con la loro riga `prima`. In **40 su 72** ci sono da 1 a 30 righe `assistant` vere fra quella riga e il confine.
- Il taglio è netto. I 40 casi hanno tutti `compactMetadata.precomputed: true`; i 32 senza quel campo hanno tutti 0 righe. Quindi la chat lavora mentre il riassunto si prepara (fino a 22 minuti): b) avrebbe scartato 40 pronti buoni.
- Fatto solo a), il segnale `.prima-in-corso`. Una prova tiene fermo il caso buono: chat che lavora durante il riassunto → `pronto: true`, anche a mano.
- **Resta aperto (provato):** pronto vecchio SENZA un secondo `prima` → esce ancora «richiesta B» come ultima, `pronto: true`. Succede solo se `prima` non parte per niente.
- **Proposta sua, non fatta:** usare b) solo se il confine nuovo è già scritto e non ha `precomputed`. Sul registro vero darebbe 0 falsi allarmi su 32; non copre i riassunti `precomputed`.

## Difetti (rosso in `t-rosso.txt`, verde in `prove/fine-ponte-riassunto.txt` nella sua cartella)
| | prova | rosso di prima | verde dopo |
|---|---|---|---|
| D1a | secondo `prima` tagliato, o fermato dal motore; anche a mano | «richiesta B», diario `pronto True` (4 righe) | «richiesta NUOVA39», `pronto False` |
| D2 | registro ripartito, diario fermo / perso | numero 3 / 2 (vero 13) | «?» → 13 in tutti e due |
| D2 | chat nuova pesante; chat senza confini | già verde | 3 dopo il costruttore; 1, niente «?» |
| D3 | diario occupato 9 s, tetto 6 s | tre fasi «fermata», 0 righe | 5,0 s l'una, 1 riga l'una |
| D3 | costruttore col diario occupato, limite 2 s | non esce, lucchetto preso | esce a 2,1 s, uno nuovo finisce |
| D4a | 4 errori (sezione o lettura rotta, `dopo` e `dopo2`) | uscita `''` | «GUASTO (tipo)», MANCA, ultima richiesta, `guasto` nel diario e nel log |
| D4b | registro vuoto · ora `null` (leggera e pesante) · disco pieno | uscita `''` | ponte senza guasti; col disco pieno n. 3 e «richiesta D» |
| D5 | chat leggera tagliata | nessuno stato | stato scritto, la fase dopo lo usa ed è intera |
| D6 | `scorta.py` lentissimo | `['','']` | testo del taglio in `dopo` e `dopo2` |
| D7 | scrittura del contatore fallita | file azzerato `''` | contatore di prima, nessun avanzo |
| D8 | sola coda | `[None, None, None]` | `coda: true` nelle tre righe |

**Prove che mordono** (difesa tolta → rosso; rimessa → verde): `start_new_session` («il costruttore è staccato … ([False, False])»); sveglia ripetuta («sveglia inghiottita una volta … (6.0 s su 6)»); `forza=True` in `chiudi` («D5: … scrive lo stato (False)»). Tolte anche segnale, seconda sveglia e limite del costruttore: rosse D1, D3, D3. In tutte e sei le copie è rossa anche una riga F1b: ipotesi sua, lì accanto mancava un altro hook; nella copia vera è verde.

## Giri finali (suoi)
- `test-ponte-riassunto` 78 s, `test-avvio-check` 129 s, `test-cerca-chat` meno di 1 s: ERRORI: 0. Verdi anche nome-main, registro, giro-account, giro-arrivi, giro-momenti, giro-titoli.
- Tempi, registro finto da 9,8 MB reso «pesante» abbassando la soglia, prima = dopo: `prima` 0,09-0,10 s, `dopo` 0,07-0,08, `dopo2` 0,07-0,08 (massimo 0,12).
- `ponte-tutto-3.patch` in un clone nuovo dà lo stesso albero; `git apply --check` passa anche su `21e738f0`.

## Aggiunte sue, da approvare (io)
- Il testo del **taglio** della parte A cerca l'ultima richiesta negli ultimi 200 kB, se il sacco non ce l'ha (io lo chiedevo solo per il guasto).
- `pronto` nel diario viene dal ripiego vero, non dal testo: con un taglio o un guasto prima del pronto avrebbe scritto `true`.
- `aggiorna_diario` non cade se la scrittura fallisce: per questo col disco pieno il numero è giusto. Ma quella scrittura persa non viene segnalata da nessuna parte.

## Aperti e NON provati
- Difetto 7 della rilettura: se il costruttore finisce dopo il confine nuovo, `dopo` ricalcola e scrive a torto «`prima` non era partito o non aveva finito». Il contenuto è giusto.
- Col diario occupato la fase dura fino a 1 s dal tetto (29 s su 30). Il ponte è già stampato, ma non si sa se il motore lo mostri prima della fine dell'hook.
- `--a-mano` aspetta ancora il lucchetto del diario senza limite (letto).
- Non provati: hook in un riassunto vero, disco davvero pieno, tempi delle fasi nuove sul registro vero da 223 MB, difetti 8 e 9 salvo `_salva_versioni`, giro completo.
- Pulizia: la guardia ha bloccato la sua pulizia e non l'ha aggirata; la sua cartella pesa 484 MB.
