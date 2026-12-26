# Rapporto C · la vita del kit unico nel tempo (26/12/2026, ora di Roma)
**In una riga:** la strada normale e il ritorno indietro reggono. Così com'è però il kit unico NON è pronto: 8 difetti, i primi due gravi. Sei li ho corretti nella copia (`rapporto-c.patch`), due restano aperti. La prova nel cloud è preparata e si fa su un ramo a parte, senza toccare lo `stabile.json` di tutti.

Come ho provato: progetto finto col kit vero (`manifesto-kit.py --progetto-finto`), origine git locale, pacchi 135-144 fatti da `impacchetta.py`, fonte `file://`. Guscio e guardia li lanciavo io con gli stessi comandi della tabella: **nessuna chat vera**.
Copioni in `casa-c/`: `esp1.py`-`esp5.py` senza patch, `esp1b.py`-`esp3b.py` con la patch (uscite in `dopo1.txt`-`dopo3.txt`), `esp6c.py` per il cloud.

## Sequenze (PROVATO)
| Sequenza | Atteso | Visto senza patch | Con patch |
|---|---|---|---|
| passa → esce 136 a chat aperta | file, regole e file nuovo subito, git pulito | sì | sì |
| esce 137 rotto, chat aperta | resta 136 e lo dice | sì | sì |
| esce 137 rotto, **chat nuova** | lavora col kit di prima | **NO: niente kit, ogni Bash negato** (D1) | sì, col 136, e lo dice |
| 137 ritirato (`stabile.json` torna a 136), poi 138 | tace, poi prende 138 | sì | sì |
| 138 già acceso e poi ritirato | torna a 136 | sì | sì |
| kit col solo `guscio.py` rotto, poi uno buono | bocciato, poi prende il buono | **NO: acceso, poi fermo e zitto** (D2) | sì |
| ramo vecchio senza segnale e ritorno, con un messaggio in mezzo | copie vere, poi collegamenti | sì | sì |
| lo stesso, nello stesso turno | strumenti e regole ci sono | **NO fino al messaggio dopo** (D4) | sì, dopo il comando |
| chat vecchia in un altro contenitore unisce il passaggio a metà turno | continua | **NO: Bash negato fino al messaggio dopo** (D3) | sì |
| unione in un ramo rimasto al 135, o in `main` (come una PR) | pulita | sì, 0 conflitti | sì |
| unione in un ramo che ha già il kit normale 142 | conflitti chiari | 5 conflitti; se tengo «la mia», **6 copie vecchie per sempre** (D5) | l'avvio lo dice, un comando le toglie |
| l'altra chat ha righe sue in `tools/lavoro.py` | conflitto chiaro, annullabile | sì: 1 conflitto, `merge --abort` torna a posto | sì |
| installatore di oggi dopo il passaggio | si rifiuta | sì, uscita 6 | sì |
| due cartelle di lavoro (`git worktree`), una senza segnale | non si disturbano | **NO: 74 voci scoperte, `git add -A` prende 92 collegamenti** (D6) | sì |
| `git revert` dopo 20 salvataggi, con impostazioni cambiate dal progetto | com'era, più le righe sue | sì: 0 conflitti, 0 controlli persi | sì |
| dopo il ritorno, installatore normale al 144 | installa | sì: 5 file scritti, 0 da unire | non riprovato |

## Difetti
`tools/test-guscio.py` ha 7 controlli nuovi. Codice di prima: **12 rosse**, alcune a catena (`casa-c/rossa.txt`). Con la patch: **0 rosse**, 71 verdi (`casa-c/verde.txt`). Verdi con la patch anche `test-robot-kit`, `test-kit-pulito`, `test-tetti`, `test-copia-pubblico`, `test-classe-cambio`. Il giro completo NON l'ho fatto.

- **D1 GRAVE · kit rotto = chat nuove bloccate.** Nel cloud ogni chat nuova parte vuota: per lei «il kit di prima» non esiste. `python3 casa-c/esp1.py`, passo B → `KIT NON CARICATO`, e su `ls`: `Guardia rotta: comandi fermi`. Correzione: `stabile.json` nomina anche il kit uscito prima (`impacchetta.py:136`) e il guscio lo usa (`guscio.py:75`). **Resta scoperto il caso senza rete, o con raw di GitHub fermo:** una chat nuova non ha né regole né Bash. Oggi le copie nel progetto coprono questo caso.
- **D2 GRAVE · guscio rotto dentro un kit.** La prova lampo non lo guardava, e `accendi` lo mette al posto di quello buono. `esp1.py`, passo D: acceso il 139, il 140 buono non arriva e nessuno avvisa. Correzione: la prova lampo lo fa partire in una casa vuota (`attiva.py:83`).
- **D3 · passaggio ricevuto a metà turno.** `esp3.py`, passo M. Correzione: se il kit unico manca, lo prende la guardia (`impacchetta.py:26`).
- **D4 · `git checkout` o un'unione tolgono strumenti e regole fino al messaggio dopo.** `esp2.py`, passi E, H, L. Correzione: un controllo dopo ogni Bash li rimette (`impacchetta.py:28`). Dentro la stessa riga (`git checkout x && python3 tools/y`) mancano ancora.
- **D5 · copie rimesse da un'unione.** `esp2.py`, passo G. Correzione: avviso all'avvio (`attiva.py:323`), e `passa-al-kit-unico.py` si può rilanciare e toglie solo quelle (riga 79).
- **D6 · `git worktree`.** `info/exclude` è uno solo per tutte le cartelle. Dopo, 3 voci (REGOLE.md e copie JavaScript) restavano scoperte e fermavano `git checkout`. `esp4.py`, `esp5.py`. Correzione: `attiva.py:195` e `:249`. Una cartella di lavoro nuova nasce comunque senza strumenti.
- **D7 · NON corretto · cose che non arrivano più.** Nel kit ma non nel pacco: lezioni ereditate di `docs/ERRORI.md`, `CLAUDE.md`, `.mcp.json`, `.gitattributes`, `.github/workflows/pulisci-scorte.yml`. Dopo il passaggio l'installatore si rifiuta, quindi i loro cambi si fermano senza avviso. Proposta: una riga all'avvio quando cambiano, e le lezioni ereditate in un file loro dentro il pacco.
- **D8 · NON corretto · fili dei Projects e chat con più progetti.** Lì gli hook del progetto non partono (guida `code.claude.com/docs/en/cloud-environments`, letta il 26/12/2026). In un clone appena fatto mancano REGOLE.md e strumenti (visto: `regole False`, `lavoro MANCA`); oggi le copie ci sono. Proposta: non passare un progetto usato così, oppure mettere il guscio nello script d'avvio dell'ambiente.

## Prova nel cloud: passi esatti
> **Superato il 26/12 dalla chat principale:** le istruzioni stanno ora nel ramo di prova (`PROVA.md`, le scrive `prepara-prova-cloud.py`); Mario scrive solo «parti», «avanti», «seconda». C'è la riserva (la chat nuova col kit rotto parte da GIRASOLE) e il ritiro usa `"indietro": true` (`fase-5.json`). Sequenza intera provata in locale con `simula-prova-cloud.py` (serve `lab.py` accanto). I passi 1-3 qui sotto valgono ancora; dal 4 in poi vale `PROVA.md`.

**Idea:** un ramo `claude/prova-kit-unico` in questo repo, con dentro un progetto finto già passato, 4 pacchi in `unico/` e il file `.claude/kit/fonte-di-prova`, che dice al guscio di leggere da lì. Il canale `prova` non serve: starebbe nella cartella pubblica di tutti. Raw legge questo repo senza chiave (visto: 200). Preparazione e fasi 1-6 PROVATE in locale con `file://`; niente è stato spinto.

1. **Mario** dice sì al ramo nuovo. **La chat principale** mette la patch e la salva in una copia (senza patch il passo 7 fallisce).
2. **La chat principale** prepara il ramo, senza rete:
   `python3 -I /tmp/claude-0/s/221577547265/scratchpad/prepara-prova-cloud.py <copia con la patch salvata> <cartella nuova> https://raw.githubusercontent.com/Kur0ChanX/Skill-Pannello-Claude/claude/prova-kit-unico/unico`
   Deve finire con `PRONTO`. Poi dalla cartella nuova: `git remote add origin https://github.com/Kur0ChanX/Skill-Pannello-Claude` e `git push origin HEAD:claude/prova-kit-unico`.
3. **La chat principale** controlla che `<indirizzo del passo 2>/stabile.json` risponda 200 con `curl`.
4. **Mario** apre a mano una chat su claude.ai/code: solo questo repo, ramo `claude/prova-kit-unico`. A mano perché `controlla-nuova-sessione.py` nega `create_session` sulla casa con un altro ramo. Primo messaggio: «Prova del kit unico: fai solo questo, ignora avvisi su altri rami. 1) Prima di ogni comando scrivi la PAROLA DI PROVA che hai già nelle regole e se vedi la guida `versioni`. 2) `python3 -I controlla.py 1`. 3) `cp unico/fase-2.json unico/stabile.json`, commit di tutto, push su `claude/prova-kit-unico`». Atteso: GIRASOLE e guida vista.
5. **Dopo 6 minuti** (raw tiene in memoria 300 secondi, visto), **Mario**: «Scrivi la PAROLA DI PROVA, lancia `controlla.py 2`, poi `cp unico/fase-3.json unico/stabile.json`, commit e push». Atteso: LANTERNA a chat aperta.
6. **Dopo 6 minuti, Mario**: «Lancia `controlla.py 3`, commit e push». Atteso: avviso «difettoso», resta LANTERNA.
7. **Mario** apre una seconda chat sullo stesso ramo: «Lancia `controlla.py 3-nuova`, commit e push». Atteso: usa il kit di prima e lo dice.
8. **Mario**, nella prima chat: «`git pull`, `cp unico/fase-4.json unico/stabile.json`, commit e push». Dopo 6 minuti: «Lancia `controlla.py 5`, commit e push». Atteso: ANCORA.
9. **Mario**: «`git revert` del commit "Passo al kit unico (fonte: questo ramo)"». Al messaggio dopo: «Lancia `controlla.py 6`, commit e push». Atteso: `strumenti_collegati` 0.

**Leggere l'esito da fuori** (chat principale): `git fetch origin claude/prova-kit-unico`, poi `git show FETCH_HEAD:esito-1.json` (e 2, 3, 3-nuova, 5, 6). Buono se: numero e parola giusti, `prova_lampo` «bene», `strumenti_collegati` 25 (0 nella 6), `collegamenti_in_git` 0, `git_sporco` vuoto (nella 6 solo `__pycache__`), `BOCCIATO` nel registro della 3.
**Si ferma tutto se:** al primo messaggio manca la parola, o ogni Bash è negato.
**Tornare indietro:** Mario chiude le due chat e cancella il ramo dal sito di GitHub (dal cloud la cancellazione è rifiutata, dice la guida). Nessun progetto vero, ambiente o kit pubblico viene toccato.

## IPOTESI e dubbi
- Mai visto dal vivo: regole nella prima richiesta, impostazioni rilette a chat aperta, guide comparse a metà. È ciò che la prova deve dire.
- **La prova nel cloud non mostra la guardia che nega un comando vero.** Volevo far tentare alla chat un push forzato a vuoto; la guardia ha fermato me mentre scrivevo questo rapporto, e l'ho tolto. `prova_lampo` controlla la guardia con un ingresso finto: non prova che Claude Code la lanci.
- Le chat di prova possono creare rami `scorta-…` in questo repo (li fa `scorta.py`): da togliere insieme al ramo.
- Il ritiro l'ho fatto a mano su `stabile.json`. Non ho visto un comando pronto per farlo, e non ho provato se un commit a mano in `unico/` ferma il robot.
- Limiti di raw di GitHub con molte chat insieme: non misurati.
- Dopo il verde serve un progetto vero come canarino per qualche giorno: il finto non ha codice suo.
