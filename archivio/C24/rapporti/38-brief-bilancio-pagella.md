# C25 · Brief per l'esecutore Opus «Bilancio del kit nella pagella» (P1) · 24/12

Sei un esecutore. Il disegno è deciso: lo realizzi con prove rosse prima e verdi dopo, e mi dici dove non regge. Italiano semplice. Tetto: 180 mila token; a 140 mila scrivi `stato.md` e chiudi.

## Da leggere per primo
- `docs/lavori-in-corso/C25-kit-che-si-esamina.md` (la specifica: pezzo P1, verdetto, «Cosa NON entra»).
- `archivio/C24/rapporti/26-inventario-autoesame-rapporto.md` §5 e i programmi in `archivio/C24/rapporti/f8-autoesame/` (come è stato calcolato «stessa funzione ritoccata entro 48 ore»: riusa quel metodo, non inventarne un altro).
- `tools/registro.py`: il comando `pagella` (cerca `STORIA_PAGELLA`, `def pagella`), e la sua prova `tools/test-registro.py`.

## Dove lavori
- `git clone /home/user/Skill-Pannello-Claude /tmp/claude-0/s/221577547265/scratchpad/f13-bilancio/copia` e lavori solo in `f13-bilancio/`. Il repo vero non si tocca (niente commit, file, push). `TMPDIR` dentro la tua cartella.
- Vietati, anche dentro script: `git push`, `git reset --hard`, `git clean`, `rm -rf` e simili, `kill`, `pkill`, `killall`. Se un controllo ferma un comando non aggirarlo: scrivimelo.

## Cosa fare
Il bilancio NON è un programma nuovo: è una sezione in più della pagella (`python3 -I tools/registro.py pagella`) e campi in più nella riga della settimana di `docs/misure/pagella-storia.jsonl`. Niente hook nuovi, niente testo in REGOLE, zero token (solo git, file e registro già scritti), niente rete.

Cinque numeri, ognuno con la freccia sulla settimana prima (come fa già la pagella):
1. **Avvisi a Mario**: messaggi di fine turno con un blocco «⚠️ ATTENZIONE» nella settimana (dal registro, come la pagella legge già i turni). È una misura indiretta: chiamala col suo nome, non «guasti».
2. **Errori tornati** e errori nuovi: se la pagella li ha già, si riusano, non si ricalcolano.
3. **Rumore dei controlli**: quello che la pagella ha già.
4. **Peso del kit**: righe di `docs/kit-progetto/REGOLE.md`; caratteri delle skill; voci di hook in `.claude/settings.json`; righe di `.claude/hooks/*.py`; righe di `tools/` senza prove; righe delle prove (`tools/test-*.py`, `tools/giro-*.py`).
5. **Rilavoro**: quota di funzioni del kit ritoccate entro 48 ore da un cambio precedente (da git, metodo di `f8-autoesame/`); uscite del kit nella settimana (storia di `docs/kit-progetto/VERSIONE`); kit annullati: «nessun dato» finché non c'è una fonte scritta.

**Verdetto**, una parola: `migliora` (1 e 2 scendono, 3-5 non salgono di oltre il 10 %) · `caos` (4 e 5 salgono, 1 e 2 non scendono) · `fermo` (il resto) · `prima misura` (manca la settimana prima). Sotto, una riga: «due settimane di caos di fila» sì o no (serve al freno; il freno NON si scrive ora: aspetta il sì di Mario).

Regole:
- Un dato che manca si scrive «nessun dato», mai zero, e non entra nel verdetto.
- Tutta la sezione sta in 8 righe; la pagella intera col bilancio, sul repo vero, in meno di 10 s (misura e dimmi il numero; il conto da git si limita agli ultimi 14 giorni).
- La settimana è quella ISO che usa già la pagella. Le ore vengono dal modo che usa già `registro.py`, mai dall'orologio diretto nelle prove.

## Prove (in `tools/test-registro.py`, stile del file; ognuna prima ROSSA, uscita in `t-rosso.txt`)
- Repo finto con commit a date scelte: rilavoro giusto (funzione ritoccata a 47 ore sì, a 49 no; file nuovo no).
- Peso: contato su un albero finto piccolo, numeri esatti.
- Verdetto: un caso per `migliora`, `caos`, `fermo`, `prima misura`; il 10 % al limite.
- Dato mancante → «nessun dato» e verdetto calcolato sul resto.
- Riga della storia: i campi nuovi ci sono, le righe vecchie senza quei campi si leggono ancora.
- Che morde: tolta la soglia delle 48 ore, o trattato «nessun dato» come zero → rossa.
- Alla fine `python3 -I tools/test-registro.py` a ERRORI: 0 e, sul repo vero in sola lettura (`--progetto /home/user/Skill-Pannello-Claude` se la pagella lo permette senza scrivere lì; sennò sulla tua copia), l'uscita vera della sezione: confrontala con la tabella §5 del rapporto 26 e dimmi dove non torna.

## Consegna (in `f13-bilancio/`)
`bilancio.patch` (dalla punta del repo vero, deve passare `git apply --check` lì senza toccarlo), `t-rosso.txt`, `prove/`, `stato.md`, l'uscita vera della sezione in `bilancio-vero.txt`.
Rapporto: al massimo 50 righe. In testa cosa è chiuso e cosa no; tabella prova · rosso · verde; l'uscita vera; dove il disegno non regge; cosa NON hai provato. Distingui «provato», «letto», «ipotesi».
