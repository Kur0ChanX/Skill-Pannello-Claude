# 41 · Inventario per «le 5 idee che mancano» (21/12/2026, sola lettura)

Fatto in fretta su richiesta della chat principale. Limiti: ricerche per parole, non letture intere. Le parti non fatte sono in fondo.

## Parte A · Cosa c'è già
1. Controllo unico prima del messaggio finale: C'È ma a mano, solo sul testo. `tools/prevolo.py:1-21` (4 controlli «dentro»: lingua-check, domande-chiare, titolo-giallo, promesse; gli altri «fuori»), `tools/domanda.py:1-10` (forma della domanda).
   - Hook Stop di `.claude/settings.json` in ordine: 1 scorta.py (copia su GitHub, non ferma) · 2 cancello-fatto.py (fatto senza prova dopo cambio codice) · 3 lingua-check.py (messaggio finale in inglese) · 4 notifiche-lette.py (notifiche in coda non lette) · 5 giri-fermi.py (giro GitHub in coda o mai partito) · 6 domande-chiare.py (domanda senza contesto, scelte, scheda) · 7 titolo-giallo.py (titolo non giallo o senza segno domande) · 8 nastro-check.py (unione PR senza nastro e notifica) · 9 promesse.py (promessa senza voce 👁) · 10 foto-chieste.py (foto in archivio mai chieste) · 11 turno-breve.py (non ferma, azzera il tempo) · 12 spreco-token.py fine (non ferma, anomalie) · 13 riquadro-sessioni.py (non ferma) · 14 da-solo.py stop (modo «da solo» senza sveglia) · 15 kit-aggiorna.py --lavora (async, non ferma).
   - Hook che scrivono file tracciati: nessuno nel turno normale. scorta.py scrive solo .git/ e un ramo a parte con indice finto (scorta.py:865-903); spreco-token scrive in .git/consumo (spreco-token.py:339-346). Eccezioni: `piano.py pronto` (solo a comando) scrive la riga «Sigillo» nel file del lavoro (piano.py:360-371); `kit-aggiorna.py --lavora` allo Stop, se c'è un kit nuovo, scrive i file del kit e fa un commit locale (kit-aggiorna.py:9-10); soglia-riassunto.py scrive `.claude/settings.local.json` (tracciato, soglia-riassunto.py:64-74). `pagella` del registro scrive docs/misure/pagella-storia.jsonl (l'ho rimessa com'era).
   - Hook Stop NON del kit: `/root/.claude/stop-hook-git-check.sh` (registrato in launcher-settings.json:38). «There are uncommitted changes» (riga 187) scatta se i file TRACCIATI hanno modifiche non salvate (`git diff`) o se c'è roba in staging. I file non tracciati hanno un altro messaggio («untracked files», riga 194); i commit non mandati un altro ancora (righe 332-334).
2. Prove del comportamento del modello: IN PARTE. `tools/registro.py pagella/blocchi` e `gemello-token.py` misurano il registro vero (fermate, costi, rifacimenti: cosa ha fatto il modello sotto gli hook), non risposte a domande. `docs/misure/quiz-L4.md:3` (quiz di memoria dopo riassunto, 10 quiz, 8→10, risposte del modello); `tools/quiz-riassunto.py` citato in ponte-riassunto.py:406 NON esiste. Le `tools/test-*.py` provano il codice degli hook. «plugin eval»: solo piano (C10:193), non fatto.
3. Prova a freddo come utente nuovo: NON C'È. «Lettura a freddo» esiste solo per i piani (`.claude/skills/fable-opus/SKILL.md:47`, aiutante `lettore-piano`). `tools/allineamenti.mjs` misura la grafica nel browser (non un utente nuovo). Playwright è citato solo come prova da lanciare (cancello-fatto.py:29).
4. Bozza visiva prima del codice: NON C'È. Foto per approvazione a lavoro fatto (`.claude/skills/foto/SKILL.md`, REGOLE.md:70-71); `artifact-salva.py` controlla le pagine Artifact che salvano dati.
5. Conto dei soldi per tipo di lavoro: C'È. `tools/registro.py:1-20` (misura, blocchi, bolletta, porta, pagella), `docs/misure/riti.json`. Categorie nei dati: `archivio/consumo/*.json` chiavi account, sessione, giorno, turni, peso, uscita, contesto_max, anomalie, remota, aiutanti, strumenti, motori, bilancia, grezzi, costo, costo_fredde, memoria_scaduta, ricreati, fredde, blocchi, esempi_blocchi. Pagella: per controllo (fermate, $ del rifare), aiutanti per motore. Una categoria «app contro kit» c'è solo come classe dei file (DOC in registro.py:~340, FOTO_B): NON verificata come tabella.
6. Precedenti e gusti di Mario: IN PARTE. `archivio/messaggi-mario/2026-12.md` (288 messaggi), `docs/STORIA-REGOLE.md`, `docs/PREFERENZE-CLAUDE.md:10`, `tools/cerca-regola.py:1-8` (cerca regole e lavori aperti), `tools/cerca-chat.py`. Un registro delle decisioni cercabile per tema: non trovato.
7. Far imparare Mario: IN PARTE. Regola «termine tecnico in grassetto con significato» (`docs/kit-progetto/REGOLE.md:16`); Preferenze:10 «vuole imparare». Glossario, lezioni, quaderno: non trovati.
8. Piano B senza Claude: IN PARTE. `README.md` (2 righe sui plugin), `docs/CHI-FA-COSA.md`, scorta su GitHub (scorta.py), skill `cambio-account`. Manuale per un programmatore o «architettura in una pagina»: non trovato. «Senza Claude» in REGOLE.md:27 e nuova-funzione:17 vale per voci dell'app gestibili da chi la gestisce, non per il kit.
9. Guardia degli errori veri degli utenti: NON C'È nel kit. Sentry citato solo come caso passato (`.claude/skills/pr/SKILL.md:55`) e come connettore a zero chiamate (C8:100); regola di avviso in nuova-funzione:17 (tetti e segnalazione a chi gestisce).
10. Revisore indipendente prima di pubblicare: IN PARTE. Agente `analista` (.claude/agents/analista.md:3: revisione, verifica avversaria), `consulente-fable` (fable-opus:82-83, nuova-funzione:19: max 2 volte), `lettore-piano` (solo piani), «secondo sguardo» dopo il commit (cancello-fatto.py:48), giro completo verde prima di unire (pr). Non c'è un revisore fisso prima di ogni pubblicazione.

## Parte B · Idee già scritte (stato: fatta / in coda / scartata)
Fonti C19 = docs/lavori-in-corso/C19-revisione-kit-completo.md.
- I1 prevolo · fatta (T4 S3, diario 19/12 13:02) · C19:59
- I2 strumento unico diario/punto/firma · fatta (`tools/lavoro.py`, 19/12 12:50) · C19:60
- I3 arbitro unico · sostituita da «stato unico»; 5 coppie con cause piccole · R2:76, R4:31 · non fatta come arbitro
- I4 scala delle difese (errore tornato 2 volte sale di gradino) · fatta 19/12 13:56 (skill nuova-regola) · C19:62
- I5 kit che impara, pagella settimanale · primo gradino fatto (`registro.py pagella`, avviso settimanale); resto del giro (diagnosi, proposta, ritorno indietro) in coda · C14:15-21, C19:63
- I6 ponte con righe «DOPO OGNI RIASSUNTO» · stato non trovato (R1 punto 9)
- I7 regole a strati · in coda (proposta R1:37; L8-c rimanda a C19)
- I8 aiutanti: rapporto su file, una sola verifica avversaria · fatta (gruppo 5, regola in chat-parallela:45)
- I9 fetch per nome all'avvio · scartata: già fatto in avvio-check.py:158-166 (R2:78)
- Gruppo 1 difetti (D1 da-solo, D2 fermate, D3 titolo, D4 numeri doppi, D5 conflitti scorta) · fatti 19/12; D5 di K4 in coda per Mario
- Gruppo 2 testi: 19 cambi, 13 applicati (T3, 19/12 12:32); 6 col sì di Mario in coda (`archivio/C19/T3/con-si.patch`)
- Gruppo 3 strumenti: titolo.py, domanda.py, prevolo.py, lavoro.py, pacco.py · fatti
- Check generale come comando del kit · in coda (C19, punto esatto)
- Impostazioni R2 punti 2 e 5 (fallire chiuso, timeout) · in coda; `onFailure: block` già presente in settings.json:213,279
- C14 giro chiuso 7 passi (misura, diagnosi, proposta, prova, applicazione, controllo, resoconto) · in coda (C14:15-35)
- C14 «cosa cambia da solo» tabella piccole/grandi · decisa (B33=1) · C14:21-30
- C16 avviso scheda mancante, riproposta in fondo, `riproponi.py`, titolo giallo con ❓N · fatti 20/12 (C16:38-50)
- C16 trappole 4-7 · patch pronte, aspettano il sì (`proposte/in-attesa/2026-12-21-...`)
- C16 studio di Fable sui «buchi» (messaggi di passaggio, cose chiuse a voce, altro account) · in coda (C16:22-27)
- C16 chiamata a voce salvata come messaggio · patch pronta, in attesa (C16 diario 21/12 09:20)
- C8 riassunto da fermo (mod Sforzo 0.9.0) · fatta il 13/12 (C8:29); la mod è in rimozione da altro aiutante
- C8 uscite lunghe accorciate · `uscite-corte.py` esiste (solo set_session_title); caso Bash: non trovato
- C8 Artifact da 17k sempre caricato · stato non trovato
- C8 soglia riassunto 300k · confermata (C8:~120)
- C8 L8-a negare 8 strumenti mai usati (~5k token) · in coda, serve il sì (C8:~118)
- C8 L8-b doppione riassunto/ponte (~1-1,5k) · in coda, col sì
- C8 L8-d spegnere Sentry dal sito (~1k) · in coda, solo Mario
- C11 «pubblica da solo» senza domande · in coda, non iniziato (C11:5)
- C12 revisione preferenze riga per riga · fatta (v47 del 21/12; C12:28-43)
- C12 4 difese dello studio esterno · 2 già coperte, 2 da chiedere (dati di prova; account giusto prima di pubblicare) · C12:43
- R5 funzioni di Claude Code che il kit rifà a mano (sessionTitle, async, `if`, updatedInput, rules con paths, campi delle skill, InstructionsLoaded) · proposte; `async` usato (settings.json:199), `.claude/rules/` non esiste, `if` non usato
- R4b lettura a freddo del piano C17 · fatta; 4 punti applicati (R7, gruppo 6), 19 testi vecchi chiusi
- Cosa NON fare (C19:123): controlli che capiscono i testi, una regola per ogni errore, sei verifiche avversarie

## Parte C · Misure
a. Registro `02fc46b3…` (18/12 12:41 → 21/12 19:53 UTC: ci sono solo 4 giorni, non 7; giorni in ora italiana).

| giorno | messaggi di Mario | turni da sveglia | fermi Stop |
|---|---|---|---|
| 18/12 | 18 | 3 | 17 |
| 19/12 | 10 | 22 | 13 |
| 20/12 | 23 | 34 | 21 |
| 21/12 | 11 | 35 | 66 |

Definizioni: messaggi di Mario = righe utente con origine «human», senza i testi di continuazione del riassunto e i comandi locali. Sveglie = notifiche «scheduled trigger» arrivate come nuovo turno (il testo «da solo: riprendi» non compare come messaggio utente, solo dentro la notifica letta con ReadNotifications: conto approssimato). Fermi = righe «Stop hook feedback»: 117 in tutto (111 «[command hook N]», 6 senza).
Fermi per tipo (prime 40 lettere, totale 4 giorni): «There are uncommitted changes» 19 · «Segno delle domande nel titolo» 24 (19+5) · «Promessa a Mario senza voce 👁» 15 · «Il turno finisce con una domanda o un pa…» 7 · «Cose rimaste indietro (C16…)» 6 · «Domanda a Mario poco chiara» 4 · «GIRI FERMI» 4 · «Scheda della pagina mancante» 3 · «Modo da solo acceso … manca la sveglia» 5 · «Domanda ripetuta» 3 · altri 2 o meno.
Dopo «uncommitted changes» (19): in 14 casi un comando Bash con `git commit` segue. Messaggi di commit per le prime 4 parole (quasi tutti a 1 sola volta): «C17: K3 fatto, presi» · «Casa del Kit r7:» · «C17: E55, ogni foto» · «C17: diff G3 di» · «C16: trappola 7, prove» · «C17: richiesta E744 da» · «Misure dei riti Co-Authored-By:» · 2 non leggibili (comando con Python/heredoc). Nessuna parola ripetuta: i messaggi sono tutti diversi. Dato fragile: il testo del commit è preso con una regex.

b. Spesa per sessione e giorno (chiave `costo`, in $; unità non scritta nel file: la chiamo usd perché `pagella` usa la stessa tabella dei prezzi):
| giorno | sessione 02fc46 (account 108763) | sessione 65300b (account cba507) |
|---|---|---|
| 15/12 | | 151,33 |
| 16/12 | | 35,46 |
| 17/12 | | 1,45 |
| 18/12 | 38,36 | 3,19 |
| 19/12 | 97,99 | 1,92 |
| 20/12 | 125,39 | 2,03 |
| 21/12 | 81,25 (giorno non finito) | |
Pagella W52 (14→21/12): 167 fermate (+43 sulla settimana prima); $ del rifare 34,63 (+10,40); aiutanti 78 chiamate-lavoro, 240,61 $ (fable 139,16, opus 89,31, sonnet 9,41).

c. Domande: B nuove per giorno (git, `docs/domande/`): 20/12 → 1, 21/12 → 12; prima: nessuna (la cartella è nata il 20/12). Righe aperte in «## 0. Aspetta Mario»: 4, età 5, 6, 6, 7 giorni (data presa dal primo gg/mm della riga; potrebbe non essere la data di nascita). Promesse 👁 in DA-FARE.md: 18 righe; età minima 0, mediana 3, massima 9 giorni (stesso metodo). Nessun conteggio su DA-FARE-FATTE.md.

d. Lamentele di Mario (messaggi, `archivio/messaggi-mario/2026-12.md`; `2026-11.md` non c'è; 288 messaggi; una parola può cadere in messaggi lunghi, quindi i numeri sono messaggi che contengono la parola):
- ripetizioni 10: 21/12 «mi ripeti le domande e si creano conflitti. Attenzione.» · 21/12 «spesso su una risposta che mi dai me lo scrivi 2 o 3 volte. Correggi questa cosa.»
- domande perse 10: 21/12 «così almeno non si perdono domande. Ti fermi quando vedi una domanda importante.» · 21/12 «se non rispondo alle domande e vado avanti, lui non le tralascia, me le ripropone»
- costi 59 (parola «token» molto frequente, rumore alto): 21/12 «hai il 5% di token, almeno li finiamo, però non lasciare…»
- chat ferma o lenta 21 (può includere testi non suoi incollati): 21/12 «Gli ho detto continua da solo e si è fermato perché un lavoro serviva a Fable e non ha pubblicato»
- non capisco 11: 21/12 «non capisco il senso del serbatoio. Ecco, dimmi in che cosa potrebbe aiutarmi, ecco, tangibile.»
- rifare 10: 21/12 «mi ha detto, sì ho sbagliato, andiamo avanti, cioè senza pensare a qual è stata la causa»
- titoli e ordine delle chat 5: 20/12 «cosa conta il punto di domanda col numero nel titolo di ogni chat»
Avviso: il file può contenere anche testi incollati da Mario (rapporti di altre chat), quindi le citazioni non sono tutte sue parole originali.

e. Pagella (copia di `python3 -I tools/registro.py pagella`):
```
Pagella · settimana 2026-W52 · ultimi 7 giorni: 2026-12-14T19:51 → 2026-12-21T19:51 (UTC) · registro 81.5 MB
controllo · fermate (settimana prima) · $ rifare · rumore = riscritto quasi uguale
strumento negato:Bash · 26 ▲ (4) · 1.92 $ · —
fine turno nastro-check.py · 25 nuovo · 5.73 $ · rumore 0.0 %
fine turno piattaforma · 21 ▲ (4) · 5.65 $ · rumore 0.0 %
fine turno giri-fermi.py · 17 nuovo · 7.48 $ · rumore 11.8 %
fine turno titolo-giallo.py · 16 ▲ (8) · 2.25 $ · rumore 0.0 % · altri 12 controlli: 62 fermate
errori tornati: 4 · E11 ×1 · E33 ×1 · E36 ×1 · E42 ×1
aiutanti: 78 · 240.61 $ · fable 638 chiamate 139.16 $ · opus 1338 chiamate 89.31 $ · sonnet 361 chiamate 9.41 $ · claude-opus-4-8 11 chiamate 2.70 $ · haiku 6 chiamate 0.02 $
rispetto a 2026-W51: fermate 167 ▲ (43) · rumore 1.7 % ▲ (0.0) · $ rifare 34.63 ▲ (10.40) · errori tornati 4 ▼ (7) · $ aiutanti 240.61 ▲ (203.54)
storia: docs/misure/pagella-storia.jsonl · riga nuova
```

## NON FATTO
- Conto dei commit «prima 4 parole» solido (regex fragile); turni da sveglia con il testo esatto «da solo: riprendi» (non compare come messaggio utente).
- Lettura di `docs/DA-FARE-FATTE.md` per le B nuove per giorno; età vere delle righe (solo prima data trovata).
- Stato di I6, uscite lunghe del Bash e Artifact differito (C8).
- Categoria «app contro kit contro rifatto» nei dati: non verificata.
