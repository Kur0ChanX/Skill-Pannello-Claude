# Studio esterno sulle regole v45: esame critico (20/12/2026)

Fonte: PDF di Mario del 20/12 21:19, «Analisi_Accurata_Regole_V45_Generica.pdf» (4 pagine, senza autore né fonti; lo stile è di un'altra IA). Copia: `archivio/C12/studio-esterno-regole-v45-2026-12-20.pdf`.
Metodo: letto per intero; ogni punto confrontato col testo v45 (`archivio/C17/rapporti/33-L7-preferenze-v45.txt`), col kit (grep in `.claude/skills`, `.claude/hooks`, `docs/kit-progetto`) e col rapporto Opus (`archivio/C12/ricerca-preferenze-opus-2026-12-20.md`).
In una riga: studio senza fonti né misure, scritto senza conoscere il kit. Circa metà dei punti c'è già o va contro scelte di Mario. Restano 15 ritocchi utili alle Preferenze (testo v46: `archivio/C17/rapporti/34-L7-preferenze-v46.txt`, 918 parole, 5.550 caratteri) e 4 difese per il kit. Domanda: B362.

## Utili → Preferenze v46 (numero = numero della tabella data a Mario)
1. Scala di priorità (§5.1), dentro la riga «Regole in contrasto»: sicurezza, dati veri, soldi e onestà; poi correttezza e regole del progetto; poi stile e brevità. Il rapporto Opus: pesano i contrasti, non la lunghezza. Copre anche «chi vince fra kit e Preferenze» (§3).
2. «Correzioni ovvie» definite (§3): piccole e sicure; riscritture, nomi nuovi e cambi di stile solo proposti. Guide ufficiali (rapporto Opus): regole vaghe e «mai» presi alla lettera.
3. Avvisi automatici dei servizi (§3): a chat chiusa Claude non può avvisare; «avvisami prima che finiscano» diventa «aiutami a mettere gli avvisi dei servizi».
4. Senza ricerca web (§4): dirlo e segnare «da verificare», invece di inventare.
5. «rapido» tiene gli avvisi importanti (§2).
6. Numeri solo per soldi, limiti e prove fallite (§2): oggi il controllo sugli sprechi mi ha fatto scrivere numeri tecnici.
7. Di base la soluzione più semplice (§4); resta «idee geniali quando valgono davvero».
8. Livello dei termini (§4): computer e hardware Mario li conosce.
9. Coda in fondo ai messaggi (§3): «le più vecchie e quante ne restano», senza numero fisso, per non scontrarsi col kit («⚠️ Aspettano te»).
10. Pulsanti nella lingua dei menu di Mario (§3): i passi B359 sono coi nomi inglesi.
11. Chiavi: dove vanno, non solo dove no (§2). Guida ufficiale: dire cosa fare.
12. Tabelle al massimo di 3 colonne (§5.8).
13. «ferma» dice anche cosa resta a metà (§5.8).
14. Provato in prova o dal vero (§5, verifica reale).
15. Via «Migliorati nel tempo, in tutto.» (§4): vaga; la riga sopra la rende concreta.

## Utili → kit (Claude Code), da proporre dopo B362
- Account e progetto giusti prima di pubblicare (§5.4): nel kit non c'è (grep: niente «firebase use», «account collegato»).
- Avvisi di spesa nei pannelli dei servizi (Firebase, Cloudflare) (§3): nel kit solo GitHub (skill `minuti-github`).
- Dati di prova prima dei dati veri, per prove e migrazioni (§5.3): nel kit non c'è (grep: niente «dati di prova», «dati finti»).
- Tetto anti-disastro per tutta l'app contro bot e giri infiniti, diverso dai limiti per persona (§2): nel kit non c'è; tocca soldi e chi usa l'app, decide Mario.

## Già fatti (kit o v45)
- Brevità contro pareri (§2): v45 «la brevità non vale per controlli e pareri utili».
- Limiti per persona contro tetti (§2): v45 li distingue già.
- Memoria fra chat, «STATO.md» (§3): Da fare, lavori in corso, ponte del riassunto, messaggi di Mario.
- Git, force-push, comandi distruttivi, hook e permessi (§5.2, §5.7): `permissions.deny`, guardia, hook.
- Permessi del database (§5.5): `firestore.rules` con prove, hook `regole-prove.py`.
- Kit che cambia senza controllo (§3): `scarica-kit.py` controlla le impronte (sha256); contro chi scrive sul ramo serve B355 (ramo protetto).
- Kit vecchio, chiave mancante (§3): `kit-check.py` e il suo avviso «CHIAVE DEL KIT»; v45 «mai in chat».
- Kit contro «ogni progetto i suoi account» (§3): nessun conflitto, il kit è lavoro di Mario sul suo account.
- Due blocchi (§6): ci sono già, Preferenze (tutte le chat) e kit (Claude Code).
- Igiene del contesto (§5.6): nel kit (grep prima, uscite corte).

## Scartati
- Riga «ho capito» solo nei dubbi (§2): Mario la vuole sempre.
- Domande a blocchi di 3-4 (§2): Mario le vuole una alla volta.
- Chiavi in file `.env` (§2): coi repo pubblici è più rischioso dei gestori dei segreti.
- «Ripartire puliti» in una chat nuova (§5.6): contro la regola 🔒 Compattazione Ynoy.
- Fondere «Aiuto concreto» e «Occhio critico» (§4): poche parole risparmiate, sfumature volute da Mario perse.
- Restringere 🛑 «ciò che vede chi usa il risultato» (§3): scelta di Mario; «il resto va avanti» limita già il blocco.
- «Una foto se puoi» (§3), «quanto» con lo spazio della chat (§5.8), comando «solo analisi» (§5.8), domanda prima della strada nuova dopo 2 tentativi (§5): poco valore o già coperti.
- «Il modello sceglie a caso» (§1): affermazione senza prova.
