# Per la chat che cura il kit (progetto RVC, altro account)

**Prima leggi [`RECAP-2026-12-18.md`](RECAP-2026-12-18.md)**: il punto della situazione al 18/12 (cosa è fatto, cosa manca, cosa puoi fare tu).

**Dove sta ogni nota** («nel kit N» · «solo qui» · «rimasta»): la tabella in fondo a questo file (C17, passo K4). Le «rimaste» rosse hanno il sì di Mario (19/12 22:57, B351 = 1): righe A, B, C, D, E, F viaggiano · G tolta dal kit · H e I solo qui (`proposte/approvate/2026-12-19-C17-K4-D5.md`).

Da Mod Claude 🧩, Principale r3, 12/12/2026. Mario ha detto sì a tutte e due (12/12 «1 sì, correggi rete del riassunto e mod all'avvio»). Nel progetto Mod Claude sono già dentro e provate; se il kit non le prende, il prossimo aggiornamento le cancella.

Si applicano con: `git apply docs/per-il-kit/2026-12-12-rete-e-mod.patch` (file di questo repo, cartella `docs/per-il-kit/`).

## 1 · Rete del riassunto troppo presto (`.claude/hooks/handoff-check.py`)
- **Cosa è successo**: la chat Principale r2 si è fermata in giallo a ~330k ed è passata a una chat nuova, invece di riassumersi. Mario: «perché chat nuova?!?! se abbiamo la compattazione Ynoy».
- **Causa (dai numeri)**: `get_session` di r2 diceva `autocompact_state.threshold` = **345000** con la finestra 395000 (r3, stessa finestra: 300000). La rete «consegne» partiva a 350k − 30k = **320k**, prima del riassunto vero; da lì il giallo oltre 180k (C455) chiede le consegne.
- **Correzione**: `RETE_DA = 355000` (345k visti + 10k di margine) e `RETE` da `SOGLIA_TOKENS` senza il −30k; le consegne partono subito da 355k (~20k di consegne stanno nei 395k).
- **Prove** (`tools/test-handoff-check.py`, 91/91): 344k niente preavviso né consegne; ferma in giallo a 340k → niente consegne (con l'hook vecchio: rossa); 356k → consegne; giallo a 356k → consegne prima di fermarsi. `stop_t` ora accetta `remota`.

## 2 · Mod in prova perse nella chat nuova (`.claude/hooks/avvio-check.py`)
- **Cosa è successo**: la mod in prova vive in `~/.claude/dev-mods/<id locale>/`, nel contenitore: la chat nuova non l'aveva e la prova si sarebbe fermata in silenzio (errore E5 di Mod Claude).
- **Correzione**: `mod_in_prova(dati)`: le cartelle in `.claude/progetto.json` › `"mod_in_prova"` (es. `["sforzo"]`) si copiano nella cartella dei mod della sessione se mancano (senza i tipi del motore), con l'avviso «MOD IN PROVA DA ACCENDERE (E5)» → caricare la skill `plugin-authoring`. Una copia già lì non si tocca. Chiamata subito dopo `pannelli_arrivati`.
- **Prove** (`tools/test-avvio-check.py`, 0 errori): senza progetto.json muto; chat nuova → copia e avviso; riavvio → muto e copia intatta; numero ignoto → istruzioni; mod tolta dal repo → avviso.

## 3 · Quiz di lucidità che non c'è (12/12 13:18)
- **Cosa è successo**: dopo il riassunto `ponte-riassunto.py` (riga 359) chiede come PRIMA azione `python3 -I tools/quiz-riassunto.py prepara`, ma in Mod Claude `tools/quiz-riassunto.py` non esiste: il comando fallisce e il quiz salta.
- **Da fare nel kit**: mettere `tools/quiz-riassunto.py` fra i file che il kit copia, oppure far tacere la riga del ponte quando il file manca.

## 4 · Schede 📮 con la pagina su un altro account (`.claude/hooks/foto-chieste.py`)
- **Cosa è successo**: la pagina «Da fare per Mario» è dell'account del kit; da qui 404. Il controllo 📮 ha fermato la chat 13 volte in un giorno.
- **Correzione**: `pagina_raggiungibile(progetto)`: con `.claude/progetto.json` › `"pagina_da_fare": "altro account"` il controllo 📮 tace; senza chiave (o `true`) resta. Prove in `tools/test-foto-chieste.py` (242 ok).

## 5 · Errori che si ripetono (`.claude/hooks/spreco-token.py avvio`, Mario 12/12 «monitora i conflitti o problemi»)
- **Cosa manca**: i blocchi degli hook erano contati in archivio/consumo ma mai detti: un conflitto fra regole poteva ripetersi per giorni.
- **Correzione**: all'avvio, una volta al giorno, «ERRORI CHE SI RIPETONO»: i blocchi uguali (numeri dentro il nome uniti) ≥ 4 volte in 7 giorni, i primi 3, con l'invito a correggere la causa. Prove in `tools/test-spreco-token.py` (104 ok). Dal vivo sui dati veri ha trovato il caso del punto 4.
- Patch: `2026-12-12-errori-ripetuti.patch`.

---
# 13/12/2026 · da Mod Claude 🧩, Principale r8 (lavoro C6 «kit al massimo»)
Cinque gruppi di correzioni, ognuno con prova rossa prima e verde dopo, applicati e provati in Mod Claude (commit `041b6bc`, `ea4f636`, `b44d515`). Se il kit non li prende, il prossimo aggiornamento li cancella. Si applicano con `git apply docs/per-il-kit/2026-12-13-<gruppo>.patch`. Studi interi: `archivio/C6/rapporti/` (01, 03, 10); note degli esecutori: `archivio/C6/correzioni/<gruppo>.md`.

## 6 · Guardia (`2026-12-13-guardia.patch` · `.claude/hooks/guardia.py`, `tools/test-guardia.py`)
- **Misura**: su 65 forme vietate ne passavano 45 (il vietato dopo la parola «command», dentro `bash -c "…"`, con `git -C .` davanti, con una variabile davanti…) e 5 cancellazioni di rami su 5. Solo testo dato all'hook, niente eseguito.
- **Correzione**: `forma_normale()` riscrive il comando come lo legge la shell e le regole si cercano anche lì (si aggiungono blocchi, nessuno tolto); `RAMI_A_MANO` nega la cancellazione e la rinomina dei rami (push con cancellazione, `branch` con le opzioni d, D, m, M, `update-ref` con d); `shutil.rmtree` e simili solo nel codice in linea (`python3 -c`).
- **Dopo**: passano 4 forme su 65 (a18, a19, a40, e06: variabili, script scritto e poi lanciato, Python in heredoc); rami negati 5 su 5; 527 comandi veri: una sola differenza, giusta; +2 ms. Prove 265/265.
- **Falso allarme visto dal vivo** (13/12 09:10): un heredoc in Bash che CITA un comando vietato dopo «command» viene negato. Giusto così: i testi che parlano dei vietati si scrivono con Write o Edit, non con Bash.
- **Non fatto, serve il sì di Mario**: 10-3 (allentare un controllo per 2 falsi allarmi al giorno).

## 7 · Ponte del riassunto (`2026-12-13-ponte.patch` · `ponte-riassunto.py`, `tools/cerca-chat.py` e le loro prove)
- 03-1: una foto nel messaggio dell'utente era base64 (6.000 caratteri) e cancellava le sue parole → ora «[foto]» o «[file]».
- 03-4: riga «ULTIMA RICHIESTA VERA» in testa alla parte A, dal registro (il riassunto 3 volte su 4 citava la penultima).
- 03-2: «errori nuovi» = file di adesso contro quello dell'ultimo commit prima del tratto (prima: righe doppie e morte).
- 03-3: il file del lavoro scritto con Bash (`>>`, `tee`, `sed -i`, `write(`) ora conta come scritto (avviso falso in 3 ponti su 4).
- 03-5: senza `tools/quiz-riassunto.py` il ponte non annuncia il quiz (è il punto 3 qui sopra, lato ponte). **Resta da decidere nel kit**: il file manca dal pacchetto; finché manca, il quiz tace senza dirlo.

## 8 · Avvisi degli hook (`2026-12-13-avvisi.patch` · `avvio-check.py`, `spreco-token.py`, `ora-futura.py`, `file-snelli.py`)
- 01-3: al RIAVVIO le 3 frasi fisse già dette nella sessione diventano un rimando (rende l'8 %; il blocco «SCORTE… NON unirla» resta intero: accorciarlo serve il sì di Mario).
- 01-4: con «sforzo» in `mod_in_prova` niente riga «MOTORE E IMPEGNO» (ordine opposto alla mod, che dice «righe 🧠 non scriverle»).
- 01-5: «Ora nel futuro» tace su «programmata alle» e sulle ore dentro «…».
- 01-6: «File del kit» avvisa una volta per file per sessione (erano 7 avvisi in un turno).

## 9 · Titoli (`2026-12-13-titoli.patch` · `titolo-forma.py`, `titolo-giallo.py`) · SPENTO di serie
- Con `.claude/progetto.json` › `"titolo_auto": {"segno": true, "verde": true}` l'hook corregge da solo il « ❓N» (`updatedInput`) e mette il verde a inizio turno (`sessionTitle`), invece di bloccare la fine del turno. **Mai provato dal vivo**: resta spento finché Mod Claude non lo prova.

## 10 · Altro per tutti i progetti
- **Regola di GitHub «Rami protetti»** (Mario l'ha creata il 13/12 su Mod Claude: niente push forzato né cancellazione su `main` e sul ramo di lavoro). Da una chat non si può creare (403 del ponte verso GitHub): la crea Mario dal sito in 2 minuti coi passi di `docs/GUIDE-GIUSTE.md`. Da proporre per ogni progetto; da verificare se nei repo privati serve un piano a pagamento.
- **Aiutanti**: 22 aiutanti a «Max» hanno finito una sessione di 5 ore in 13 minuti senza un rapporto (E13). Regole che hanno funzionato: metro del costo prima del lancio (`archivio/C6/metro/consumo.py`), rapporto scritto su file per primo, scaglioni, tetto di chiamate, risposta corta. Mario 13/12 (B7 = 1): nella mod Sforzo gli aiutanti partono un gradino sotto la chat, mai sotto «Alto».
- **Sforzo 0.8.1** (nel repo, non è un file del kit): lo «sforzo per passo» non arrivava al motore (0 cambi su 370 passi): spento.

## 6 · Idee dalle skill Northstar (Mario 13/12 «solo se migliorano senza consumare troppi token»)
- Fonte: github.com/Memnoc/northstar (licenza MIT, da Matt Pocock: citarli). Lette per intero debug, crosscheck, harden.
- **6a · skill nuova `debug`**: testo pronto in `docs/per-il-kit/2026-12-13-skill-debug.md` → `.claude/skills/debug/SKILL.md`. Costo: la sola riga della descrizione in ogni chat; il resto (~1,2k token) solo davanti a un guasto difficile. Perché: nel kit non c'è un metodo per i guasti, solo regole sparse; caso vero E9/E10 di Mod Claude.
- **6b · skill `pr`, una riga**: prima del push, «fa quello che ha chiesto Mario?»: rileggo le sue parole in `docs/lavori-in-corso/<C>.md` e segno cosa manca, cosa non era chiesto, cosa è fatto male, con la sua frase accanto. Senza aiutanti (crosscheck ne usa 2 a ogni revisione: troppi token).
- **6c · skill `nuova-funzione`, una riga**: alla fine una tabella, una riga per ogni cosa chiesta: passa (visto funzionare) · non passa · non verificabile (cosa manca). Leggere il codice vale solo come ultima strada, e si scrive.
- Scartati: crosscheck e harden interi (aiutanti, ticket di Northstar), fullstack-mentor (Mario: «insegnante non mi serve»), le altre 22 skill (doppioni del kit).

## 11. Guardia che non si spegne in silenzio (13/12, C6 02-1 / 22-1 / 09-1)
In `.claude/settings.json`, aggancio PreToolUse della guardia: al posto di `|| true` ora `|| echo` di un `permissionDecision: deny` («Guardia rotta…»), come già fa `workflow-mario.py`. Prova: guardia finta con errore di scrittura → deny; sana → uscita vuota. `test-guardia` 265/265, `test-hook-vivi` 223. Da aggiungere nel kit: la stessa riga e una prova «guardia rotta → deny» in `test-hook-vivi.py`.

## 12. Regola bloccata delle consegne allineata alla Compattazione (13/12, C6 05-1, sì di Mario)
Mario 13/12: «nessuna consegna la compattazione inoy secondo me è meglio». In `REGOLE.md` (sezione 🔒) la riga «Quando» ora dice: niente consegne di routine, la Compattazione riassume e si continua; consegne solo quando l'hook le chiede (riassunto che non parte). Stessa cosa in testa a `.claude/skills/consegne/SKILL.md`. Da portare nel kit per tutti i progetti. Prove: kit-check 64, soglia 91/91, hook vivi 223.

## 13. Scorta: il file dei consumi non è «lavoro da unire» (13/12, C6 11-1)
In `.claude/hooks/scorta.py`: costante `CONSUMO = "archivio/consumo/"` esclusa in `lavoro_della_scorta` (file e conflitti). Toglie l'avviso «SCORTE con lavoro non presente» che usciva a ogni riavvio (16 su 16) e sblocca la pulizia notturna. Prove: `test-scorta` 127 (caso nuovo «C6 11-1»), `test-pulisci-scorte` 25 (attesa aggiornata: 2 scorte già nel ramo), hook vivi 223. Scorta vera `…3w2Hs`: da «nuovo» a «niente». Limite: se una notte `--consumo` fallisce, `--unite` può togliere scorte col solo consumo non raccolto (si perdono solo totali dei token, mai messaggi di Mario).

## 14. Avviso «promessa»: stime e ipotesi non sono promesse (13/12, C6 08-3 / 07-3)
In `.claude/hooks/promesse.py`: `STIMA` (stima, stime, stimato, ipotesi) nella frase trovata = non è una promessa. La promessa vera nella stessa riga resta (prova). Prove: `test-promesse` 69 (4 casi nuovi «C6 08-3»), hook vivi 223.

## 15. Aiutanti: file nello scratchpad, li salva il capo (13/12, C6 02-2)
In `.claude/skills/chat-parallela/SKILL.md` «Aiutanti», riga nuova: nel brief «rapporti e file nello scratchpad, mai nel progetto»; il capo li copia e li salva in un commit solo prima del messaggio finale. Perché: il controllo git della piattaforma a fine turno («uncommitted/untracked») ha respinto 13 chiusure il 13/12, la classe più grande del giorno. Solo testo: se ricapita, diventa un hook.

## 16. Titolo: interruttori accesi in prova (13/12, C6 01-1 / 01-2)
In `.claude/progetto.json`: `"titolo_auto": {"segno": true, "verde": true}` (codice nel commit `6b2ed73`, spento di serie). Da portare agli altri progetti solo dopo la misura dei blocchi del 14-15/12.

## 17. Prove della soglia che vedono due guasti (13/12, C6 15-1 / 15-2)
In `tools/test-handoff-check.py`: `lancia()` accetta `percorso=` (registro scritto a mano) e 3 prove nuove: contesto tutto in `cache_creation_input_tokens` → avviso; strumento del modello (`toolu_01…`) oltre soglia → avviso; strumento di un mod (`toolu_plugin_…`) → muto. Guasti messi apposta in una copia (somma senza `cache_creation`; `startswith("toolu_")`): prima passavano verdi, ora 93/94. Hook non toccato. Prove: 94/94.

## 18. Prove del ponte per «DA SALVARE O ALLINEARE» (13/12, C6 15-3)
In `tools/test-ponte-riassunto.py`, in fondo: origin finto (repo vuoto), 3 prove: ramo pari → nessuna riga; 1 commit locale in più → «1 salvataggi non ancora su GitHub (push)»; origin avanti di 2 → «ramo indietro di 2». Prima toglie l'origin finto della prova A4. Guasti messi apposta con `PONTE_HOOK` (riga del push tolta, riga del ritardo tolta): prima verdi, ora ERRORI 1 ciascuno. Hook non toccato.

## 19. Pannello Sessioni: l'hook del kit guardava la fonte vecchia (13/12, C6 20-1)
In `.claude/hooks/riquadro-sessioni.py`: `FONTE` = `https://raw.githubusercontent.com/Kur0ChanX/Skill-Pannello-Claude`, `RAMO` = `main`, nuova `CARTELLA_FONTE = "sessioni"` (dentro la fonte) distinta da `CARTELLA` (la copia sotto la casa), come in `sessioni/hooks/register.tsx` righe 196-199. Prima leggeva RVC, ferma alla 0.5.0, e diceva «già l'ultima». `tools/test-riquadro-sessioni.py`: la sezione 10 cerca il codice anche in `sessioni/` (prima solo nel posto vecchio, e si saltava in silenzio) e confronta anche `CARTELLA_FONTE`; la fonte finta usa `CARTELLA_FONTE`. Rossa prima («FONTE uguale» fallita), verde dopo (74 controlli, prima 56). Dal vivo: copia del contenitore da 0.5.0 a 0.11.0.
- 14/12 (C6 20-10), solo commento nello stesso hook: «Perché anche qui»: il 404 con la chiave valeva quando la fonte era privata; dalla v0.5.2 è pubblica e l'hook resta per le chat senza copia e come seconda via.

## 20. Skill: il «quando usarla» arriva di nuovo al modello (13/12, C6 07-1)
Causa vera (provata): `.claude/settings.json` › `skillOverrides` del kit 76 metteva «name-only» 11 skill nostre su 12; il tetto dell'elenco non c'entrava. Cambi: (1) tolte le nostre da `skillOverrides`; al loro posto «name-only» a 12 skill di sistema mai usate qui (dataviz, code-review, update-config, run, loop, session-start-hook, keybindings-help, artifact-diagramming, fewer-permission-prompts, simplify, security-review, init): circa 5.000 caratteri tolti contro circa 2.300 aggiunti (stima dal registro: elenco di 18.348 caratteri). (2) Le 12 descrizioni riscritte: tra virgolette (5 YAML rotti), al massimo 200 caratteri, «Usala quando…» in testa, stesso senso. (3) Prova nuova `tools/test-skill-intestazioni.py`: rossa prima (29 errori), verde dopo; `claude plugin validate .claude/skills` passa. Dal vivo: il motore ha rimandato subito l'elenco con le 12 descrizioni. Da vedere al prossimo riassunto: le 12 di sistema senza descrizione.

## 21. Un hook che manca non blocca più (13/12, C6 16-1)
In `.claude/settings.json` i 15 comandi senza `||` (11 Stop, 3 PreToolUse, 1 PostToolUse) ora sono `f="$CLAUDE_PROJECT_DIR/.claude/hooks/x.py"; [ -f "$f" ] || exit 1; python3 -I "$f" …`: file mancante = uscita 1 (errore visibile, non blocca); prima `python3` usciva con 2 = «blocca», su Stop senza fine. Prova nuova `tools/test-hook-mancante.py` (tutti i comandi in un progetto vuoto, mai uscita 2): rossa prima (15 su 57), verde dopo. Batteria intera: 53 prove, 0 rosse.

## 22. Pacchetto del kit a metà: non si installa più (13/12, C6 16-2)
`tools/scarica-kit.py`: tutte le parti prima in memoria; una parte che risponde con un errore, vuota o pagina web → «Pacchetto incompleto alla fonte», uscita 3, niente scritto (prima: file da 0 byte, o pagina web accettata, uscita 0; il 404 di una parte dava la colpa alla chiave). `tools/estrai-kit.py` › `leggi_file`: una parte senza nessun file → FERMO, uscita 2, niente scritto. Prove: `test-scarica-kit` 19 (2 casi nuovi), `test-estrai-kit` ERRORI 0 (caso nuovo «16-2»), tutte e due rosse prima. Pacchetto vero Kit 76 (34 parti): stesso esito di prima. Da fare alla fonte (`fai-pacchetto.py`): numero dei file e impronta di ogni parte nella parte 1.

## 23. Compattazione Ynoy: riassunto da fermo del motore e «battito» della mod (13/12, C8)
- **Correzione (13/12 23:50, registro)**: dal riavvio delle 15:05 UTC il motore il riassunto da fermo lo fa anche in cloud. Lo PREPARA ~55 minuti dopo l'ultima risposta (`session.compact` con `trigger: "precompute"`: non cambia la chat) e lo METTE al ritorno solo se la memoria è scaduta, in un attimo (registro: `compacted_while_away`, `precomputed: true`). 2 pause su 2 dopo il riavvio (247k e 278k), 0 su 6 prima: dipende dal processo (ipotesi). Sforzo 0.10.1 lo riconosce: niente «/compact» doppio, niente battito sprecato; il «/compact» della mod resta solo se il motore non l'ha preparato. Per `riassunto.json`: «da_fermo» non è «solo sul PC».
- **Battito provato** (14/12): notte di ~7 ore e 40 minuti, chat a 176k: 8 battiti da 4 token di risposta ciascuno, al ritorno la chat intera letta dalla memoria (scritti 156 token). Costo stimato 2,5 volte meno che riscriverla.
- **Scoperta** (manuale settings-reference «idleCompaction», letto 13/12): il riassunto da fermo del motore gira solo sul proprio PC (terminale, VS Code, app desktop), mai nelle sessioni in cloud. `"da_fermo": true` di `.claude/riassunto.json` in cloud non fa niente (errore E17): 4 pause oltre l'ora hanno riscritto tutta la chat (~1/5 della spesa di un giorno).
- **Misura** (registro di 2 giorni): 7 pause oltre l'ora (87 minuti-6 ore) con la chat a 190-290k; il motore riassume da solo a 294-302k.
- **Rimedio, nella mod Sforzo 0.9.6** (repo Mod Claude, `sforzo/hooks/register.tsx`, 69 prove): poco prima che la memoria veloce scada (`promptCache.expiresAt`), chat sotto 250k → «battito» (`$.model.fork`: una domanda a parte che rilegge la memoria, nella chat non resta niente), fino a 8 ore; da 250k → «/compact» (arriverebbe comunque). Costo stimato sulle 7 pause: battito ~550k, riassunto ~1.300k, niente ~3.500k (unità di lettura); il battito non perde dettagli. Spia: un battito che non legge la memoria si ferma da solo.
- **Per il kit**: quando la mod è su `main`, in `riassunto.json` la nota «da_fermo: solo sul proprio PC; in cloud lo fa la mod Sforzo». Anche: strumenti rari e pesanti dietro la ricerca (`tool.describe` con `isDeferred`, da una chat nuova): Artifact da solo ~17k token riletti a ogni passo (stima).
- **Anche** (Sforzo 0.9.9): dopo ogni riassunto il motore rimette il testo intero delle skill usate in tutta la chat (`invoked_skills`, ~10k token riletti a ogni passo); la mod tiene solo quelle delle ultime 3 ore. Una regola del kit che dice «apri la skill prima del lavoro» basta a richiamarle.

## 24. Limite della settimana senza foto (14/12, C6 voce 5)
- Il motore dà alle mod i limiti dell'account (`$.session.usage().rateLimits`: 5 ore e settimana); la mod Sforzo li salva a ogni fine turno. `spreco-token.py inizio` li legge (`~/.claude/plugins/store/sforzo_*.json`, `SPRECO_STORE` nelle prove) e avvisa a 80, 90, 95 % della settimana, una volta per gradino e per sessione; da 90 % «skill cambio-account». Zero token sotto l'80 %. Patch: `2026-12-14-limiti-settimana.patch` (con la prova dei nomi doppi in `test-kit-check.py`, E18). Vale dove c'è la mod Sforzo; altrove resta muto.

## 25. Skill fable-opus: il passo con Haiku della mod Sforzo non è un cambio di motore (14/12)
- Riga «Mai una skill o un comando che cambia motore da solo» → aggiunto «(il motore della chat; non è un cambio il passo singolo con Haiku per un saluto della mod Sforzo, scelta di Mario 12/12: la memoria di Opus resta intatta)». Perché: la mod lo fa per scelta di Mario e il motore toglie solo il ragionamento firmato da altri motori; senza la nota una chat potrebbe «correggere» la mod o segnalarla a vuoto.

## 26. Aiutanti col motore scelto: cercatore (Sonnet) e analista (Opus) (14/12, C8, E19)
- Misura 12-14/12: gli aiutanti hanno speso ~1/3 del totale; 22 su 22 erano `general-purpose` e prendevano il motore della chat (15 con Fable, 2 volte Opus). La regola «aiutante dedicato, motore leggero» c'era, gli aiutanti dedicati no.
- Nel kit: `.claude/agents/cercatore.md` (`model: sonnet`, `omitClaudeMd: true`: niente regole del progetto da rileggere) e `analista.md` (`model: opus`); hook `aiutanti.py` (PreToolUse `Agent`: generico senza `model` → negato col perché; prova `tools/test-aiutanti.py`, 11 controlli); riga «Aiutanti» della skill chat-parallela. Il pensiero della chat principale non cambia.

## 27. Avvio: avviso se la copia del pannello Sessioni resta vecchia (14/12, C6 20-2)
- Il 13/12 la copia in `~/.claude/skills/sessioni` è rimasta un giorno alla 0.5.0 con la 0.11.0 pubblicata: l'hook `riquadro-sessioni.py` è muto per scelta e nessuno se n'è accorto.
- In `avvio-check.py` la funzione `pannello_vecchio()` (chiamata dopo `mod_in_prova`): solo nel cloud e dove `origin/main` ha `sessioni/pubblicata.json`; al primo sguardo alla copia vecchia scrive il segno `~/.claude/.pannello-vecchio-dal`, avvisa solo se dopo più di un'ora è ancora vecchia; copia allineata = segno tolto. Negli altri progetti tace.
- Prova: 8 controlli in fondo a `tools/test-avvio-check.py`. Patch: `2026-12-14-pannello-vecchio.patch`.


## 28. Workflow: motore scritto per ogni aiutante quando la chat è su Fable o «max» (14/12, C9 rapporto 10)
- Misura (gemello dei token, `tools/gemello-token.py --scenario S4`): il 13/12 gli aiutanti dei Workflow hanno ereditato Fable e «max» (105 $ contro 61 $ su Opus); resta aperta una parte da 20-25 $/giorno nei giorni con un giro di Workflow. `aiutanti.py` copre solo `Agent`.
- Nel kit: hook `.claude/hooks/workflow-motore.py` (PreToolUse `Workflow`, in `settings.json` dopo `workflow-mario.py`, `|| true`, timeout 10). Parte solo con la chat su Fable o a «max»; legge il copione (anche `scriptPath`) e nega con le righe gli `agent()` senza `model` (o `agentType` dedicato) e, a «max», senza `effort`. Fable voluto: `model: 'fable'` scritto. Spento: `.claude/progetto.json` › `"workflow_motore": "spento"`. Il modo «metti» c'è ma è sconsigliato (serve `allow`, salta la conferma).
- Prova: `tools/test-workflow-motore.py` (21 verdi, 3 copioni veri del 13/12 in `tools/copioni-workflow/`).

## 29. Nomi di file con lettere accentate (14/12, C9 rapporto 09 P3)
- Guasto provato: con `docs/novità.md` l'hook `file-nuovi` fermava due volte e il nome usciva `novit\303\240.md`. Rimedio: `git -c core.quotepath=off` in 9 hook (`avvio-check`, `cancello-fatto`, `file-nuovi`, `file-vecchi`, `foto-check`, `kit-push`, `piano`, `ponte-riassunto`, `scorta`). Prova nuova in `tools/test-file-nuovi.py` (rossa prima, verde dopo).

## 30. Pacchetto unico per il kit (14/12, C9 rapporto 09 P1)
- Le patch di questa cartella vanno una sopra l'altra e alcune righe sono solo a parole: applicate sul Kit 76 lasciavano 27 file diversi. `tools/per-il-kit.py` rifà a macchina UNA patch unica dal Kit 76 a oggi (54 file uguali al byte); prova `tools/test-per-il-kit.py` (20 ok). La chat del kit usa quella al posto delle patch sparse.

## 31. Aiutanti: prima la qualità, poi il tempo (14/12, Mario)
- Mario 14/12: «in generale se metti aiutanti priorità a migliorare il lavoro non solo a velocità che mi importa poco finire prima». Contraddiceva `REGOLE.md` «Aiutanti (agenti): solo se fanno guadagnare tempo».
- `REGOLE.md` (sezione «Token, file e aiutanti»): «Aiutanti (agenti): prima per fare meglio il lavoro (secondo sguardo, angoli diversi, verifica che prova a smontare), poi per il tempo, che conta poco; mai per le consegne; sempre col motore scelto e il costo stimato; a Mario una riga…». Skill `chat-parallela` «Aiutanti»: prima riga «Scopo: prima la qualità … costo stimato prima di lanciarli (E13, E15)». Skill `foto`: «quando fa guadagnare tempo» → «quando conviene».

## 32. `ora-futura.py` legge anche le ore «a decina» (14/12, E20)
- Le ore scritte a stima nei diari («16:2x») sfuggivano all'hook, che leggeva solo «HH:MM»: lo stesso errore è tornato due volte in un giorno. Ora `ORA` accetta anche «HH:Mx» e lo conta come «HH:M0» (le «:9x» restano fuori). Prova: 2 casi in `tools/test-ora-futura.py` (il caso vero rosso col vecchio hook).

## 33. Sette correzioni sicure dopo i 3 giudici (14/12, C9 rapporto 15)
- Nomi di file non UTF-8: `errors='replace'` nelle chiamate git di 10 hook (prima un nome strano faceva tacere l'hook). Prova nuova `tools/test-quotepath.py`.
- Guardia: `"onFailure": "block"` sulla sua riga in `settings.json` (chiave del motore dalla 2.1.295: un PreToolUse fuori tempo prima lasciava passare il comando). Prova in `tools/test-guardia.py`.
- `ponte-riassunto.py` (dopo il riassunto): riga «SCORTA DA UNIRE» quando la propria scorta ha messaggi di Mario o lavoro che il ramo non ha (solo riferimenti locali, niente merge nell'hook). Il 14/12 i messaggi di Mario del giorno stavano solo nella scorta. Prova in `tools/test-ponte-riassunto.py`.
- `notifiche-lette.py`: le sveglie messe dalla chat stessa non fermano più il turno (4 blocchi su 4 falsi nel registro). Prova in `tools/test-notifiche-lette.py`.
- `REGOLE.md` «Domande a Mario»: «cose irreversibili» come nelle Preferenze (7.140 token su 7.160).
- `tools/per-il-kit.py`: ogni programma parte con la sua prova; uso consigliato `git apply --3way` (patch con `--full-index`).
- `.claude/agents/analista.md`: `omitClaudeMd: true` e le sue regole nel file (gli aiutanti ricevevano le regole del progetto rivolte alla chat, e una copia vecchia).

## 34. Modo «da solo»: riparto con una sveglia (14/12, C9 B14 = 2, Mario)
- Hook nuovo `.claude/hooks/da-solo.py` (UserPromptSubmit `prompt` + Stop `stop`), prova `tools/test-da-solo.py` (98 casi, 81 frasi vere di Mario; il prototipo esce ROSSO su 12).
- Con «continua da solo» (o «vai avanti», «fai un altro po'», «fino alle 14») il modo si accende per 4 ore (fino a 8 con l'ora detta). Lo spengono «ferma», «pausa», «aspetta», «basta», «non continuare» o una domanda di Mario; una richiesta nuova NO (scelta di Mario).
- A ogni messaggio di Mario, col modo acceso, una riga di contesto ricorda la sveglia. Finito un pezzo, PRIMA del messaggio finale: `send_later` di 1 minuto. Ogni resoconto resta l'ultimo del suo turno e i messaggi di Mario entrano fra un turno e l'altro (mai un turno lungo ore).
- Lo Stop ferma UNA volta solo se manca la sveglia (o un lavoro in sottofondo ancora aperto). Niente sveglia con ❓ DOMANDE, 🛑, 👉 DA FARE TU, una domanda nelle ultime righe o «LAVORO FINITO»: poi il modo aspetta un messaggio di Mario.
- Tetto: 10 ripartenze di fila senza Mario; una ripartenza senza strumenti chiude il modo. Memoria per sessione in `.git/da-solo/`.
- Secondo sguardo (analista, 14/12): 9 difetti provati e corretti (segni solo come intestazione, risposta in coda, lavori in sottofondo per id anche fra un turno e l'altro e campo `background_tasks` dello Stop, lancio rifiutato, sveglia già in volo o già letta, tetto detto al turno-sveglia, foto sola di Mario, «LAVORO FINITO» dopo un blocco, riassunto, prefisso [AVVIO]). Prova: 117 casi; il prototipo ne sbaglia 22.
- Primo uso vero (14/12 17:1x): blocco falso, «LAVORO FINITO» dopo «⚠️ Aspettano te» veniva tolto insieme al blocco. Corretto: il blocco finisce alla prima riga vuota e «LAVORO FINITO» si legge sull'ultima riga intera. Dopo un blocco: UNA riga, come la skill `domande`.

## 35. Controlli 🔎 provati dal registro: li chiude Claude (14/12, C9 B17 = 1, Mario)
- Skill `domande` «Controlli 🔎», riga «Chiusi da me»: un 🔎 senza «👁» che il registro della chat prova con un numero lo chiude Claude e lo dice a Mario in una riga; le promesse «👁» restano di Mario.

## 36. `workflow-mario.py` blocca anche fuori tempo (14/12, C9, dubbio del rapporto 15)
- `"onFailure": "block"` anche sulla riga di `workflow-mario.py` in `settings.json` (regola di Mario «Workflow solo se lo scrivo io»): prima un controllo fuori tempo lasciava partire il copione. Prova in `tools/test-guardia.py` (rossa prima, verde dopo).

## 37. Gli aiutanti ricevono le regole vecchie (14/12, C9 dubbio 3, misura)
- Nei registri degli aiutanti: 5 su 5 lanciati dopo il cambio della riga «Aiutanti» di `REGOLE.md` (14/12 14:07 UTC) avevano la riga di prima. Se la copia si rinnova al riassunto: non provato.
- Skill `chat-parallela` «Aiutanti»: regola cambiata in sessione e utile all'aiutante → nel brief. `cercatore` e `analista` hanno `omitClaudeMd: true`.

## 38. Dati delicati nei file del kit e filtro dei dati personali (14/12, C9 giro 3, controllo privacy)
- Il repo di questo progetto è pubblico: un controllo su tutte le versioni dei file ha trovato 0 chiavi vere, ma nei file del kit c'erano l'indirizzo vero di un programma di lavoro (nelle prove della guardia) e il nome di una collega (3 file). Ora: indirizzo inventato nelle prove (`tools/test-guardia.py`, la guardia blocca la marca, non l'istanza) e «la responsabile di HK» / «la collega di HK» in `artifact-salva.py`, skill `domande` e `nuova-funzione`. Il kit li ha uguali: senza questa nota il prossimo aggiornamento li rimette.
- `scorta.py` › `togli_segreti`: oltre alle chiavi toglie email, cellulari, fissi col +39, IBAN e codice fiscale prima di archiviare i messaggi («[dato personale tolto dalla scorta]»). Prova `tools/test-scorta.py` 3d-bis (130 verdi): ore, date, importi, id e indirizzi normali restano intatti.

## 39. Elenco delle skill più corto: le skill dell'account «solo nome» (14/12, C9 giro 3, misura)
`skillOverrides` vale anche per i nomi `anthropic-skills:*` (provato: la skill `anthropic-skills:docx` arriva «solo nome»). In `.claude/settings.json` messe «name-only» le 16 skill dell'account (docx, pdf, pptx, xlsx, docs, i due widget, i tre browser e computer, morning, import-memory, deep-research, google-workspace, skill-creator, artifact-emulator) più `claude-api` e `artifact-capabilities`: restano richiamabili per nome. Effetto misurato su un cercatore: partenza da 20.432 a 15.213 token (−26 %); con la riga `disallowedTools: mcp__claude-code-remote` nei file degli aiutanti (da 29.122 a 20.432) fa −48 % in tutto. Il divieto degli strumenti remoti si carica al riassunto o all'avvio, non subito (un aiutante nuovo creato a chat aperta non viene visto). Nella chat principale l'elenco si accorcia dal prossimo riassunto (19,0k caratteri prima).

## 40. «Da solo» legge meglio Mario (14/12, C9 piano «I riti li fa il codice», passo P0)
- `.claude/hooks/da-solo.py`: (a) senza «?» è una domanda solo una frase corta, fino a 7 parole (`CORTA`): l'ordine vero di Mario delle 18:35, 26 parole che iniziano con «si può», era letto come domanda e spegneva il modo; (b) in una frase col «?» gli ordini si cercano nei pezzi prima della virgola («continua da solo, riesci a finire entro le 14?» = acceso); (c) `ORA_ENTRO`: «entro le HH» dà l'ora di fine solo se c'è già un ordine; (d) `NON_ORDINE` anche per le parole riportate («dirti», «dire», «scrivo»); (e) «LAVORO FINITO» si cerca sull'ultima riga dopo aver tolto il blocco «⚠️ Aspettano te» e le righe «───».
- Prova: `python3 -I tools/test-da-solo.py`, 131 casi (13 nuovi, rossi 5 col codice di prima). Sui 128 messaggi veri del registro cambia classe solo quello delle 18:35.

## 41. `numero-scheda.py`: il numero di una scheda chiusa non torna (15/12, C1, difetto trovato)
- `tools/numero-scheda.py`: legge anche `docs/lavori-in-corso/*.md`, ma solo i segni sicuri («📮 B<n>» e «<progetto>--B<n>»). Guasto provato: chiuse le schede B14-B19 (righe tolte da «Aspetta Mario», numeri rimasti solo nel file del lavoro) dava di nuovo «B14».
- Difesa vera, nel piano (passo P18): la riga chiusa va in `docs/DA-FARE-FATTE.md` col suo numero.
- Prova: `python3 -I tools/test-numero-scheda.py`, 9 controlli (2 nuovi).

## 42. Prova dal vivo, temporanea: una riga scritta dal codice a fine turno (15/12, C9, per il passo P7)
- `.claude/hooks/turno-breve.py`, modo `stop`: con `"prova_riga": true` in `.claude/progetto.json` scrive UNA volta `{"systemMessage": …}` (segno `.git/prova-riga-fatta`). Nel registro arriva come `hook_system_message` (provato 15/12 09:01). Se Mario la vede (controllo B21) diventa la base di P7; sennò si toglie. Non va nel kit prima dell'esito.
- Prova: `python3 -I tools/test-turno-breve.py`, 65 controlli (5 nuovi).

## 43. Misura unica e una sola tabella dei prezzi (15/12, C10 passo A1)
- `tools/registro.py` (nuovo): `misura [--da --a] [--json]` e `blocchi` (A2: una riga per hook, costo del rifare), soli numeri, scrive `.git/misure/riti.json` (misura 3). Facciata di `tools/cerca-chat.py` e `tools/gemello-token.py`, caricati per percorso.
- `.claude/hooks/spreco-token.py`: tolta la sua tabella `PREZZI`; i costi vengono da `tools/gemello-token.py`. **Il nuovo `spreco-token.py` viaggia SOLO insieme a `tools/gemello-token.py`**: senza, non stima e lo dice all'avvio, una volta per sessione. Haiku adesso ha un prezzo.
- Aggiunte dello stesso giorno (C10 A3, A3b, A4), nella stessa patch: `bolletta --giorno A[:B] [--prima A:B]` (una riga per leva, verdetto «riuscita» solo se il numero per caso scende, le chiamate per turno non salgono e il $ a chiamata di ogni motore in comune non sale); `porta` (copia la misura in `docs/misure/riti.json` e aggiunge al massimo una riga al giorno a `docs/misure/riti-storia.jsonl`; non fa commit; nessun hook lo lancia). `.claude/hooks/ponte-riassunto.py`: nella riga del TITOLO, solo se il progetto ha `tools/registro.py`, la frase « e, prima del commit, `python3 -I tools/registro.py porta`» (il ponte non lancia niente).
- Aggiunta del 15/12 (C10 B5b), nella stessa patch, solo `blocchi`: i nomi dei fine turno respinti si leggono dalla lista di QUEL momento (`hookCount` del registro), non da quella di oggi; l'ultimo della lista col messaggio in inglese «There are …» è il controllo di Claude sulle modifiche non salvate e si chiama «piattaforma»; i messaggi senza numero prendono il nome da `SENZA_NUMERO` (da tenere uguale all'inizio del messaggio dell'hook: lo controlla la prova). Per gli strumenti negati due colonne nuove, «fino al riuso: chiamate · $» (`chiamate_riuso`, `spesa_riuso_usd` nel JSON): dal blocco alla chiamata che usa di nuovo lo stesso strumento. Il messaggio che ha fatto la chiamata negata non conta mai, nemmeno se una sua riga è scritta dopo il rifiuto (strumenti in parallelo).
- Patch: `docs/per-il-kit/2026-12-15-registro-e-prezzi.patch` (6 file, rifatta il 15/12 con A5, poi con B2 e B4, note 46 e 47, poi con B5b). Prove: `python3 -I tools/test-registro.py` (100 controlli), `python3 -I tools/test-spreco-token.py` (147: 9 nuovi di A1, 12 di B2 e 14 di B4; il caso 6 vecchio ora dice «Haiku → costo»), `python3 -I tools/test-ponte-riassunto.py` (117, 3 nuovi).

## 44. `piano.py`: l'ordine in testa, poi una domanda su altro, è una scelta (15/12, C10, difetto trovato)
- `.claude/hooks/piano.py`: «fable vai» in `SCELTA_FABLE`; con un «?» la scelta vale solo se sta in testa ed è chiusa da un segno o da «e», «poi», «ma» (`ORDINE_POI_DOMANDA`). Guasto provato: «Fable vai e quanto manca al completamento di tutto?» lasciava il fermo «PIANO PRONTO». «vai con Fable?» e «se vai con Fable quanto costa?» restano domande.
- Patch: `docs/per-il-kit/2026-12-15-piano-fable-vai.patch`. Prova: `python3 -I tools/test-piano.py`, 357 controlli (6 nuovi).

## 45. `tools/tutte-le-prove.py`: le prove 4 alla volta (15/12, C10 B3)
- `tools/tutte-le-prove.py` (nuovo): lancia `tools/test-*.py` 4 alla volta (`--insieme`), 240 secondi al massimo l'una (`--tempo`; scaduto = rossa, e si ferma tutto il gruppo di processi della prova); stampa solo le rosse (nome, ultime 5 righe) e il totale; esce 0, 1 (almeno una rossa) o 2 (nessuna prova trovata: mai un verde a vuoto); `--cartella`, `--tempi`. Qui: 62 prove in 85 secondi, prima 290 in fila, stessi esiti.
- `.claude/skills/nuova-regola/SKILL.md`, passo 4: il comando `python3 -I tools/test-*.py` (lancia solo la prima prova, le altre diventano argomenti) diventa `python3 -I tools/tutte-le-prove.py`.
- Patch: `docs/per-il-kit/2026-12-15-tutte-le-prove.patch` (3 file). Prova: `python3 -I tools/test-tutte-le-prove.py`, 26 controlli.

## 46. `spreco-token.py`: «mai meccanica su Fable» lo dice il codice (15/12, C10 B2)
- `.claude/hooks/spreco-token.py`, ramo dopo ogni strumento: con `"avviso_meccanica": true` in `.claude/progetto.json` (chiave assente = spento) conta nel turno le letture e i comandi di fila della chat (`MECCANICI` del gemello meno `Edit`, `Write`, `NotebookEdit`; ogni altro strumento azzera la fila; le chiamate di un aiutante sono fuori). Alla quinta, se il motore è Fable, una riga nel turno: «⚠️ 5 letture o comandi di fila con Fable: mettili in UN comando, oppure passali a un `cercatore` (qui costano 6 volte di più che su Opus, misura del 14/12).» Nessun blocco.
- Il «6 volte» è la misura di QUESTO progetto del 14/12 (0,451 $ a chiamata contro 0,074): in un altro progetto va rimisurato prima di accendere l'interruttore.
- Patch: dentro `docs/per-il-kit/2026-12-15-registro-e-prezzi.patch` (nota 43, rifatta). Prova: `python3 -I tools/test-spreco-token.py`, 133 controlli (12 nuovi).

## 47. `spreco-token.py`: risposte a misura di telefono, solo il richiamo (15/12, C10 B4)
- `.claude/hooks/spreco-token.py`, ramo `inizio`: con `"avviso_telefono": true` in `.claude/progetto.json` (chiave assente = spento), se l'ultimo messaggio della chat aveva `❓ DOMANDE` o `👉 DA FARE TU` dopo più di 400 caratteri, una riga di contesto al turno dopo («domanda dopo N caratteri»), una volta al giorno per sessione, nessun blocco. Un messaggio senza quei blocchi non la fa mai scattare. Il segno sta nello stato della sessione (`.git/spreco-<sessione>.json`, chiave `telefono`).
- `ASPETTA` è scritta uguale in `da-solo.py`: la prova controlla che le due righe restino identiche.
- Patch: dentro `docs/per-il-kit/2026-12-15-registro-e-prezzi.patch` (nota 43, rifatta). Prova: `python3 -I tools/test-spreco-token.py`, 147 controlli (14 nuovi).

## 48. Aiutanti: tetto nel brief, rapporto a strati, rete, chi giudica (15/12, C10 B1)
- `.claude/agents/cercatore.md`: `effort: medium`, `maxTurns: 50`; `.claude/agents/analista.md`: `effort: high`, `maxTurns: 100` (la rete: il tetto vero sta nel brief). In tutti e due, due righe: il rimando «Tetto e rapporto a strati: skill `chat-parallela` («Aiutanti»).» e «Registro delle chat: usa `python3 -I tools/registro.py`; non scrivere un lettore nuovo.»
- Skill `chat-parallela`, in fondo a «Aiutanti»: «Brief in 5 righe» (riga 4: tetto di N chiamate di strumenti, cercatore 35, analista 60), «Lavoro meccanico», «Rapporto a strati», «Chi giudica». Vale per ogni tipo di aiutante.
- `docs/kit-progetto/REGOLE.md`, riga «Aiutanti»: dopo «per fare meglio il lavoro» entra «poi per il lavoro meccanico lungo, che a un `cercatore` costa meno e tiene corta la chat», e «a Mario una riga a fine turno».
- Da sistemare nel kit: «Brief modello: `archivio/C10/rapporti/00-brief-plugin.md`» è un file di questo progetto: va copiato accanto alla skill, o la frase tolta. `effort` e `maxTurns` nelle intestazioni: qui non ancora provati sul registro (un campo sbagliato è ignorato in silenzio): le prove T5 e T6 si fanno dopo un riassunto.
- Provato il 15/12 (T5, T6 e la prova in scala, sul registro): `maxTurns` ferma l'aiutante al numero scritto (3 e 8) e lo si può riprendere; `effort` del file vale senza chiederlo al lancio («high» in 8 righe su 8); con la riga «Rapporto a strati» nel brief, sotto un tetto di 8 il rapporto nasce coi primi 5 fatti, senza la riga non nasce (con un tetto di 3 non nasce mai); l'impegno «low» per il `cercatore` non si adotta (2 risposte giuste su 3). Provato su aiutanti NUOVI: per `analista` e `cercatore`, che sono file cambiati, guardare il primo lancio vero dopo un riassunto.
- Patch: `docs/per-il-kit/2026-12-15-aiutanti-tetto.patch` (5 file; si applica dopo `2026-12-14-aiutanti.patch`). Prova: `python3 -I tools/test-aiutanti.py`, 24 controlli (9 nuovi).

## 49. Sentinella «kit non caricato» (15/12, C10 C5)
- Hook nuovo `.claude/hooks/kit-sentinella.py` (`UserPromptSubmit`, `timeout` 10, «|| true»): al primo messaggio di una sessione, se `.claude/kit-plugin.json` › `dal_plugin` non è vuoto e manca `.git/kit/<sessione>/visto` (il segno che lascia il plugin «kit»), lo dice alla chat. Una volta per sessione. Non scrive mai in un file del repo.
- Arriva spenta: `.claude/kit-plugin.json` = `{"dal_plugin": []}` → silenzio. Si accende quando un progetto toglie un hook perché lo porta il plugin (C10 C7). Serve il plugin `kit/` (C10 C1-C2).
- Patch: `docs/per-il-kit/2026-12-15-kit-sentinella.patch` (4 file). Prova: `python3 -I tools/test-kit-sentinella.py`, 21 controlli.

## 50. `tools/test-guardia.py`: gli stessi casi anche contro la guardia del plugin (15/12, C10 C3)
- Variabile `GUARDIA_DEL_KIT=<cartella del kit>`: ogni caso va contro la guardia del plugin «kit», lanciata dal suo lanciatore (`kit/hooks/lancia.py guardia`), invece che contro `.claude/hooks/guardia.py`. Senza la variabile non cambia niente. La usa `tools/test-kit-guardia.py`: 266 casi su 266 con le stesse risposte.
- Perché: la seconda guardia è una copia byte per byte della prima; così si prova che risponde uguale anche passando dal lanciatore.
- Provato dal vivo il 15/12 con un motore nuovo (`claude -p`, Haiku, kit caricato all'avvio da `<configurazione>/skills/kit`), prove in `archivio/C10/c3-vivo/esiti.txt`: un hook di plugin nega; se la prima guardia tace e la seconda nega, il comando è negato; se negano tutte e due la chat riceve un solo messaggio; senza la prima nega la seconda da sola; se il file della seconda manca il comando passa e la chat riceve l'avviso. A chat aperta il motore non rilegge l'elenco delle voci di `hooks.json`: una voce nuova arriva solo alle chat nate dopo.
- Patch: `docs/per-il-kit/2026-12-15-test-guardia-kit.patch` (1 file). Prova: `python3 -I tools/test-kit-guardia.py`, 28 controlli.

## 51. Modo «da solo»: domande e passi a mano non lo fermano più (16/12, B27 = 2 di Mario)
- Skill `domande`, paragrafo «Da solo»: parte solo con l'ordine «continua da solo»; da lì una domanda di Mario, una domanda normale ❓ o un passo a mano 👉 non lo fermano. Niente sveglia solo con una 🛑 nuova sul lavoro in corso, se resta solo lavoro che aspetta Mario, con «LAVORO FINITO», al tetto o con «ferma».
- Perché: il 14/12 e il 15/12 domande che non bloccavano il lavoro lo hanno tenuto fermo (una volta mezz'ora).
- Manca: il codice in `da-solo.py` (oggi una domanda di Mario spegne il modo, e con ❓ o 👉 nel turno la sveglia non è chiesta). È il passo P8 del piano C10; fino ad allora la regola si applica a mano.
- Patch: `docs/per-il-kit/2026-12-16-da-solo-b27.patch` (1 file).

## 52. «Da solo» riconosce «LAVORO FINITO» anche con la riga «🧠 Sforzo» in fondo (16/12, E38)
- Cosa è successo: la mod Sforzo aggiunge la sua riga in fondo a ogni risposta; `da-solo.py` guardava l'ultima riga e non trovava mai «LAVORO FINITO».
- Correzione: `RIGA_SFORZO` in `.claude/hooks/da-solo.py`: la riga «🧠 Sforzo» si salta (righe crude, grezze e ultime 3).
- Prova: `tools/test-da-solo.py` (caso E38 e controprova: rossa prima della correzione, verde dopo).

## 53. Titoli: nome della catena di più parole (18/12, C18; Mario «La sessione si può chiamare Casa del Kit», poi «staccato» = sì)
- Cosa è successo: il controllo dei titoli voleva il nome della catena in una parola sola; la catena «Casa del Kit» doveva chiamarsi «CasaDelKit».
- Correzione: nome fino a 4 parole, solo se la tabella «## Catene» di `docs/CHI-FA-COSA.md` lo ha così (sennò come prima: una parola); «r2» o un numero non sono mai parole del nome. Contatore delle versioni col trattino: `.claude/riassunti/Casa-del-Kit.json`. File: `titolo-forma.py`, `titolo-giallo.py`, `domande-chiare.py`, `ponte-riassunto.py`; in `avvio-check.py` la colonna Numero della tabella accetta anche «r2» (prima una catena con la versione spariva da «Aspettano te»).
- Prove: `tools/test-titolo-forma.py`, `test-titolo-giallo.py`, `test-domande-chiare.py`, `test-ponte-riassunto.py`, `test-avvio-check.py` (casi C18: rossi prima, verdi dopo); `tutte-le-prove.py` 66/66 verdi; titolo vero «📗 🧩 Casa del Kit r2 · piano del kit» accettato.
- Patch: `docs/per-il-kit/2026-12-18-titoli-piu-parole.patch` (10 file).

# 19/12/2026 · Dove sta ogni nota (C17, passo K4)

Una parola per nota. «nel kit N» = RVC l'ha presa: N è il primo numero nuovo del suo kit che la contiene. Il Kit 76 è dell'11/12 e le note partono dal 12/12: fino al 18/12 RVC le ha messe nel pacchetto senza cambiare numero, poi è uscito il 77. «solo qui» = resta in questo repo, non va nel kit. «rimasta» = RVC non l'ha portata: sta nei nostri file e la porta la Casa del Kit col sì di Mario (domanda D5 e righe A-L: `archivio/C17/rapporti/13-K4-per-mario.md`). Fonti: la tabella «preso?» di `docs/kit-progetto/PROPOSTE.md` (Kit 81), `archivio/C17/rapporti/06-O10-correzioni-nel-kit.md`, il piano C17 («Già deciso» 6). Tutte le note «nel kit» stanno nel Kit 82 preso qui con K3 e K4.

Conto sui 53 numeri: nel kit 43 (35 nel 77, 1 nel 78, 7 nel 79) · solo qui 5 · rimasta 5. Il numero 6 ha due titoli: 54 righe.

| Nota | Parola | In breve |
|---|---|---|
| 1 | nel kit 77 | rete del riassunto: consegne da 355k |
| 2 | nel kit 77 | mod in prova ricordate all'avvio |
| 3 | nel kit 77 | riga del quiz muta se manca il programma |
| 4 | nel kit 77 | pagina «Da fare» su un altro account |
| 5 | nel kit 77 | avviso «errori che si ripetono» |
| 6 (guardia) | nel kit 79 | `forma_normale` e `RAMI_A_MANO` |
| 7 | nel kit 77 | ponte del riassunto, 03-1…03-4 |
| 8 | nel kit 77 | avvisi degli hook: tutti e 4 i pezzi (01-3 preso il 15/12: l'elenco O10 diceva ancora «in parte») |
| 9 | rimasta | titoli che si aggiustano da soli, spenti di serie: 🔴 riga A della D5 |
| 10 | rimasta | rami protetti: non è un file, li crea Mario dal sito in ogni progetto (riga L); il resto della nota non è del kit |
| 6 (Northstar) | nel kit 77 | 6a, 6b e 6c tutte e tre. QUI 6b e 6c sono entrate il 19/12 con O13 (skill `pr` e `nuova-funzione`) |
| 11 | nel kit 79 | guardia rotta = blocco |
| 12 | nel kit 78 | blocco 🔒 «Sessioni e Compattazione Ynoy». QUI il blocco è ancora il nostro: aspetta la lettura di Mario |
| 13 | nel kit 77 | scorta: i consumi non sono lavoro da unire |
| 14 | nel kit 77 | promesse: stime e ipotesi |
| 15 | nel kit 77 | aiutanti: file nello scratchpad |
| 16 | rimasta | interruttori dei titoli accesi qui: va col 9 (riga A) |
| 17 | nel kit 77 | prove della soglia |
| 18 | nel kit 77 | prove del ponte |
| 19 | nel kit 79 | fonte del pannello Sessioni |
| 20 | nel kit 77 | «Usala…» nelle descrizioni delle skill |
| 21 | nel kit 79 | un hook che manca: uscita 1 |
| 22 | nel kit 77 | pacchetto a metà: non si installa |
| 23 | solo qui | solo un appunto sulla mod Sforzo: nessun file |
| 24 | nel kit 77 | limite della settimana |
| 25 | nel kit 77 | nota Haiku nella skill `fable-opus` |
| 26 | nel kit 77 | aiutanti `cercatore` e `analista` |
| 27 | nel kit 77 | avviso del pannello Sessioni vecchio |
| 28 | nel kit 77 | motore scritto per ogni aiutante nei workflow |
| 29 | nel kit 77 | nomi di file con lettere accentate |
| 30 | solo qui | `tools/per-il-kit.py`: attrezzo di questo repo, lo toglie K23 |
| 31 | nel kit 77 | aiutanti: prima la qualità |
| 32 | nel kit 77 | ore «a decina» in `ora-futura.py` |
| 33 | nel kit 79 | sette correzioni sicure: il grosso nel 77, `onFailure: block` nel 79 |
| 34 | nel kit 77 | modo «da solo» |
| 35 | nel kit 77 | controlli 🔎 chiusi da Claude |
| 36 | nel kit 79 | `workflow-mario.py` blocca anche fuori tempo |
| 37 | nel kit 77 | regole vecchie nel brief degli aiutanti |
| 38 | nel kit 79 | dati delicati: scorta e nomi nel 77, indirizzo inventato nella prova della guardia nel 79 |
| 39 | nel kit 77 | skill dell'account «solo nome» (`security-review` no: resta nostra, riga H) |
| 40 | nel kit 77 | «da solo» legge meglio Mario |
| 41 | nel kit 77 | numero di una scheda chiusa |
| 42 | solo qui | prova temporanea; il codice sta in `turno-breve.py`, spento di serie (riga I) |
| 43 | nel kit 77 | registro e prezzi. `tools/registro.py` e la sua prova erano fuori dal pacchetto di RVC: viaggiano da qui interi (riga F), dividerlo non serve |
| 44 | nel kit 77 | `piano.py`: ordine in testa e poi una domanda |
| 45 | nel kit 77 | prove 4 alla volta |
| 46 | nel kit 77 | «mai meccanica su Fable» (interruttore spento di serie) |
| 47 | nel kit 77 | risposte a misura di telefono (interruttore spento di serie) |
| 48 | nel kit 77 | tetto nel brief e rapporto a strati |
| 49 | solo qui | sentinella «kit non caricato»: serve il plugin «kit» |
| 50 | solo qui | seconda guardia: `tools/test-kit-guardia.py` e il blocco `GUARDIA_DEL_KIT` nella prova della guardia |
| 51 | nel kit 77 | la regola, nella skill `domande`. Il codice in `da-solo.py` non esiste né qui né in RVC: è il passo P8 di C10, non una correzione da portare |
| 52 | rimasta | «LAVORO FINITO» con la riga «🧠 Sforzo»: 🔴 riga B; in `da-solo.py` è unita alla correzione E714 di RVC |
| 53 | rimasta | nome della catena di più parole: 🔴 riga C |
