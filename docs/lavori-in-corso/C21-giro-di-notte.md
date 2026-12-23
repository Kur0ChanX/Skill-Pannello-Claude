# C21 · Giro di notte sul NZXT: le prove delle app e il kit intero

**Mario 23/12 08:48 (parole intere):** «Ti faccio una domanda, ma le prove che devo fare io delle applicazioni, quando mi dici prova se quello funziona, prova se si possono aggiungere tutte quelle prove nei giri nel mio NZXT la notte. E poi volevo chiederti se nella notte nel mio NZXT si può fare un giro nel kit, se funziona tutto, se ci sono un bel giro completo e curato nei dettagli, se funziona perfettamente tutto quanto, se ci sono problemi, conflitti, se si può ottimizzare qualcosa. Parlo del giro del mio NZXT e non di Claude.»

**Mario 23/12 08:49 (parole intere):** «Parlo delle prove di tutti i progetti, quando mi dici nei progetti, quando mi chiedi prova se effettivamente quello funziona, verifica che c'è quella funzione che ho messo, tutte le cose che hai già messo nell'applicazione che devo visionare io si possono mettere nei giri. Parlo in generale di tutti i progetti, ecco, quando mi chiedi cose del genere.»

**Mario 23/12 08:49 (parole intere):** «e poi è un bel test super completo del kit, con tutto il kit, regole, preferenze, Cloud MD, skill, tutto quanto. Adesso non ricordo tutto quanto, però mettilo tutto. È possibile farlo?»

**Mario 23/12 08:51 (parole intere):** «Ma deve coprire proprio tutto il kit, tutto completamente, compattazione, tutto. Non scrivere solo quello che ti dico io, ma visione cosa significa tutto.»

## Cosa vuole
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

## Passi
- [ ] 0 · 🔴 Cambio d'anno (prova `e`, 31/12 → 01/01) prima di tutto: scade il 31/12
- [ ] 1 · `tools/giro-notte.py`: prima la mappa (coperti N su N), poi un modo per volta (a → f), ognuno con la sua prova (qui, in copia). 👁 Lo vedi: questa chat → primo rapporto · Cosa devi vedere: «coperti N su N», i rossi e cosa ho corretto
- [ ] 2 · Collegarlo al PC: aspetta i fatti da NZXT r30 (chiesti il 23/12 08:50)
- [ ] 3 · Regola del percorso scritto nel kit; poi le voci aperte di RVC, poi gli altri progetti
- [ ] 4 · Prima notte vera e rapporto a Mario

## Diario
- 23/12 08:50 · Lavoro aperto. Domanda di Mario: «È possibile farlo?» → sì, con un limite detto: il senso delle regole un programma non lo capisce. Fatti chiesti a NZXT r30 (session_01WTjqUvcZyrgVkrbPEnrgFP) alle 08:50: sistema del PC, comando non di RVC nel Programma, posto del rapporto fuori dai limiti del cliente, numero dei «👁» aperti.

PUNTO ESATTO (23/12 08:50): PROSSIMO PASSO: passo 1, tools/giro-notte.py in una copia (scratchpad/w-notte da HEAD), blocco 4-6 per primi (regole, Preferenze, skill: è ciò che oggi non ha prove), poi 1, 2, 3, 7, 8; ogni blocco con la sua prova rossa e verde; primo giro qui e rapporto a Mario. Va in casa/fuori-dal-kit.txt o elenco.txt (lo decide il collegamento). Domande tenute per ultime: B435 e correzione foto (spreco). Copia scratchpad/w-spreco: patch già in proposte/in-attesa, si può togliere.
