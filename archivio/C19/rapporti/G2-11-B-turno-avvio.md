# G2-11 gruppo B · turno e avvio (22/12/2026)
In una riga: 5 coppie; la più certa è la 1: leggere una notifica qualunque fa dimenticare all'hook la sveglia già messa, e lui ne chiede un'altra (5 fermi falsi su 12).

## Tabella delle coppie
| n | momento | le due parti | prova | danno | cura più piccola |
|---|---|---|---|---|---|
| 1 | notifica che arriva, da solo acceso | `.claude/hooks/da-solo.py:590-592` (cerca «scheduled trigger» in ciò che ha letto) contro la piattaforma, che scrive quella frase in OGNI lettura; poi `:558-560` (una sveglia arrivata cancella anche quella dopo) | DAL VIVO: 5 fermi falsi su 12 (21/12: 2; 22/12: 3); rifatta in prova | secondo messaggio, sveglie doppie, una ripartenza in più | `:590` cerca `origin: scheduled trigger`; `:560` non cancella una sveglia non ancora scaduta |
| 2 | nasce una domanda, da solo acceso | `tools/fine-turno.py:194` e `:214` (con `--domanda`: titolo giallo, niente sveglia) contro `da-solo.py`, ramo «la domanda va PER ULTIMA» (sveglia e continua) | DAL VIVO 1 volta (22/12, 20:20 UTC); rifatta in prova | Mario legge la domanda, poi «vado avanti, te la rifaccio alla fine»; titolo giallo a chat che lavora | togliere l'eccezione `and not nuove` a `:194` e passare all'hook un messaggio con la domanda |
| 3 | fine del lavoro libero, da solo acceso | `da-solo.py` («gliela rifai quando il lavoro libero è finito») e skill `domande:21` contro `fine-turno.py:214` e `domande-chiare.py:473` (modo acceso = niente domande vecchie) | DAL CODICE, rifatta in prova; mai vista dal vivo | la domanda rimandata non torna intera: resta una riga in «Aspettano te» | in `fine-turno.py:214` nasconderle solo se il piano ha ancora una voce libera |
| 4 | cambio account, da solo acceso | skill `cambio-account:16-20` (chat chiusa, passi in 👉) contro `da-solo.py` (👉 non ferma: vuole la sveglia) | DAL CODICE, rifatta in prova; mai vista dal vivo | la chat chiusa si risveglia e lavora sullo stesso ramo della nuova, coi token quasi finiti | «cambio account» fra le parole che spengono il modo (`FERMI`) |
| 5 | domanda riproposta 🔁, da solo acceso | skill `domande:21` («anche riproposta 🔁 … niente sveglia»; «parte solo col suo ordine») contro `da-solo.py:516-524` (solo 🔁 = sveglia) e skill `domande:98` («senza nessun ordine») | DAL CODICE, rifatta in prova | la chat segue la skill e l'hook la ferma | solo testo: togliere da `:21` «anche riproposta 🔁» e «parte solo col suo ordine» |

## Prove
- **1, premessa falsa.** 208 letture su 215 (18-22/12) contengono «scheduled trigger»: sta nel testo fisso («A scheduled trigger is a stored prompt…»). 74 letture portavano solo altro (chat, GitHub). L'intestazione vera è `origin: scheduled trigger (…)`.
- **1, fermi falsi (UTC).** Per la frase fissa: 21/12 14:50 · 22/12 15:27 · 22/12 18:45. A catena, la sveglia A cancella la B: 21/12 10:05 · 22/12 18:46.
- **1, esempio.** 18:43:54 sveglia per le 18:46 · 18:44:31 letta una notifica di un'altra chat · 18:45:23 fermo «manca la sveglia» · 18:45:25 seconda sveglia · 18:46:54 altro fermo, con la seconda in volo.
- **1, in prova** (`B-prova1.py`): testo vero = fermo; stesso testo senza la frase = passa.
- **1, perché le prove sono verdi:** `tools/test-da-solo.py:449` usa un testo inventato, non quello della piattaforma.
- **2, in prova** (`B-prova2.py` A): `fine-turno.py --domanda B9` dà il titolo giallo e nessuna sveglia; subito dopo l'hook ferma con «PER ULTIMA». `test-fine-turno.py:118` e `test-da-solo.py:532` chiedono cose opposte; nessuna prova le mette insieme.
- **3, in prova** (B e C): domanda B5 aperta, piano senza voci libere. `fine-turno.py` non la stampa, `domande-chiare.py` passa; con «LAVORO FINITO» passa anche `da-solo.py`. A modo spento la domanda torna (D).
- **4, in prova:** «continua da solo», poi «cambio account», messaggio coi passi → fermo «manca la sveglia», modo ancora acceso. Dal 22/12 il modo si accende anche dal piano, senza ordine.
- **5, in prova:** messaggio con la sola domanda 🔁 → fermo «manca la sveglia».

## Guardate e scartate
- Messaggi di Mario a turno aperto senza hook: no, 91 su 106 hanno l'uscita degli hook entro 40 righe. Gli altri 15 sono del 18-21/12, causa non cercata.
- Piattaforma «commit and push» a fine turno: 35 fermi in 5 giorni (20 file non in commit, 13 commit non spediti, 2 file nuovi). Vera, ma già trattata in `domande:20` e nella coppia nota 1. Resta la frase «ask it again in full», contro «mai riscrivere»: 5 volte con una domanda nel messaggio, 4 riscritte.
- Scorta «uniscila» al riavvio (`avvio-check.py:546`): 51 unioni dal 18/12, 2 con file fuori da messaggi e archivio. Ripetizione più che conflitto; le copie sono dell'altro aiutante.
- `kit-aggiorna.py` a fine turno: nella casa del kit esce subito, negli altri non fa push (dal testo in testa al file).
- Titolo: `REGOLE.md:65` dice giallo col ❓, la skill verde se c'è la sveglia; l'hook segue la skill. Solo testo.
- Soglia a 300 mila: il file locale (347000) è delle 21:52 UTC, il riassunto delle 22:07 è partito ancora a 347.978. La macchina non è ripartita dopo: DUBBIO, da rivedere al prossimo riavvio. In una chat nuova quel file nasce dopo la partenza: il primo tratto dovrebbe andare a circa 345 mila (IPOTESI).

## Non guardato
- `piano.py inizio`, `kit-sentinella.py`, `promesse.py`, `nastro-check.py`, `foto-chieste.py`: non letti.
- `ponte-riassunto.py` e `avvio-check.py`: solo le righe cercate. Riassunto e avvio: nessuna coppia nuova provata, ma lettura parziale.
- Registri delle altre chat e degli altri progetti: non aperti.
