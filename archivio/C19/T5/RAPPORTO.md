# C19 T5 · Pagella della settimana: rapporto

La patch è `t5-pagella.patch` e si applica su `d5fe4e2` con `git apply`. L'ho provata su un clone pulito: `--check` passa e la prova resta verde.
La patch tocca 4 file:
- `tools/registro.py`: sottocomando `pagella`;
- `.claude/hooks/avvio-check.py`: avviso settimanale;
- `tools/test-pagella.py`: prova nuova;
- `tools/test-avvio-check.py`: 7 casi nuovi.

La patch non fa commit e non tocca `settings.json`, le guardie, le skill, le regole né i registri dei consumi.

## Come si usa (giro dal vivo, sola lettura)
Comando lanciato dalla copia sul registro vero (`02fc46b3….jsonl`, 23 MB), con `--progetto` sulla copia. Ci ha messo 1,2 s.
Uscita della seconda volta, la prima diceva «riga nuova»:
```
Pagella · settimana 2026-W51 · ultimi 7 giorni: 2026-12-12T12:36 → 2026-12-19T12:36 (UTC) · registro 23.0 MB
controllo · fermate (settimana prima) · $ rifare · rumore = riscritto quasi uguale
fine turno notifiche-lette.py · 8 · 4.16 $ · rumore 0.0 %
fine turno titolo-giallo.py · 8 · 1.67 $ · rumore 0.0 %
fine turno promesse.py · 6 · 1.22 $ · rumore 0.0 %
fine turno piattaforma · 4 · 1.22 $ · rumore 0.0 %
strumento guardia · 4 · 0.90 $ · — · altri 5 controlli: 13 fermate
errori tornati: 7 · E20 ×2 ⬆ difesa da alzare (2 in tutto) · E4 ×1 · E33 ×1 · E36 ×1 · E399 ×1 · RVC E20 ×1
aiutanti: 46 · 202.86 $ · fable 637 chiamate 138.96 $ · opus 889 chiamate 60.08 $ · sonnet 153 chiamate 3.80 $ · haiku 6 chiamate 0.02 $ · senza prezzo nel gemello: claude-opus-4-8 11 chiamate (costo 0)
rispetto alla settimana prima: nessuna riga in docs/misure/pagella-storia.jsonl
storia: docs/misure/pagella-storia.jsonl · riga della settimana aggiornata
uscita 0
```
Le opzioni sono queste:
- `--giorni N`: da 1 a 366, 7 se manca;
- `--json`: l'uscita in JSON;
- `--registro FILE` e `--progetto CARTELLA`;
- `--da` e `--a` sono rifiutate, con uscita 2.

La storia ha una riga per settimana ISO. Se la pagella si rilancia nella stessa settimana, la riga viene sostituita.
Le frecce confrontano con l'ultima settimana più vecchia di quella attuale.
La pagella stampa al massimo 11 righe.
Lanciata da un hook (c'è `CLAUDE_PROJECT_DIR`) non stampa niente.

L'avviso di avvio esce una volta per settimana ISO, contata in ora italiana: «📊 Pagella della settimana: python3 -I tools/registro.py pagella».
La settimana resta segnata in `.git/pagella-settimana.json`.
L'avviso non esce se manca `.git/` o se manca `tools/registro.py`, perché il kit vive anche in progetti che non ce l'hanno.

## Cosa ho riusato di registro.py
- **Controlli**: `blocchi()` così com'è.
  - Fine turno: fermate = `volte`; $ rifare = `spesa_dopo_usd`; rumore = `riscritture_quasi_uguali / volte`.
  - Strumenti negati: $ rifare = `spesa_riuso_usd` (il «fino al riuso», cioè il rifare stretto); rumore «—».
- **Aiutanti**: i casi di `casi_bolletta()`. Le chiamate degli aiutanti sono raggruppate per motore con `NOME_MOTORE`; il numero di aiutanti viene da `C['aiutanti']`. I prezzi sono solo quelli del gemello.
- **Ore e giorni**: `leggi_ora`, `iso_ms`, `giorno_it`, `leggi`.
- **Cose nuove**, solo per la pagella:
  - la lettura di `docs/ERRORI.md` (escono solo sigle e date);
  - la storia settimanale (scritta in un file a parte, poi sostituito);
  - il costo 0 per i motori senza prezzo, applicato solo durante la pagella e poi rimesso com'era.

## Casi di prova
L'uscita rossa, presa prima del codice, è in `rossa-prima.txt`.

`tools/test-pagella.py` ha 32 controlli, tutti su un registro e un progetto finti in una cartella temporanea, con l'ora fissata da `PAGELLA_ORA`. Coprono:
- un blocco fuori finestra che non conta;
- rumore 50 % su alfa: 1 riscrittura quasi uguale su 2;
- beta 0 %;
- strumento negato con il costo fino al riuso;
- totale: 4 fermate e rumore 33.3 %;
- errori nelle due forme del file («tornato il …» e «Torna RVC E20 ed E36»), con il conto nella finestra e in tutto il file, e «⬆» solo per chi è tornato 2 volte o più;
- aiutanti opus e sonnet al centesimo col gemello, e un motore senza prezzo contato a parte senza crash;
- tabella di 12 righe al massimo;
- frecce sulla settimana prima, anche per controllo (▼ e «nuovo»);
- stessa settimana: riga aggiornata, non doppia;
- settimana dopo: riga nuova;
- muta da un hook;
- registro assente: gli errori escono lo stesso;
- `--giorni` sbagliato: uscita 2;
- nessun commit e un solo file scritto;
- l'aiuto nomina la pagella;
- la parola spia non compare nella tabella, nel JSON e nella storia.

`tools/test-avvio-check.py` ha 7 casi nuovi:
- la fase è collegata;
- senza `.git` non esce niente;
- senza `tools/registro.py` non esce niente;
- la prima volta esce la riga;
- sabato e domenica della stessa settimana non esce;
- il lunedì dopo esce, una volta sola;
- lo stato è solo in `.git/`.

Su `test-registro.py` nessuna regressione: `ok 100 controlli · ERRORI: 0`.

Ultima riga di `timeout 280 python3 -I tools/tutte-le-prove.py`, nella copia con la patch:
`73 prove · 73 verdi · 0 rosse · 91 s (4 alla volta)`

## P3 · Testo proposto per la skill `nuova-regola` (NON scritto)
> **Scala delle difese.** Un errore si difende col gradino più basso che basta. I gradini sono, in ordine: testo (REGOLE o ERRORI), skill, avviso di un hook, blocco di un hook.
> Un errore che torna 2 volte sale di un gradino. La pagella settimanale lo segna con «⬆ difesa da alzare» (`python3 -I tools/registro.py pagella`).
> **Una proposta alla volta.** Si cambia un controllo per volta. Una settimana dopo si rilancia la pagella con gli stessi numeri (fermate, $ rifare, rumore, errori tornati).
> Se i numeri sono meglio, il cambio resta. Se sono peggio, si torna indietro e lo si scrive nel diario del lavoro.

## P4 · `docs/ERRORI.md` sopra il tetto (proposta, NON applicata)
Il tetto è 10 KB (10240 byte). Lo controlla `.claude/hooks/file-snelli.py`: riga 26 `('docs/ERRORI.md', 10, 300)` e riga 122 `tetto * 1024`.
Oggi il file pesa 11519 byte.
Criterio: si spostano solo le voci la cui difesa è già un hook o una prova che la controlla. La riga intera va in `ERRORI-STORIA.md` e qui resta una riga corta.

| Voce | Difesa che la controlla (file:riga) | Byte ora → riga corta |
|---|---|---|
| RVC E37 E48 E49 | hook `.claude/hooks/foto-check.py` (righe 32-33, 173) + `tools/test-foto-check.py` | 182 → 88 |
| E18 | `tools/test-kit-check.py:341-342` (nessuna funzione doppia) | 257 → 76 |
| E19 | hook `.claude/hooks/aiutanti.py:6-9` + `tools/test-aiutanti.py` | 247 → 84 |
| E22 | `tools/test-da-solo.py:138-139` (ordine che inizia con «si può») | 284 → 83 |
| E26 | `tools/test-numero-scheda.py:38-40` (B usata in lavori-in-corso) | 272 → 72 |
| E28 | `tools/test-piano.py:394-397` («Fable vai e quanto manca…?») | 274 → 79 |
| E31 | `tools/test-registro.py:289-299` (B5b caso 9) | 277 → 95 |
| E32 | `tools/test-kit-uguale.py:161` (parte 5) | 203 → 80 |
| E38 | `tools/test-da-solo.py:238-240` | 303 → 77 |

Con lo spostamento si liberano 1565 byte e il file scende a 9954 byte, sotto il tetto.
Anche E38 rientra nel limite di 300 byte per riga: oggi ne ha 302 più l'a capo.

Voci tenute apposta:
- **E20**: ha la difesa in `ora-futura.py:28` e `test-ora-futura.py:134`, ma è tornata 2 volte e la pagella la segna «⬆». Toglierla nasconderebbe proprio l'errore che torna.
- **E23**: la sigla in `guardia.py:8,373` è RVC E23 (list_sessions), non l'E23 di qui (heredoc).
- **E41**: la sigla in `guardia.py:108` è un altro numero, non l'E41 di qui.
- **E27**: `tutte-le-prove.py:6` copre solo le prove, non gli hook lanciati a mano.

Le righe corte proposte, una per voce:
- `- **RVC E37 E48 E49** Foto piccole a me e a Mario: le controlla l'hook `foto-check.py`.`
- `- **E18** (14/12) Funzione doppia in un hook: la ferma `test-kit-check.py`.`
- `- **E19** (14/12) Aiutanti generici sul motore caro: li ferma l'hook `aiutanti.py`.`
- `- **E22** (14/12) Ordine lungo letto come domanda: casi veri in `test-da-solo.py`.`
- `- **E26** (15/12) Numero di scheda già usato: `test-numero-scheda.py`.`
- `- **E28** (15/12) «Fable vai e …?» non letto come scelta: `test-piano.py`.`
- `- **E31** (15/12) «Fino al riuso» contava il messaggio negato: caso 9 di `test-registro.py`.`
- `- **E32** (15/12) Voci del kit senza `[ -f ]`: parte 5 di `test-kit-uguale.py`.`
- `- **E38** (16/12) «LAVORO FINITO» sopra la riga Sforzo: `test-da-solo.py`.`

## DUBBI
1. **Guasto che c'era già, trovato oggi.** Sul registro vero `registro.py blocchi` si ferma con `ErroreGemello: prezzo mancante per il motore 'claude-opus-4-8'`. Il motore compare in 29 righe, per esempio un aiutante in `subagents/agent-a8940fc….jsonl`.
   - Lo stesso guasto vale per `bolletta` e per le voci di `misura`, perché tutti usano `gt.carica`.
   - La pagella lo aggira: dà costo 0 a quelle chiamate e le conta a parte.
   - La cura vera è aggiungere il prezzo a `PREZZI` di `gemello-token.py`, con la fonte e la data (E21). Non l'ho fatto: niente prezzi a memoria.
2. **Rumore 0 % su tutti i 29 fine turno della settimana.** Ci sono due spiegazioni possibili:
   - il criterio ≥ 0,9 di `blocchi` è troppo stretto;
   - le riscritture quasi uguali davvero non ci sono.

   Non l'ho verificato. Un secondo criterio fatto di soli numeri, per esempio «dopo lo scatto 1 sola chiamata e niente strumenti», va deciso prima di scriverlo: oggi misurerebbe anche le correzioni utili.
3. **«Torna RVC E20 ed E36».** Ho letto «RVC» come valido solo per E20, quindi E36 conta come l'E36 di questo progetto. La frase però è ambigua.
4. **«Torna E399»** (voce E43): nel file non esiste nessuna E399, forse è un errore di battitura. La pagella la conta così com'è scritta.
5. **E4**: il file dice «tornato 14/12» ma aggiunge che i ritorni del 18/12 non sono provati. La pagella conta solo la data scritta dopo «tornato».
6. **Il registro è uno solo**: il `.jsonl` più recente, con i suoi aiutanti, come per gli altri sottocomandi. Le altre sessioni della settimana, che stanno in altri file, non si contano. Una pagella su tutta la settimana vera sarebbe il gradino dopo.
7. **Storia**: viene scritta anche quando la pagella parte da un hook (muta, come `porta`). Non viene scritta senza registro, così una riga buona della settimana non viene sostituita da una piena di `null`. Il file `docs/misure/pagella-storia.jsonl` va nel commit della chat.
8. **Avviso di avvio**: esce anche al riavvio del contenitore, una volta a settimana. In `passi` l'ho messo prima di «difetti dei giri».
9. **Numeri dal vivo**: cambiano da un giro all'altro, perché il registro è quello della sessione che lavora e cresce (opus è passato da 887 a 889 chiamate fra i due giri).
10. **Voci RVC in P4**: forse sono uguali in tutti i progetti del kit. Prima di spostarle conviene controllare il pacchetto del kit.
