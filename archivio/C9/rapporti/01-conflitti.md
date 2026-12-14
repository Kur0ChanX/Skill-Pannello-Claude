# C9 · tema 1 · Conflitti e buchi fra le regole del kit

Studio del 14/12 (analista, Opus). Nessun file del progetto è stato toccato. Ho letto REGOLE.md, CLAUDE.md, PREFERENZE-CHAT.txt, le 12 skill, i 2 aiutanti, settings.json (permessi e 58 agganci degli hook), i testi che gli hook mandano alla chat e docs/ERRORI.md.
Prima ho letto i rapporti C6 05, 17, 21, il controllo e la tabella F2. Qui c'è solo ciò che è nuovo, oppure ciò che ha fatti nuovi (sono segnati «fatto nuovo»).

**Come rifare le misure.** Script in `/tmp/claude-0/s/232122482971/scratchpad/c9/t1/`:
- `rimandi.py <repo>`: percorsi e skill citati che non esistono.
- `m1.py [dal]`: ultimi messaggi, «Aspettano te», DOMANDE, prove+commit.
- `m2.py`: cosa separa la prova dal commit.
- `reg.py`: lettore del registro.

Registro: `65300bd8-….jsonl`, 11.888 righe, dal 12/12 08:36 al 14/12 08:09 UTC. Gli orari sotto sono UTC (in Italia +1).

**In una riga.** Il conflitto che costa di più è uno solo. Nove hook di fine turno dicono «NON riscrivere, Mario l'ha già letto», mentre REGOLE dice «l'app nasconde il testo fra gli strumenti». Risultato: dopo il blocco di un hook, la risposta resta nascosta (3 volte su 4 anche dopo la correzione dei titoli del 13/12). Poi vengono tre difese vecchie che oggi sbagliano senza dirlo:
- il controllo 📮 è spento, ma la pagina funziona dal 13/12;
- all'avvio l'hook chiede di rileggere 32 messaggi «dopo l'handoff», ma il passaggio di consegne non si fa più;
- nessuno ferma una prova messa in fila al commit con «| grep».

## Trovate

### C9-1-1 · contraddizione · «Mario l'ha già letto» contro «l'app lo nasconde»
- **PROVA.**
  - `REGOLE.md:21` dice: «SEMPRE nell'ultimo messaggio del turno (l'app nasconde il testo fra gli strumenti)». Nella stessa riga e in `domande/SKILL.md:11`: «mai la domanda o il messaggio interi di nuovo».
  - Nove hook di Stop scrivono «NON riscrivere il messaggio»; tre di loro aggiungono «Mario l'ha già letto»:
    - `titolo-giallo.py:23, 297, 309, 328`
    - `domande-chiare.py:331`
    - `promesse.py:260`
    - `foto-chieste.py:359, 365`
    - `cancello-fatto.py:229`
    - `consegne-push.py:126`
    - `nastro-check.py:112`
    - `handoff-check.py:385`
  - Il titolo-giallo chiede poi `set_session_title`, cioè uno strumento: la risposta lunga finisce fra gli strumenti.
  - **Fatto nuovo:** misura sulle risposte nascoste (ultimo testo sotto 150 caratteri, prima un testo sopra 800, con un blocco di Stop nel turno):

    | Periodo | Turni | Risposte nascoste | Turni con un blocco di Stop |
    |---|---|---|---|
    | fino al 13/12 08:05 | 43 | 13 | 19 |
    | 08:05-15:26 | 19 | 2 | 4 |
    | dopo `titolo_auto` (15:26) | 16 | 3 | 4 |

    I 3 casi dopo la correzione: 13/12 18:56 (hook 8, titolo), 20:41 (hook 10, promessa), 14/12 07:01 (hook 8). La voce 4 del RESOCONTO C6 è ancora aperta.
- **Causa.** Due premesse opposte su cosa vede Mario, scritte in due posti. La regola di Mario (11/11, «non dare risposte uguali una dietro l'altra») parla di ciò che LUI vede. Se il primo testo è nascosto, riscriverlo non è un doppione.
- **Rimedio.**
  1. Un 🔎 controllo per Mario: una foto di un turno con un blocco, per vedere se il testo lungo si vede davvero (non è mai stato provato: lo dice anche il controllo C6).
  2. Se è nascosto, in tutti e 9 gli hook la frase fissa diventa: «Se dopo questo avviso usi uno strumento, il messaggio di prima resta nascosto: dopo lo strumento riscrivilo intero, Mario ne vede uno solo.»
  3. In `REGOLE.md:21`: «Il resto una volta sola **in ciò che Mario vede**».
  4. Prova: `test-titolo-giallo.py` deve trovare la frase nuova nel testo dell'avviso.
- **Valore 5 · costo 2 · rischio 2** (più token di uscita, ~1-3k per ogni blocco; oggi 4 blocchi al giorno).

### C9-1-2 · contraddizione + difesa cieca · prova e commit nello stesso comando
- **PROVA.**
  - Una parte dice «comando a parte»:
    - `ERRORI.md:12` (RVC E20): «Mai `prove … | grep … && git commit`: prima l'esito, poi il commit a parte»;
    - `pr/SKILL.md:44`: «commit e push in un comando a parte»;
    - `guardia.py:229-230`: nega «prove e commit nello stesso comando (E20)».
  - L'altra dice il contrario: `ERRORI.md:48` (E16, 13/12): «prove e commit SEMPRE con «&&»».
  - La guardia guarda solo `npm test`, `vitest`, `playwright` (`guardia.py:51-52`). Le prove di questo progetto (`tools/test-*.py`, `claude plugin test`) non le riconosce: in due giorni non ha mai fermato niente.
  - Registro: 33 comandi con prova e commit insieme, così divisi: 17 con `&&`, 7 con `;`, 1 andando a capo, 8 con «| grep/tail».
  - 5 dei casi con la barra sono DOPO la riga E16. Esempio, riga 9067 (13/12 19:11): `tsc … | tail -3; echo …` e poi `(claude plugin test sforzo | grep -E " pass$| fail$") && git add … && git commit … && git push`. È proprio il caso di RVC E20: grep esce con 0 anche se stampa la riga «N fail». Lì c'era anche il push (E310).
- **Causa.** E16 ha corretto un errore (il «;») contraddicendo E20. Il controllo era tarato su un altro progetto (RVC, con npm).
- **Rimedio.**
  1. Una regola sola in `ERRORI.md`. E16 e RVC E20 diventano: «Prova e commit: o in due comandi (leggo l'esito, poi commit), o nello stesso solo con `set -o pipefail` e `&&`; mai `|` né `;` fra la prova e il commit.»
  2. Via la frase di `pr:44`.
  3. In `guardia.py`, PROVE conosce anche `python3 -I tools/test-` e `claude plugin test`. Nega solo se fra la prova e `git commit`/`git push` c'è una barra senza `pipefail`, oppure un `;`.
  4. Casi in `test-guardia.py`: la riga 9067 → nega; `python3 -I tools/test-x.py && git commit` → passa.
- **Valore 4 · costo 2 · rischio 2** (la guardia nega di più: prima la prova coi 33 comandi veri).

### C9-1-3 · superata dai fatti · la pagina «Da fare» funziona, la difesa E7 la crede rotta
- **PROVA.**
  - `ArtifactData` nel registro: il 12/12 alle 08:38-08:39, 2 errori («no such artifact… or no access»). Dal 13/12 07:40 al 18:56, 11 scritture riuscite (B6-B11, `mod-claude--B11`).
  - Però `.claude/progetto.json` dice ancora `"pagina_da_fare": "altro account"`. Con quella chiave il controllo 📮 di `foto-chieste.py` tace (nota 4 di `docs/per-il-kit/LEGGIMI.md`).
  - `ERRORI.md:39` (E7) dice ancora «domande in chat e in «0. Aspetta Mario»».
  - In `DA-FARE.md` §0 c'è una riga senza 📮: «12/12 · 🟡 Principale r4 · 👉 C4…». Oggi nessuno la vede.
- **Causa.** La difesa ha un interruttore, ma non una data né un controllo che lo rimetta a posto.
- **Rimedio.**
  1. Togliere la chiave (oppure metterla a `true`). Riga E7 in ERRORI-STORIA.
  2. Al primo turno ci si aspetta un blocco sulla riga C4: farle la sua scheda.
  3. Difesa: `foto-chieste.py` con la chiave accesa dice una volta al giorno «pagina segnata come irraggiungibile: è ancora vero?» se nel registro c'è un `ArtifactData` riuscito.
- **Valore 4 · costo 1 · rischio 1.**

### C9-1-4 · superata · l'avvio conta «messaggi dopo l'handoff» da consegne che non si fanno più
- **PROVA.**
  - `avvio-check.py:745-778` (`messaggi_dopo_handoff`) prende come punto di partenza l'ultimo commit di `docs/PASSAGGIO-CONSEGNE.md`, fermo al 13/12 00:40. Dopo B9 (niente consegne di routine) il numero cresce solo:
    - 13/12 06:50 → 4
    - 07:17 → 10
    - 12:21 e 15:05 → «32 dal 2026-12-13 01:40 … leggili TUTTI prima di lavorare»
  - La fase «consegne superate» (C575 E2, `avvio-check.py:736`) nel registro non ha mai scritto niente.
  - `REGOLE.md:65` e `consegne/SKILL.md:36` dicono all'avvio «leggo diario e consegne». Il file dice ancora «Cosa preme a Mario adesso: … migliorie Sforzo», che è vecchio di un giorno.
- **Causa.** B9 ha cambiato la regola, non il punto di partenza dell'hook.
- **Rimedio.**
  1. (Codice, decido io.) Col metodo «riassunto», il punto di partenza è il più nuovo fra le consegne e l'ultimo riassunto (`~/.claude/registri-chat/<id>/riassunti.jsonl`, ora di fine), più l'ultimo messaggio già letto in questa sessione. Prova in `test-avvio-check.py`: consegne vecchie e riassunto di 1 ora fa → conta solo i messaggi dopo il riassunto.
  2. (🔒, domanda a Mario.) `REGOLE.md:65` diventa «leggo il diario e, se più nuove dell'ultimo riassunto, le consegne».
- **Valore 4 · costo 2 · rischio 2.**

### C9-1-5 · contraddizione · unire su `main`: «col sì di Mario» o «da solo»?
- **PROVA.**
  - `CLAUDE.md:14`: «pubblicare una mod = unirla su `main`, solo col sì di Mario».
  - Dicono invece di unire da soli:
    - `REGOLE.md:72` (🔒): «Verde → unisco da solo e lo dico»;
    - `pr/SKILL.md:28`: «unisco io, da sola, sempre»;
    - `unione-pr/SKILL.md:9`: «Unisco da sola, senza chiedere».
  - CLAUDE.md «nei dettagli vince» (`REGOLE.md:3`), ma le due skill lo contraddicono parola per parola. Nessuna difesa: `guardia.py` su `merge_pull_request` guarda solo `commit_message` e «[skip ci]».
  - Qui unire vuol dire pubblicare a tutti: il pannello si aggiorna da solo da `main` (`CLAUDE.md:15`). Finora la pratica segue CLAUDE.md (pannello 0.11.1 «NON pubblicata… col sì di Mario», C6 14/12 10:1x).
- **Causa.** Le skill del kit sono scritte per le app (giro verde = pubblico). Questo progetto è un negozio.
- **Rimedio.**
  - Voce `"unione_main": "chiedi"` in `.claude/progetto.json`.
  - Con quella voce, `guardia.py` risponde `permissionDecision: "ask"` su `merge_pull_request` verso `main`: il sì lo dà Mario nel riquadro dei permessi della piattaforma, senza parole da interpretare.
  - Ipotesi da provare: che quel riquadro arrivi a Mario anche nel cloud e sul telefono. Se non arriva: `deny` con «chiedi a Mario».
  - Una riga in CLAUDE.md: «qui “unisco da sola” delle skill `pr` e `unione-pr` non vale».
- **Valore 4 · costo 2 · rischio 2.**

### C9-1-6 · contraddizione · «guardo l'ambiente a ogni avvio» con lo strumento vietato
- **PROVA.**
  - `REGOLE.md:47`: «a ogni avvio e prima di salvarne una guardo l'ambiente». `chiave-ambiente.py:19` chiede `get_environment`.
  - `settings.json` › `deny` contiene `mcp__claude-code-remote__get_environment` e `list_environments`.
  - Registro: 0 chiamate a `get_environment` in 2 giorni. Nessuna «⚠️ ATTENZIONE» su un ambiente condiviso: le 6 ATTENZIONE con «ambiente» parlano tutte della guardia mancante.
  - In più `ERRORI.md:17` (RVC E29) dice «Segreti… vanno nelle impostazioni dell'ambiente», contro `REGOLE.md:47` «mai variabili d'ambiente».
- **Causa.** I permessi del kit sono stati stretti dopo la regola.
- **Rimedio (non 🔒, decido io).**
  - `REGOLE.md:47` diventa: «prima di salvarne una (hook `chiave-ambiente.py`): l'ambiente qui non si può leggere, quindi «⚠️ ATTENZIONE» a Mario».
  - Via «a ogni avvio».
  - Nel testo dell'hook: «`get_environment` è vietato dal kit: scrivi subito l'ATTENZIONE».
  - E29 → «chiavi: col modulo sicuro (`request_credential`)».
- **Valore 3 · costo 1 · rischio 1.**

### C9-1-7 · doppione + costo · `ERRORI.md`: la metà delle lezioni RVC ripete regole già caricate
- **PROVA.** Le 20 righe «RVC» pesano 2.349 caratteri, circa 1.119 token. Quindici hanno un doppione (05-7 ne aveva trovati 2; **13 sono nuovi**):

  | Lezione RVC | Doppione |
  |---|---|
  | E1 | `REGOLE:8` |
  | E7 | `REGOLE:35` |
  | E11 | `REGOLE:62` |
  | E19 | `unione-pr:29` |
  | E20 | `pr:44` (e C9-1-2) |
  | E21 | `domande:109` |
  | E24 | `REGOLE:69` |
  | E28 | `REGOLE:58` |
  | E30 | `REGOLE:41` |
  | E31 | `unione-pr:25` |
  | E37/E48/E49 | `foto:10-15` + `foto-check.py` |
  | E59 | `nuova-regola:30` e `:60` (tre copie) |
  | E60 | `cambio-account:35` |
  | E61 | `pr:44` |
  | E64 | `domande:33` |

  - Uno è in contraddizione (E29, vedi C9-1-6).
  - Fra le lezioni di questo progetto, 7 hanno già la difesa nel codice: E4, E5, E7, E9, E10, E18, E19.
  - Il file cresce senza un tetto: 6.787 caratteri il 13/12 (rapporto 05), oggi 7.799 (circa 3.714 token, +15% in un giorno). Si legge a ogni avvio (`avvio-check.py:1162`).
- **Causa.** `REGOLE.md:48` chiede «una riga in ERRORI.md e, se si può, un hook»: la riga resta anche quando l'hook c'è.
- **Rimedio.**
  - Regola: in ERRORI.md restano solo le lezioni difese a parole. Le lezioni con un doppione o con un hook o una prova vanno in ERRORI-STORIA.md, con il nome della difesa.
  - Oggi si tolgono 15 righe RVC più 7 di questo progetto: circa 3.900 caratteri, circa 1.850 token per avvio (stima).
  - Tetto in `kit-check.py` › `TETTI` (proposta: 3.000 token).
  - `REGOLE.md:48`: «…una riga in `docs/ERRORI.md` finché la difesa è solo a parole».
- **Valore 3 · costo 1 · rischio 1** (una lezione tolta per sbaglio: resta in STORIA e nella difesa).

### C9-1-8 · regola contro pratica · «il kit non lo cambio» e il tetto a margine zero
- **PROVA.**
  - `nuova-regola/SKILL.md:44`: «Progetto che non è la fonte: il kit non lo cambio».
  - Dal 11/12, invece: 21 commit su hook e skill del kit, `REGOLE.md` cambiato (`af57430`, B9), 11 patch in `docs/per-il-kit/`. Tutto col sì di Mario e con la nota per il kit: la pratica è buona, la regola è vecchia.
  - **Fatto nuovo sul tetto** (05-3): `REGOLE.md` è a 15.037 caratteri, cioè 7.160,48 token, che `kit-check.py:153` arrotonda a 7.160 = tetto. Un carattere in più fa scattare «ATTENZIONE kit» a ogni avvio. La riga B9 l'ha portato da 15.013 a 15.037.
  - `nuova-regola:35` dice ancora «~6.740».
  - `nuova-regola:23` cita `docs/PER-IL-KIT.md`, che non esiste (08-7).
- **Rimedio.**
  - `nuova-regola:44` diventa: «Progetto che non è la fonte: correggo qui solo con la prova verde, la patch in `docs/per-il-kit/` e la nota in `LEGGIMI.md`; al prossimo kit `estrai-kit.py` la segna «DA UNIRE».»
  - `:23` punta a `docs/per-il-kit/LEGGIMI.md`.
  - Prima di ogni riga nuova in REGOLE, i tagli A-F del rapporto 05 (−143 token).
- **Valore 3 · costo 1 · rischio 1.**

### C9-1-9 · rimandi rotti · aiutanti che non esistono e altri 4
- **PROVA.** `ls .claude/agents` dà solo `analista.md` e `cercatore.md`. Le skill invece citano:
  - `fotografo` (`foto:8`, `domande:90`);
  - `pensatore` (`fable-opus:41`);
  - `lettore-piano` (`fable-opus:47`);
  - `consulente-fable` (`fable-opus:82, 83`), l'unico senza strada di riserva.

  Ancora (`rimandi.py`):
  - `CLAUDE.md:4` `tools/fai-kit.py` e `:6` `.claude/rules/`, `GUIDA-*.md`: già in 05-4, **ancora lì un giorno dopo**, con CLAUDE.md a 973 token su 1.000;
  - `REGOLE.md:81` `docs/piani-finiti/`: la cartella non esiste;
  - `handoff-check.py:193-194` «come da CLAUDE.md»: il protocollo sta in REGOLE.md, e lì dice «niente consegne di routine»;
  - `consegne:8` `docs/MISURE-SOGLIA.md` e `docs/misure/prova-soglia.json`: non esistono, ma il testo dice «se c'è».
- **Rimedio.**
  - Gli aiutanti diventano `analista` (con `model: fable` dove serve Fable) o `cercatore`.
  - Prova `tools/test-rimandi.py` (la stessa di 08-7): legge regole, skill e testi degli hook. Ogni `docs/…`, `tools/…`, `.claude/…` e ogni nome di aiutante deve esistere, salvo una lista «del kit, altri progetti».
- **Valore 3 · costo 1 · rischio 1.**

### C9-1-10 · costo · regole per le app in un progetto senza app
- **PROVA.** Quanto si carica sempre:
  - REGOLE 7.160 token;
  - CLAUDE 973;
  - Preferenze 1.193;
  - descrizioni delle skill 2.077 caratteri, circa 989 token. Sono **tutte e 12** dal 13/12 16:35 (C6 voce 7); prima 11 erano solo nome.
  - Totale: circa 10.300 token, più ERRORI 3.714 all'avvio.

  Non servono in Mod Claude (mod, non app con persone e accessi):
  - `REGOLE:28, 29, 43` («App indipendenti», «Nessuno resta fuori», «Allineamenti»): 956 caratteri, circa 455 token;
  - le descrizioni di `foto`, `nuova-funzione`, `pr`, `unione-pr`, `minuti-github`: circa 866 caratteri, circa 410 token.

  Il kit ha già i «moduli» per progetto (`ERRORI.md:30`: `moduli/app-con-prove.md`).
- **Causa.** REGOLE è uguale in tutti i progetti.
- **Rimedio (al kit).**
  - Le 3 righe vanno nel modulo «app», caricato solo dai progetti con un'app.
  - Le 5 skill restano fuori dall'elenco nei progetti senza app (`skillOverrides`: quale valore la toglie del tutto va verificato sulla guida; Context7 era senza quota).
  - Il guadagno in soldi è piccolo (05-2: centesimi). Quello vero è avere meno ordini sbagliati per il progetto, come C9-1-5.
- **Valore 2 · costo 2 · rischio 2.**

### C9-1-11 · senza difesa e non seguite · «Fable sì o no» e «Aspettano te in ogni messaggio»
- **PROVA.**
  - `REGOLE.md:12`, «all'avvio e a ogni lavoro nuovo dico se serve Fable o no, col perché»: una frase su Fable che serve o non serve compare in 9 turni su 78 (in qualunque testo del turno). Mario ha scritto 33 messaggi oltre 60 caratteri. È una stima: non so quali erano lavori nuovi. Nessun hook la guarda.
  - `REGOLE.md:51`, «⚠️ Aspettano te in ogni messaggio»: è nell'ultimo messaggio in 52 turni su 78 (67%), con la §0 mai vuota. Nessun hook la chiede (`domande-chiare.py` la salta e basta).
- **Rimedio.** Niente hook di Stop: un blocco in più nasconde la risposta (C9-1-1).
  - `REGOLE:12` diventa «lavoro grande o vago: dico se serve Fable (→ `nuova-funzione` «Motore giusto»)».
  - `REGOLE:51` diventa «in ogni messaggio che chiude un lavoro o fa una domanda».
  - Non 🔒: le cambio io e lo dico.
- **Valore 2 · costo 1 · rischio 1.**

### C9-1-12 · contraddizione piccola · il silenzio-assenso c'è già, e REGOLE non lo sa
- **PROVA.**
  - `domande/SKILL.md:66`: «dopo 7 giorni senza risposta… vale il consiglio; le 🛑 aspettano sempre Mario» (Mario 04/12).
  - Contro: `REGOLE.md:36` «solo Mario sceglie», `PREFERENZE:11` «mai scegli tu per me», `domande:37`.
  - **Fatto nuovo per 17-7** (bocciata perché «va contro solo Mario sceglie»): il consenso di Mario c'è già, con 7 giorni.
- **Rimedio.** `REGOLE.md:36` diventa «solo Mario sceglie (o il silenzio-assenso della pagina dopo 7 giorni, mai sulle 🛑)». Tocca le sue scelte: va chiesto a Mario in una riga.
- **Valore 2 · costo 1 · rischio 2.**

### C9-1-13 · superata · ordini delle consegne che con la Compattazione non scattano più
- **PROVA.**
  - `consegne/SKILL.md:32` dice di fare PRIMA le consegne se ci si ferma ad aspettare Mario oltre 180k, o prima di una sveglia da 60 minuti oltre 250k.
  - In `handoff-check.py` quei rami (righe 358 e 378) si raggiungono solo se c'è la rete delle consegne: col metodo «riassunto» l'hook esce prima (riga 316: `if SENZA and not RETE: … sys.exit(0)`). Il testo della skill invece li ordina sempre.
  - I titoli in uso sono «Principale r11» (177 titoli nel registro), ma `REGOLE.md:66` e `CLAUDE.md:5` dicono `<numero>` con l'esempio «Principale 12». La forma «r<N>» sta solo in `consegne:22`.
- **Rimedio (🔒, una sola domanda a Mario con C9-1-4).**
  - `consegne:32` comincia con «Solo col metodo consegne o con la rete:».
  - `REGOLE:66`: `<numero>` diventa `<numero o rN>`.
- **Valore 2 · costo 1 · rischio 1.**

## Cercato e non trovato (con la misura)
- **«Turni brevi ogni 20 minuti» contro «vai avanti da solo»:** la ripresa «sleep 60» chiesta da `turno-breve.py` non compare mai («ripresa automatica»: 0 su 127 turni). Oggi non si scontrano.
- **«Una domanda alla volta»:** 0 messaggi finali con più di una «DOMANDA B<n>» su 78. Gli avvisi degli hook chiedono più cose, ma a Claude, non a Mario.
- **Hook senza una regola che li nomini** (`file-vecchi`, `file-snelli`, `controlla-js`, `artifact-salva`, `lingua-check`, `cancello-fatto`, `uscite-corte`, `notifiche-lette`): il loro testo spiega da solo cosa fare. Non è un difetto.
- **C458 «MOTORE E IMPEGNO» contro la mod Sforzo** (01-4): già corretto (`spreco-token.py:656`, `if not mod_sforzo()`).
- **«Italiano anche nel ragionamento»** (`PREFERENZE:4`): solo 15 ragionamenti su 843 sono leggibili, tutti in italiano. Non si può giudicare.

## Ordine consigliato
1. C9-1-1: prima il 🔎 a Mario sulla foto, poi la frase nei 9 hook. È il conflitto che gli nasconde le risposte.
2. C9-1-3: una chiave in `progetto.json`. Il valore è alto, il costo minimo.
3. C9-1-2: una regola sola per prova e commit, e la guardia che vede le prove di questo progetto.
4. C9-1-5: «ask» sull'unione verso `main` (prima prova dal vivo).
5. C9-1-4: il punto di partenza dell'avvio (codice). La riga 🔒 va nella domanda unica con C9-1-13.
6. C9-1-6, C9-1-9, C9-1-7, C9-1-8: testi e una prova dei rimandi. Non 🔒, li faccio io e li dico.
7. C9-1-11, C9-1-12 (riga a Mario), C9-1-10 (al kit).

Sono tutti file del kit: ogni cambio va con la sua patch in `docs/per-il-kit/` e la nota in LEGGIMI.

## Cosa NON ho verificato
- Che l'app nasconda davvero il testo fra gli strumenti: C9-1-1 dipende da questo (serve la foto di Mario).
- Che `permissionDecision: "ask"` mostri il riquadro a Mario nel cloud e sul telefono (C9-1-5).
- Quale valore di `skillOverrides` toglie una skill del tutto (C9-1-10). Context7 era senza quota; la ricerca sul web non l'ho fatta.
- Se un lavoro era «nuovo» in C9-1-11: le cifre sono stime su regex.
- Le prove (`tools/test-*.py`) non le ho lanciate: è solo studio. Quindi nessun rimedio è provato.
- Le altre chat e gli altri progetti. Tutte le misure vengono da questa sola chat (12-14/12).
