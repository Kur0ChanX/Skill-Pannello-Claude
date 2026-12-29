# Kit dopo il 147: niente prove ferme e guardia pari nei progetti già passati al kit unico (C26)

Stato: patch `archivio/C26/kit-dopo-147-prove-ferme.patch`, base b2107853 (ramo dopo il Kit 147); prova rossa poi verde in `tools/test-guscio.py`.

**Cosa è successo** (RVC Main, 29/12 14:27; rifatto qui in un progetto finto): arrivato il Kit 147, in RVC 3 prove su 38 sono rosse e la chat non salva i file nuovi.
- `test-titolo-giallo.py` e `test-avvio-check.py`: sono rimaste nel progetto dal passaggio (fatto prima del 147, quando le prove restavano). Il pacco del kit unico porta una prova sola, `test-guardia.py` (`PROVE_CHE_SERVONO` in `impacchetta.py`): le altre non si aggiornano mai più e diventano rosse appena il codice cambia. Il Kit 147 non le lascia più nei passaggi NUOVI, ma non le toglieva da chi era già passato: buco della cura di E128.
- `test-guardia.py` (nuova) controlla che la guardia riceva anche la lettura web del connettore: nelle impostazioni del progetto la guardia è quella scritta il giorno del passaggio, e nessuno la rimetteva pari. La guardia del kit unico (impostazioni dell'utente, `accendi()`) ce l'ha già.

**La correzione**: `passa-al-kit-unico.py aggiorna` toglie le prove ferme (mai quelle del progetto, mai quelle con modifiche non salvate), dice quale lavoro automatico del progetto le nomina ancora, e mette pari la guardia nelle impostazioni lasciando i controlli del progetto. `attiva.py` se ne accorge da solo all'arrivo di un kit e lo dice, col comando.

**Perché così**: mettere tutte le prove nel pacco le farebbe girare in ogni progetto senza i file che leggono (14 su 85 rosse, misura del 29/12). Toglierle da sé a ogni avvio cambierebbe il progetto senza un salvataggio.
