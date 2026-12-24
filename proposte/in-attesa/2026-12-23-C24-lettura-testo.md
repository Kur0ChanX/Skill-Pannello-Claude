# C24 · Un nome o un messaggio con una lettera «strana» non fa più cadere o tacere i programmi del kit

**Cosa è successo** (rilettura C24, gruppo F3; esecutore Opus, brief `archivio/C24/rapporti/10-brief-lettura-testo.md`, rapporto `14-lettura-testo-rapporto.md`). 53 punti del kit leggono la risposta di un altro programma (quasi sempre git) pretendendo testo UTF-8 perfetto. Un solo byte diverso (nome di file, di ramo o di cartella, messaggio di un commit scritto da un altro programma) faceva cadere il programma o, peggio, gli faceva saltare la riga in silenzio. Guardati uno per uno: 18 corretti, 35 lasciati col motivo (tabella nel rapporto). Il caso grave, la chiave che passava nella scorta, sta nella proposta a parte `2026-12-23-C24-scorta-chiavi`.

**Correzione** (15 file, una regola sola): dove il testo si mostra o si conta, il byte strano diventa «�» (`errors="replace"`); dove un nome torna a git o al disco, viaggia com'è (`errors="surrogateescape"`); `pulisci-scorte.py` copia i file del consumo a byte (prima cambiava anche i fine riga). Nessun comportamento cambia coi nomi normali.

**Prove** (rifatte da me il 23/12 in una copia a parte, base `0a4f308`):
- Ognuna delle 15 correzioni da sola: con la sola prova nuova sul programma di prima la prova è rossa (15 su 15), con la correzione verde (15 su 15).
- Tutte insieme alle altre cinque proposte in attesa (prove pulite, ponte, dubbi, fine turno, scorta): 26 prove verdi su 26 fra quelle dei file toccati.
- L'esecutore: 67 prove verdi su 67 fra quelle che nominano un file toccato.

**Aggiornamento 24/12**: `2026-12-23-C24-fine-turno` è ora in `archivio/C24/rapporti/`; il suo posto l'ha preso `2026-12-24-C24-domande-1-2-3`. Questa patch va riprovata sopra quella.

**Ordine**: questa patch si applica DOPO `2026-12-23-C24-fine-turno` (provato: sopra la sola fine-turno si applica, sulla base da sola no). Due file di prova, `test-domande-chiare.py` e `test-richieste.py`, li toccano tutte e due nello stesso punto: li ho uniti a mano (143 e 96 controlli verdi). Le 15 patch una per una, sulla base, restano in `archivio/C24/rapporti/f3-patch/per-file/`.

**Cosa cambia per le chat**: niente che si veda. Serve a non avere blocchi strani il giorno in cui arriva un nome particolare: caso raro, utilità bassa, rischio basso. È l'ultima della fila.
**Resta**: `avvio-check.py:1169` corretta senza una prova sua; in `pulisci-scorte` il caso del ramo dal nome strano sul programma di prima non è stato raggiunto (cadeva prima, sul consumo); `fine-turno.py` con un ramo non UTF-8 può ancora cadere quando lo stampa (si vede, non tace); non toccate le `open(…, encoding='utf-8')` senza `errors=`; tre copie identiche di `del_kit()` nelle prove (servirebbe un file comune nuovo).

File: `.claude/hooks/avvio-check.py`, `domande-chiare.py`, `kit-check.py`, `nota-turno.py`; `tools/archivio-messaggi.py`, `fine-turno.py`, `giri-fermi.py`, `numero-scheda.py`, `prevolo.py`, `pulisci-scorte.py`, `pulizia-kit.py`, `registro.py`, `richieste.py`, `riproponi.py`, `scarica-kit.py`; e le loro 15 prove.
