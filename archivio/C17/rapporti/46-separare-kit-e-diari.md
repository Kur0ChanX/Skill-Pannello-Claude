# 46 · B381: separare il kit pubblico dai diari · analista, 22/12/2026 · sola lettura, niente provato; stime chiamate stime

## A · Strada consigliata
1. Repo pubblico NUOVO con un nome NUOVO. Un lavoro corto nel privato ci spinge i soli file del kit, con un token a grana fine: solo quel repo, solo «Contents: write», senza «Workflows».
2. Prove, numero e pubblicazione girano nel pubblico (gratis). Il controllo del «sì di Mario» resta nel privato.
3. Prima si pulisce, poi si fa il primo push: con il push forzato vietato, quello che entra nella storia resta.
4. «Make private» è l'ULTIMO passo, dopo un giro intero riuscito dal repo nuovo.
5. Quanto sono sicuro: alto sulla strada (la guida la prevede), medio sui dettagli (nessun pezzo è stato provato). Oggi NON darei a Mario il via a rendere privato. I passi 1-6 danno la prova senza toccare la casa di adesso.

**Momento buono:** dal diario nessun progetto legge ancora il kit da qui. `primo-messaggio.md` non è partito (DA-FARE, riga K20; C17 «PUNTO ESATTO» 22/12) e K30 è aperto (C17:310). RVC è fermo al Kit 82, uscito da RVC. Dentro RVC non ho guardato. Quindi il ponte serve solo per il pannello Sessioni.

## B · Le strade
Base del conto: GitHub Free ha 12 $ al mese, divisi fra i repo privati dello stesso proprietario. Linux 1 core 0,002 $/min, 2 core 0,006 $/min, ogni lavoro arrotondato al minuto. Misurato: 214 giri di «Pubblica il kit» in 2 giorni (20 e 21/12, non 4), 340 minuti arrotondati per giro.

| Strada | A mano (Mario) | Scadenza | Costo al mese (stima) | Chiave rotta o rubata |
|---|---|---|---|---|
| **a1 · token a grana fine** (consigliata) | Link già compilato, sceglie il repo, copia, incolla in Settings › Secrets: 2 pagine web | 1-366 giorni o mai; cade se non usato per un anno | Filtro sui file del kit, 1 core: circa 1,80 $ (al massimo 30 giri al giorno). Senza filtro: circa 6,40 $ | Rotta: robot rosso, i progetti restano all'ultimo kit. Rubata: scrive solo nel pubblico, ma può pubblicare un kit falso |
| a2 · deploy key | Serve `ssh-keygen`: dal telefono no, e se la crea Claude la chiave passa dalla chat (vietato) | Mai | Uguale | Uguale; vale finché non la togli |
| a3 · GitHub App propria | Creare l'app e scaricare un file `.pem` | Gettoni da 1 ora | Uguale | La migliore per sicurezza, troppi passi |
| b · chat con due repo | Nessuno | — | 0 | Scartata: gli hook non partono (sotto) |
| c1 · il pubblico legge dal privato | Come a1 | — | 0 | Scartata: nel repo pubblico starebbe una chiave che legge i diari |
| c2 · scambio dei nomi (il nuovo prende il nome vecchio) | Rinomina | — | — | Scartata: GitHub lo sconsiglia, e le chat aperte spingerebbero le scorte coi messaggi di Mario nel repo pubblico (mia deduzione: le scorte vanno su `origin`) |
| c3 · robot com'è, nel privato | Nessuno | — | Circa 30 $ al ritmo di questi 2 giorni | Scartata: supera i 12 $ |

**E28 è ancora vero?** Sì per le sessioni nate con più repo: partono sopra i cloni e leggono solo `enabledPlugins` ed `extraKnownMarketplaces`, «not permission rules, hooks, env». Nei fili dei Projects gli hook non girano mai, nemmeno con un repo solo. Per `add_repo` a metà chat: non risulta una frase ufficiale. La regola resta. Attenzione: in ERRORI-STORIA «E28» è anche un altro errore (15/12); questo è «RVC E28» (ERRORI.md:16).

## C · Passi in ordine
| # | Chi | Cosa | Prova | Indietro |
|---|---|---|---|---|
| 1 | Claude | Pulizia nei file sorgente (elenco sotto), in un kit col sì di Mario | Cerca-nomi a zero, prove verdi | `git revert` |
| 2 | Claude | Scrive: programma che copia SOLO una lista chiusa; lavoro corto nel privato (filtro sui percorsi, 1 core); robot del pubblico; puntatore separato per il privato (`stato` oggi parte dal commit di `casa/pubblicata.json`) | Prove con due repo finti in locale | Non ancora acceso |
| 3 | Mario | Crea il repo pubblico vuoto; regola «Rami protetti» su `main` e sul ramo del kit; se l'app Claude vede solo repo scelti, lo aggiunge | Claude legge la pagina senza accesso | Cancella il repo vuoto |
| 4 | Claude | Chat aperta SOLO sul repo nuovo: prende i file puliti (la casa è ancora pubblica), un commit senza storia, robot, primo numero | Kit scaricato in una cartella vuota e progetto finto verde | Repo buttato e rifatto; la casa vecchia lavora |
| 5 | Mario | Token e segreto nel privato; poi toglie l'app Claude dal repo pubblico: ci scrivono solo robot e token | Kit di prova dal privato al pubblico, da solo | Revoca il token |
| 6 | Claude | Indirizzo nuovo nei file (sotto). Pannello: versione nuova sul `main` VECCHIO che punta al nuovo | Una chat già aperta passa alla versione nuova | Pannello successivo con l'indirizzo vecchio |
| 7 | Mario | Preferenze nuove nei due account; in github.com/settings/installations controlla che l'app Claude veda questo repo | Foto | Testo vecchio |
| 8 | Claude | Spegne il robot vecchio; `primo-messaggio.md` ai 5 progetti con l'indirizzo nuovo, poi K30 | Rapporto del passo 7 di ogni chat | `KIT-FERMO.txt` |
| 9 | Mario | Settings › Danger Zone › Make private | Pagina e raw danno 404 (dopo 5 minuti), kit scaricato dal nuovo, una chat per account apre il privato | Make public (ma tornano pubblici diari e log) |

Scelta aperta: il 9 prima dell'8 protegge prima i diari. Il prezzo: nei progetti col kit vecchio il pannello non si aggiorna. Consiglio 9 prima di 8, se il 7 è verde.

**Indirizzo da cambiare:** `tools/scarica-kit.py:2,22` · `.claude/hooks/riquadro-sessioni.py:31` · `PREFERENZE-CHAT.txt:49` · `archivio/C17/primo-messaggio.md` (passi 1 e 2) · mancavano nel brief `sessioni/hooks/register.tsx:197` e `aggiorna.test.tsx:9`. Tenendo gli stessi nomi dei rami cambia solo la stringa.
**Da NON cambiare** (sono il repo di lavoro): `controlla-nuova-sessione.py:27`, `scegli-giro.py:31`, `conta-minuti.py:33`, `CLAUDE.md:5`.

**File che vanno nel pubblico:**
- i 180 testi del manifesto (campo `da`), più `MANIFESTO.json`, `IMPRONTE.txt`, `casa/pubblicata.json`;
- per il robot: le liste di `casa/`, `valori-finti.json`, `manifesto-kit.py`, `test-kit-pulito.py` e la parte «numero» di `pubblica-kit.py`;
- su `main`: `sessioni/`, `marketplace.json`, `README.md`.
- MAI: `archivio/`, `proposte/`, gli altri `docs/`, e soprattutto `.claude/settings.json` vivo. Con quello una chat aperta lì farebbe partire la scorta e pubblicherebbe i messaggi di Mario.

**Da pulire prima.** `test-kit-pulito.py --giro` dà «25 punti · 0 fuori eccezione», ma cerca segreti e siti, non nomi né frasi: verde non vuol dire pulito. Contati:
- «Mario» 1.508 volte in 137 file su 180; 294 sue frasi fra virgolette in 73 file; 37 righe con frasi oltre 60 caratteri in 19 file (10 nella skill `domande`).
- Nomi di progetti: 193 in 48 file (PROPOSTE.md 57, `casa/modelli/docs/ERRORI.md` 22, `moduli/app-con-prove.md` 19). Pannello: 59 righe con «Mario», 9 con nomi di progetti.
- Dominio del gestionale dell'hotel: `guardia.py:59` e `test-guardia.py.modello:54,55,65,67,110` (lasciato da Mario con B353 = 1: da richiedere).
- Id veri di sessione e percorsi: `audit-kit-wf_…js:10-11`, `esperimento-riassunto-prep-…js:9-10`, `test-avvio-check.py:695`. Città: solo «Europe/Rome».
- A posto: `casa/modelli/docs/STORIA-REGOLE.md` è vuoto. `proposte/approvate/` ed `ERRORI-STORIA.md` non viaggiano.
- Consiglio: via frasi lunghe, progetti, hotel e id; «Mario» e le frasi corte restano (sono il testo delle regole). È una scelta sua. La lista dei nomi da cercare sta nel privato, sennò li pubblica lei.

## D · Cosa si rompe col privato, e la difesa
- **raw**: 404 senza chiave. `scarica-kit.py` esce con 3 e il progetto tiene il suo kit.
- **Pannello Sessioni**: con 404 resta la versione che c'è (`register.tsx`, `aggiornaDaSolo`). Le chat nuove partono dalla 0.3.4 dello script d'ambiente. Difesa: passo 6, poi script nuovo.
- **Negozio «ynoy»**: non è configurato nei contenitori (C1:127), quindi lì non cambia niente. Sul PC di Mario non risulta; da privato servirebbero le credenziali git. `ambiente/avvio.sh`: non lo scarica nessuno (lo dice il file).
- **Rami protetti**: con GitHub Free le regole valgono solo sui repo pubblici. Nel privato resta la guardia; il proxy di Claude rifiuta le cancellazioni di rami, ma la guida non dice che fermi i push forzati.
- **Robot vecchio**: il passo «ramo protetto» diventerebbe rosso. Va spento prima.
- **`pulisci-scorte`**: continua, circa 0,06 $ al mese.
- **Chat e «postine»**: serve l'app Claude (o `/web-setup`) su questo repo.
- **Pages**: non c'è. **Fork**: 0.
- **Log del robot pubblico**: dalla chat del privato forse non si leggono (il proxy serve solo i repo collegati). Difesa: il robot scrive l'esito in un file letto con raw.
- **Kit falso con token rubato**: revoca, e freno `commit: null`. Il rischio c'è già oggi con ogni chat che può spingere qui.
- **Ciò che è già uscito non torna**: 12.879 cloni da 1.770 origini diverse in 14 giorni (GitHub, 22/12). Che siano quasi tutti contenitori nostri è un'ipotesi. Restano possibili copie in cloni e archivi pubblici.

## E · Fonti (data della copia letta, dicembre 2026)
- code.claude.com/docs/en: `settings` 20/12; `cloud-environments`, `claude-projects`, `web-quickstart`, `permissions` 21/12; `plugins/host-marketplace` letta oggi.
- docs.github.com: visibilità del repo 15/12; fatturazione Actions 17/12; prezzi delle macchine 20/12; piani 15/12; token a grana fine 21/12; scadenza dei token 17/12; deploy key 11/12; `GITHUB_TOKEN` che non fa ripartire giri 8/12; uso sicuro dei segreti 14/12; dati sensibili 21/12; «Available rules for rulesets» e «Renaming a repository» lette oggi.
- 404 del raw privato: solo fonti non ufficiali (lazytools 07/10/2026, discussione GitHub 25/11/2026). Cache di 5 minuti misurata da me (`max-age=300`).

## F · Dubbi rimasti
1. Piano GitHub dell'account (Free o Pro): non risulta, API negata. Cambia rami protetti e quota.
2. Se l'app Claude è installata su questo repo o si entra con `/web-setup`: non risulta. Si vede al passo 7.
3. Il rifiuto dei file `.github/workflows` con un token senza «Workflows» è chiaro per i token classici; per quelli a grana fine lo deduco dalla tabella dei permessi. Da provare al passo 5.
4. Se si può far scrivere il ramo finale solo al robot su un repo personale: non provato.
5. Se una copia sta già negli archivi pubblici: non cercato, avrei dovuto mandare fuori il nome del repo.
6. Conti in dollari: stime sul ritmo di 2 giorni molto pieni, con 1 minuto per giro (il passo `stato` ne usa 4 secondi, C17:725).

Nota: la guardia ha fermato un mio comando di conteggio («stamperebbe tutte le variabili»). Non le stampava. Non l'ho rilanciato: ho contato con la ricerca semplice.
