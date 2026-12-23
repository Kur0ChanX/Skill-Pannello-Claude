# C21 · Giro di notte sul NZXT: le prove delle app e il kit intero

**Mario 23/12 08:48 (parole intere):** «Ti faccio una domanda, ma le prove che devo fare io delle applicazioni, quando mi dici prova se quello funziona, prova se si possono aggiungere tutte quelle prove nei giri nel mio NZXT la notte. E poi volevo chiederti se nella notte nel mio NZXT si può fare un giro nel kit, se funziona tutto, se ci sono un bel giro completo e curato nei dettagli, se funziona perfettamente tutto quanto, se ci sono problemi, conflitti, se si può ottimizzare qualcosa. Parlo del giro del mio NZXT e non di Claude.»

**Mario 23/12 08:49 (parole intere):** «Parlo delle prove di tutti i progetti, quando mi dici nei progetti, quando mi chiedi prova se effettivamente quello funziona, verifica che c'è quella funzione che ho messo, tutte le cose che hai già messo nell'applicazione che devo visionare io si possono mettere nei giri. Parlo in generale di tutti i progetti, ecco, quando mi chiedi cose del genere.»

**Mario 23/12 08:49 (parole intere):** «e poi è un bel test super completo del kit, con tutto il kit, regole, preferenze, Cloud MD, skill, tutto quanto. Adesso non ricordo tutto quanto, però mettilo tutto. È possibile farlo?»

## Cosa vuole
1. **App, tutti i progetti**: ogni volta che oggi una chat gli dice «prova se funziona» o «guarda se c'è», quella prova la fa di notte il suo PC.
2. **Kit**: di notte, sul suo PC e senza Claude, un controllo completo: kit, regole, Preferenze, CLAUDE.md, skill, hook, strumenti, aiutanti, impostazioni. Problemi, conflitti, cose da rendere più leggere.

## Fatti (23/12)
- Il giro di notte c'è già: «Programma» del Giro intelligente, ogni notte alle 03:00, 4 ore (si può arrivare a 10), solo RVC, emulatore, dati finti (NZXT r29, 21/12; diario C17).
- Prove del kit oggi: 93, tutte lanciate da una chat. Tutti i 44 hook hanno una prova; dei 30 strumenti manca solo `taglia-foto`.
- Installazione vera del Kit 123 in un progetto finto: 198 secondi, prove comprese, senza chiavi (misura del 23/12 01:16).
- Buchi: skill, aiutanti e Preferenze quasi non hanno prove sul contenuto; nessuna prova mette insieme TUTTI i controlli (le fermate del 22/12 nascevano lì: `archivio/C19/rapporti/G2-6-peso-vero.md`).

## Parte B · Il giro del kit (programma `tools/giro-notte.py`, zero token, zero chiavi, zero minuti di GitHub)
Ogni blocco scrive verde o rosso con la prova; uno rotto non ferma gli altri; tetto di tempo per blocco e in tutto.
1. **Installazione**: scarica il kit pubblico in una cartella vuota; progetto nuovo; aggiornamento da numeri vecchi; a cavallo della mezzanotte (E89); rete che cade a metà; due volte di fila (la seconda non cambia niente).
2. **Prove**: tutte, più volte, in ordine mescolato, con 1, 4 e 8 insieme, con fusi orari diversi. Una prova che cambia esito = instabile (così è nata quella dell'orologio, 23/12).
3. **Conflitti fra controlli**: tanti messaggi finti per tutti gli stati (da solo, domanda, sottofondo, titolo, notifica) contro TUTTI i controlli insieme. Rosso: un messaggio giusto fermato, due controlli che chiedono il contrario, un giro che non finisce mai.
4. **Regole**: rimandi a skill che non esistono, righe doppie fra REGOLE, Preferenze, CLAUDE.md e skill, tetti, righe 🔒 cambiate senza file del sì, parole di regole tolte che girano ancora.
5. **Preferenze e CLAUDE.md**: lunghezza, numero di versione uguale nei due file, file importati che esistono, percorsi e ruoli nominati che esistono.
6. **Skill e aiutanti**: intestazione giusta, ogni file e comando nominato esiste e risponde, motore dell'aiutante valido, descrizioni non troppo lunghe.
7. **Impostazioni e robot**: ogni hook acceso esiste e ogni hook che esiste è acceso o ha il suo perché; un hook che manca o si rompe non blocca la chat; i `.yml` si leggono.
8. **Peso e velocità**: tempo di ogni hook, token sempre caricati, file più grandi, confronto con la notte prima. Solo numeri: niente si toglie (B433 = 2).
- Rapporto corto: verde in una riga; se rosso: cosa, dove, come rifarlo. La mattina la Casa del Kit legge solo i rossi.
- **Cosa un programma non può fare**: capire se due regole dette con parole diverse si contraddicono, e se Claude le segue davvero. Lì resta Claude, sui soli casi segnalati. Idea da valutare dopo: un modello di IA locale sul PC.

## Parte A · Le prove delle app (tutti i progetti)
- Regola nuova: una funzione è finita solo col suo **percorso scritto** (apri, tocca, cosa si deve vedere) accanto al «👁 Lo vedi». Di notte il PC lo esegue, fa la foto e chiude la voce; rosso → la chat corregge.
- A Mario restano solo le cose che il PC non vede: iPhone vero, notifiche vere, ingresso con Google e impronta, dati veri, e i gusti.
- File da cambiare: skill `nuova-funzione`, `domande` («Controlli 🔎»), hook `promesse.py` («👁» senza percorso → avviso). Gli altri progetti hanno bisogno del loro giro: oggi c'è solo RVC.

## Passi
- [ ] 1 · `tools/giro-notte.py`, un blocco per volta, ognuno con la sua prova (qui, in copia). 👁 Lo vedi: questa chat → primo rapporto · Cosa devi vedere: 8 righe, verdi o rosse, con cosa ha trovato
- [ ] 2 · Collegarlo al PC: aspetta i fatti da NZXT r30 (chiesti il 23/12 08:50)
- [ ] 3 · Regola del percorso scritto nel kit; poi le voci aperte di RVC, poi gli altri progetti
- [ ] 4 · Prima notte vera e rapporto a Mario

## Diario
- 23/12 08:50 · Lavoro aperto. Domanda di Mario: «È possibile farlo?» → sì, con un limite detto: il senso delle regole un programma non lo capisce. Fatti chiesti a NZXT r30 (session_01WTjqUvcZyrgVkrbPEnrgFP) alle 08:50: sistema del PC, comando non di RVC nel Programma, posto del rapporto fuori dai limiti del cliente, numero dei «👁» aperti.

PUNTO ESATTO (23/12 08:50): PROSSIMO PASSO: passo 1, tools/giro-notte.py in una copia (scratchpad/w-notte da HEAD), blocco 4-6 per primi (regole, Preferenze, skill: è ciò che oggi non ha prove), poi 1, 2, 3, 7, 8; ogni blocco con la sua prova rossa e verde; primo giro qui e rapporto a Mario. Va in casa/fuori-dal-kit.txt o elenco.txt (lo decide il collegamento). Domande tenute per ultime: B435 e correzione foto (spreco). Copia scratchpad/w-spreco: patch già in proposte/in-attesa, si può togliere.
