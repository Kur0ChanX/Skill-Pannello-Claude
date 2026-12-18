# C17 · Lettura a freddo, giro 1 (aiutante Opus, 18/12 ~14:20)

Ha letto solo il piano «La casa del kit» e i file del repo che il piano nomina (sola lettura).

## 1. Dubbi
1. K6: dice «guarda solo i file di `casa/elenco.txt`, di `casa/` e di `.github/`; fuori elenco non conta». Però R8 vuole rosso un hook nuovo, che nell'elenco ancora non c'è. R5 vuole rosso `.mcp.json`, R1 e R2 i file di `kit/`, che per «Già deciso» 10 non sono nel kit. Con la regola sullo scopo, il caso 11 esce verde. Opus non sa quale delle due regole vince.
2. K18: `pubblicata.json` nasce col «commit di adesso». Così `stato` vede cambiato solo `pubblicata.json`, dice «niente da pubblicare» e il Kit N+1 non esce mai. In più, a quel commit `VERSIONE` non dice «Kit N». Non è scritto quale commit va nel puntatore, né da quale base si confronta.
3. K12 e K10: da dove prende `installa` lo storico `IMPRONTE.txt`? `--cambiati` non lo scarica. `estrai-kit.py:44` dice «mai scritto nel progetto». `impronte_storiche` (riga 190) vuole l'elenco delle parti, non un file. Il caso 11 nella realtà non si può fare.
4. Quali file nuovi vanno nei progetti e quali restano solo qui? `classe-cambio`, `pubblica-kit`, `manifesto-kit`, `test-kit-pulito` con le loro prove, e VERSIONE, MANIFESTO, IMPRONTE, INSTALLATO. Se nell'elenco finisce una prova che serve solo alla casa, nei progetti `tutte-le-prove` diventa rosso e `installa` rimette tutto com'era, ogni notte.
5. K16 lancia `stato --da` dentro l'hook. L'hook ha un tetto di 15 s (`settings.json`, con `|| true`) e oggi il comando ne ha 8 (`kit-push.py:52`). Se `stato` fa anche la «prova rossa a macchina», il tempo scade, l'hook tace e il push passa. Serve un modo veloce di `stato` che guardi solo le rosse.
6. K3 scarta i file R rossi «secondo `classe-cambio`», ma K6 arriva dopo e K3 non ne dipende. Opus deve applicare R1-R11 a occhio?
7. K22: non dice come si cambia `main` (push di `HEAD:main`? una copia di lavoro a parte?). È l'unico passo che tocca il negozio.
8. K14, K10 e gli altri passi rossi vogliono «il file del sì», ma `proposte/approvate/` nasce solo in K17.
9. K9 dice «riprova il push 6 volte». Se ci si riallinea con un rebase, il commit scritto nel puntatore non è mai arrivato su GitHub e tutti i progetti prendono 404. Va scritto: si rifà da capo (`prepara` e `puntatore`) sopra la punta nuova.
10. Prova di K18: «da una cartella vuota» col percorso `tools/scarica-kit.py` il programma non si trova. In più raw.githubusercontent tiene le risposte in memoria per circa 5 minuti: subito dopo il giro può leggere il puntatore vecchio.
11. K5 parla dei «157 nomi già noti»: stanno nei 3 file di RVC salvati nella scratchpad. Una sessione nuova non li ha.

## 2. Cose false
- Riga 101, «già vicino al tetto»: è già SOPRA il tetto. 15.098 caratteri / 2,1 = 7.190 token, tetto 7.160 (`kit-check.py:27-28,153`). `kit-check` avvisa già oggi, e K15 deve togliere circa 30 token netti. `test-kit-check.py`, la prova di K15, non misura il `REGOLE.md` vero: usa solo progetti finti (righe 60 e 171).
- Riga 102, «le prove vecchie non si riscrivono»: oggi la fonte finta è la cima del RAMO (`scarica-kit.py:20`, `test-scarica-kit.py:43-55`, `test-kit-check.py:197-222`). La fonte nuova vuole `<fonte>/<ramo>/casa/…` e `<fonte>/<commit>/…`: le prove vanno riscritte comunque.
- K13, «parte solo se c'è `tools/installa-kit.py`»: il giro scarica solo 8 percorsi (`sparse-checkout`, `pulisci-scorte.yml:33-45`), quindi quel file sul disco non c'è mai e il passo salta in silenzio. Il giro ha anche un tetto di 15 minuti.
- K4, «il punto 50 entra nell'elenco del kit»: `test-kit-guardia.py:9-10` vuole la cartella `kit/`, che nei progetti non c'è. La prova sarebbe rossa ovunque.
- K23, «ricerca a zero»: «PACCHETTO-v» e «fai-pacchetto» stanno in `estrai-kit.py`, che K12 carica per forza, e in `test-estrai-kit.py` e `test-nuova-regola.py`.
- K7: `togli_segreti` toglie i valori delle variabili d'ambiente che finiscono in `_URL` o contengono `TOKEN` (`scorta.py:297,303`) e ogni parola di 32 caratteri o più con cifre e lettere (riga 296). Sul robot `GITHUB_SERVER_URL=https://github.com` «sporca» 5 file del kit. Lo sha256 intero di MANIFESTO viene preso per una chiave. Almeno 12 prove contengono indirizzi di posta finti. Il «giro vero verde» cambia da macchina a macchina.
- `pulisci-scorte.yml:52` ha scritto dentro il ramo della casa. Se il file viaggia come `uguale`, nei progetti (su `main` non c'è `ramo-di-lavoro.txt`) il giro cerca un ramo che non esiste. Deve essere un `modello` col segnaposto `<RAMO>`.

## 3. Contraddizioni
- «Già deciso» 2: la rossa non entra senza sì. Ma per R11 sono rossi anche K6, K7, K8, K12 (file nuovi del cancello) e K23 (riga tolta dall'elenco). D1 parla di «8 cambi» e non li ferma.
- «Già deciso» 6 dice «lo ha deciso Mario», poi D1 ferma K14.
- «Già deciso» 16: ogni progetto ha già il giro notturno. K20: la chat del progetto scrive 2 file, `installa-kit.py` e il giro notturno.
- «Già deciso» 10 tiene `kit/` fuori dal kit; il punto 50 di K4 ne ha bisogno.
- Le dritte (riga 94): K5, K7 e K17 non aspettano RVC. Ma K5 dipende da K4; il «giro vero» di K7 vuole `casa/elenco.txt` (K5); K17 si prova con K7.
- K11: «nella casa niente fonte», ma K12, K13 e K22 non escludono la casa. Se K22 viene dopo K13, il giro su `main` lancia `installa` sulla casa stessa.

## 4. Meglio a Fable
- K8 🧠: cuore della sicurezza; «prova rossa a macchina» e «copia del commit con dentro solo la prova nuova» lasciano troppe scelte.
- K6 🧠: finché il dubbio 1 non è chiuso.
- K7 🧠: eccezioni «a occhio» su dati veri (caso (c) della skill `fable-opus`).
- K18 🔧: primo numero vero, arriva a tutti i progetti, ha il buco del dubbio 2. Caso (c).
- K20 e K21 🔧: lavoro dentro altri progetti e sul loro `main`.
- K3 🔧: patch di RVC su `.claude/`, col giro di riserva E69.

## 5. Cosa farei io
1. Prima del sigillo, Fable chiude i dubbi 1-5 e 9: poche righe di piano.
2. D1 diventa «un sì a tutto il piano», con l'elenco completo dei cambi rossi (compresi i programmi del cancello).
3. Per i primi 3 kit, «verde» solo per i testi: il codice di hook e `tools` è rosso. Oppure `installa` aspetta 24 ore dal numero.
4. K7 usa solo i modelli `SEGRETI` e `PERSONALI`, in un ambiente pulito, senza leggere le variabili d'ambiente.
5. Robot «pubblica» in due parti: prima le prove senza permesso di scrivere, poi la pubblicazione.

## 6. Rischi non coperti
- Sicurezza: un cambio «verde» a un hook arriva di notte in tutti i progetti senza che nessuno lo guardi. R7 si aggira facilmente (`"ht"+"tps"`). Indebolire `test-guardia.py` risulta verde. Il file «sì di Mario» lo può scrivere qualunque chat: il robot potrebbe controllare che quelle parole ci siano in `archivio/messaggi-mario`. Le prove del kit girano nei progetti col permesso di scrivere nel loro repo.
- Chiave vecchia (da provare): negli ambienti dove la chiave «Kit RVC lettura» è salvata per raw.githubusercontent.com, il proxy la mette in OGNI richiesta, anche verso la casa pubblica. Scaduta o cancellata (K21), potrebbe dare 401 o 404 anche sul repo pubblico. K21 deve dire di toglierla anche dagli ambienti.
- Due account: nessun lucchetto per «un account alla volta». Che l'altro account possa fare push su questo repo non è verificato.
- Due chat: i 2 commit del robot fanno rifiutare più spesso i push delle chat, con unioni anche sulla prima riga di `REGOLE.md`.
- Il giorno dopo: un «KIT DIVERSO» (stesso numero, contenuto diverso) non lo ripara nessuno, perché `installa` col numero uguale dice «a posto».
- Repo pubblico: le parole di Mario in `proposte/approvate/` finiscono in pubblico. Prima del commit serve il filtro dei dati privati.
