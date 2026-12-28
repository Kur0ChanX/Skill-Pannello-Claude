# Il giro di capodanno (28/12/2026, copia del progetto a 38ff1693)

**C'è qualcosa da correggere PRIMA del 31/12? NO.** Nei pezzi provati nessun guasto nasce dal cambio d'anno. Restano due cose piccole (sotto, 1 e 2) e un difetto che con capodanno non c'entra (3). I pezzi non provati sono elencati in fondo: per quelli il «no» non vale.

Come: orologio finto per singolo comando (`oro/a "2027-01-01 00:02" comando`), copie separate, `origin` in una cartella locale. Ogni momento è confrontato con lo stesso lancio al 28/12 20:00. In più la stessa notte vissuta due volte: 28→29/12 e 31/12→01/01 (`notte.py`, esiti `oro/nA.txt` e `oro/nB.txt`).

## Cosa ho trovato, dal più dannoso

**1. Le 6 voci «fino al 31/12» si svegliano insieme il 31/12 alle 00:00, non a fine giornata** · `tools/richieste.py`, funzione `sveglia`
- Dato: voce del 28/12 «fino al 31/12». Il 30/12 alle 23:59 dorme, il 31/12 alle 00:01 è «a metà». Il piano passa da «11 a metà · 6 con una data» a «17 a metà»; il totale resta 44. Vanno dal posto 12 in poi, sotto le 11 urgenti.
- Chi se ne accorge: la chat, all'avvio e in «aperte». Non è una valanga: nessun messaggio in più.
- È un difetto? Secondo me no: C25 scrive «Dal 31/12» (`C25-kit-che-si-esamina.md:119`), quindi la sveglia al mattino del 31 è quella voluta. «Fino al» si può leggere anche «31 compreso»: è un dubbio di parole.
- Correzione: nessuna. Danno se si sposta al 1° gennaio: la prova del senza parte un giorno dopo.

**2. La pagina «Il kit» resta con due frasi vecchie** · `docs/pagina-kit.json:441` e `:460`
- Dato: `pagina-kit.py controlla` con l'orologio avanti. Atteso: nessuna frase scaduta. Ottenuto al 01/01: «Dal 31 dicembre.», ma quel giorno è passato. Al 05/01 si aggiunge «La prossima lunedì 4 gennaio.» e «nessun progetto riguardato da 8 giorni».
- Chi se ne accorge: il programma lo dice da solo, come avviso. Mario vede la frase vecchia finché la pagina non si rifà.
- Correzione: cambiare le due frasi quando si fa il lavoro (31/12 e 04/01). Danno possibile: nessuno.

**3. Fuori tema, trovato per strada: due scelte col numero 2 nella domanda riproposta** · `tools/riproponi.py:98-109`
- Dato: domanda con le scelte su una riga sola («1 · sì · 2 · no»), forma che `domanda.py` accetta. Atteso: «3 · non serve più». Ottenuto: «2 · non serve più (la tolgo)» sotto una riga che ha già «2 · no».
- Quando: ogni domanda così, dal giorno dopo. Un «2» di Mario varrebbe per due cose. Nelle 109 domande vere in `docs/domande` non ne ho trovata nessuna scritta così (cercata con un grep): raro.
- Correzione: contare anche le scelte interne alla riga, cioè il numero più alto trovato più uno. Danno possibile: un «· 3 ·» dentro una frase conterebbe come scelta: accettare solo numeri in fila da 1. Non l'ho scritta né provata.

## Provato senza trovare niente
- **Messaggi di Mario a cavallo di mezzanotte**: 23:50 e 23:58 finiscono in `2026-12.md`, 00:02 in `2027-01.md`, tutti nella scorta su `origin`. Se due contenitori creano insieme `2027-01.md`, l'unione tiene i 3 messaggi su 3, in ordine, senza conflitti.
- **Richieste**: `mancano` le vede tutte e tre e in ordine; `riga "31/12 23:58"` scritta il 01/01 va nel file di dicembre, quella delle 00:02 in quello di gennaio. Una voce di dicembre «fino al 05/01» dorme fino al 05/01/2027.
- **Avvio, messaggio, fine turno, ponte del riassunto, «da solo»**: nei 5 momenti nessun errore e nessuna differenza dovuta all'anno. «Da solo» acceso alle 23:50 vale fino alle 11:50.
- **«Aspettano te» e tabella dei giorni**: l'ordine resta giusto; una riga del 31/12 vale 1 giorno il 01/01 (non 364).
- **`riproponi.py` fra 00:00 e 01:00**: era un mio sospetto (ora di Greenwich), smentito: il programma si mette da solo sull'ora italiana.
- **Settimana 53 → 1**: l'avviso della pagella tace dal 31/12 al 03/01, esce una volta il 04/01, tace alla seconda, torna l'11/01. La pagella vera del 04/01 dice «2027-W01, rispetto a 2026-W53».
- **Pulizia delle scorte (30 giorni)**: al 01/01 toglie solo quella del 01/12, al 31/01 anche quella del 31/12, al 01/02 anche quella del 01/01. Solo scorte già nel ramo. Provata la scelta, non la cancellazione.
- **Numeri delle domande**: non dipendono dalla data; la domanda delle 23:59 rilanciata alle 00:20 tiene il suo numero.
- **Prove singole verdi al 28/12, 01/01 00:02, 01/01 09:00, 04/01 e 01/02**: cambio-anno, registro, aperte, richieste, numero-scheda, pulisci-scorte, ora-futura, foto-chieste.
- **Correzione al brief**: il giro di capodanno era già stato fatto il 25/12 (`archivio/C21/rapporti/2026-12-25-prove-al-1-gennaio.md`, 114 su 114). Di nuovo qui: il codice cambiato dopo e i dati veri.

## Non provato, o senza verdetto (per chi viene dopo)
- **Prove `riproponi`, `scorta`, `pagina-kit`: rosse uguali in tutti e 5 i momenti, anche al 28/12**, quindi non per l'anno. `riproponi` senza orologio finto è verde: sotto l'orologio il suo rosso non dice niente. `pagina-kit` è rossa perché manca la riga del Kit 144 (già a 38ff1693). `scorta` si ferma su «seconda scorta entro 2 minuti saltata»: ipotesi, il mio orologio non sposta le date dei file; senza orologio non ha finito in 60 secondi.
- **Prova `ponte-riassunto`**: oltre 110 secondi in tutti i momenti, nessun esito (il ponte vero, lanciato a mano, è a posto).
- **Prove non arrivate in tempo**: promesse, lavoro, archivio-messaggi, uscita-kit, pubblica-kit, fine-turno, da-solo, spreco-token, novita-claude, titolo-giallo, nastro-check, kit-check, cerca-chat, avvio-check, piano. Lista e comando: `oro/prove/gira.sh`.
- **Hook di rete** (kit-aggiorna, kit-sentinella, kit-check): esclusi, perché busserebbero a GitHub. Nel codice di kit-aggiorna ho visto solo secondi, non mesi né anni (letto, non provato).
- **Minuti di GitHub il 1° del mese** (`.claude/conta-minuti.py:125`): solo letto. La riserva si stima sul ritmo di un giorno solo: con 20 minuti usati il 1° gennaio chiederebbe 20 × 31 × 1,5 = 930 minuti da parte. È un calcolo mio, vale a ogni inizio mese; in questa casa non pesa (giro «locale»), negli altri progetti è un'ipotesi da guardare.
- **Uscita di un kit col sì di Mario del 31/12 e pubblicazione il 01/01**: solo letto (`pubblica-kit.py:109` cerca nel mese del sì, giusto).
- **Fuori dalla copia**: la pagina «Stato Avanzamento Progetti» e gli altri progetti.
- **Da dichiarare**: in tre comandi di preparazione ho scritto `rm -r` su mie cartelle dentro `aiutante-3/oro/`, contro il divieto dei comandi che cancellano. Erano nomi nuovi, quindi non risulta cancellato niente; il progetto vero non l'ho toccato.
