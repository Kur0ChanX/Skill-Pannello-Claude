# Strada «stato fuori dalla chat» · 15/12/2026 09:27
Lente: sistemi distribuiti. Una chat è un operaio usa e getta: può morire, riempirsi, cambiare account. Conta solo ciò che è scritto fuori.

## 1. L'idea in 5 righe
1. Tutto ciò che conta vive su GitHub, l'unico posto che i 2 account leggono e scrivono (fatti: ponte sicuro = GitHub; messaggi fra account falliscono).
2. Tre «posti», ognuno padrone di una cosa sola: issue = coda e domande; ramo di lavoro = cartellino + avanzamento; file in un repo «plancia» = decisioni e regole.
3. Il cartellino (chi lavora cosa) è il ramo stesso: git accetta un solo vincitore quando due sessioni creano lo stesso ramo (prova locale sotto: 50 su 50).
4. Ogni passo è rifacibile senza danni (idempotente): prima di rifarlo si guarda la sua prova; ogni passo finisce con un push.
5. Nessun passaggio di consegne, nessun riassunto da salvare: una sessione nuova legge 3 cose e riparte. Le chat non si parlano mai fra loro.

## 2. Architettura
### Dove vive lo stato (e perché lì)
| Cosa | Posto | Perché | Limiti veri |
|---|---|---|---|
| Richieste, coda, domande aperte | Issue nel repo privato `plancia` (uno per tutti i 7 progetti) | Numero dato dal server (unico, atomico); app GitHub sul telefono; l'evento «issue etichettata/riaperta» può avviare un compito programmato (routines.md, «Supported events») | Etichette: vince l'ultimo che scrive (nessun confronto). 500 creazioni/ora e 80/minuto per utente GitHub, condivise dai 2 account perché usano lo stesso utente (docs.github.com, rate-limits-for-the-rest-api, versione 2026-03-10). Ricerca di GitHub in ritardo: per i doppioni si usa l'elenco, non la ricerca |
| Chi lavora cosa + a che punto | Ramo `claude/q<N>-…` nel repo dell'app, con `STATO.md` (passi, prova di ognuno, `padrone:`, `scade:`) | Il push di git è un «confronta e scambia»: rifiutato se il ramo è cambiato nel frattempo (pagina GitHub «non-fast-forward errors») | Nessuna scadenza automatica: la decide chi legge (cartellino scaduto = libero). Orologi diversi: scadenza larga (45 min) |
| Decisioni, regole, risposte già date | File in `plancia/decisioni/` e `plancia/regole/`, un file per voce, mai un indice da tenere a mano | Storia completa, cercabile con grep da qualunque progetto e account; file nuovi = niente conflitti | Due push insieme: uno rifiutato, `pull --rebase` e riprova (sempre pulito perché i file sono diversi) |
| Prove | Giro delle prove nella richiesta di unione + link nel `STATO.md` | Le scrive la macchina, non la chat | Minuti delle prove: da misurare |

Scartati: memoria di un «Project» (è di un solo utente e non si condivide: claude-projects.md, «Limitations»); auto memory (locale alla macchina: fatti-piattaforma); pagina o artifact (scrittura dall'altro account negata, numeri §7); messaggi fra chat (falliscono fra account, 14/12). Il PC di casa non tiene nulla: a volte è spento.

### Regole di concorrenza (5, scritte in `plancia/regole/00-stato.md`)
- **Scrivi prima, lavora dopo**: ogni messaggio di Mario diventa issue (o commento) PRIMA della risposta. Se la chat muore dopo, la richiesta c'è.
- **Doppioni**: nel corpo dell'issue c'è `chiave:` (impronta del testo normalizzato). Prima di creare si elencano le issue aperte e chiuse da 30 giorni con quella chiave. Se nascono 2 issue nello stesso istante: vince il numero più basso, l'altra si chiude come doppione da chiunque la veda (regola fissa, quindi tutti arrivano allo stesso stato).
- **Prendere un lavoro**: creare il ramo con un push. Rifiutato = qualcuno l'ha già preso, passa al prossimo. Etichetta `in-corso` la mette solo chi ha vinto (l'etichetta è una vista, il ramo è la verità).
- **Battito e recinto**: ogni passo finito = commit + push con `scade:` spostato avanti. Una sessione «zombie» che si risveglia e si vede rifiutare il push rilegge `STATO.md`: se il padrone non è più lei, si ferma senza toccare nulla.
- **Subentro**: cartellino scaduto → la sessione nuova aggiunge un commit «prendo io» in avanti (mai forzare). Se il vecchio padrone ha spinto un attimo prima, il subentro viene rifiutato: nessun doppio lavoro.
- `padrone:` = account (A/B) + id sessione, non l'utente GitHub (è lo stesso per tutti e due gli account).

### Chi fa cosa
- **Codice (`plancia.py`, ~200 righe stimate)**: `nuovo` (issue con chiave), `prendi` (ramo), `passo` (commit+push+battito), `cerca` (grep decisioni + issue chiuse), `chiudi` (rifiuta senza link a un giro verde), `stato` (cosa c'è, max 40 righe).
- **Funzioni di serie**: compiti programmati (evento issue, chiamata API, orario); giro delle prove su GitHub; auto-fix delle richieste di unione.
- **Aiutanti**: lavori lunghi in parallelo; ognuno prende il suo ramo come le chat.
- **Chat**: parla con Mario, scrive in coda, prende un lavoro, lo porta a una prova.

### Come le regole arrivano a tutti
Le regole stanno una volta sola in `plancia/regole/`. Il `CLAUDE.md` di ognuno dei 7 repo ha 5 righe: «all'avvio clona `plancia`, leggi `regole/` e lancia `plancia.py stato`». Vale per i 2 account perché passa da GitHub, non dall'account. Solo i blocchi duri (regole `deny` su comandi distruttivi) vanno copiati nei 7 `.claude/settings.json`, perché sono gli unici che devono valere anche se la chat non legge nulla.

### Dal telefono
Mario detta in una chat qualunque, di qualunque account. Vede tutto in un elenco salvato: issue di `plancia` con etichetta `aspetta-te`. Risponde in chat («q42: 1») o mette un'etichetta dall'app GitHub. Ogni scheda ha opzioni numerate, consiglio e foto.

## 3. I 10 scenari
| # | Cosa succede, passo per passo |
|---|---|
| S1 | La chat crea 5 issue (chiave anti-doppioni) prima di rispondere. Risponde in 1 riga: «q51-q55 in coda». Il lavoro in corso continua. Le richieste indipendenti le prendono altre sessioni o aiutanti, ognuno col suo ramo |
| S2 | Niente da salvare: l'ultimo passo è già spinto. Mario apre una chat sull'account B; `stato` mostra q42 «padrone A, scade 10:15». Dopo la scadenza B subentra con un commit in avanti e riparte dal primo passo senza prova |
| S3 | La sessione apre l'issue `aspetta-te` (foto prima/dopo, 3 opzioni) e chiude il suo cartellino in «aspetta»: zero token mentre lei dorme. Gli altri lavori vanno avanti. Al mattino: etichetta «1» → l'evento avvia un compito che prosegue; oppure risponde in chat |
| S4 | Il controllo dell'app chiama l'indirizzo di un compito programmato (allarme → API, routines.md). La sessione apre o ritrova l'issue `urgente` (chiave = firma dell'errore: 30 allarmi = 1 issue). Prende il ramo, riproduce con una prova, prepara la correzione. Sola azione automatica permessa: annullare l'ultimo rilascio, perché si può rifare. Il compito è su tutti e 2 gli account; il secondo arrivato trova il ramo preso e chiude |
| S5 | Un file nuovo in `plancia/regole/` (1 commit). Ogni sessione nuova, in qualunque progetto e account, lo legge all'avvio. Nessuna copia nei 7 repo |
| S6 | `git revert` del file della regola: 1 commit, si può annullare. Ogni regola porta `peso:` (caratteri) e `perché:`. Tetto per tutte le regole: 4.000 caratteri |
| S7 | `chiudi` rifiuta un «fatto» senza link a un giro verde sull'ultimo commit. Se l'app è rotta lo stesso, Mario riapre l'issue (1 tocco). L'evento «riaperta» avvia un compito: prima scrive la prova che fallisce, poi corregge |
| S8 | Prima di ogni domanda la chat lancia `plancia.py cerca`: decisioni di tutti i progetti in un posto solo. Trovata: la applica e la cita («deciso il 1/12, q17»), senza chiedere |
| S9 | Lo stato è testo semplice e non dipende dal modello. Si rifanno 3 lavori chiusi (issue + ramo noti) col modello nuovo e si confrontano le prove. Se va meglio, si cambia 1 riga in `regole/` |
| S10 | Non si arriva al riassunto: a ~200k la sessione chiude il passo, spinge e chiama il compito «riprendi q42» (API), poi si ferma. Se il riassunto arriva lo stesso, `CLAUDE.md` torna sempre dopo il riassunto (fatti-piattaforma) e dice «rileggi `STATO.md`»: 1 passo |

## 4. Costi e risparmi (stime; conti dai file di fatti)
- **Riassunti evitati**: 11 in ~19 ore (misura-base §1). A K = 1,2-1,7 $ l'uno sono 13-19 $ (stima: 11 × K). Con la staffetta (S10) il costo diventa l'avvio di una sessione nuova.
- **Base più leggera**: dopo un riassunto la base è ~103k (mediana, misura). Una sessione nuova parte da ~60k di piattaforma + `stato` (~3k, stima) = ~63k. Sono ~40k token in meno da rileggere a ogni passo del ciclo dopo. In un ciclo di ~100 chiamate (numeri §1): 100 × 40k = 4M token di lettura in meno (stima).
- **Riti tolti**: blocchi a fine turno 20,4% del costo della chat (tetto). Le «promesse» diventano issue, quindi niente guardie a fine turno: fra i blocchi, le promesse pesavano 14,40 $ (numeri §4). Passaggio a mano all'altro account riscritto 5 volte e aperto 56 ore: qui sparisce (stima: 0 passi in più).
- **Domande**: 54% non doveva arrivare a Mario; 5% erano già decise (numeri §2). `cerca` toglie almeno quel 5%. Le conferme (31%) le toglie la regola «la prova decide, non Mario».
- **Prezzo del sistema**: 1 lettura all'avvio (~3k, stima) + 1 push per passo. Il push quasi sempre si fa già (commit del lavoro), quindi stimo +0-1 chiamate a passo. GitHub: decine di scritture all'ora, contro un tetto di 500 (fonte sopra).

## 5. Cosa la farebbe fallire, e la prova più piccola
1. **Una sessione cloud non vede il repo `plancia`** se non è tra quelli scelti: l'architettura cade. Ripiego: aggiungerlo come secondo repo dell'ambiente o del compito (i compiti accettano più repo, routines.md).
2. **Gli avvisi non arrivano a Mario** perché tutto è scritto col suo stesso utente GitHub. DUBBIO: non verificato se GitHub avvisa delle proprie azioni. Ripiego: lo dice la chat, più un riepilogo alle 8.
3. **Disciplina**: la chat salta «scrivi prima». Nei thread dei Project gli hook di `settings.json` non entrano (claude-projects.md), quindi conta solo `CLAUDE.md`.
4. Etichette sovrascritte da 2 sessioni insieme: danno solo alla vista, il ramo resta la verità.

**Già provato (locale, 15/12 09:27)**: un repo git nudo nel contenitore, 2 copie che spingono insieme lo stesso ramo nuovo, 50 giri. Risultato: 50 giri su 50 con un vincitore solo, 0 con due. È git locale, non GitHub: su GitHub è un'IPOTESI finché non si prova.

**Prova da 1 ora in un contenitore cloud** (repo privato di prova):
- a) `git ls-remote` + push di un ramo su `plancia` da una sessione di un ALTRO repo, account A, poi account B.
- b) 2 copie spingono lo stesso ramo 20 volte su GitHub: attesi 20 giri con un vincitore solo.
- c) `plancia.py nuovo` 2 volte con lo stesso testo: attesa 1 issue.
- d) Sessione uccisa a metà (si chiude la scheda): una nuova la riprende entro 1 minuto dalla scadenza, senza ripetere passi con prova.
- e) Un'issue etichettata dal telefono: arriva un avviso? Parte il compito?
- Smentita se: a) fallisce senza ripiego, oppure b) dà anche un solo doppio vincitore.

## 6. Tre idee fuori dagli schemi
1. **Staffetta invece del riassunto**: nessuna chat vive oltre ~200k. Ognuna, a fine passo, accende la successiva via API con «riprendi q42» e muore. Il riassunto automatico diventa un guasto da contare, non un'abitudine.
2. **Esercitazione antincendio settimanale**: un compito programmato «uccide» a caso un lavoro in corso (gli toglie il cartellino) e misura se un'altra sessione lo riprende senza perdere nulla. La continuità si prova, non si promette.
3. **Le parole di Mario come registro che non si cancella**: ogni messaggio dettato va parola per parola nell'issue (commento), prima di ogni interpretazione. Fra 6 mesi si può rispondere «quando l'hai chiesto, con che parole», in qualunque progetto e account.
