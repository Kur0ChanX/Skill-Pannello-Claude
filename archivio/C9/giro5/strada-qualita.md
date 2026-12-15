# Strada «qualità» · 15/12/2026 09:26 (Roma)
Lente: la qualità sta nel prodotto, non nelle regole. Una regola scritta per Claude è una speranza; una prova che gira da sola è un fatto.
Fonti lette oggi (15/12): indirizzi accanto a ogni fatto nuovo. Fatti della piattaforma Claude: `fatti-piattaforma.md`. Cifre: `numeri.md`, `misura-base.md`.

## 1. L'idea in 5 righe
1. «Fatto» non è una frase di Claude: è un segno verde su GitHub, un link all'anteprima e una foto prima/dopo. Senza quei tre, non è fatto.
2. Ogni progetto ha la stessa «rete» (prove automatiche, foto confrontate, controllo prima di unire, allarme, ritorno indietro), scritta UNA volta nel progetto strumenti e richiamata dagli altri 6.
3. Ogni errore trovato diventa prima una prova rossa, poi la correzione: la lezione vive nel codice, non in un file di regole.
4. La persona approva guardando: anteprima e foto sul telefono, un'etichetta «sì» su GitHub. Tutto ciò che non cambia l'aspetto si unisce da solo col verde.
5. Le regole per Claude scendono a una paginetta: solo ciò che nessuna macchina può controllare.

## 2. Architettura
**Dove vive lo stato.** Tutto su GitHub, che vedono entrambi gli account: una «issue» (scheda di lavoro) per richiesta, con la frase «come si prova» (quale prova deve diventare verde); un ramo e una PR (richiesta di unione) per issue; le prove rosse sono il lavoro a metà. Le decisioni sull'aspetto sono le foto di riferimento salvate nel repo: una decisione presa non si richiede, perché la macchina la confronta.

**Il minimo in ognuno dei 7 progetti** (le 6 app; il progetto strumenti al punto 8):
1. Un solo comando di prova (`npm test` o simile): prove piccole + 3-5 percorsi veri dell'app nel browser (entrare, la funzione principale, salvare).
2. Foto automatiche delle 3-5 pagine chiave confrontate col riferimento: `toHaveScreenshot()` di Playwright confronta pixel per pixel e alla prima corsa crea il riferimento (playwright.dev/docs/test-snapshots, 15/12).
3. Un file di 10 righe `.github/workflows/qualita.yml` che richiama il controllo comune: `uses: <proprietario>/strumenti/.github/workflows/qualita.yml@v1`. Un repo privato può dare i suoi workflow agli altri repo privati dello stesso utente (impostazione «Access», docs.github.com/.../managing-github-actions-settings-for-a-repository, 15/12).
4. Controllo obbligatorio prima di unire («required status check» sul ramo principale). ATTENZIONE: col piano gratuito i rami protetti esistono solo sui repo PUBBLICI; sui privati servono Pro, Team o superiori (docs.github.com/.../about-protected-branches, 15/12). Team costa 4 $ a utente al mese (github.com/pricing, 15/12); il prezzo di Pro non l'ho verificato.
5. Anteprima a ogni PR: un indirizzo per commit e uno per ramo, il link arriva nei commenti della PR (vercel.com/docs/deployments/preview-deployments, 15/12). DUBBIO: non so su quale servizio girano le 7 app; se non è questo, serve l'equivalente.
6. Allarme sugli errori: piano gratuito di un servizio di errori (1 utente, 5.000 errori al mese, avvisi SOLO via email; webhook e API solo dal piano Team a 29 $/mese) (sentry.io/pricing, 15/12).
7. Interruttore: un file `interruttori.json` (o una variabile d'ambiente) letto dall'app. Ogni funzione visibile nuova entra SPENTA; la si accende cambiando una riga, la si spegne uguale.
8. Ritorno indietro: «Instant Rollback» in un tocco dal pannello; sul piano gratuito solo al rilascio precedente, sui piani a pagamento a qualunque (vercel.com/docs/instant-rollback, 15/12). Copie dei dati: DUBBIO, dipende dal database (non letto): da verificare per ogni app prima di tutto il resto, perché il codice si rifà, i dati no.
9. Dati finti per le prove: le anteprime e le prove usano un database di prova, mai quello vero (obiettivo 4).
Il progetto strumenti ha la sua rete: `claude plugin eval` con e senza plugin, con soglia (fatti-piattaforma, plugin-evals.md).

**Come arriva a tutti senza copiare a mano.** Il controllo comune vive nel progetto strumenti con un'etichetta di versione (`v1`). Cambiarlo = una PR lì, provata prima su un solo progetto che punta a `@main`; poi si sposta `v1` e vale per tutti e 6. Le poche regole per Claude viaggiano come plugin dell'account, acceso su entrambi gli account (fatti-piattaforma: plugin dell'account, vale per account). Un progetto nuovo: un compito programmato «metti la rete» apre la PR con i 10 file del minimo.

**Chi fa cosa.**
- Codice (gira da solo, gratis o quasi): prove, foto, controllo comune, allarme, sentinella (vedi 6).
- Funzioni di serie di Claude: compiti programmati con innesco «evento GitHub» (PR etichettata) o «chiamata API» (da un allarme), e l'auto-fix delle PR che risponde da solo ai controlli rossi (fatti-piattaforma).
- Aiutanti: uno solo fisso, il «verificatore» (Sonnet, pochi strumenti): apre l'anteprima, fa le foto, legge l'esito del controllo, risponde «verde/rosso + link». Non scrive codice.
- Chat: scrive codice e prove, apre PR, unisce col verde.

**Dal telefono.** La persona usa due cose: le notifiche di GitHub (PR da guardare) e la chat. In una PR vede: anteprima, foto prima/dopo con le differenze in rosso, il pallino verde. Risponde con l'etichetta `si-aspetto` o `no` + una frase. Niente «vai avanti»: se il controllo è verde e l'aspetto non cambia, Claude unisce e passa oltre.

**Cosa resta da scrivere come regola per Claude (e perché nessuna macchina basta):**
- R1 «Fatto» solo con: link alla PR, sigla del commit, controllo verde su QUEL commit, link anteprima. (La macchina non ferma una frase.)
- R2 Ogni correzione parte da una prova che fallisce e riproduce il guasto. (Una macchina non sa se la prova riproduce il guasto vero.)
- R3 Domande solo su aspetto, soldi, irreversibile, cose che può fare solo lei; prima di chiedere, cerca nelle issue chiuse.
- R4 Mai abbassare la rete per far tornare il verde. Questa è anche una macchina: il controllo comune fallisce se il numero di prove scende o se una foto di riferimento cambia senza l'etichetta `si-aspetto`. La regola copre i trucchi che il contatore non vede (una prova svuotata).

**Come si prova che un «fatto» è vero.** Tre fatti indipendenti da Claude: (a) controllo obbligatorio verde sul commit unito; (b) entro 10 minuti dal rilascio, la sentinella prova la produzione e scrive verde o apre una issue; (c) l'allarme errori resta muto per 24 ore. Se (b) o (c) cadono, il «fatto» diventa una issue rossa da sola.

## 3. I 10 scenari
| # | Cosa succede, passo per passo |
|---|---|
| S1 | Il lavoro in corso non si ferma. Claude apre 5 issue (una per richiesta) con la riga «come si prova», risponde con l'elenco di 5 link e chiede solo ciò che tocca l'aspetto. Ognuna avrà la sua PR e la sua anteprima: si approvano una per una, senza mescolarsi. |
| S2 | Lo stato è già su GitHub: ramo, PR in bozza, prove rosse. L'account B apre una sessione sullo stesso ramo con una sola frase: «rendi verdi le prove rosse della PR n». Il «da fare» è la prova rossa: non si perde e non va riscritto. |
| S3 | La PR resta aperta con anteprima e foto; la funzione è dietro l'interruttore spento. Claude passa alle issue che non toccano l'aspetto. Al risveglio lei guarda la foto e mette `si-aspetto`: l'etichetta fa partire un compito programmato (evento PR «labeled», code.claude.com/docs/en/routines.md, 15/12) che unisce col verde e accende l'interruttore. |
| S4 | La sentinella (prova oraria sulla produzione) diventa rossa, oppure arriva l'email d'allarme. Se il rosso arriva entro un'ora da un rilascio: ritorno al rilascio precedente (reversibile: si annulla promuovendo di nuovo, pagina rollback sopra) e issue aperta. Poi una chiamata API sveglia un compito programmato: riproduce il guasto con una prova rossa e apre la PR, senza unire. Il testo dell'allarme arriva come dato «non fidato» (routines.md). Lei la mattina trova: app già tornata come prima + PR pronta. |
| S5 | Se la regola si può controllare, diventa un passo nel controllo comune `v1`: una PR nel progetto strumenti, provata su un progetto, poi vale per i 6. Se non si può controllare, va nel plugin dell'account, acceso nei 2 account. Nessuna copia a mano. |
| S6 | Ogni passo nuovo del controllo parte come «avviso» (non blocca) per una settimana e conta quante volte scatta a ragione. Costoso o sbagliato: si spegne con una riga, oppure si torna a `v1` di prima. Le regole del plugin si misurano con `plugin eval` (con e senza). |
| S7 | Non si può unire col rosso (controllo obbligatorio). Se le prove erano bucate, la sentinella o l'allarme lo scoprono, si torna indietro in un tocco e la prima cosa che si scrive è la prova che mancava. Così quel guasto non torna più (la «regressione» diventa impossibile per quel caso). |
| S8 | Le decisioni stanno in issue chiuse con etichetta `decisione` (comuni a tutti i progetti nel progetto strumenti) e, per l'aspetto, nelle foto di riferimento. Prima di chiedere Claude cerca lì (R3). Se trova, applica e cita il link della decisione. |
| S9 | Le prove non dipendono dal modello. Si prova il modello nuovo su 2-3 issue vere: stesse prove verdi? quanti token? E `plugin eval` dice se le regole servono ancora o vanno tolte. |
| S10 | Il lavoro delicato vive nel ramo: prove rosse e lista nella PR. Dopo il riassunto un solo hook (avvio con origine `compact`) stampa `git status` e il riepilogo delle prove (solo i nomi rossi). Claude riparte da lì, non dalla memoria. |

## 4. Costi e risparmi (tutte stime, col conto)
- **Minuti GitHub.** Free: 12 $ di calcolo al mese = 2.000 minuti Linux a 0,006 $ (docs.github.com/en/billing/concepts/product-billing/github-actions, 15/12), da dividere fra i repo privati. Nel mese più pieno il progetto più grande ha fatto 2.500 giri (numeri §7): a 4 minuti = 10.000 minuti, 5 volte il tetto. Quindi: un giro solo quando la PR è pronta, `concurrency` che annulla il giro vecchio, prove veloci prima dentro la sessione Claude (non consumano minuti). Stima: 300 PR al mese × 1,4 giri (il progetto medio fa 107 giri su 75 PR) × 4 minuti = 1.680 minuti, sotto i 2.000. I 4 minuti sono da misurare.
- **Gratis fuori dal tetto.** I runner standard sono gratis sui repo PUBBLICI (stessa pagina): la sentinella va in un repo pubblico a parte, senza codice dell'app. Costo minuti: 0.
- **Token.** Oggi i blocchi a fine turno pesano 33,49 $ su 164 in 3 giorni (20,4%, tetto) e i riti 14,83-42,47 $ (numeri §1). Spostando il «è vero?» nel controllo GitHub, che non costa token: stima risparmio 15-40 $ ogni 3 giorni, cioè 5-13 $ al giorno.
- **Base dopo il riassunto.** Oggi regole fisse 17.041 caratteri ≈ 5,3k token, più skill rimesse fino a 14,6k token (misura-base §2, #11). Con una paginetta di 3.000 caratteri ≈ 1k token e niente skill grandi rimesse, si tolgono ~18k token per chiamata. 18k × 1.247 chiamate in 43 ore = 22M token letti in meno × 0,20 $ al milione (prezzo lettura del gemello, numeri §1, DISCORDANTE) ≈ 4,5 $ ogni 43 ore.
- **Attenzione.** 47% dei controlli chiesti a lei si potevano provare col codice (numeri §2): su 481 schede in 4 settimane ≈ 226 schede in meno. «Vai avanti» = 24% dei messaggi: con «unisci da solo col verde se l'aspetto non cambia» quasi tutti spariscono (ipotesi).
- **Soldi nuovi.** 0 $ col minimo. Opzioni: Team 4 $/mese per proteggere i rami privati; servizio errori Team 29 $/mese solo per svegliare Claude in automatico di notte.

## 5. Cosa la farebbe fallire, e la prova più piccola
- **Foto ballerine** (caratteri, date, animazioni): falsi rossi, e la persona torna a dover leggere. Prova (1 ora, contenitore cloud): una pagina di esempio, `toHaveScreenshot()` 10 volte sullo stesso commit → 0 differenze attese; poi cambio un colore → deve uscire rosso con l'immagine delle differenze. Misuro anche minuti e token della corsa.
- **Il contenitore cloud non fa girare un browser**: allora le foto si fanno solo in GitHub (minuti). Prova: installare Playwright in una sessione cloud e fotografare una pagina. NON verificato oggi.
- **Rami privati non protetti col piano gratuito** (verificato sopra): allora il «mai unire col rosso» torna a essere una regola, cioè una speranza. Decisione da chiedere alla persona: 4 $/mese o repo pubblici.
- **Prove scarse**: verde ma rotto. Rimedio: sentinella sulla produzione + «ogni guasto = prova nuova». Misura: guasti in produzione al mese, deve scendere.
- **Prove che toccano i dati veri**: rischio grave. Prova: verificare per ogni app quale database usa l'anteprima prima di accendere le prove nel browser.

## 6. Tre idee fuori dagli schemi
1. **Il «diario degli errori» diventa una cartella di prove.** Le 46 lezioni scritte (numeri §5) si riscrivono come prove automatiche dove possibile; la riga di testo si cancella quando la prova esiste. Regole che si possono far girare, non leggere.
2. **La sentinella pubblica.** Un repo pubblico, senza codice delle app, che ogni ora apre le app vere come un utente e fa le foto: minuti gratis, nessun server acceso, e il suo rosso fa tornare indietro da solo l'ultimo rilascio. Dubbio: gli indirizzi delle app diventano pubblici; i segreti stanno nei «secrets» del repo.
3. **Un «contatore di fiducia» per ogni regola.** Ogni passo del controllo e ogni regola del plugin registrano quante volte hanno fermato un guasto vero. Una volta al mese un compito programmato propone di togliere quelli a zero. Il sistema dimagrisce da solo.
