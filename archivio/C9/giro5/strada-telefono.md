# Strada «La persona al telefono» · 15/12/2026
Lente: la risorsa più scarsa è l'attenzione di lei, non i token. Fonti dei fatti: i 3 file del brief + 3 pagine ufficiali aperte oggi (in fondo). «stima» = conto mio, con il conto accanto.

## 1. L'idea in 5 righe
1. Una sola porta: lei detta nella **conversazione di un «Project»** dell'app Claude (scheda Code). È una funzione di serie, in prova pubblica (beta): divide un messaggio con 5 richieste in 5 lavori paralleli (fonte A).
2. Claude risponde subito con una **ricevuta** di 5 righe al massimo: «ho capito così». Poi lavora senza chiedere «vado avanti?».
3. Le domande non arrivano una alla volta: si raccolgono in **2 appuntamenti al giorno** (13 e 19). Ogni domanda ha scelte numerate e un consiglio. Lei risponde «1B 2A».
4. «Fatto» è una **scheda di prova**: link per provare l'app, foto prima e dopo, prove verdi e cosa toccare in 30 secondi. Senza scheda non è fatto.
5. Lo stato vive su **GitHub** (richieste, decisioni, lavori a metà). La memoria del Project è solo una copia comoda: i 2 account la leggono entrambi da GitHub.

## 2. Architettura
**Dove vive lo stato (GitHub = la verità, il resto è copia)**
- Ogni richiesta di lei diventa una issue (una scheda di lavoro su GitHub) nel repo giusto, con le sue parole originali. Così niente si perde, nemmeno cambiando account.
- Un lavoro a metà = un ramo + una PR in bozza (richiesta di unione). La descrizione della PR tiene la lista dei passi con le spunte. È il «segnalibro» per qualsiasi sessione.
- Decisioni di lei: il file `decisioni.md` nel repo degli strumenti, una riga per decisione (data, progetto, parole sue). Claude lo legge prima di ogni domanda.
- La memoria del Project (file `MEMORY.md`, di serie) è solo una copia veloce. Vale per un account solo (fonte A: «A project belongs to one user»).

**Chi fa cosa**
- *Funzioni di serie*: i Project (smistano, lavorano in parallelo, pagina Overview con «Waiting on you» e «Ready for review»). Poi l'auto-fix delle PR (il thread risponde da solo alle prove fallite), la ripresa da sola al reset del limite (fonte A) e i compiti programmati (routine).
- *Codice e GitHub*: le prove automatiche (CI) e un controllo che scatta da sé e fa foto prima/dopo delle pagine cambiate. Fanno da guardia, perché nei thread dei Project gli hook di `settings.json` **non girano** (fonte A, tabella «What threads pick up»).
- *Coordinatore* (la conversazione del Project): fa la ricevuta, smista e raccoglie le domande. Non scrive codice.
- *Thread* (un lavoro = una sessione corta): codice, prove, scheda di prova.
- *Chat a mano*: solo se lei la vuole.

**Come le regole arrivano a tutti (7 repo, 2 account)**
- Un solo testo di regole, corto, nel repo degli strumenti. Una GitHub Action lo copia in `.claude/rules/` dei 7 repo con una PR, che si unisce col verde. I thread caricano `.claude/rules` di ogni repo (fonte A). Vale per entrambi gli account perché sta nei repo, non nell'account.
- Le istruzioni del Project (massimo 16.000 caratteri, fonte A) dicono solo: tono con lei, ricevuta, appuntamenti, scheda di prova. Sono 2 copie, una per account: la Action le stampa e lei le incolla una volta.

**Come interagisce lei dal telefono (scelta e motivo)**
- *App Claude → Project*: entrata, ricevuta, domande, approvazioni. Motivo: un posto solo e voce nativa, e «Waiting on you» le mostra solo ciò che è suo.
- *Notifiche*: per le sessioni cloud le notifiche push sul telefono **non sono documentate**. Sono documentate solo con Remote Control, cioè col PC acceso (fonte B), e nei Project sul computer (app desktop). Quindi non conto su di loro. Scelgo **appuntamenti fissi**: una routine alle 13 e alle 19 scrive il riepilogo nella conversazione.
- *App di GitHub*: solo per l'urgente vero. Una Action scrive un commento con la menzione di lei, e GitHub Mobile manda una notifica per le menzioni (fonte C). Arriva lì solo ciò che non può aspettare l'appuntamento.
- *Scorciatoie sulla schermata home*: link con il testo già scritto (`claude.ai/code/new?repo=…&q=…`, fonte B), per esempio «È rotto: [foto]» o «Idea per X». Un tocco e lei detta.
- Contro l'abitudine: **niente pagina con schede separata**. Era un secondo posto da guardare: 481 schede in 4 settimane, 54% non dovevano arrivarle (numeri.md §2).

## 3. I 10 scenari
| # | Cosa succede, passo per passo | Tocchi di lei |
|---|---|---|
| S1 | Detta nella conversazione. In meno di un minuto arriva la ricevuta: «Ho capito 5 cose: 1) … → lavoro nuovo; 2) … → aggiunta al lavoro di X già in corso; 3) domanda veloce: risposta qui; 4) decisione già presa il 2/12, la applico; 5) non chiaro: va all'appuntamento delle 13». Il lavoro in corso non si ferma. | 1 (dettare). Corregge solo se la ricevuta sbaglia. |
| S2 | Il thread dell'account A si ferma al limite e riparte da solo al reset (di serie). Se serve prima: lei tocca la scorciatoia «Continua su B». Il Project di B apre un thread che legge ramo + PR in bozza (lista spuntata) e riparte. Niente foto dei limiti. | 0, oppure 1 |
| S3 | Il thread fa foto prima/dopo (video se qualcosa si muove), le mette nella PR e nell'appuntamento, e passa ad altro. Al mattino lei vede la coppia di foto e risponde «sì» o «no, più scuro». Nessuno la sveglia. | 1 |
| S4 | Un allarme del sito chiama una routine via API. Una sessione nuova cerca la causa e scrive un test che fallisce, poi la correzione in PR. Se c'è una regola decisa prima da lei («di notte torna alla versione buona»), torna indietro: si annulla con un tocco. Avviso GitHub solo se ci sono dati veri a rischio. Al mattino: una scheda. | 0-1 |
| S5 | Lei la detta. Il coordinatore apre un thread sul repo degli strumenti: testo della regola, una prova (eval) prima/dopo, PR. La Action propaga ai 7 repo e stampa le 2 istruzioni da incollare. | 1 + 2 (incollare) |
| S6 | Lei dice «questa regola costa o è sbagliata», oppure il riepilogo settimanale mostra il costo per regola. Il thread la toglie o la corregge (git tiene la storia, si torna indietro) e la Action propaga. | 1 |
| S7 | Lei preme la scorciatoia «È rotto» e allega una foto. Il thread riproduce con un test che fallisce, corregge e rimanda la scheda di prova. La lezione diventa un **test**, non una regola in più. Se è grave: annullo della PR con un tocco. | 1-2 |
| S8 | Prima di chiedere, il coordinatore cerca in `decisioni.md` (vale per tutti i progetti e i 2 account). La trova: la applica e lo dice nella ricevuta («come deciso il 1/12»). Lei non rivede la domanda. | 0 |
| S9 | Una routine fa girare 5 lavori veri e piccoli, già pronti, col modello vecchio e quello nuovo: esito delle prove + token. Lei riceve una scheda: «nuovo: 5/5 verdi, −20% token, consiglio: usalo per i thread». | 1 |
| S10 | Raro, perché ogni thread fa un lavoro solo e vive poco. Se capita: la lista nella PR e i passi già salvati e pubblicati (commit e push) bastano per ripartire. Il coordinatore lavora dalla memoria, non dalla storia (fonte A). | 0 |

## 4. Costi e risparmi (tutte stime, col conto)
**L'attenzione di lei in una giornata tipo**
- *Oggi* (stima): 122 messaggi in 3 giorni ≈ 41 al giorno, e il 24% sono «vai avanti» ≈ 10 al giorno. Schede: 481 in 28 giorni ≈ 17 al giorno, di cui il 54% evitabili ≈ 9. Foto dei limiti: 18 in 3 giorni = 6 al giorno. Con 1 minuto per interazione (ipotesi): ≈ 41 + 17 = **58 tocchi, circa 1 ora al giorno**. In più, 379 minuti di attese oltre 10 minuti in 3 giorni ≈ 2 ore al giorno in cui fa da sveglia.
- *Questa strada* (stima, con ipotesi di durata scritte):

| Momento | Tocchi | Minuti |
|---|---|---|
| 3 messaggi dettati (2 min l'uno) | 3 | 6 |
| 2 appuntamenti × 3 domande (20 s l'una + lettura) | 8 | 4 |
| 2 approvazioni di aspetto (foto, 30 s) | 2 | 1 |
| 1 scheda di prova provata a mano | 2 | 2 |
| Riepilogo serale + 1 parola imparata | 1 | 2 |
| **Totale** | **≈16** | **≈15** |

Da circa 58 a circa 16 tocchi, e da circa 60 a circa 15 minuti. «Vai avanti» e foto dei limiti scendono a 0.
- *Token* (stima): la chat lunga di oggi rilegge in media 211.701 token a passo (misura-base §3). Un thread per un solo lavoro parte da circa 60k di piattaforma e cresce di circa 1,6-2k a passo. Con 30 passi (stima) arriva in media a circa 90k: circa 2,3 volte meno lettura a passo.
- Spariscono i riti e i blocchi degli hook: 14,83 $ (9%) fino a un tetto di 33,49 $ (20,4%) in 3 giorni (numeri.md §1).
- In più c'è il coordinatore. La pagina ufficiale avvisa che un Project consuma il piano più in fretta di una sessione sola (fonte A). Il costo non è misurato: è la prima cosa da misurare (pagina Usage del Project).

## 5. Cosa la farebbe fallire, e la prova più piccola
- **R1. Niente notifica sul telefono per le sessioni cloud.** Se gli appuntamenti non bastano, lei torna a fare da sveglia.
  *Prova (circa 20 minuti, contenitore cloud)*: in un repo di prova, una Action con il token di serie scrive un commento con la menzione di lei. Con `gh api notifications` controllo che la notifica esista. Il dubbio: le menzioni fatte da sé stessa non avvisano, quindi deve scrivere un bot. Se fallisce: mail della routine.
- **R2. Senza hook nei thread nessuno blocca l'azione distruttiva.** Restano la modalità Auto, la CI e le regole dei rami. Ma le regole dei rami sui repo privati col piano gratuito sono DA VERIFICARE (fatti-piattaforma).
  *Prova (circa 15 minuti)*: `gh api repos/<prova>/rulesets` su un repo privato e uno pubblico, per vedere se si possono creare.
- **R3. La ricevuta sbaglia lo smistamento** di un messaggio dettato e confuso.
  *Prova (circa 25 minuti)*: 10 messaggi dettati lunghi. Li do con le istruzioni della ricevuta a `claude -p` nel contenitore e conto gli smistamenti giusti. Soglia: almeno 9 su 10.
- **R4. I Project sono in prova pubblica (beta)** e possono cambiare. Lo stato su GitHub limita il danno: se spariscono, basta una chat normale che legge issue e PR.

## 6. Tre idee fuori dagli schemi
1. **La tastiera delle scorciatoie**: 4 icone sulla schermata home del telefono («Idea», «È rotto», «Com'è andata?», «Continua su B»). Sono link con testo e repo già scritti (fonte B). Ogni richiesta parte da un tocco e ha già la forma giusta, così la ricevuta sbaglia meno.
2. **Risposte da ascoltare**: ricevute e riepiloghi scritti per essere letti ad alta voce dal telefono mentre lei cammina. Frasi corte, niente codice, numeri a parole. Massimo 600 caratteri (oggi 24 risposte finali su 80 superano i 1.500).
3. **La lezione nasce dal suo lavoro**: ogni sera 1 parola tecnica presa dalle sue PR del giorno (esempio: «ramo = copia di lavoro separata»). Ogni venerdì 3 domande-gioco su quelle parole. Le parole imparate finiscono in `glossario.md`, e da lì Claude smette di spiegarle.

## Fonti (aperte il 15/12/2026)
- A: code.claude.com/docs/en/claude-projects.md (beta; smistamento di più compiti; Overview; memoria; istruzioni 16.000 caratteri; hook non eseguiti nei thread; ripresa al reset del limite; un Project per utente; notifiche sull'app desktop).
- B: code.claude.com/docs/en/mobile.md e remote-control.md §«Mobile push notifications» (push solo con Remote Control; link precompilati `claude.ai/code/new`).
- C: docs.github.com/en/get-started/using-github/github-mobile («push notification when someone mentions your username»).
