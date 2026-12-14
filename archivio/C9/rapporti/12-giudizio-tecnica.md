# C9 · 12 · Giudizio TECNICA E GUASTI (giudice 3 di 3)

14/12/2026, aiutante. Ho solo letto, misurato e fatto girare prove su copie. Nessun file del progetto toccato (`git status` pulito; HEAD del progetto ora `4f59c63`, le prove girano sulla copia a `87f339c`). Nessun hook lanciato senza entrata.
Copie e uscite: `/tmp/claude-0/s/232122482971/scratchpad/c9/giudici/tec/` (`esiti.txt` e `log-*.txt` delle prove; `repo/` è la copia del progetto).

## Tabella (in testa)

| Proposta | Verdetto | Prova principale | Classe e prezzo | Prio |
|-|-|-|-|-|
| 11 confine (riassunto a fine turno da 250k) | REGGE SE | 8/8 verde, ma è solo una funzione di 6 righe; `$.command.run('compact')` (mod:516) mai partito dal vivo | ⚖️ tocca la mod in prova; regge solo dopo 1 prova dal vivo | 2 |
| 11 skill «in tasca» | REGGE SE | 77/77 verde; si SCONTRA con la patch A (1 pezzo su 4 rifiutato) | ⚖️ mod in prova; da fare con A in UNA versione; non si somma con 09-P6 | 2 |
| 11 suggerimenti grigi spenti | REGGE | la chiave `promptSuggestionEnabled` c'è nella CLI 2.1.346 (cercata nel programma) | ✅ lato tecnico; il risparmio resta un'ipotesi | 1 |
| 11 raffica | REGGE | 8/8 verde; 0,03 s su un registro vero da 36 MB | ⚖️ piccolo: ~22 avvisi al giorno, guadagno ≤0,6 $ | 3 |
| 13 P1 «da solo» resta acceso | REGGE SE | si accende per sbaglio con «si aggiorna da solo?» e «perché il test non continua?» (provato) | ⚖️ più turni; da correggere prima | 2 |
| 13 P2 blocco falso → prova | REGGE SE | verde (0/8 falsi, 5/6 utili, 17/17 frasi ufficiali) | ✅ dopo 3 correzioni (sotto) | 1 |
| 13 P3 🔎 misurabili chiusi da Claude | REGGE SE | verde, ma 3 difetti provati: una riga sparisce, l'anno è fisso al 2026, un registro tronco lo fa crollare | ✅ dopo le correzioni | 2 |
| 13 P4 sveglie mie non fermano | REGGE | 4 blocchi su 4 tolti; se cambia il formato torna a bloccare (sbaglia dalla parte sicura) | ✅ | 1 |
| 10 A `agent.spawn` nella mod | REGGE SE | 79/79 verde; stessi soldi di B, che è già fatto | ⚖️ solo dopo la pubblicazione della mod; aggiunge poco | 3 |
| 09 P2 analista senza CLAUDE.md | REGGE | `omitClaudeMd` va bene, ma la patch 04 ha già chiuso gli ordini opposti | ⚖️ resta solo il risparmio (~1 $ in 5 ore) | 3 |
| 09 P4 `skillListingMaxDescChars: 400` | REGGE SE | 12 skill di sistema sono già «name-only» (settings) | ⚖️ taglia le righe «SKIP» di claude-api e docx | 3 |
| 09 P6 skill grandi a pezzi | REGGE SE | va aggiornata la prova delle intestazioni e i rimandi a sezione | ⚖️; vale per i 7 progetti, anche senza mod | 2 |
| 14 workflow su `main` (pulizia e archivio) | REGGE SE | il file non è mai partito: alla prima notte cancella rami per davvero | ⚖️ serve il sì di Mario per `main`; prima un giro «prova a secco» | 2 |
| 14 cercatore → analista per il web | REGGE | tocca solo il testo di `aiutanti.py` e la sua prova | ⚖️ costo | 2 |
| 14 «irreversibili» in REGOLE:35 | REGGE | REGOLE 14.975 caratteri = 7.131 token su 7.160; +16 caratteri ≈ +8 token | ⚖️ piccolo | 3 |
| Nuova: unire la propria scorta dopo il riassunto | REGGE SE | il riferimento locale della scorta c'è già (`scorta.py:822`); il `dopo` ha 30 s | ✅ se è solo un avviso, senza rete e senza merge dentro l'hook | 1 |

## Cose già fatte: regressioni?
- **Prove: 57 su 57 verdi** (tutte le `tools/test-*.py` tranne allineamenti, entrata vuota, 180 s massimo ciascuna). In tutto 285 s, la più lunga `test-avvio-check` (85 s). Ho riletto i 10 registri con parole come «fallito»: sono nomi di casi di prova, gli esiti dicono «ERRORI: 0», «VERDE», «233 riusciti, 0 falliti».
- **`core.quotepath=off`: regressione PROVATA, rara.** Ho creato in una cartella di prova un file con un nome non UTF-8 (`\xe9-latin1.txt`). `git status` con `text=True`:
  - con quotepath acceso → funziona;
  - con quotepath spento → `UnicodeDecodeError`.
  - Nei 9 hook l'errore finisce in `except` e il comando git sembra «fallito». Così `file-nuovi`, `cancello-fatto` e `file-vecchi` tacciono, e `lavoro_della_scorta` (`scorta.py:251`) può vedere «niente» dove c'è un file.
  - Succede solo con nomi da zip di Windows o da vecchi sistemi. Rimedio: `errors='surrogateescape'` (o `'replace'`) nelle 9 chiamate.
- **`per-il-kit.py`: funziona**, ma con 2 difetti:
  - Oggi la patch ha 66 file (copia: `repo/docs/per-il-kit/TUTTO-dal-kit-76.patch`).
  - (1) Spedisce `tools/gemello-token.py` ma NON la sua prova `tools/test-gemello-token.py`, lasciata fuori perché LEGGIMI non la cita.
  - (2) `git apply` è tutto o niente: in un progetto dove anche un solo file del kit è stato ritoccato (es. `settings.json`), salta tutta la patch. Nel testo per la chat del kit: `git apply --3way`.
- **`workflow-motore.py`:** 21 prove verdi. Se va oltre i 10 s o si rompe, il Workflow passa: è voluto ed è giusto per un controllo di costo.
- **`ora-futura` «16:2x»:** verde. Piccolo buco: «16:2X» con la X maiuscola non lo vede (provato).
- **Patch 01-08 e regola Aiutanti:** `test-kit-check` e `test-aiutanti` verdi; REGOLE sotto il tetto (margine 29 token).

## Hook che vanno oltre il tempo o falliscono
Fonte: code.claude.com/docs/en/hooks («Timeouts») e la pagina degli hook dell'Agent SDK, lette il 14/12/2026 con Parallel Search.
- **Guardia: buco vero, c'era già prima.** Un hook PreToolUse che va oltre il suo tempo NON blocca: lo strumento parte.
  - La riserva `|| echo deny` (settings.json:274) scatta solo se Python si rompe, non per il tempo scaduto: in quel caso Claude Code ferma tutto il comando.
  - Quindi una guardia lenta (oltre 20 s, ad esempio a contenitore pieno) lascia passare tutto.
  - Rimedio: `"onFailure": "block"` sulla riga della guardia. C'è dalla 2.1.295; qui c'è la 2.1.346. Prezzo: con una guardia lenta, Bash si ferma.
- **Ponte `prima` (PreCompact, 30 s) cresce.** Durata misurata nel diario dei riassunti (`~/.claude/registri-chat/<chat>/riassunti.jsonl`):
  - 335 ms il 12/12, 4.704 ms il 14/12, con un registro da 36 MB;
  - se un giorno va oltre i 30 s, il riassunto parte senza le ISTRUZIONI del ponte, in silenzio;
  - margine di oggi: circa 6 volte. Causa della crescita non provata (ipotesi: `prepara`).
- **Hook nuovi proposti, cosa fanno se scadono:**
  - P1 (Stop): il turno finisce normale, è sicuro (0,44 s su 36 MB).
  - P4: come oggi.
  - raffica (PostToolUse): il risultato resta.
  - P3 e P2 SCRIVONO file con `open(...,'w')`: se vengono fermati a metà, `DA-FARE.md` resta troncato. Serve scrivere su un file temporaneo e poi `os.replace`.

## Difetti trovati nei prototipi (provati)
- **P1:** `ACCENDI` scatta anche sulle domande:
  - «il pannello si aggiorna da solo?» e «perché il test non continua?» accendono 4 ore di modo «da solo»;
  - poi, a fine risposta, l'hook fa ripartire il lavoro dopo una semplice domanda di Mario;
  - «basta un comando?» e «il blocco Stop è falso» lo spengono (questo è il lato sicuro);
  - «fermati alle 25» diventa l'01:00 del giorno dopo.
  - La memoria `.git/autonomia.json` non ha l'id della sessione: due chat nello stesso contenitore si accendono a vicenda.
  - Correzioni: frase-comando a inizio messaggio, mai con «?», memoria per sessione.
  - Rischio non provato (C9-1-1): il resoconto resta nascosto in mezzo agli strumenti dopo ogni ripartenza. Serve una foto.
- **P3** (`autoverifica.py`), tutti provati in `giudici/tec/p3x/`:
  - un `DA-FARE.md` senza la sezione «## 1.» perde la riga chiusa: tolta, e mai scritta in «0b»;
  - `anno=2026` è fisso: dal 1/1/2027 (fra 18 giorni) ogni «dal gg/mm» punta all'anno sbagliato;
  - una riga tronca in fondo al registro (la chat sta scrivendo) dà `JSONDecodeError` e il programma si ferma.
- **P2:**
  - L'etichetta «falso» la mette Claude da solo. Se diventa subito una prova, il banco IMPONE all'hook di non bloccare più quel caso, e un blocco giusto, segnato male, sparisce per sempre. Correzione: i casi entrano come «da vedere» e diventano prova solo col sì di un giudice o di Mario.
  - I casi copiano nel repo i messaggi finali di Claude. In RVC e Jona Ordini possono esserci nomi di ospiti o clienti (REGOLE: «nomi coperti»), e questo repo è PUBBLICO (`gh api`: `"private": false`). Vanno coperti prima del commit.
  - Il percorso dell'hook è scritto per intero (`/home/user/Skill-Pannello-Claude/...`).
- **suggerimenti.py `--metti`:**
  - cambia i permessi del file da 644 a 600;
  - rifiuta un `{}` valido come «illeggibile»;
  - riscrive il JSON con un altro formato.
  - Per il kit basta la chiave in `settings.json` con `tools/unisci-json.py`: lo script non serve.
- **raffica:** il testo dell'avviso usa il prezzo di lettura di Opus (0,20 $/M) anche se la chat gira su un altro motore. Lo stato `~/.claude/raffica/` cresce, un file per sessione, e non si pulisce mai.
- **confine:**
  - `rete=300_000` è fisso, ma il motore ha dato anche 345.000 (commento in `handoff-check.py` C3). Va letto da `autocompact_state.threshold`.
  - Il controllo «niente in sottofondo» c'è solo per gli aiutanti, non per i comandi in sottofondo (lo `sleep 60` di «Turni brevi»): il risveglio arriverebbe durante il riassunto.
- **tasca + A:** le due patch si scontrano su `sforzo.test.tsx`: la seconda dà «1 out of 4 hunks FAILED». A porta la versione 0.10.2 → 0.11.0. Farle separate fa ripartire due volte il giorno di prova (C1).
  - Ipotesi: una skill lanciata da Mario con `/nome` non passa da `tool.call` e diventa subito indice.

## I 7 progetti che ricevono il kit
- **Senza la mod Sforzo:** confine, tasca e A non fanno niente (né male né bene). Lì le leve vere sono quelle del kit: B (già fatto), P6, P4, suggerimenti, P1-P4 di 13.
- **Su un altro motore:**
  - `workflow-motore` parte solo con Fable o «max», quindi è innocuo;
  - con una finestra da 200k, confine non scatta mai;
  - raffica sbaglia solo il prezzo nel testo.
- **Senza Workflow:** `workflow-motore` non scatta mai.
- **Ramo predefinito diverso** (workflow su `main`): il file va sul ramo predefinito di OGNI progetto, da controllare uno per uno. Qui è `main` (`gh api`).
- **`DA-FARE.md` con un'altra forma:** P3 cancella righe (difetto sopra).
- **Dati di persone:** P2 (sopra).

## Sovrapposizioni (non si sommano)
- **tasca = 09-P6 = C9-3-1:** risparmiano tutte lo stesso testo delle skill dopo il riassunto. Se se ne fa una sola, meglio P6: vale anche dove la mod non c'è.
- **A = B** (già fatto): stessi 20-25 $/giorno. A aggiunge solo i Workflow salvati per nome e quelli figli.
- **09-P2 e patch 04** (già fatta): il conflitto degli ordini è già chiuso; resta il solo risparmio.
- **09-P4 e `skillOverrides` «name-only»** (12 skill di sistema): non contare due volte le stesse.
- **13-P1, P2 e P4 sui «vai avanti»:** 7 dei 19 avevano un blocco a fine turno. I minuti risparmiati si sovrappongono.
- **Nuova (scorta dopo il riassunto) e workflow notturno:** l'archivio di notte copia gli stessi messaggi, ma solo in `archivio/` e con fino a 24 ore di ritardo; `docs/MESSAGGI-MARIO.md` resta indietro. Servono tutte e due, ma il guadagno sui messaggi non si somma.
- **confine e raffica:** un riassunto a 250k toglie passi sopra i 150k, quindi la raffica rende un po' meno.

## Nuova: come farla senza guasti
- Nel `dopo` (30 s, oggi 0,4-0,9 s), niente `fetch` né `ls-remote`: usare i riferimenti locali che `scorta.py` scrive già (`:822`, `:904`).
- Usare `lavoro_della_scorta(..., scadenza)` come fa l'avvio. Se dice «nuovo», una riga: «unisci la tua scorta (merge normale)».
- Mai un `git merge` dentro l'hook: con l'albero sporco o un conflitto lascerebbe il ramo a metà mentre parte il riassunto.
- Prezzo: un commit di merge per riassunto (~5-10 al giorno, stima), storia più rumorosa.

## Workflow su `main`: cosa può rompere
- Non è mai partito: alla prima notte `pulisci-scorte.py --unite --cancella` cancella rami per davvero. Primo giro a mano con «prova a secco»: anche `workflow_dispatch` vuole il file su `main`.
- Gira la copia di `main`. Ogni cambio del file sul ramo di lavoro vale solo dopo un'altra unione su `main`, che vuole il sì di Mario: due copie che si allontanano.
- Alle 05:17 spinge un commit sul ramo: una chat sveglia di notte trova il push rifiutato e deve fare un merge normale.
- Minuti: il repo è pubblico. Che i minuti siano gratis per i repo pubblici lo so a memoria, NON l'ho verificato.

## Cosa NON ho provato
- Niente dal vivo: confine, tasca, A, P1 in Claude Code vero; se i suggerimenti girano davvero in una sessione cloud.
- Il commit `4f59c63`, arrivato dopo la mia copia.
- Se la causa della crescita del ponte `prima` è `prepara`.
- I minuti gratis per i repo pubblici (a memoria).
- I progetti diversi da questo (non ho i loro repo).
