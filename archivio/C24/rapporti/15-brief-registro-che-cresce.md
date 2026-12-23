# C24 F4 · Brief per l'esecutore: il ponte e la misura non reggono un registro che cresce per sempre

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f4-cresce/`

## Il problema (fatti misurati, non ipotesi)
- Regola del kit: la chat resta sempre la stessa. Il suo registro (`~/.claude/projects/…/<sessione>.jsonl`) quindi non riparte mai: quello di questa chat pesa 217 MB alla versione r76 e cresce di circa 3 MB a ogni riassunto (da 15 a 40 riassunti al giorno).
- Il ponte (`.claude/hooks/ponte-riassunto.py`, con `tools/cerca-chat.py`) a ogni lancio legge TUTTO il registro vivo più la storia salvata (194 MB). Con la proposta `proposte/in-attesa/2026-12-23-C24-ponte-ordine.patch` applicata: `prima` 6-8 secondi, `dopo` 11-13 a macchina quieta e 10,8-16,7 a macchina carica, memoria di picco circa 460 MB. Il tetto dell'hook è 30 secondi.
- `dopo` lancia anche `python3 -I tools/registro.py porta` con un tetto di 5 secondi (`ponte-riassunto.py`, `porta_misura`, `PORTA_TEMPO`): era pensato per un registro di 13 MB (0,44 s). Oggi da solo vuole 8,0-8,7 secondi e 641 MB: nel ponte non finisce mai, e butta 5 secondi a ogni riassunto.
- Conto mio (stima, da verificare): se il tempo cresce in linea col peso, col registro a 600-650 MB `dopo` tocca i 30 secondi a macchina carica. A questo ritmo sono da 4 a 10 giorni.

## Cosa ti chiedo
### Pezzo 1 · Misura come cresce (prima di toccare niente)
Parti dalla copia con la patch `ponte-ordine` applicata (commit «ponte-ordine»). Il banco di prova dell'esecutore di prima è in `/tmp/claude-0/s/221577547265/scratchpad/f4-ponte2/` e `…/f4-ponte/` (sola lettura: copia del registro vero, `misura.py`, `giro.sh`, uscite `cli-*`): riusalo copiandolo.
1. Costruisci registri finti più grandi partendo dalla copia del registro vero: ×2 e ×3 (attento a non rompere l'ordine: le righe aggiunte devono sembrare tratti nuovi, con ore e identificativi che vanno avanti; se farlo bene costa troppo, dimmi come l'hai fatto e il limite della misura). Disco libero: circa 8 GB, non superare 3 GB e togli i file grossi a fine lavoro.
2. Misura `prima` e `dopo` (3 lanci, secondi e memoria di picco) a ×1, ×2, ×3, macchina quieta e carica (4 processi che girano a vuoto, come nel brief 08). Dimmi: cresce in linea? A che peso si toccano i 30 secondi?
3. Dimmi dove va il tempo (lettura del file, `json.loads`, il resto): una misura, non un'impressione.

### Pezzo 2 · Il ponte legge solo quello che gli serve
1. Elenca TUTTO quello che il ponte ricava dal registro e dalla storia (ogni parte delle uscite di `prima`, `dopo`, `dopo --a-mano`, `erede`), e per ognuna da quanto indietro deve leggere davvero (ultimo tratto, ultimi N messaggi di Mario, tutto).
2. Strada che preferisco, se i fatti la reggono: **niente stato nuovo**; il registro vivo si legge dalla FINE, a blocchi, finché ogni parte ha quello che le serve; se una parte non lo trova (registro strano, segno del riassunto mancante) si torna alla lettura intera di oggi. La storia salvata si legge solo se serve davvero. Se i fatti le danno torto (una parte ha bisogno di tutto), fermati e scrivimi quale parte, con file e riga: decido io fra uno stato salvato in `.git/` e altro.
3. Prova d'uguaglianza: sul registro vero copiato le uscite di `prima`, `dopo`, `dopo --a-mano`, `erede` e dei comandi di `cerca-chat.py` usati dal ponte sono IDENTICHE byte per byte fra il commit «ponte-ordine» e il tuo (usa il `giro.sh` del banco). Una differenza → fermati e dimmela, non «aggiustare».
4. `cerca-chat.py` usato a mano (ricerca nella chat) deve continuare a cercare in tutto: la lettura dalla fine vale solo per le chiamate del ponte.
5. Misura di nuovo come al pezzo 1: i numeri a ×1, ×2, ×3 devono restare quasi fermi al crescere del registro. Se non lo sono, dimmi perché.

### Pezzo 3 · La misura (`registro.py porta`)
1. Misura dove vanno i suoi 8 secondi e i 641 MB.
2. Proponi con i numeri, senza farle tutte: (a) renderla leggera (lettura a righe, senza tenere tutto in memoria); (b) il ponte non la lancia più quando il registro supera un peso che non può finire nei 5 secondi, e lascia la riga che chiede il comando a mano, come fa già oggi dopo il tempo scaduto; (c) altro che vedi. Fai quella che toglie la causa col cambio più piccolo; se è la (b), il peso-soglia viene da una misura e la prova copre i due lati.
3. I numeri che `porta` scrive in `docs/misure/riti.json` non devono cambiare (confronto sul registro vero copiato, prima e dopo).

## Cosa mi riporti (al massimo 45 righe)
Per pezzo: cosa hai cambiato (file:riga), la prova rossa-poi-verde, i numeri prima e dopo in una tabella (peso del registro × secondi × MB). Patch nella CARTELLA: `cresce-ponte.patch` (pezzo 2, sopra «ponte-ordine»), `cresce-porta.patch` (pezzo 3), `ponte-tutto.patch` (da `0a4f308` alla fine, ponte-ordine compresa: prenderà il posto di quella in attesa). Cosa NON hai provato. Ogni fatto che dà torto a questo brief.

## Vincoli duri
Gli stessi di tutti gli esecutori di C24: leggili PER INTERO nella sezione «Vincoli duri» di `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/08-brief-ponte-memoria.md` prima di cominciare, e rispettali alla lettera (repo vero in sola lettura, copia nella CARTELLA a `0a4f308`, registro vero mai stampato, niente push, niente rete, niente altri aiutanti, comandi vietati, file che non si toccano, prove rosse-poi-verdi, al massimo 2 prove alla volta). In più:
- Un altro mio giro di prove gira in sottofondo sulla stessa macchina (1 processore): le tue misure di tempo falle guardando `uptime` e scrivi il carico accanto al numero.
- I testi di comandi che contengono parole vietate non si scrivono nemmeno dentro un comando Bash (la guardia ferma il comando per il suo testo): usa lo strumento Write per i file.
