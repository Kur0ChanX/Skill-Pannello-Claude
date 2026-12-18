# R2 · Controlli e impostazioni (C19, 19/12/2026 00:50)

Analista R2, solo lettura. Kit letto dall'istantanea `kit-HEAD` (prima del commit di C19). Prove su una COPIA (banco) con origin, HOME e TMPDIR finti: `/tmp/claude-0/s/221577547265/scratchpad/R2/` (`script/banco.py`, `script/prevolo.py`, `banco-*.json`). Registro: copia di `02fc46b3-….jsonl` (18/12 12:41 → 23:41 UTC = 13:41 → 00:41 ora italiana, 78 fine turno, 553 chiamate al modello). Ore del registro in UTC (in Italia +1). Guida: `code.claude.com/docs/en/hooks.md`, scaricata il 19/12 00:45 (`R2/web/hooks.md`). Claude Code installato: 2.1.353.

## I 10 punti (ordine: valore su costo)

| # | Cosa | Prova | Rimedio più semplice | Verde/rossa | Costo · rischio |
|---|---|---|---|---|---|
| 1 | **F1, causa trovata**: il ponte fa passare il titolo da rN a rN+1, `titolo-giallo` conta solo le righe con lo STESSO rN. Dopo ogni riassunto le domande aperte «spariscono» e l'hook fa togliere il ❓ | stesse 7 righe: «Casa del Kit r4 ❓2» → giusto; «r5 ❓2» → «togli ❓» (prova 1) | contare anche le righe della stessa chat con r(N-1) (dal contatore `.claude/riassunti/<catena>.json`), oppure il ponte riscrive rN nelle righe aperte | verde | 1 · 1 |
| 2 | **11 controlli che negano falliscono aperti e muti** (`2>/dev/null \|\| true`): se si rompono, l'azione passa e nessuno lo sa | `aiutanti.py` con un errore di sintassi: uscita 0, niente testo, aiutante generico permesso (prova 2) | sui controlli che negano: via `\|\| true`, `"onFailure": "block"` (c'è dalla 2.1.295, come già `guardia`); oppure un piccolo lanciatore che scrive i guasti in `.git/hook-guasti.log` e li conta all'avvio | verde | 1-2 · 2 |
| 3 | **F9 confermato e rifatto**: con un file non salvato l'avvio scrive «ramo X non allineato a X» e NON stampa Aspetta Mario, promesse, messaggi | banco: una riga in README → la frase uguale al registro delle 23:48 (prova 3) | dividere i due casi: «non salvato» ≠ «non allineato»; le liste si stampano se HEAD = origin | verde | 1 · 1 |
| 4 | **I1 pre-volo si può fare, ma solo a mano**: nessun evento controlla il testo prima che Mario lo legga (`MessageDisplay` cambia solo lo schermo del terminale, non blocca) | prototipo `prevolo.py`: 6 controlli di fine turno sulla bozza in 0,4 s; prende la domanda senza «📌» (prova 4) | strumento `tools/prevolo.py` (sessione finta, nessuna memoria vera toccata); lo Stop resta la rete | verde | 1-2 · 1 |
| 5 | **`notifiche-lette` è il blocco più caro** e l'informazione c'è prima della fine del turno | `registro.py blocchi`: 5 fine turno su 15 respinti, ~2,43 $ dopo i blocchi (stima del programma) | stessa funzione anche in PostToolUse: «notifica in coda: leggila prima del messaggio» | verde | 1 · 1 |
| 6 | **F7 (E40) si può chiudere per costruzione**: `numero-scheda.py` nei file del lavoro conta solo «📮 B<n>» | copia con le righe B34x tolte da DA-FARE e «📮» tolto nei lavori: risponde **B36** con B340-B347 scritti (prova 5) | nei lavori contare ogni «B<n>» (la regex `NUMERO` c'è già) | verde | 1 · 1 |
| 7 | **F19: 2 delle 5 cose del ponte le può fare il programma** (`registro.py porta`, contatore delle versioni) | `registro.py misura` su 13 MB: 0,44 s (il ponte dice «decine di MB, non lo lancio»); ponte: 8,7k-13,6k caratteri a riassunto | lanciarli nel ponte (o hook `async`), lasciare in chat solo l'esito | verde | 1 · 1 |
| 8 | **F3 confermato a metà**: lo Stop di `da-solo` guarda già `background_tasks`; è il testo a inizio turno che dice sempre «metti la sveglia» | `da-solo.py` righe 233-250 (nessun controllo degli aiutanti aperti); 18 righe così nel registro (6.404 car.) | in `su_prompt`: con `aperti` non vuoto «aiutanti in volo: niente sveglia» | verde | 1 · 1 |
| 9 | **F17 confermato**: il codice distingue già «messaggi» da «lavoro», il testo no | `ponte-riassunto.py` 592-604: una sola frase «lavoro o messaggi … prima un commit, poi il merge» | due frasi: solo messaggi → copia del file dei messaggi; lavoro → elenco dei file, «guarda prima di unire» | verde | 1 · 1 |
| 10 | **F2 confermato**: `piano.py` nega il push, lo Stop della piattaforma (e `consegne-push` sui suoi 4 file) lo chiede | registro: push negato 16:39 e 16:40, blocco della piattaforma 19:37 (UTC); `piano.py` 445-484; `/root/.claude/stop-hook-git-check.sh` 169 e 212 | il testo del diniego dice «commit sì; a fine turno scrivi "NON è su GitHub perché…"»; la vera soluzione è nel piano (R4) | rossa (regola del piano) | 2 · 2 |

## Mappa: evento → controlli → cosa fermano → quanto mettono in chat

Fonte: `.claude/settings.json` (62 comandi, 40 file in `.claude/hooks/`, 601.672 byte, 11.543 righe). Le prove sul banco sono in `R2/banco-*.json`. Secondo la guida, gli hook dello stesso evento **girano in parallelo** («its matching hooks run in parallel», `hooks.md`). Quindi l'ordine in settings non conta e due Stop che bloccano costano un giro solo.

| Evento | Controlli | Possono fermare? | In chat (registro, 11 h) | Tempo |
|---|---|---|---|---|
| UserPromptSubmit | handoff-check, scorta msg, fermo-fable, piano inizio, titolo-giallo inizio, spreco-token, da-solo, kit-sentinella | no (solo contesto) | 28 volte su 49 messaggi, 8.568 car.; `da-solo` da solo 6.404 (75 %) | banco: muro 0,23 s |
| SessionStart resume/startup | avvio-check, kit-check, fermo-fable, spreco-token, riquadro | no | 3 riavvii: 2,2k-4,8k car.; ogni volta 1.398 car. di kit-check (tetti CLAUDE/REGOLE + CHIAVE 404) | banco 1,0 s |
| PreCompact + SessionStart compact | ponte prima; handoff-check, ponte dopo, dopo2 | no | 4 riassunti: 9.146 · 8.716 · 13.558 · 10.274 car. | banco 1,7 s + 1,4 s |
| PostModelSwitch | fermo-fable cambio | no (l'evento esiste, guida) | 0 | 35 ms |
| Stop | 16 del kit + 1 della piattaforma; 11 possono bloccare (uscita 2) | sì | 15 fine turno respinti su 78 (19 %), 7.203 car. di motivi | muro mediana 268 ms, max 399 (registro) |
| PreToolUse | 19 comandi; 14 possono negare | sì | 10 strumenti negati (`registro.py blocchi`) | 22-126 ms a gruppo |
| PostToolUse | 12 comandi | no (contesto, `updatedToolOutput`) | 38 volte, 7.467 car. | 31-115 ms a gruppo |

- **Tempo**: non è un problema. È lo stesso esito di C6-02 e C9-02, e torna anche oggi. Per ogni Bash partono 7 hook prima e 7 dopo, circa 0,1 s per lato.
- **Token fissi a ogni turno**: nessuno. Tutti i testi escono solo a condizione. Il più frequente è la riga di `da-solo` a ogni messaggio (~356 car.) mentre il modo è acceso.
- **Costo vero: i giri dopo un blocco di Stop.** Nelle chiamate al modello dopo i 15 blocchi ho contato 20,7 M token letti, cioè il 17 % dei 118,8 M di tutta la chat. È un tetto massimo: in quei giri c'è anche lavoro vero. Media: 1,38 M a blocco.
- Chi ha bloccato: notifiche-lette 5, titolo-giallo 5, promesse 3, piattaforma 3, domande-chiare 2. In 2 turni hanno bloccato insieme domande-chiare e titolo-giallo (16:16, 22:58). `registro.py blocchi` dà gli stessi numeri.

## Prove (comandi ripetibili)

1. **F1**: `cd R2/banco/.claude/hooks`, poi `segno_domande()` di `titolo-giallo.py` con le righe di `righe_aspetta()`.
   - Uscita: `r4 ❓2 -> ''` e `r5 ❓2 -> '… Casa del Kit r5 · piano del kit'`.
   - Le righe vere di DA-FARE dicono «Casa del Kit r4» (righe 24-25), il titolo dice r5.
   - Il ponte chiede «Rinominala adesso … r6 … Le righe nuove con r6» (`ponte-riassunto.py` 427-431). Le righe vecchie restano r4.
   - La prova `test-titolo-giallo.py` 203-207 vuole proprio questo («r3 conta solo r3»). Quindi è un conflitto di disegno, non un errore di battitura.
   - Nel registro: 22 titoli in 11 ore. Il ❓ è stato tolto alle 16:42, 25 minuti dopo il passaggio r3→r4 delle 16:17.
2. **Errori ingoiati**: copia di `aiutanti.py` con `def (` in fondo, lanciata col comando esatto di settings: `rc=0`, nessun testo; la copia sana nega.
   - Comandi con `2>/dev/null || true`: 42 su 62.
   - Di questi, 11 sono PreToolUse che negano: workflow-motore, aiutanti, chiave-ambiente, artifact-salva, regole-prove ×2, numeri-doppi, kit-push, piano prima, file-nuovi, file-vecchi.
   - `test-hook-mancante.py` vuole proprio «un hook che manca non blocca mai» (C6 16-1). Va bene per Stop. Per chi nega è il contrario della sicurezza.
   - Guida: «A policy hook with a wrong path or a crashing script then lets everything through», poi `onFailure: "block"`.
3. **F9**: banco con un commit, una riga in README, `avvio-check.py` con `source: resume`.
   - Esce «ATTENZIONE: modifiche non salvate…» e «LISTE NON STAMPATE (E330): ramo claude/kit-ramo-definitivo non allineato a claude/kit-ramo-definitivo».
   - Causa: `avvio-check.py` 1171, `if avvisi[0].startswith("ATTENZIONE") or …`. Qualunque ATTENZIONE spegne le liste.
   - «origin/<ramo> mancava»: non riprodotto. Il repo vivo ha `+refs/heads/*` e non è una copia corta. Resta ipotesi.
4. **Pre-volo**: `python3 -I R2/script/prevolo.py R2/banco R2/reg.jsonl < bozza1.txt` (bozza1 = una domanda senza «📌» né scelte) → ROSSO domande-chiare, ROSSO titolo-giallo, 0,42 s.
   - `foto-chieste` rosso anche lui, ma è colpa del banco: tutti i file stanno in un mio commit.
   - Guida su MessageDisplay: «display-only … Claude never sees the replacement». In caso di errore «The original text is displayed».
   - Se vale anche nell'app del telefono: non risulta.
5. **E40**: copia di `numero-scheda.py` + DA-FARE senza le righe B34x + lavori con «B34x» senza «📮» → `B36`. Causa: `NEI_LAVORI` richiede «📮 » o «--».
6. **Ponte**: banco, `ponte-riassunto.py dopo` e `dopo2` → 2.606 + 4.229 car.
   - La coda dei file del lavoro è `read()[-(1800 // n):]`, cioè solo la fine (riga 733). F6 è confermato: una riga in testa non arriva mai.
   - I6 è utile. Il trucco di oggi («PROSSIMO PASSO» in fondo) tiene solo se sta sotto ~900 car. con due file.

## Gli altri fatti e idee

- **F4**: confermato. Gli Stop partono dopo il messaggio e nessun evento li può anticipare (vedi prova 4).
- **F5**: in parte. `ora-futura.py` guarda solo le ore NEL FUTURO oltre 5 minuti e solo dopo un commit. Un'ora passata sbagliata non la vede nessuno. E4 non ha un controllo fra gli hook (la difesa è nella mod `sforzo`). Rimedio alla radice: I2.
- **F8**: nessun hook impone la scheda (grep «📮/scheda» negli Stop: 0). Il conflitto è solo nel testo: va a R1.
- **F10**: confermato. Ogni avvio porta 1.398 car. (CHIAVE 404 + «CLAUDE.md ~1004 su 1000» + «REGOLE ~7190 su 7160»). Sono avvisi ripetuti che nessuno segue. Rimedio verde: una volta al giorno, o niente finché la fonte è pubblica.
- **F11**: confermato. Le soglie sono 3 aiutanti (6 con Fable) e non leggono le parole di Mario (`spreco-token.py` 48-49 e 334). Meglio misurare quanti caratteri di rapporto rientrano in chat: è quello il costo (F11, I8).
- **F14**: `avvio-check.py` pesa 69.845 byte. La versione divisa di RVC non l'ho vista: non risulta.
- **F15**: confermato. DA-FARE ha 14 voci: 12 sopra 360 car., 3 sopra 400, la più lunga 795 (`misura()` di `file-snelli.py`).
- **F17, F19**: vedi punti 9 e 7.
- **F12, F13, F16, F18**: non sono hook, fuori dal mio angolo.
- **I3 (arbitro)**: i conflitti trovati sono 5 coppie, ognuna con una causa piccola e diversa: numero rN, regola del piano, testo della scorta, testo di da-solo, soglia degli aiutanti. Una coppia tocca un hook che non è nostro (piattaforma), e quello una tabella non la legge. Proposta più semplice: una «prova dei conflitti» che fa girare le coppie sullo stesso caso. È un'ipotesi da pesare (costo 2).
- **I5**: i dati ci sono già: `stop_hook_summary` (indice, durata, motivo) e `tools/registro.py blocchi`. Il kit che impara può partire da lì senza un lettore nuovo.
- **I9**: utile solo per il caso «riga fuori dal confronto» (prova 3). Il fetch per nome `avvio-check` lo fa già (righe 158-166).

## Cosa si può togliere o sistemare (piccolo)

- **Due hook senza `timeout`**: Stop `handoff-check` e PreToolUse `foto-check` (su ogni Read). Il valore di serie è 600 s (guida). Basta mettere 10.
- **Avviso superato e ancora vivo**: «MESSAGGI DOPO L'HANDOFF: 40 dal 13/12 … leggili TUTTI». C9 lo ha segnato il 14/12 (C9-1-4, «superata»), ma il registro lo mostra ancora il 18/12 alle 13:49.
- **`artifact-salva.py`**: guarda lo strumento `Artifact`. Qui le pagine sono `mcp__claude-artifacts__*`, negate in settings. Nel registro ci sono 0 chiamate: in questo ambiente non scatta mai. Da verificare negli altri ambienti prima di toglierlo.
- **Commenti che dicono il falso**:
  - `handoff-check.py` 11 dice autoCompactWindow «600000», ma settings ha 395000.
  - `kit-check.py` 7 dice REGOLE «~6.475», ma l'avviso usa 7160.
- **Hook di Bash che guardano solo `git push`**: `numeri-doppi`, `kit-push`, `piano prima` partono su ognuno dei 368 Bash. Il campo `if` (R5) li farebbe partire solo sul push. Il guadagno è piccolo (il tempo non è un problema): solo pulizia.

## Dubbi aperti

- Se `sessionTitle` (UserPromptSubmit) cambia il titolo che Mario vede nell'app non l'ho provato. L'interruttore `titolo_auto.verde` è acceso, ma nel registro non ho trovato una prova che sia servito.
- I 20,7 M token dopo i blocchi sono un tetto: non ho separato il lavoro vero dalla sola correzione.
- `foto-chieste` rosso sul banco: penso sia colpa del banco (un mio commit), ma non l'ho dimostrato.
