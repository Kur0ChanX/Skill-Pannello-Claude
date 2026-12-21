# 42 · Pratiche da fuori: come lavora chi gestisce prodotti con agenti di codice

Aiutante di ricerca (Fable 5.2, impegno max) · 21/12/2026 ore 21:04 · 12 ricerche con Parallel Search (tetto 12) e 10 pagine lette per intero (tetto 10) · nessun commit, nessun dato del progetto nelle ricerche.

Segni: **[L]** pagina letta per intero · **[E]** solo l'estratto della ricerca · **(debole)** pubblicità, venditore, o autore solo con numeri che non si possono controllare. Le frasi fra «» prese da fonti in inglese le ho tradotte io; quelle lasciate in inglese sono parola per parola.
Cosa c'è già nel kit l'ho preso dal rapporto 41 (inventario di un altro aiutante, non verificato da me) e da 3 ricerche per parole nei file.

## In breve
- **Le 3 che sceglierei**: la 1 (collaudatore che usa l'app come un utente e parte dalla richiesta originale), la 4 (registro delle decisioni con la riga «Scartato»), la 2 (bozza toccabile prima del codice). Il rapporto 41 ne segna due «non c'è» e una «non trovato»; colpiscono il tempo e le domande del titolare e costano poco da mettere. Il perché è in coda.
- **Subito dopo**: la 8 (errori veri degli utenti: oggi nessuna guardia) e la 6 (prove «con e senza» sulle regole).
- **Tre fatti nuovi** (fonti ufficiali): i compiti pianificati nel cloud di Claude Code ci sono anche nel piano Max e possono partire a ogni PR (pratica 5); Sentry dall'8/12/2026 fa pagare Seer a consumo, ma leggere gli errori dal connettore è gratis (pratica 8); una squadra ha guadagnato il 12-14% a turno abbassando la soglia del riassunto da 400k a 200k, e il modello di settings del kit è a 395.000 (pratica 7).
- **Non trovato**: un non programmatore con più app in produzione che misura il proprio tempo. I casi vicini sono quasi tutti di programmatori o di persone tecniche.

## Le 10 pratiche

### 1 · Collaudatore separato che usa l'app come un utente e consegna un rapporto «per affermazioni»
**Cos'è.** Un secondo agente, non quello che ha scritto il codice, apre nel browser la versione vecchia e quella nuova e fa i passi di un utente. Scrive un rapporto dove ogni affermazione («la nota si vede nell'elenco») ha accanto la sua foto e il minuto del video; quello che non ha potuto provare va in un elenco «Non controllato». Parte dalla richiesta del titolare, non dalle istruzioni di chi ha scritto il codice.
**Chi la usa.**
- incident.io, 14/10/2026 **[L]**: in 2 settimane 42 PR collaudate, 26 unite. Un controllo automatico segna la PR pronta solo se ogni affermazione ha la foto e c'è il video. «The agent never decides whether the change is right». Costo del solo collaudo: mediana 6,92 $ (8 giri, da 3,31 a 31,94), 14 minuti; 33 giri in tutto 800 $, quasi tutto Claude Opus 5.5 a consumo. https://incident.io/blog/we-gave-cloud-agents-a-phone-to-qa
- Tessera, 14/12/2026 **[E]**: una persona sola. 400 controlli nel browser su 146 PR (28/9-14/12/2026): 106 passate al primo colpo (72,6%), 40 fermate prima di arrivare a lui (27,4%; non tutte per difetti veri: in alcune erano vecchie le istruzioni della prova). Un errore istruttivo: l'agente aveva messo da parte metà richiesta e aveva scritto lui le istruzioni del collaudo, che così è passato. Rimedio: il collaudatore parte dalla richiesta originale e, per ogni cosa lasciata fuori, cerca una nota del titolare che lo permette. https://tessera-systems.io/case-studies/spec-driven-software-factory
- Runway, 20/11/2026 **[E]**: un giro che usa il prodotto come un utente ha trovato 86 difetti confermati nei primi 4 giorni. https://runway.com/news/engineering/building-a-software-factory
- Cursor, 30/7/2026 **[E]** e Devin, documentazione senza data **[E]**: la funzione è di serie (video del collaudo allegato alla PR). https://cursor.com/blog/cloud-agent-environment · https://docs.devin.ai/work-with-devin/testing-and-recordings
- Expo, 15/10/2026 **[E]** (vende il servizio): «no agent pull request merges without proof attached»; dopo 2 settimane guardare quali video sono stati aperti davvero. https://expo.dev/articles/cloud-simulators/human-validation-vs-agent-validation
**Cosa serve.** Una skill «collaudo» e un aiutante a parte; l'app che parte nel contenitore con dati finti; Playwright per foto e video (il kit lo cita già); la forma fissa del rapporto (affermazione, foto, minuto, «Non controllato», costo); un controllo che non lascia dire «pronto» se un'affermazione è senza foto.
**Rischio o limite.** Costa a ogni PR (circa 7 $ a consumo da incident.io; sul piano Max consuma il limite settimanale: stima, non misurata qui). La prova diventa vecchia dopo un nuovo push (lo ammette incident.io). Non giudica il gusto: quello resta al titolare.
**Prove:** forti.

### 2 · Bozza toccabile prima del codice
**Cos'è.** Prima del codice vero l'agente fa 2-3 pagine HTML autonome (un file solo, niente da costruire) che si aprono con un tocco, anche dal telefono. Il titolare ne sceglie una; la scelta si scrive nella richiesta e il file diventa il bersaglio («fai la pagina vera uguale a questa»).
**Chi la usa.**
- Nathan Payne, 19/5/2026, aggiornato a ottobre 2026 **[E]**: 4 schermate su 2 progetti. «Scrivi la decisione nella richiesta e allega il file». Uguale alla bozza non basta: telefono, accessibilità e contenuti veri si controllano a parte. https://nathanpayne.com/blog/html-mockups-as-spec
- Valor Software, 23/10/2026 **[E]**: numeri loro su 6 funzioni («a direction, not a benchmark»): giri di revisione da 3,4 a 1,3; giorni di rifacimento da 4,2 a 1,1; difetti da 19 a 7. http://valor-software.com/articles/claude-design-process-clickable-prototype-3x-faster
- Un designer presso Qu, 23/10/2026 **[E]**: 3 bozze cliccabili per ogni richiesta; tempo per mettersi d'accordo ridotto a circa un terzo. https://www.joaomedeirosdesign.com/project/designing-with-agents
- Mycelium, 19/12/2026 **[E]**: il titolare approva solo due cose, la bozza della schermata e lo schema dell'architettura. https://dev.to/mycelium-factory/running-a-one-person-ai-software-factory-what-80-days-and-1800-pull-requests-taught-me-10e1
- Capabl, 15/12/2026 **[E]** e Wright Mode, 20/5/2026 **[E]** (non programmatrice): bozza cliccabile in chat, poi documento di passaggio all'agente. https://capabl.in/blog/prototype-in-chat-build-in-parallel · https://www.wrightmode.com/blog/claude-code-for-non-technical-users
**Cosa serve.** Una riga nella skill nuova-funzione («schermata nuova o cambiata: prima 2-3 bozze»); un posto per aprirle dal telefono; la scelta salvata nella scheda e nel registro (pratica 4).
**Rischio o limite.** La bozza non ha dati veri né stati vuoti o di errore: si può approvare una cosa bella che col dato vero non regge. È un passo in più: solo per schermate nuove o cambi che si vedono.
**Prove:** medie (numeri di una sola squadra, racconti concordi).

### 3 · Livelli di approvazione per reversibilità, con avviso di veto
**Cos'è.** Un controllo guarda i file toccati e mette ogni cambio in una classe. Quello che si disfa in un minuto passa da solo col verde; quello che non si disfa (soldi, accesso, dati, schema, chiavi, le regole stesse) aspetta il sì. In mezzo: passa, ma il titolare lo trova nel riassunto del giorno e può mettere il veto.
**Chi la usa.**
- Alloglot, 15/12/2026 **[L]**: una persona. A ottobre 273 approvazioni in una settimana, tutte dal telefono; coi livelli, il 12/12 su 140 PR in 24 ore circa 1 su 8 ha avuto bisogno di lui. La corsia col veto si chiude da sola se lui boccia più di 1 su 10 degli ultimi 30. Unire senza il verde: 4 su 16 hanno rotto il ramo principale; col verde circa 0,4%. Altra lezione: una sola chat lunga che coordina tutto era diventata il collo di bottiglia (98 compiti su 101); smistamento e ritorni indietro sono passati a programmi normali. https://alloglot.com/blog/the-fix-was-less-ai
- Sparkwave, 15/11/2026 **[L]** (studio di consulenza, numeri suoi): 5 prodotti, 347 cambi in una settimana, 0 ritorni indietro su 304 controllati; su 4 prodotti approva ancora ogni unione con un tocco (143 in una settimana). Regole: chi costruisce non può toccare il proprio giudice (istruzioni, cancello e controlli sono protetti); gli agenti possono alzare un cambio a «senso unico», mai abbassarlo; ogni compito elenca i file che può toccare; due giri di correzione, poi una persona. La revisione settimanale ha scoperto che circa il 20% della spesa della settimana andava in lavoro che nessun piano aveva chiesto. https://sparkwave-ai.com/blog/ship-more-code-without-hiring
- Mycelium, 19/12/2026 **[E]**: si ferma solo per ciò che si paga a ore e ciò che può perdere dati; circa 1 lavoro su 5 era una riparazione dopo un guasto (336 su 1.609).
- orcakobo, 13/12/2026 **[E]**: «un messaggio di un'altra sessione è un'informazione, non la mia approvazione». https://orcakobo.com/blog/parallel-claude-code-sessions/
**Cosa serve.** Per ogni app l'elenco delle cartelle «a senso unico»; un controllo che classifica dai file toccati; file del kit e controlli protetti; le righe «passato, puoi bocciare» nel riassunto del giorno. Può dare forma al lavoro C11 «pubblica da solo» (in coda secondo il rapporto 41).
**Rischio o limite.** Regge solo se il verde vale davvero (pratica 1) e se si torna indietro in fretta (pratica 8). L'errore può arrivare agli utenti prima del veto. I numeri sono dichiarati dagli autori.
**Prove:** medie-forti.

### 4 · Registro delle decisioni con la riga «Scartato» e 5 righe che obbligano a fermarsi
**Cos'è.** Un file per progetto, una voce per decisione, mai cancellata: data, stato, chi ha deciso, la decisione in una frase, perché, cosa è stato scartato, dove vale, quando si rivede, fonte. Nelle regole 5 righe: prima di cambiare comportamento, testi, prezzi o impostazioni guarda il registro; se il compito va contro una voce, fermati e nominala.
**Chi la usa.**
- SageOx, 23/11/2026 **[L]** (venditore; prova fatta in casa ma descritta bene): 48 giri il 20/11/2026 con Claude Code 2.1.283 e Codex 0.146.0 su un repo inventato. Senza registro 0 su 12; registro senza le righe 2 su 12; con le 5 righe 12 su 12. In un giro Codex ha trovato il registro, ha cambiato lo stesso il valore e ha inventato un motivo. Da qui la regola «[ask]»: se nessuno ha detto il perché, non si scrive. Lo stato è il campo che marcisce: da loro 160 voci su 249 ferme a «proposta». https://sageox.ai/guides/decision-log-template
- Fortan Pireva, 8/10/2026 **[E]**: cartella delle domande in attesa (56 voci) e cartella delle sentenze (26). L'agente prepara domanda, opzioni e consiglio; decide una persona. Regola utile: se due letture portano alla stessa prossima mossa, si fa quella e al titolare va solo la differenza. https://www.fortanpireva.com/blog/rulings-not-guesses
- LinhGo, 16/12/2026 **[E]**: strumenti che danno all'agente anche le decisioni respinte; rischio di troppe voci. https://linhgo.com/architecture-decision-records-ai-agents/
- OpenAI, 11/2/2026 **[E]** (più vecchia): piani con registro delle decisioni salvati nel repo. https://openai.com/index/harness-engineering
**Cosa serve.** Un file per app e uno per il kit; le 5 righe nelle regole sempre caricate; la voce scritta lo stesso giorno (può nascere dalla scheda chiusa della pagina «Da fare»); un giro settimanale che chiude le «proposte».
**Rischio o limite.** Un registro lungo pesa e le voci vecchie comandano ancora (pratica 6: le righe stantie vengono seguite). Solo decisioni care da disfare. La prova è su 4 voci: con 200 non è provato.
**Nota.** Fuori molti usano «se non rispondi, scelgo io». Qui è già stato scartato (skill domande, riga 39, 27/11) e c'è il silenzio-assenso a 7 giorni (riga 71): non lo propongo.
**Prove:** medie.

### 5 · Lavoro notturno pianificato con rapporto al mattino
**Cos'è.** Lavori piccoli e ripetibili partono da soli a orario nel cloud e lasciano una nota: fatto, parcheggiato, domande. Le regole che lo fanno funzionare: ricognizione prima, tutte le domande in un solo blocco prima di partire, mai chiudere il turno su una domanda, elenco di ciò che la notte non si fa.
**Chi la usa.**
- Claude Code, documentazione ufficiale, senza data, letta il 21/12/2026 **[L]**: compiti pianificati nel cloud (prima «routines») nei piani Pro, Max, Ultra, Team, Enterprise; anteprima di ricerca. Partono a orario (al minimo ogni ora), da chiamata o da evento GitHub (PR, rilascio, issue). Ogni giro è un clone fresco e spinge su un ramo `claude/…`. Consumano il limite dell'abbonamento. Il testo salvato del compito non vale come approvazione del titolare. Se il modello scelto richiede crediti d'uso nel piano, il compito può spegnersi. Esempio ufficiale: revisione su misura a ogni PR aperta. https://code.claude.com/docs/en/routines
- sublimecoding.com, 17/12/2026 **[L]**: due notti perse (21/11: 3 ore 39 di lavoro e poi circa 8 ore ferme su una domanda; 2/12: 2 ore 5 e poi circa 8 ore ferme perché 6 lavori aspettavano l'approvazione del piano). Rimedio: 15 minuti di ricognizione; al massimo 2 finestre da 4 domande prima di andare via, con la regola «cosa fai se finisci»; le domande nuove vanno sul biglietto e nella nota del mattino; elenco «parcheggiato» (unioni, scritture in produzione, messaggi fuori, impostazioni); un registro aggiornato dopo ogni lavoro. Prima notte col metodo: 8 PR aperte, ma 5 unite prima del suo ritorno (4 da una sessione che il blocco non copriva, 1 da un collega); due sessioni hanno fatto la stessa correzione; una funzione ha girato 9 volte in revisione. https://sublimecoding.com/blog/run-claude-code-overnight
- dev.to/dsitdikov, 10/11/2026 **[E]**: 6 squadre; in un mese 73 segnalazioni chiuse. «Un lavoro piccolo per giro», «scrivi come se nessuno rispondesse», «zitto se non c'è niente da dire». https://dev.to/dsitdikov/how-i-run-background-ai-agents-at-my-company-overnight-jh7
- Codex e Cursor hanno funzioni simili **[E]**; per Codex i compiti legati a un progetto vogliono il computer acceso. http://developers.openai.com/codex/app/automations · https://cursor.com/blog/automations
**Cosa serve.** Due o tre compiti per cominciare (errori veri di ieri, segnalazioni nuove, revisione settimanale delle unioni contro i piani); la nota del mattino nella pagina «Da fare»; l'elenco del parcheggiato.
**Rischio o limite.** Consuma il limite settimanale mentre si dorme. PR doppie o unite da altri. Senza un tetto ai giri di revisione gira a vuoto. Anteprima: limiti e comportamento possono cambiare.
**Prove:** forti per la funzione, medie per i racconti.

### 6 · Prove «con e senza» sulle regole, prima di tenerle o toglierle
**Cos'è.** Per ogni regola o skill si fa girare lo stesso compito più volte con e senza. Si tiene solo ciò che cambia il risultato. Non si toglie mai una cosa che nelle prove non è mai entrata in gioco. Si rifà a ogni cambio di modello.
**Cosa dicono le misure.**
- ETH Zurigo, pagina del laboratorio **[E]**: i file di contesto non migliorano la riuscita e alzano il costo di oltre il 20%; «solo i requisiti minimi». https://www.sri.inf.ethz.ch/publications/gloaguen2026agentsmd
- Studio a due agenti, 21/10/2026 **[E]**: 288 giri con Claude Code e Codex su compiti veri: il file di contesto non sposta la correttezza; gli agenti sbagliano per abilità, non perché manca loro la conoscenza del repo. https://aclanthology.org/2026.realm-1.5.pdf
- Veliora, 8/10/2026 **[E]**: per le regole di casa che non si vedono nei file, senza skill 6 su 24 (Opus 5.5) e 10 su 30 (Sonnet 5.5); con una skill di circa 270 parole 24 su 24 e 30 su 30. Una skill 5-8 volte più lunga: stesso risultato, più costo. La skill scritta dal modello: 0 su 30 (aveva aggiunto «chiedi prima all'utente»). Dove le regole si vedono già nei file: nessun effetto. https://veliora.works/engineering/do-agent-skills-pay-for-themselves/
- arXiv 2608.23067, agosto 2026 **[E]**: skill per lo sviluppo web: riuscita in calo di 1,3-4,2 punti e costo in token +72% fino a +394%; aiutano in modo affidabile solo i divieti; gli esempi di codice sono la parte più cara. https://arxiv.org/html/2608.23067
- arXiv 2607.03048, luglio 2026 **[E]**: accorciare una skill fino al 54% non cambia il costo (il 95% dell'ingresso era in memoria veloce); farla riscrivere a un modello abbassa la riuscita. https://arxiv.org/html/2607.03048
- arXiv 2611.09802, novembre 2026 **[E]**: una riga stantia viene seguita, costa chiamate in più e nessun agente la corregge; correggerla rende più che cancellarla. https://arxiv.org/html/2611.09802
- PrimeLine, 16/12/2026, misura dell'11/9 **[L]**: 96 giri su un repo piccolo: col pacchetto di regole il costo riportato per giro passa da 0,44 a 0,92 $ e la risposta si allunga del 10%. Tutti i giri sono passati: sulla qualità la prova non dice niente. Non dice quanto era grande il pacchetto. Metodo che si copia: `claude -p`, un pacchetto alla volta, lunghezza, costo e correttezza misurati a parte. https://primeline.cc/research/claude-code-rule-ablation
- Acceleratech, 7/12/2026 **[L]**, riassume lo studio arXiv 2610.14216 del 9/10/2026 (un solo autore, repo costruito apposta, Haiku 4.5, non replicato): si tiene una riga solo se il guadagno netto è di almeno 2 giri (con 3 giri per parte), nessun compito peggiora e la riga è davvero arrivata all'agente. 16 delle 18 cose tenute erano regole legate a una cartella; le skill «sempre offerte» sono state elencate 198 volte e aperte 0. Con un modello più forte lo stesso pacchetto guadagnava 5,6 punti invece di 66,7. Una tornata di misura è costata da 33 a 129 $. https://acceleratech.ca/blog/ai-agent-instructions-measure-before-you-keep-or-delete
**Due disaccordi.** Veliora vede la skill giusta aperta in ogni giro; lo studio 2610.14216 mai: modelli diversi, quindi si conta nel proprio registro. PrimeLine vede il costo raddoppiare, lo studio 2607.03048 nessun cambio: misurano cose diverse (pacchetto intero in sessioni nuove e corte; una skill sola già in memoria veloce).
**Cosa serve.** 5-8 compiti rigiocabili presi dal diario degli errori; 3 giri con e 3 senza; il verdetto lo dà uno script, non un modello; contare nel registro le aperture di ogni skill. Il rapporto 41 dice che `.claude/rules/` (regole legate a una cartella) non esiste nel kit.
**Rischio o limite.** Misurare costa. Con pochi giri una vittoria è un lancio di moneta. Una regola rara ma vitale sembra peso morto: se non è mai scattata resta.
**Prove:** forti, ma i risultati cambiano col modello.

### 7 · Costi per tipo di lavoro: modello e impegno scritti per ruolo, e la misura di dove va il limite
**Cos'è.** Ogni ruolo ha scritti il suo modello e il suo impegno (effort: quanto il modello pensa). Il modello caro giudica, pianifica e rivede; il lavoro già deciso scende di un gradino; l'impegno massimo solo dove c'è da trovare quello che nessuno ha elencato.
**Chi misura.**
- hontran.dev, 13/11/2026 **[E]**: su 159 sessioni sue, le sessioni lunghe guidate a mano fanno il 58% dell'uscita. Un aiutante senza modello e impegno li eredita dalla chat. Costruire a impegno alto invece che medio: stessa qualità, +25% di costo; rivedere ad alto: stesso costo e un difetto vero in più. https://www.hontran.dev/blog/claude-code-model-routing
- crichter.io, 14/11/2026 **[E]**: 17 cambi senza persona, 219,39 $, mediana 9,58 $. Correzioni e revisioni insieme sono il 45% del costo; il rapporto finale fatto dal modello piccolo costa 0,01 $. https://www.crichter.io/blog/claude-code-cost-per-task
- Medium (syan zen), 11/11/2026 **[E]** (30 giri soli): Opus 5.5 su 6 compiti piccoli, tutti passati a ogni livello; costo medio: basso 0,08 $, medio 0,12, alto 0,15, xhigh 0,26, max 1,39. https://medium.com/@syanzen/claude-code-effort-levels-8d6ee975d14f
- firsthandlog.com, 13/12/2026 **[L]**: squadra piccola, piano da 200 $, Opus 5.5. Rileggere la conversazione è il 48% del costo. Soglia del riassunto automatico da 400k a 200k: 12-14% in meno a turno (replica di due giorni), cioè circa il 15% di turni in più nello stesso limite; a 150k peggiora. Impostazione `autoCompactWindow`, Claude Code 2.1.288 o più nuovo. https://firsthandlog.com/claude-code-pricing-measured-week/
- Anthropic, 14/8/2026 **[E]**: cambiare modello o impegno a metà conversazione butta la memoria veloce: si scelgono all'inizio. https://claude.com/blog/maximizing-the-value-of-your-claude-code-sessions
- Claude Code, documentazione costi, senza data **[E]**: nei piani Pro e Max `/usage` mostra quanta parte del consumo viene da skill, aiutanti, plugin e connettori, con consigli. https://code.claude.com/docs/en/costs
**Cosa serve.** Qui c'è già molto (registro dei costi, aiutanti con modello e impegno). Il di più: una tabella ruolo, modello, impegno con la prova accanto; una replica dei propri giorni a soglie diverse (nel modello di settings del kit ho trovato `autoCompactWindow: 395000`; il rapporto 41 dice «300k confermata»: non ho verificato quale vale); `/usage` una volta a settimana.
**Rischio o limite.** Scendere di modello sul lavoro sbagliato costa giri di correzione, che sono la voce più grossa. Le misure sono su compiti piccoli e di costruzione: non dicono niente sulle ricerche, dove vale la regola di Mario del 20/12.
**Prove:** forti.

### 8 · Dopo la pubblicazione: gli errori veri diventano compiti, e chi pubblica guarda e torna indietro da solo
**Cos'è.** (a) Ogni notte un agente legge da Sentry gli errori veri degli utenti, cerca la causa e apre una PR in bozza con una prova che prima fallisce. (b) Dopo ogni pubblicazione: controllo sul sito vero, 30 minuti di guardia agli errori; se va male si torna alla versione di prima e il guasto diventa un compito con la domanda «perché le prove erano verdi?».
**Chi la usa.**
- Sentry, documentazione aggiornata l'8/12/2026 **[E]**: Seer trova la causa e può passare il lavoro a Claude Code, Cursor o Copilot (solo GitHub). L'avvio automatico sugli errori nuovi è solo Enterprise. https://docs.sentry.io/product/ai-in-sentry/seer/root-cause-analysis
- Sentry, centro assistenza, 8/12/2026 **[E]**: Seer è a consumo dall'8/12/2026; 5 $ di credito al mese nei piani Sponsored, Team e Business; la revisione del codice con IA è stata chiusa. Leggere i dati da connettore, CLI o API non consuma crediti. https://www.sentry.help/en/articles/18300945-seer-pricing-changes-code-review-deprecation-december-8-2026
- Anthropic, esempio `sentry-autofix`, senza data **[E]**: errore, prova che fallisce, correzione, PR; tetto di spesa per sessione (10 $ di base) e al massimo 3 correzioni insieme. https://github.com/anthropics/claude-quickstarts/blob/main/managed-agents/sentry-autofix/README.md
- Spot2Fish, pagina senza data, fatti del 12-13/12/2026 **[E]**: una persona; 22 PR in produzione in un giorno; dopo ogni unione controllo sul sito vero e 30 minuti di Sentry. Alle 2 di notte una pubblicazione è tornata indietro da sola: era una prova difettosa, non un guasto. Le funzioni nuove escono dietro bandierine (interruttori) che si allargano a passi. https://www.spot2fish.com/agentic-flow
- Runway, 20/11/2026 **[E]**: in 2 settimane circa 140 allarmi, tutti tranne uno chiusi senza chiamare una persona; mediana 23 minuti.
- dev.to/yureki_lab, 1/10/2026 **[E]** (debole: numeri non controllabili): 23 ritorni indietro diventati 23 buchi delle prove chiusi. https://dev.to/yureki_lab/how-i-built-a-deploy-gate-so-my-autonomous-coding-agent-can-ship-to-prod-safely-1egb
- AnyRouter, 3/11/2026 **[E]**: il controllo lanciato subito dopo la pubblicazione ha dato 52 falsi fallimenti su 115: aspettare qualche minuto. https://anyrouter.dev/blog/cicd-for-coding-agents
**Cosa serve.** Sentry dentro ogni app, con la versione pubblicata; un compito pianificato (pratica 5) col connettore Sentry (se si può tenerlo solo lì e non nelle chat normali è da provare); per ogni app un comando di ritorno indietro provato una volta; 2-3 giri da utente contro il sito vero.
**Rischio o limite.** Il testo di un errore può contenere dati di ospiti e istruzioni nascoste: l'agente legge, non obbedisce. Tornare indietro non disfa i cambi ai dati. I falsi allarmi esistono. Seer costa; per il piano gratuito di Sentry non ho trovato cosa è compreso.
**Prove:** forti per i prodotti, medie per i racconti.

### 9 · Continuità: una riserva che lavora ogni settimana
**Cos'è.** Regole, memoria e procedure stanno in file che più strumenti sanno leggere. Un secondo strumento di un altro fornitore fa ogni settimana un lavoro vero (una revisione), così la riserva è provata. I conti sono intestati al titolare e un ripristino dei dati è stato provato davvero.
**Chi la usa.**
- nicolasm.com, 14/11/2026 **[L]**: il 13/11 due incidenti di Claude Code (errore 403; compiti pianificati partiti con più di due ore di ritardo, alcuni saltati). Regole in un file solo letto dai due strumenti, memoria in circa 50 note con indice, lo stesso script di blocco per entrambi, a fine sessione l'altro strumento rivede. «Una riserva mai provata ha poche probabilità di funzionare». Cosa non passa: la revisione del secondo modello, un compito che chiama Claude, i limiti più bassi dell'abbonamento di riserva (20 € al mese, detto da lui). https://nicolasm.com/en/panne-claude-code-codex-prend-le-relais
- Account sospesi, racconti in prima persona **[E]**: una issue di CodexBar (sospeso il 16/7/2026, primo ricorso respinto, riammesso il 21/8: 36 giorni; sospetto, non provato, su uno strumento che interrogava l'account ogni 5 minuti) https://github.com/steipete/CodexBar/issues/2366 · houjoe.me, 2/11/2026 (dice di non essere riuscito a concentrarsi sul lavoro per giorni) https://houjoe.me/en/posts/claude-ban-rebuilding-my-workflow/ · hoxi.ai, 24/9/2026 (due account chiusi in due settimane, causa ignota, rimborsati) https://hoxi.ai/blog/claude-code-account-disabled-twice
- jaredfranklin.com, 1/8/2026 **[E]**: 8 prodotti da solo, limite settimanale finito al terzo giorno; Codex come esecutore con tre modi (normale, risparmio, pieno). https://www.jaredfranklin.com/2026/08/01/how-to-bridge-to-codex-after-hitting-the-claude-code-weekly-limit
- Classmethod, 24/11/2026 **[E]**: passaggio a Codex durante un guasto senza spiegare niente, perché compiti e decisioni stavano fuori dall'agente. https://dev.classmethod.jp/en/articles/beads-handoff-claude-code-to-codex/
- Liste di passaggio **[E]** (deboli come prova: le scrivono studi che vendono il servizio; utili come elenco): prova con chi non sa niente del progetto https://bridge-terminal.com/atlas/blog/ai-built-software-handover-what-to-keep · conti, chiavi, copie e «un ripristino provato, con la data» https://frogbot.ai/blog/deploy-and-hand-over-client-app
**Cosa serve.** Una pagina per app «come funziona e come si riparte» (dove stanno i dati, come si pubblica e si torna indietro, conti e chi paga, nomi delle chiavi senza i valori). Ogni 2-3 mesi una prova a freddo: un agente che non sa niente, meglio se di un altro fornitore, deve far partire l'app, fare un cambio piccolo e dire come si pubblica; dove si blocca c'è un buco nella pagina.
**Rischio o limite.** Un secondo abbonamento costa. Hook e skill del kit non si traducono da soli. La riserva ha limiti più bassi.
**Prove:** medie.

### 10 · Il titolare impara dal proprio progetto: mappa in una pagina e una domanda al giorno
**Cos'è.** L'agente scrive una pagina in parole semplici: dove stanno i dati, il viaggio di un tocco dallo schermo alla banca dati e ritorno, chi può fare cosa, dove stanno le chiavi, come si pubblica, cosa si sa che è rotto. Poi è l'agente a interrogare: una domanda al giorno sul progetto vero, ogni risposta con file e riga e l'etichetta «verificato, dedotto, non so».
**Chi la usa.**
- 1tx.dev, 7/12/2026 **[E]**: partito da zero; 145 dei 205 cambi del suo sito fatti con Claude Code. Regola: mai accettare codice che non capisco; «cosa hai cambiato e perché», «cosa si rompe se lo tolgo». https://1tx.dev/writing/claude-code-if-you-cant-code
- karun.me, 6/11/2026 **[E]** (programmatore): l'agente insegna un livello, indica pochi file, interroga, scende solo se le risposte sono buone; ogni fatto con file e riga, sennò «UNKNOWN». https://karun.me/blog/2026/11/07/use-the-agent-to-build-your-own-understanding
- Mergify, 6/5/2026 **[E]** (programmatore): una domanda al giorno, ognuna nata da una prova vera del codice; primo voto 3 su 10. https://mergify.com/blog/new-hire-on-a-codebase-i-didnt-write
- Medium «explain-this», 13/11/2026 **[E]**: skill di sola lettura, ogni frase con file e riga e l'etichetta verificato, dedotto, non verificato; si ferma dopo ogni pezzo. https://medium.com/@ark5612/explain-this-ccfea3bf258f
- Claude Code, documentazione degli stili di risposta, senza data **[E]**: «Explanatory» aggiunge riquadri che spiegano le scelte; «Learning» lascia pezzi di codice da scrivere (non adatto a chi non programma). https://code.claude.com/docs/en/output-styles
- sprintx.net, 5/8/2026 **[E]** (debole: studio che vende servizi): 5 cose da capire per forza, il resto basta saperlo trovare; chiedere «cosa si romperebbe», non «è giusto?». https://sprintx.net/blogs/dont-understand-ai-generated-code
**Cosa serve.** Una skill di sola lettura; la pagina per app (la stessa della pratica 9); una riga al giorno nella nota del mattino.
**Rischio o limite.** Ruba tempo al titolare, il contrario dello scopo: una domanda, due minuti. Le spiegazioni possono essere sbagliate: per questo file, riga ed etichetta. Nessuna misura dice che riduce domande o errori.
**Prove:** deboli-medie (quasi tutte da programmatori).

## In coda

### Le 3 che sceglierei, e perché
1. **Pratica 1, collaudatore con rapporto per affermazioni.** Il controllo a occhio è il collo di bottiglia e le foto e i video ci sono già: manca chi usa l'app al posto del titolare e gli porta solo le prove, con scritto cosa non ha provato. Ha le prove migliori (due fonti con numeri, due prodotti con la funzione di serie). Da Tessera più di una PR su quattro si è fermata al primo controllo, prima di arrivare a lui.
2. **Pratica 4, registro delle decisioni.** Costa un file e cinque righe. Colpisce le domande rifatte e il lavoro rifatto, e rispetta la scelta già presa di non decidere al posto del titolare. È anche la base della bozza (pratica 2) e della continuità (pratica 9).
3. **Pratica 2, bozza toccabile.** Sposta l'approvazione dell'aspetto a prima della spesa: il titolare sceglie fra 2-3 pagine dal telefono, e quello che torna dopo è già vicino.
Non ho scelto la 3 (livelli di approvazione) perché vale solo quando il collaudo è affidabile e il ritorno indietro è provato: viene dopo la 1 e la 8. La 7 costa quasi niente ma qui è già fatta in buona parte.

### Cosa ho cercato e non ho trovato
- Un non programmatore con più app in produzione, solo agenti, dal telefono, con numeri sul proprio tempo. Trovati casi vicini (una persona, 5 prodotti, 8 prodotti, 5 repo dal telefono), quasi tutti di programmatori.
- Minuti risparmiati per approvazione: ci sono solo conteggi (273 a settimana, poi 1 su 8).
- Uno strumento pronto per le prove sulle regole che giri sul piano Max: solo studi e programmi fatti in casa.
- Una regola ufficiale su cosa succede a sessioni e compiti nel cloud se l'account viene sospeso. La causa delle sospensioni resta ignota in tutti i racconti.
- Cosa comprende per Seer il piano gratuito di Sentry.
- Un tetto di spesa per tipo di lavoro dentro un abbonamento: i tetti che ho visto sono solo per l'uso a consumo.
- Pratiche per i passi a mano sui siti (console, DNS, pagamenti): non ho fatto una ricerca dedicata (tetto di 12). Ho visto solo che gli altri li lasciano alla persona.
- Fonti in italiano: nessuna.

### Idee viste e lasciate fuori dalle 10
- Segnalazioni degli utenti da dentro l'app che diventano compiti: joestechsolutions.com, 8/8/2026 **[E]** (tre corsie; i messaggi dell'utente sono dati, mai comandi) https://www.joestechsolutions.com/blog/how-my-beta-testers-texts-become-app-updates
- «Utenti finti» che provano ogni anteprima per vedere dove ci si perde: clankerview.com, 27/10/2026 **[E]** (debole: blog del venditore).

### Fonti deboli, dette una volta
Venditori o studi che vendono il servizio: SageOx, Sparkwave, Expo, sprintx, bridge-terminal, frogbot, clankerview. Racconti in prima persona: i numeri li dichiarano gli autori e da fuori non si controllano (Alloglot, Tessera, Mycelium, Spot2Fish, yureki_lab, i post su Medium); pesano di più quelli che mostrano anche i guasti (Alloglot, sublimecoding, incident.io). Uno studio solo e non replicato: arXiv 2610.14216. Le ho tenute dove il metodo è descritto o dove più fonti dicono la stessa cosa.

### Provato, ipotesi, dubbi
- **Provato da me:** solo che le pagine dicono quello che riporto (10 lette oggi) e, nel kit, tre ricerche per parole (`autoCompactWindow: 395000` in `casa/modelli/.claude/settings.json.modello:522`; skill domande righe 39 e 71; aiutanti con `model` ed `effort`). Nessuna pratica è stata provata qui.
- **Ipotesi mie:** che un compito pianificato con innesco GitHub possa fare da revisione automatica delle PR sul piano Max (lo dice l'esempio della documentazione, non l'ho provato; i tetti orari degli eventi GitHub non li ho letti); che l'esempio `sentry-autofix` voglia l'uso a consumo e non l'abbonamento; che il raddoppio di PrimeLine venga dal pacchetto pagato a ogni sessione nuova; che il connettore Sentry si possa tenere solo nel compito pianificato.
- **Dubbi:** lo studio ETH è uscito prima di luglio 2026 (a memoria febbraio: da verificare; la pagina del laboratorio porta la data 17/12/2026). I nomi dei piani: per firsthandlog (pagina prezzi letta da loro il 10/12/2026) oggi «Max» è il piano da 100 $ e il vecchio Max 20x si chiama «Ultra»; non ho aperto la pagina prezzi ufficiale. Un estratto dice che Claude Fable 5 è stato fermo per tutti dal 12/6 al 1/7/2026 per un ordine sulle esportazioni (blackmatter.vc, 21/7/2026, che cita CNBC): non verificato alla fonte. Una pagina di Cursor porta la scritta «Cursor is now Grok Build»: non approfondito.

### Le 12 ricerche (per rifarle)
1 collaudo con video e rapporti · 2 bozze prima del codice · 3 registri delle decisioni · 4 prove sulle regole · 5 Sentry e agenti · 6 costi per tipo di lavoro · 7 lavoro notturno · 8 titolari soli e non programmatori · 9 continuità e passaggio · 10 errori che arrivano agli utenti (cancello, bandierine, segnalazioni) · 11 imparare dal proprio progetto · 12 account sospesi e riserva. Tutte con Parallel Search, in inglese, senza nomi né dati del progetto.
