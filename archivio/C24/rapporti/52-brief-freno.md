# C25 · Freno, prima «prova del senza», esaminatore (B453): brief per l'esecutore · 24/12 09:39

Sei un esecutore (motore Opus · impegno Extra, chiesto da Mario 24/12 09:37). Il giudizio finale è della chat che ti lancia: tu esegui, misuri e dici dove il disegno non regge.

- Lavori SOLO in una copia: `git clone /tmp/claude-0/s/221577547265/scratchpad/pacchetto /tmp/claude-0/s/221577547265/scratchpad/f19-freno/copia`. Lì applichi `/home/user/Skill-Pannello-Claude/proposte/in-attesa/2026-12-24-C25-bilancio.patch` e fai un commit locale «base». Il repo vero si legge soltanto.
- Tetto RIGIDO: 45 chiamate di strumenti. Alla 38 ti fermi e consegni, dicendo cosa manca.

## La scelta di Mario (24/12 08:37: «453 1 ottimizziamo meglio 3 settimane è ecessivo correggiamo tutto»)
Domanda intera: `docs/domande/B453.txt`. Scelta 1, con una correzione: l'esaminatore si decide dopo UNA settimana di numeri, non tre. Specifica: `docs/lavori-in-corso/C25-kit-che-si-esamina.md` («I pezzi», «Il freno»). La sua paura, che comanda ogni scelta: «sto creando del rumore a furia di cercare ottimizzazioni». Quindi: niente hook nuovi, niente programmi nuovi, niente righe nuove in REGOLE; se per una cosa basta togliere, si toglie.

## I tre pezzi, in quest'ordine
1. **Freno.** Il bilancio sa già dire «due settimane di caos di fila» (`tools/registro.py`, `pagella`). Quando è vero, l'avvio della chat della CASA del kit (il repo con `casa/elenco.txt`) dice UNA riga: questa settimana solo togliere, unire e correggere guasti. Trova dove l'avvio legge già la pagella (`avvio-check.py` o altro) e attaccati lì. Finisce da solo dopo una settimana. In un progetto ospite: silenzio. Dato mancante = niente freno. È un avviso, non un blocco.
2. **Prova del senza, solo la prima.** L'avviso «Modo «da solo» acceso fino alle…» (`.claude/hooks/da-solo.py`) esce a ogni messaggio (522 volte in 5 giorni). Deve uscire a ogni CAMBIO di stato (acceso, spento, ora di fine spostata da Mario, prima volta dopo un riassunto) e tacere quando non è cambiato niente. Il comportamento del modo (sveglie, fermate, tetto) NON cambia: cambia solo quando lo dice. Attenzione: la stessa nota porta anche notizie vere (lavori in sottofondo aperti, «niente sveglia»): decidi coi fatti quali servono alla chat per lavorare bene e quali sono ripetizione, e scrivi il perché. «File nuovo» e «Secondo sguardo» NON si toccano: uno alla volta.
3. **Esaminatore: solo il momento giusto, niente aiutante che parte da solo.** Dopo una settimana di numeri (due pagelle vere a 7 giorni), se il verdetto non è «migliora», la riga del bilancio aggiunge che è ora di decidere sull'esaminatore. Nient'altro: il tetto di spesa lo decide Mario.

## Come
- Prima la prova rossa, poi il codice, poi verde. I casi vanno nelle prove che ci sono già (`test-registro.py`, `test-da-solo.py`, `test-giro-da-solo.py`, `test-avvio-check.py`…), non in file nuovi.
- Per ogni cambio un guasto messo apposta nel tuo codice: la prova deve diventare rossa.
- Misura vera del pezzo 2, su un registro in SOLA LETTURA (`/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl`): quante volte la nota è uscita negli ultimi 5 giorni e quante sarebbe uscita con la regola nuova.
- Le prove `test-giro-*.py` lavorano sul commit HEAD della copia: prima il commit locale, poi la prova.
- Alla fine: le prove toccate, più `test-file-snelli.py`, `test-kit-pulito.py`, `test-classe-cambio.py`, `test-rimandi-regole.py`.

## Vincoli
- Mai sul repo vero: né comandi di git che scrivono, né hook lanciati lì. Mai rete vera, niente push, niente messaggi ad altre chat, niente altri aiutanti.
- MAI un giro completo (`tutte-le-prove.py`, `giro-notte.py`). Prove al massimo due insieme: la macchina ha 4 processori e ci lavoriamo in tre.
- `docs/kit-progetto/VERSIONE`, `MANIFESTO.json`, `IMPRONTE.txt`, `casa/pulito-eccezioni.txt`, `.claude/hooks/guardia.py` non si toccano.
- I comandi vietati (`docs/kit-progetto/REGOLE.md` «Divieti»: forzature di git, cancellazioni ricorsive, processi fermati a mano) non si usano né si ottengono per un'altra strada (nemmeno `shutil.rmtree` fuori dalle cartelle temporanee delle prove). Un controllo ti ferma: lo scrivi e vai avanti col resto.
- Repo pubblico: niente nomi di persone, indirizzi, telefoni, chiavi. Ore nei file mai a stima: `date`.

## Consegna, in `/tmp/claude-0/s/221577547265/scratchpad/f19-freno/`
`freno.patch` (`git diff` dal commit «base»), `stato.md` (scritto dall'inizio e aggiornato a ogni pezzo). Rapporto finale corto: per ogni pezzo file e riga, rosso prima, verde dopo, guasto apposta; la misura del pezzo 2; cosa NON hai provato; dove il disegno non regge.
