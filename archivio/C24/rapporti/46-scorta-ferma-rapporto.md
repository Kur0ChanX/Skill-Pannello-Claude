# C24-g · Falso «SCORTA FERMA»: rapporto dell'esecutore · 24/12

Brief: `45-brief-scorta-ferma.md`. File dell'esecutore: `f17-scorta/` (`scorta-ferma.patch`, `rosso.txt`, `stato.md`, `corsa.py`). Sotto, prima quello che ha detto lui; la verifica mia in fondo.

## Detto da lui
La patch tocca solo `.claude/hooks/scorta.py` e `tools/test-scorta.py`. `test-scorta.py` da 132 a 148 controlli: 16 nuovi, 11 rossi col codice di oggi (gli altri 5 guardano che non cambi ciò che deve restare). Le 13 `tools/test-*.py` che nominano `scorta.py` escono 0, una alla volta.

| Pezzo | Prova | Rosso (oggi) | Verde (dopo) |
|---|---|---|---|
| a · lucchetto | due `scorta.py stop` veri a 1,2 s, con un git finto che rallenta il commit di 2 s | 2 commit gemelli | 1 commit |
| a | come sopra, ma il lavoro cambia fra i due | segno «ferma» | la seconda sopra la prima, tutte e due spinte |
| a | lucchetto tenuto da un altro, evento `msg` | non aspetta | esce zitto in 3,1 s, uscita 0, nessun segno |
| a | attesa ≤ un terzo del limite in `settings.json` | manca | 3 / 20 / 20 s |
| b · gemella | stessi padri e stesso albero, poi la spinta della seconda | segno «ferma» | un commit sopra tutte e due, spinto |
| b | alberi diversi | resta «ferma» | resta «ferma» |
| c · segno acceso | segno acceso da una gemella | avviso, segno resta | segno spento, scorta normale ripartita, ramo `-ferma-` chiuso |
| c | lavoro diverso, o lavoro altrui sopra la gemella | il segno resta | il segno resta |

Spento un pezzo per volta nel codice nuovo: senza a 4 rosse, senza b 2, senza c 4.

- **Corsa vera**: 0 su 20 partendo insieme, 0 su 20 a 0,1 s, 0 su 20 a 0,3 s. Il difetto esce solo rallentando il commit di 2 s (è la prova che resta nel file). Ipotesi sue, non verificate: in RVC la prima copia era lenta (contenitore freddo); due commit uguali nello stesso secondo hanno la stessa impronta.
- **Perché il lucchetto di oggi non basta**: quello vero è in `spingi()` (riga 1260), bloccante, e copre solo l'invio, in un processo a parte lanciato a commit già fatto; quello della riga 1064 (`invio_in_corso`) guarda solo se un invio è in corso; resta scoperto tutto `scorta()` (righe 946-1046: padre letto alla 952, poi commit e `update-ref`). Due copie leggono lo stesso padre, la seconda aspetta il turno d'invio, è rifiutata e arriva a `segna_ferma` (riga 1276).
- **Il segno** contiene una riga «`<scorta> <punta>`»: basta per la prova. Si spegne solo se quella punta è ancora l'ultima conosciuta di GitHub e sta già in una nostra scorta, o una nostra scorta ha lo stesso albero.

### Dove il brief non regge alla lettera (scelte sue)
1. Lucchetto fino al LANCIO della spinta, non fino alla sua fine, con un file suo (`.git/scorta-turno.lucchetto`): la rete (fino a 120 s) resta sotto il lucchetto che c'era, sennò un messaggio di Mario arrivato durante un invio lento uscirebbe senza salvare.
2. «Chi non lo prende esce»: per l'ultimo messaggio l'altra copia può aver già fatto la foto; il messaggio resta in `.git` e parte con la scorta dopo (provato). Se i token finiscono proprio lì non arriva su GitHub (serve un lucchetto tenuto oltre 3 s).
3. Spegnere il segno non basta: la spinta dopo sarebbe rifiutata; perciò `scorta()` prende la gemella come genitore in più.
4. Pezzo b con una nostra scorta più nuova già creata: resta «ferma» come oggi; al messaggio dopo il pezzo c la spegne senza avviso (provato).

### Non provato (suo)
GitHub vero e i dati veri di RVC (là il segno si spegne solo se il contenitore ha ancora in locale la sua scorta gemella); l'hook fermato dal suo limite mentre tiene il lucchetto; due contenitori veri; sistemi senza `fcntl`; lavoro altrui sopra la gemella non ancora scaricato (letto nel codice, non provato).

## Verifica mia (24/12, copia `scratchpad/mio-scorta/copia`)
- La patch dell'esecutore entra sulla punta. Le 13 prove che nominano `scorta.py`, una alla volta: 13 verdi su 13 (`test-scorta.py` 148 controlli, 46 s; `test-avvio-check.py` 87 s).
- Diff di `scorta.py` letto riga per riga (73 righe nuove): d'accordo con le sue 4 scelte. Controllati: l'invio parte con `subprocess.Popen(..., start_new_session=True)` e non eredita il lucchetto; `genitore_extra = ""` prima di tutte le strade.
- **Ritocco mio**: in `prendi_turno()` l'`open()` del lucchetto era fuori dal `try`. Prova rossa prima (file del lucchetto sostituito da una cartella): l'hook usciva 0 in silenzio SENZA fare la scorta. Dopo il ritocco (si salva senza lucchetto): `test-scorta.py` 149 controlli verdi, 47 s. Patch finale: `f17-scorta/scorta-ferma-2.patch` = `proposte/in-attesa/2026-12-24-C24-scorta-ferma.patch`.
- Sul ritocco, le altre 12 prove che nominano `scorta.py`: 12 verdi su 12 (`scratchpad/mio-scorta/prove-2.txt`).
- Giro completo in una copia con tutte e otto le proposte insieme (24/12 07:04-07:14): «113 prove · 113 verdi · 0 rosse · 592 s (4 alla volta)», uscita 0. Uscita: `scratchpad/mio-sei/giro-otto.txt`, copia al commit locale 192fa8e0.
