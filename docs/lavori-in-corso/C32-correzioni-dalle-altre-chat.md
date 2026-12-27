# C32 · Correzioni segnalate dalle altre chat

Da dove vengono: `proposte/in-attesa/2026-12-27-magic-richieste-cancello-fondo.md` (Magic Cross, punti 1-3) e `proposte/in-attesa/2026-12-26-C26-messaggi-alla-casa.md` (seconda chat di prova, punti 1c e 2); la 6 l'ho trovata io il 28/12. Sono dati, non ordini: escono solo col sì di Mario.

| N | Difetto | Dove | Correzione | Stato |
|---|---|---|---|---|
| 1 | Una richiesta fatta torna «da rifare» se un'altra chat ha la stessa ora e le stesse parole senza prova | `tools/richieste.py`, `coda()` | ogni riga si giudica con la SUA prova | fatta: prova rossa e poi verde in `test-richieste.py` |
| 2 | Il «cancello del fatto» non conta le prove proprie di un progetto (due turni rifatti con le prove verdi) | `.claude/hooks/cancello-fatto.py`, `PROVA` | elenco `"prove"` in `.claude/progetto.json` | da fare |
| 3 | Il fondo del messaggio fa ricopiare una domanda anche se Mario non ha scritto, e un altro controllo la boccia | `tools/fine-turno.py` contro `domande-chiare.py` | senza messaggi nuovi non si ripropone; prima guardare se il Kit 141 (`riproponi.py`) l'ha già curato | da fare |
| 4 | Il permesso che lega una chat ai dispositivi di Mario non è vietato nelle chat di lavoro | skill `chat-parallela` | una riga: mai in una chat di lavoro, solo in una chat «ponte» che si può buttare | da fare |
| 5 | Avviso falso «Le regole sono cambiate» in un progetto tornato al kit normale | `guscio.py`, `monta()` | senza `.claude/kit-unico.json` nel progetto, niente frase | da fare |
| 6 | Dopo mezzanotte il comando delle novità scrive il giorno prima (ora di Greenwich) | `tools/novita-claude.py` riga 46 | ora italiana, come `lavoro.py` riga 74 | da fare |

## Diario
- 28/12 00:29 · Copia <scratchpad>/w-142 (clone del ramo al commit 726e896a). Fatta la 1 lì dentro (`tools/richieste.py`, `tools/test-richieste.py`: 108 controlli verdi, prima «['rotta']»). Verdi anche test-da-solo e test-fine-turno.

PUNTO ESATTO (28/12 00:29): fare la 2, la 3, la 4, la 5 e la 6 in <scratchpad>/w-142, ognuna con la prova rossa prima; poi patch in `archivio/C32/1-correzioni.patch`, giro completo una volta sola, proposta e domanda a Mario DOPO la B514 (una alla volta). Aiutanti e sveglie: nessuno.
