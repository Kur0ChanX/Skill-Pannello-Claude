# C17 · Lavoro aperto dell'Officina di RVC (18/12 15:06)

Mandato dall'Officina con `send_message`; copia fedele, solo cose del kit. Serve perché il «dopo» stia anche qui.
Cosa resta all'Officina, in RVC, finché la fonte del kit è lì:
1. ADESSO · E714 (proposta di un'altra chat di RVC, C593): `.claude/hooks/da-solo.py` > `classifica` legge male due frasi vere di Mario («… fatto bene, e basta, e poi continuiamo a chiudere tutto» → FERMA; «Devi andare avanti da solo e ti devi fermare solo se c'è una domanda … E perché non lo fai?» → DOMANDA). Parole di Mario (18/12, in RVC): «C'è un problema grave, quando ti dico vai avanti da solo ti interrompi sempre». Correzione: «e basta»/«e niente» a fine elenco non sono FERMA (lo è solo «basta» da solo); «(devi|puoi) andare avanti (da solo)», «continuiamo», «ti fermi solo per/se …» fra gli ORDINI; un ordine «da solo» vince sul «?» dello stesso messaggio; le due frasi come casi in `tools/test-da-solo.py`. Esce come Kit 81. Per la casa: cambio già fatto da prendere con K3/K4.
2. O2 e il resto di O1-O7, quando arrivano.
3. Errori che si ripetono (avvisi d'avvio di RVC, 18/12): «Stop 18 uncommitted» 76 volte, «Stop 13 📮» 41, «Stop 10 segno delle domande nel titolo» 39. Indizio su Stop 10: l'hook del titolo leggeva «Officina 1» invece di «Officina r1» e contava come domanda un passo 👉 (ipotesi, da provare). Causa vera e difesa, poi Kit 82. (Qui, in Mod Claude, 7 giorni: «promessa senza voce» 28, «fine turno» 19, «📮 righe di oggi» 15.)
4. Alla parola «pronti» della casa (O6): l'Officina dà l'ultimo numero e in RVC chiude; prima manda l'ultima versione del suo file C594.
Dati per C8/C16 su richiesta: quiz di lucidità dopo il riassunto in RVC, 8 validi, voto a memoria 9-10 su 10, 0 inventate (`docs/misure/c575-serie-*.md` di RVC).

## Aggiornamento 18/12 15:13 (Officina)
- Kit 81 su RVC (unito in 414f3b710b): E714 fatto (da-solo.py > classifica: ordini «continuiamo», «devi/puoi andare avanti», «ti fermi solo per/se/quando»; «basta» FERMA solo da solo; parole intere di Mario nel commit; test-da-solo rossa prima e verde dopo; impronta 253a1f75).
- L'Officina ha già mandato tutto quello che sa. Ha proposto a Mario di restare aperta ma ferma solo per O2-O7; se Mario sceglie di chiuderla, O2-O7 vanno alla Principale di RVC. La scelta arriva con un messaggio.

## Aggiornamento 18/12 15:17 (Officina)
- Resta aperta e ferma solo per O2 e O6 (scelta 1 della sua domanda a Mario; se Mario dice 2, chiude e O2/O6 le fa la Principale di RVC: lo scrive lei).
- E714 chiuso (Kit 81, 414f3b710b, impronta 253a1f75). PUNTO ESATTO dell'Officina: HEAD di RVC 1e39471f42, niente in sottofondo; aspetta O2 e la risposta di Mario.
- Il file C594 intero arriva con O6, come ultimo invio.
- ERRORE NUOVO del kit, passato alla casa: domande fatte in chat senza scheda nella pagina «Da fare» (nella chat mancava lo strumento ArtifactData) e senza riga in DA-FARE → `tools/numero-scheda.py` ridà lo stesso numero (B340, B341 usati due volte in RVC). Causa: numero preso solo da DA-FARE e pagina. Difesa da pensare: hook che ferma una domanda in chat senza riga in «0. Aspetta Mario», o numero preso anche dal registro dei messaggi. → va nel passo degli errori che si ripetono (C14).
- 15:16: Mario ha scelto 1: l'Officina resta aperta e ferma solo per O2 e O6; al «pronti» di O6 dà l'ultimo numero (oggi Kit 81) e il file C594 intero, poi chiude.
