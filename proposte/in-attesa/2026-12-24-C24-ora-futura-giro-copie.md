# C24 · Avviso sulle ore future e copie del giro, coi ritocchi della rilettura (rossa: hook e strumenti)

Due patch, IN QUEST'ORDINE: `2026-12-24-C24-ora-futura.patch` (entra sulla punta), poi `2026-12-24-C24-giro-copie.patch` (entra solo dopo la prima: toccano righe vicine di `tools/giro-momento-lavoro.py`). Storia: `archivio/C24/rapporti/20-brief-correzioni-126.md`, rilettura `35-…`, ritocchi `43-ritocchi-gialli-rapporto.md`.

## Cosa correggono
- **ora-futura**: la prova rossa ogni sera dalle 23:20 a mezzanotte (C24-c). Coi ritocchi: l'anno scritto conta («24/12/2025 00:20» non è un'ora futura); «24/12 00:00 parte il giro» non avvisa più; niente falso avviso con le date anno-mese-giorno già passate né nell'ora doppia di ottobre.
- **giro-copie**: una preparazione del giro che fallisce lo dice subito, col comando e l'errore di git. Col ritocco: un `commit -a` con soli file nuovi è «niente da salvare», non un guasto; un file cambiato e non aggiunto resta un guasto.

## Prove (rifatte da me in una copia, 24/12)
- `test-ora-futura.py` verde (13 controlli nuovi: 6 rossi col codice di prima) · `test-giro-lavoro.py` 33 verdi · `test-giro-notte.py` 30 verdi (il caso nuovo era rosso prima della riga).
- Giro completo del 24/12 con le SEI proposte insieme (ponte nuovo, avanzo del kit, bilancio, ora-futura, giro-copie, C21-pr), in una copia: «113 prove · 113 verdi · 0 rosse · 586 s (4 alla volta)», uscita 0.

## Non provato
- La sera vera fra le 23:20 e mezzanotte (il giro è stato fatto alle 05:13; il caso della sera lo copre `test-ora-futura.py` con l'orologio finto).

## Limiti che restano
- «24/12 00:00 giro delle prove», senza «parte», avvisa ancora. Nell'ora doppia, al secondo passaggio, un'ora futura entro le 2:59 non viene segnalata.
