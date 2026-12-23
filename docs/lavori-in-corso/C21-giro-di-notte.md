# C21 · Giro di notte sul NZXT: le prove delle app e il kit intero

**Mario 23/12 08:48 (parole intere):** «Ti faccio una domanda, ma le prove che devo fare io delle applicazioni, quando mi dici prova se quello funziona, prova se si possono aggiungere tutte quelle prove nei giri nel mio NZXT la notte. E poi volevo chiederti se nella notte nel mio NZXT si può fare un giro nel kit, se funziona tutto, se ci sono un bel giro completo e curato nei dettagli, se funziona perfettamente tutto quanto, se ci sono problemi, conflitti, se si può ottimizzare qualcosa. Parlo del giro del mio NZXT e non di Claude.»

**Mario 23/12 08:49 (parole intere):** «Parlo delle prove di tutti i progetti, quando mi dici nei progetti, quando mi chiedi prova se effettivamente quello funziona, verifica che c'è quella funzione che ho messo, tutte le cose che hai già messo nell'applicazione che devo visionare io si possono mettere nei giri. Parlo in generale di tutti i progetti, ecco, quando mi chiedi cose del genere.»

**Mario 23/12 08:49 (parole intere):** «e poi è un bel test super completo del kit, con tutto il kit, regole, preferenze, Cloud MD, skill, tutto quanto. Adesso non ricordo tutto quanto, però mettilo tutto. È possibile farlo?»

**Mario 23/12 08:51 (parole intere):** «Ma deve coprire proprio tutto il kit, tutto completamente, compattazione, tutto. Non scrivere solo quello che ti dico io, ma visione cosa significa tutto.»

**Mario 23/12 08:53 (parole intere):** «Mi raccomando, poi ogni funzione in più va aggiunta al giro, se no fa sempre gli stessi giri, e le prove devono essere, i controlli devono essere intelligenti.»

**Mario 23/12 09:13 (parole intere):** «Ovviamente non va a toccare i giri che fa Claude, nel senso i controlli che fa Claude non va a toccarli solo perché lo faccio io come NZXT. Insomma, questa è una cosa in più che sto facendo.»

## Cosa vuole
**Il giro sull'NZXT è IN PIÙ** (Mario 23/12 09:13): nessun controllo, prova o giro che fa Claude si toglie, si accorcia o si salta perché di notte lo rifà il PC.
1. **App, tutti i progetti**: ogni volta che oggi una chat gli dice «prova se funziona» o «guarda se c'è», quella prova la fa di notte il suo PC.
2. **Kit**: di notte, sul suo PC e senza Claude, un controllo completo: kit, regole, Preferenze, CLAUDE.md, skill, hook, strumenti, aiutanti, impostazioni. Problemi, conflitti, cose da rendere più leggere.

## Fatti (23/12)
- Il giro di notte c'è già: «Programma» del Giro intelligente, ogni notte alle 03:00, 4 ore (si può arrivare a 10), solo RVC, emulatore, dati finti (NZXT r29, 21/12; diario C17).
- Prove del kit oggi: 93, tutte lanciate da una chat. Tutti i 44 hook hanno una prova; dei 30 strumenti manca solo `taglia-foto`.
- Installazione vera del Kit 123 in un progetto finto: 198 secondi, prove comprese, senza chiavi (misura del 23/12 01:16).
- Buchi: skill, aiutanti e Preferenze quasi non hanno prove sul contenuto; nessuna prova mette insieme TUTTI i controlli (le fermate del 22/12 nascevano lì: `archivio/C19/rapporti/G2-6-peso-vero.md`).

## Parte B · Il giro del kit: TUTTO (programma `tools/giro-notte.py`, zero token, zero chiavi, zero minuti di GitHub)
**Regola madre: la mappa.** Niente elenco scritto a mano. Il programma legge ogni notte gli elenchi veri e per OGNI pezzo pretende almeno un controllo. Pezzo senza controllo = 🔴 «NON COPERTO», anche se è nato ieri. «Tutto» si misura: coperti N su N.

**I pezzi (contati il 23/12):** 190 file che viaggiano + 22 della casa · 44 hook, 61 agganci in 7 eventi · 44 divieti · 93 prove · 30 strumenti · 14 skill (circa 410 righe di passi) · 2 aiutanti · 58 righe di REGOLE, 4 bloccate 🔒 · Preferenze (42 righe) · CLAUDE.md · impostazioni, connettori accesi e spenti, impegno, soglia · 4 robot di GitHub · file modello dei progetti nuovi · messaggio di prima installazione · mod e pannello Sessioni · file di lavoro (Da fare, diari, richieste, errori, archivio dei messaggi).

**I momenti della vita di una chat** (ognuno rifatto dall'inizio alla fine in un progetto finto):
1. nascita: installazione, primo messaggio, giro del passato · 2. avvio: prima volta, ripresa, dopo giorni, dopo una chat morta · 3. arriva un messaggio: di Mario, di un'altra chat, sveglia, notifica, foto · 4. lavoro: comandi, file scritti, divieti, uscite lunghe · 5. **Compattazione**: soglia a 300 mila, due avvisi, ponte prima e dopo, ultima richiesta parola per parola, domande aperte, versione nel titolo, due riassunti di fila, riassunto a metà lavoro; prova coi 56 riassunti veri nel registro · 6. domande: numero, forma, riproposta, risposta, scadute, silenzio mai preso per un sì · 7. fine turno: tutti i controlli insieme · 8. «da solo»: ripartenze, fermate, 12 ore, limite settimanale · 9. titoli: 6 forme, colori, numero ❓ · 10. salvataggio: commit, push, scorta, rete giù, due chat sullo stesso ramo · 11. promesse, richieste e piano: niente si perde · 12. cambio di motore e piano di Fable · 13. cambio di account · 14. chat parallele e aiutanti: carico, costo, messaggi · 15. foto e misure · 16. PR, giri, minuti, versioni, novità · 17. uscita del kit: file del sì, classe del cambio, numero, impronte, copia pubblica · 18. arrivo nei progetti: aggiornamento da solo, ritorno indietro, file cambiati a mano · 19. pulizia di notte dei rami · 20. pannello Sessioni.

**Come provo ogni pezzo (6 modi):**
- a. **C'è e si legge**: file, forma, rimandi, comandi nominati che rispondono, tetti, 🔒 intatte.
- b. **Fa il suo lavoro**: le 93 prove, mescolate, ripetute, 1 · 4 · 8 insieme. Prova che cambia esito = instabile.
- c. **Insieme agli altri**: migliaia di messaggi e comandi finti contro TUTTI i controlli. Rosso: cosa giusta fermata, cosa sbagliata passata, due che chiedono il contrario, giro senza fine.
- d. **Quando qualcosa si rompe**: rete giù, GitHub giù, disco pieno, file rovinato o mancante, hook che cade, programma ucciso a metà, orologio spostato.
- e. **Nel tempo**: mezzanotte, ora legale, fine mese, **31/12 → 01/01** (14 programmi leggono «gg/mm» senza anno: da provare PRIMA del 31/12), settimana 53, 29/02, file cresciuti 10 volte.
- f. **In progetti diversi**: vuoto, con un kit vecchio (ogni numero dal 76), con app, senza pagina, altro account, nomi con spazi e accenti; versione nuova di Claude Code o motore nuovo senza prezzo.

**Regole, Preferenze, CLAUDE.md, skill:** ogni riga ha una scheda «chi la fa rispettare»: un programma (allora si prova), o solo Claude (allora si dice). Doppioni, rimandi rotti, parole di regole tolte che girano ancora, tetti, 🔒 cambiate senza sì.
**Sicurezza:** chiavi, nomi, indirizzi mai nel pubblico; ogni divieto provato in 20 modi di scriverlo; strumenti negati davvero negati.
**Peso e velocità:** tempo di ogni hook, token sempre caricati, file più grandi, confronto con la notte prima. Solo numeri: niente si toglie (B433 = 2).

**Rapporto:** 🟢 in una riga, 🔴 cosa · dove · come rifarlo · da quando; «coperti N su N»; confronto con ieri. La mattina la Casa del Kit legge solo i rossi e li corregge.
**Il limite, detto a Mario:** il PC prova i programmi e le carte. Non può dire se Claude segue una regola che vive solo a parole, né se due frasi diverse vogliono dire il contrario. Per quelle la mappa dà l'elenco preciso, e lì serve Claude. Idea da valutare: un modello di IA locale sul PC.

## Parte A · Le prove delle app (tutti i progetti)
- Regola nuova: una funzione è finita solo col suo **percorso scritto** (apri, tocca, cosa si deve vedere) accanto al «👁 Lo vedi». Di notte il PC lo esegue, fa la foto e chiude la voce; rosso → la chat corregge.
- A Mario restano solo le cose che il PC non vede: iPhone vero, notifiche vere, ingresso con Google e impronta, dati veri, e i gusti.
- File da cambiare: skill `nuova-funzione`, `domande` («Controlli 🔎»), hook `promesse.py` («👁» senza percorso → avviso). Gli altri progetti hanno bisogno del loro giro: oggi c'è solo RVC.

## Parte C · Mai lo stesso giro, e controlli intelligenti (vale per il kit e per le app)
1. **Il nuovo entra da solo.** Kit: la mappa. App: l'elenco delle funzioni viene dalle Novità e dalle voci «👁»; funzione senza percorso scritto = rosso, e non è «finita».
2. **Ogni notte diverso.** Ordine, dati e strade si pescano a caso; il numero della pesca è scritto nel rapporto, così un rosso si rifà identico.
3. **Prima dove serve.** Priorità: pezzi cambiati da ieri e quelli che li usano, pezzi rotti di recente, pezzi non provati da più notti. Le cose stabili a rotazione, nessuna oltre 7 notti senza prova.
4. **Ogni errore vero diventa una prova fissa.** Un errore di `docs/ERRORI.md` senza la sua prova = rosso.
5. **Si controllano anche i controlli.** In una copia il programma guasta apposta un pezzo (toglie una riga, gira una condizione): se nessuna prova se ne accorge, quella prova è finta → rosso.
6. **Niente falsi allarmi.** Un rosso si rifà 3 volte: sempre rosso = guasto; a volte = «instabile», elenco a parte. Lo stesso rosso non torna ogni mattina come nuovo: «aperto da N notti».

## Passi
- [ ] 0 · 🔴 Cambio d'anno (prova `e`, 31/12 → 01/01) prima di tutto: scade il 31/12
- [ ] 1 · `tools/giro-notte.py`: prima la mappa (coperti N su N), poi un modo per volta (a → f), ognuno con la sua prova (qui, in copia). 👁 Lo vedi: questa chat → primo rapporto · Cosa devi vedere: «coperti N su N», i rossi e cosa ho corretto
- [ ] 2 · Collegarlo al PC: aspetta i fatti da NZXT r30 (chiesti il 23/12 08:50)
- [ ] 3 · Regola del percorso scritto nel kit; poi le voci aperte di RVC, poi gli altri progetti
- [ ] 4 · Prima notte vera e rapporto a Mario

## Diario
- 23/12 08:50 · Lavoro aperto. Domanda di Mario: «È possibile farlo?» → sì, con un limite detto: il senso delle regole un programma non lo capisce. Fatti chiesti a NZXT r30 (session_01WTjqUvcZyrgVkrbPEnrgFP) alle 08:50: sistema del PC, comando non di RVC nel Programma, posto del rapporto fuori dai limiti del cliente, numero dei «👁» aperti.
- 23/12 08:52 · Disegno rifatto sulle parole delle 08:51: non un elenco ma una MAPPA (ogni pezzo degli elenchi veri deve avere un controllo, sennò rosso «NON COPERTO»), 20 momenti, 6 modi. DECISIONI col perché: zero Claude nel giro (lo chiede Mario); il rapporto dice sempre «coperti N su N» così «tutto» si misura; niente si toglie (B433). Trovato: 14 programmi leggono «gg/mm» senza anno, il 31/12 è fra 8 giorni. Segnalazione di RVC Main (silenzio preso per un sì): risposto alle 08:52, il codice della pagina non è qui.
- 23/12 08:54 · TROVATO nel chiudere il turno: promesse.py legge solo le TABELLE di Da fare; dal 21/12 le mie voci sono a elenco («- …»): 18 su 28 con 👁 invisibili, quindi fermate false (promesse.py: 15 in 5 giorni) e promesse non sorvegliate. La skill domande dice tabella: l'errore è nel file, non nell'hook. Esempio perfetto per il giro di notte (modo c).
- 23/12 09:02 · Voci di Da fare in tabella: 28 su 28 viste da promesse.py (erano 10); voce in più dello stesso lavoro = lettera (C19-b), perché numeri-doppi.py vieta il doppio numero. CAMBIO D'ANNO: dei 14 programmi la maggior parte SCRIVE soltanto il giorno; chi lo CONFRONTA: avvio-check (guasto vero: ordine di «Aspettano te» e «Da ripetere oggi» sbagliati dal 1/1), registro e riproponi (già giusti), nastro, titolo-giallo, foto-chieste, ponte (solo «è di oggi?», giusti). Proposta con prova rossa e verde: proposte/in-attesa/2026-12-23-C21-cambio-anno (.md e .patch), fuori PRIMA del 31/12, serve il sì. In sottofondo: tutte le prove con l'orologio finto (scratchpad/orologio/finto.so, OROLOGIO_PASSO in secondi) a 28/12 10:00 (confronto), 1/1 00:10, 2/1 10:00: esiti in scratchpad/orologio/giro-*.txt.
- 23/12 09:06 · Giri con orologio finto a 28/12, 1/1 e 2/1: stesse 5 prove rosse in tutti e tre (avvio-check, cancello-fatto, kit-check, riquadro-sessioni, scorta) → il rosso viene dall'orologio finto, non dal cambio d'anno. Il cambio d'anno è provato da tools/test-cambio-anno.py (rossa col codice di prima, verde dopo). Il finto non sposta le date di ogni programma: per il giro vero serve un altro metodo.
- 23/12 09:10 · Risposta dal PC NZXT (r30, 23/12 08:10, solo lettura): (1) «👁 Lo vedi» aperti: 74; circa 36 fattibili con un percorso nel browser di prova (stima a parole chiave, ±5). Gli altri 38: 13 su pagine di Claude, 11 su servizi veri, 9 sul PC o sulla pagina dei giri, 5 sul telefono. (2) Le foto NON salgono al server: il giro porta al server solo righe di testo (≤160 caratteri). Quindi oggi una chat può scrivere «Visto da Claude · giro <id>» ma non la foto. (3) Il lanciatore del PC accetta SOLO i giri di RVC, due forme chiuse: il giro del kit oggi non è possibile senza cambiarlo. Altra strada: i «progetti ospiti» (GitHub + chiave di registrazione, non è «senza chiavi»). (4) Il giro di RVC alle 03:00 lascia 1,4 GB liberi e fino a 1814 s di attesa del processore: il giro del kit meglio dopo le 07:00. Scelta per Mario: il giro del kit sul PC è un cambio di programma del PC di RVC, o resta solo per RVC.
- 23/12 09:13 · CORREZIONI a ciò che ho scritto dalle 09:03 alle 09:12: (1) le tre righe di B432 ci sono, messaggio delle 01:21 (ritrovate nel registro): era sbagliato dire «non le ho trovate da nessuna parte». (2) Consiglio sul PC cambiato da «dentro il programma di RVC» a «lavoro separato»: la prima strada passa dal server di RVC, che è del cliente (REGOLE «Ogni progetto i suoi limiti»), e il lanciatore va comunque cambiato; la seconda vuole prima il repo privato (oggi è pubblico, letto da GitHub alle 09:14): B436. (3) tools/giro-notte.py NON dipende da dove gira: si costruisce e si prova qui. (4) Il «si» delle 09:12 rispondeva a tre domande: non basta da solo per B436 e B432.
- 23/12 09:23 · tools/giro-notte.py FATTO, prima versione (solo della casa, non viaggia): la MAPPA dagli elenchi veri, 9 tipi di pezzi (file, divieti, agganci, impostazioni, regole, passi di skill, errori, promesse, momenti), 4 copie insieme, senza rete, HOME finta, origine finta; numero di pesca, rosso rifatto 3 volte, «aperto da N notti». Prova tools/test-giro-notte.py: 21 controlli, guasti messi apposta. Primo giro senza prove (seme 23, 15 s): 913 pezzi, 314 verdi, 2 rossi, 137 scoperti (92 sono le prove, non lanciate), 460 a parole. ROSSI VERI: nuova-funzione/SKILL.md:39 e :44 rimandano a i18n-sync ed e2e-testing, skill che nel kit non ci sono (solo in RVC). SCOPERTI VERI: tools/taglia-foto.py senza prova, 23 errori con la sola difesa a parole, 20 momenti senza giro intero. RVC Main (09:18): il codice della pagina che manda i «sì» da solo non è nemmeno lì.
- 23/12 09:29 · GIRO INTERO vero (seme 37613, 177 s, con le 94 prove, copia pulita): pezzi 915; PROVATI 411 su 455 che un PC può provare: 409 verdi, 2 rossi (nuova-funzione:39 e :44, rimandi a skill solo di RVC), 44 scoperti (taglia-foto.py, 23 errori, 20 momenti); 460 righe a parole, contate A PARTE e mai come provate (deciso: il titolo «coperti 871» ingannava). Falsi rossi trovati e tolti: copia senza nome Git, rete chiusa anche verso se stessa. Opzione --solo per rifare una prova.
- 23/12 09:33 · Cambio d'anno APPLICATO alle 09:31 col permesso di Mario su quel comando: 95 prove su 95 verdi, 143 s. Resta: farlo uscire nel kit prima del 31/12.
- 23/12 09:41 · Mario 23/12 09:40: B436 = 2, il giro di notte del kit è un LAVORO SEPARATO sul PC (strada «progetti ospiti»), niente server di RVC. Prima il repo privato (passo 9 di B381, lo fa Mario, ultimo), poi la chiave del PC.

PUNTO ESATTO (23/12 09:29): PROSSIMO PASSO: (a) giri interi dei 20 momenti in MOMENTI di tools/giro-notte.py, uno alla volta: prima COMPATTAZIONE (l'ha nominata Mario), poi fine turno; ogni giro con guasto finto che lo fa rosso; (b) modo c: messaggi finti contro tutti i controlli insieme; modo e: la data come parametro, mai l'orologio finto; (c) parte C 5: guasti apposta nei pezzi veri; (d) una proposta sola coi rimandi rotti di nuova-funzione e la prova di taglia-foto (rossa: skill). CAMBIO D'ANNO da applicare (proposte/in-attesa), fuori prima del 31/12. ASPETTO da Mario: B436, B432 (tre righe delle 01:21). DOMANDE TENUTE: B435, correzione foto. SERA 19:40: numeri e Preferenze v51. Niente in sottofondo.
