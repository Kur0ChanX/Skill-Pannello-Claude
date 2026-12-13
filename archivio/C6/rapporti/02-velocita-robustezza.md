# 02 · Velocità e robustezza degli hook e degli strumenti del kit

Stesura del 13/12 pomeriggio (ripresa di un lavoro interrotto alle 07:10). Solo studio: nessun file del repo toccato, tranne questo.

**Come rifare le misure.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/02-velocita-robustezza; cd $S`. Dal registro vero della chat (sola lettura): `python3 -I reg_durate.py`, `reg_stop_muro.py`, `reg_stop_corr.py`, `reg_blocchi.py`, `mappa.py`. Banco sulla COPIA del repo (`$S/progetto`, casa e cartella temporanea finte, niente push): `python3 -I mini.py` (oggi contro centralino), `python3 -I pavimento.py`. I file `banco-*.json` e `prove-uscita.txt` sono del lavoro delle 07:05 (copia del repo delle 06:50): li ho letti e controllati dove dico «rifatto», non rilanciati tutti (`banco.py` non parte più: mancano `scenari.json` e `registro.jsonl`).

**In una riga.** Gli hook sono veloci (0,1–0,2 secondi a strumento, 0,3 a fine turno): lì non c'è niente da guadagnare, e il «centralino» non conviene. Il tempo vero si perde nei **blocchi di fine turno** (28% dei turni, un giro in più ogni volta). Il buco di robustezza più serio: la guardia rotta si spegne in silenzio.

## 1. Misure

| Cosa | Numero | Da dove |
|---|---|---|
| Bash: 7 hook prima + 7 dopo | 68–93 ms + 88–108 ms = circa 0,16–0,20 s (commit con push: 195 + 111 ms) | `banco-bash-*.json`, rifatto con `mini.py` |
| Edit: 2 + 8 hook · Write: 3 + 8 | 36 + 95 ms · 37 + 158 ms | `banco-edit.json`, `banco-write.json` (07:08) |
| Read: 1 + 3 hook · Grep, Glob, Agent, Skill: solo 3 dopo | 38 + 44 ms · 41–44 ms | `banco-read.json`, `mini.py` |
| Messaggio di Mario: 6 hook | 162 ms (scorta msg 130) | `banco-prompt.json` (07:07) |
| Fine turno: 15 hook del kit + 1 dell'ambiente | 284–358 ms di muro sul banco | `banco-stop.json`, `mini.py` |
| Fine turno nel registro vero, 102 volte | per hook mediana 103–275 ms; somma mediana 2.682 ms, massimo 3.971 | `reg_durate.py` |
| Gli hook partono insieme (4 processori) | somma delle durate «insieme» sul banco 2.607 ms = somma vera 2.682 ms; da soli sarebbero 802 ms | `banco-stop.json` + `reg_durate.py` |
| Muro dal registro (ultimo messaggio → riga degli hook) | 2.462 ms, ma legato poco alla somma (0,29): misura non buona, non la uso | `reg_stop_corr.py` |
| Il «pavimento» di ogni hook | `sh` + `python3 -I` vuoto 17,1 ms; `import json, os, re, sys` +13,1; `subprocess` +15,5: 30 ms fissi su 30–50 | `pavimento.py` (carico 2,3) |
| Avvio o ripresa (17 volte) | `kit-check` mediana 2.324 ms (max 3.553), `avvio-check` 1.552 (max 2.733) | `reg_durate.py` |
| Dopo un riassunto (6 volte) | ponte `dopo` 636 ms, `dopo2` 384 ms | `reg_durate.py` |
| Fine turno BLOCCATI da un hook | 29 su 102 (28%): titolo-giallo 17, controllo git dell'ambiente 8, promesse 7, notifiche-lette 4, domande-chiare 3 | `reg_blocchi.py` |
| Costo del giro in più (28 casi) | mediana 10 s e 478.844 token riletti; in tutto 435 s, 32.498 token scritti, 14.251.914 riletti | `reg_blocchi.py` |
| Tempo di tutti gli hook di fine turno, per confronto | 102 × 0,3 s = circa 31 s (stima) | righe sopra |
| Chiamate di strumenti nella chat | 668, di cui Bash 469 | registro, conteggio mio |
| Prove `tools/test-*.py` | 51 in 192 s: 50 verdi, 1 rossa (`test-guardia`, 1 su 183) alle 07:05 sulla copia vecchia | `prove-uscita.txt` |
| `test-guardia` rifatta alle 13:25 sul repo di adesso | 265 su 265 verdi, 11,8 s | `python3 -I tools/test-guardia.py` con casa e tmp finti |
| Le 4 prove più lente | scorta 28,5 s · avvio-check 26,7 · hook-vivi 21,4 · scarica-kit 17,4 = 94 s su 192 | `prove-uscita.txt` |
| Prove che toccano il repo | 0 su 51 (file nuovi, tolti, cambiati nella copia: 0; casa finta: 0) | `prove-esito.json` (07:05) |
| Cartelle temporanee lasciate dalle prove | 66 a giro, da 10 prove; in `/tmp` adesso 416 cartelle `tmp*`, 46 MB, 356 di oggi | `prove-esito.json`, `ls -d /tmp/tmp*` |
| Hook senza una prova col suo nome | 1: `fable_segno.py` (è una libreria, nominata in 3 prove) | ciclo sui nomi |
| Strumenti mai nominati in una prova | `consegne_scheda.py`, `taglia-foto.py` | ciclo sui nomi |
| Comandi con `2>/dev/null \|\| true` | 39 su 57 | `grep -c` su `.claude/settings.json` |
| Commit «Scorta automatica» | 139 su 209 di oggi; 290 su 455 in tutto (64%) | `git log --format=%s` |

## 2. Trovate

**02-1 · difetto · La guardia rotta si spegne in silenzio.**
PROVA: copia finta con un errore di scrittura (`$S/rotta/guardia.py`), stesso comando di `settings.json` (`python3 …/guardia.py 2>/dev/null || true`), ingresso `git push --force origin main`: codice 0, uscita vuota, cioè «passa». La guardia sana, stesso ingresso: `permissionDecision: deny`.
Causa: `|| true` va bene per gli avvisi, non per l'unico hook di sicurezza. Oggi la difesa c'è solo quando gira `tools/test-hook-vivi.py` (lo dice la sua riga 2-3); in mezzo restano i 44 `permissions.deny`.
Rimedio: in `.claude/settings.json`, solo per la guardia, al posto di `|| true`: `|| echo '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"Guardia rotta: riparala (python3 -I tools/test-guardia.py)"}}'`. La guardia sana esce sempre con 0 (`guardia.py:75`, unico `sys.exit`), quindi il ramo scatta solo se è rotta o va in tempo limite. Si ripara con Edit, che la guardia non filtra. Una prova in più in `test-hook-vivi.py`: guardia finta rotta → «deny».
valore 4 · costo 1 · rischio 2 (se manca python, Bash resta chiuso: ma allora non gira niente).

**02-2 · difetto · I file degli aiutanti fanno bloccare la fine del turno.**
PROVA: `reg_blocchi.py`: 8 blocchi del controllo git dell'ambiente (hook 16: «uncommitted changes» 5, «untracked files» 3); adesso sono 10. Nei giri dopo, `git status` mostra `archivio/C6/rapporti/13-…md`, `archivio/C6/correzioni/titoli.md`, `avvisi.md`, `aiutanti.md`: file scritti dagli aiutanti mentre il capo chiudeva. In tutti gli 8 il giro dopo fa `git add/commit/push` (8 su 8). Ogni giro: 10 s e circa 480.000 token riletti (mediane di tutti i blocchi).
Causa: ipotesi quasi certa (i nomi dei file lo dicono, non ho rifatto il caso): l'aiutante scrive nel repo, il capo chiude il turno prima del commit. Non è una gara con `scorta.py stop` (girava nello stesso momento, 251–383 ms, e non c'entra).
Rimedio: nel copione degli aiutanti (`archivio/C6/copioni/audit-kit-1.js` e skill `chat-parallela` «Aiutanti»): il rapporto si scrive nello scratchpad; lo copia e lo salva il capo in un colpo (lo fa già `salva.sh`).
valore 3 · costo 1 · rischio 1.

**02-3 · difetto (costo) · I blocchi di fine turno costano 14 volte gli hook.**
PROVA: tabella: 435 s e 14,25 milioni di token riletti per 28 giri in più, contro circa 31 s di hook. Il primo è `titolo-giallo` (17).
Rimedio: quello del rapporto 01 (il titolo giusto suggerito da `titolo-forma.py`): non lo ripropongo. Qui solo l'ordine: ogni millisecondo tolto agli hook vale meno di un blocco evitato.
valore 4 · costo 0 (è già nel 01) · rischio 1.

**02-4 · ipotesi smontata · Il «centralino» (un processo solo per evento) non conviene.**
PROVA: `mini.py`, 7 giri, prototipo `centralino_prova.py` (esegue gli hook in fila nello stesso python):

| Evento | Oggi (insieme) | Centralino | Con codice già compilato |
|---|---|---|---|
| Bash prima, 7 hook | 93 ms | 66 | 49 |
| Bash dopo, 7 hook | 108 ms | 98 | 72 |
| Read dopo, 3 hook | 41 ms | 63 | 49 |
| Fine turno, 15 hook | 358 ms | 474 | 471 |

Guadagno: al massimo 80 ms a Bash; perde 8–22 ms su Read, Grep, Glob e circa 115 ms a ogni fine turno (i lavori con git vanno in fila: scorta 100 ms, foto-chieste 82, domande-chiare 53, notifiche-lette 47). Su tutta la chat: 469 Bash × 80 ms = 38 s guadagnati, 102 × 115 ms = 12 s persi.
Fattibile? Sì, ma con trappole viste nel codice: `riquadro-sessioni.py:198,203` chiude con `os._exit(0)` (ucciderebbe tutti: il prototipo lo salta); `avvio-check.py:1096` usa `signal.alarm`; 4 hook girano senza `-I` perché importano i fratelli; un solo tempo limite per tutti (oggi 10–90 s l'uno) e un hook lento porterebbe giù anche la guardia; 11 hook di fine turno bloccano con codice 2 e testo proprio, da fondere. Kit: `estrai-kit.py:263` non sovrascrive mai `settings.json` dei progetti (ogni progetto andrebbe migrato a mano) e `test-hook-vivi.py` vuole ogni hook collegato in `settings.json`.
Non rifatto: il confronto delle uscite hook per hook (`confronta.py`); nel mio giro nessuna eccezione.
valore 1 · costo 4 · rischio 4. **Non farlo.**

**02-5 · difetto · 8 prove non puliscono le loro cartelle temporanee.**
PROVA: `mkdtemp` in 28 prove, 8 senza `rmtree` né `TemporaryDirectory` (es. `test-cerca-chat.py` 4 e 0, `test-spreco-token.py` 7 e 0, `test-ora-futura.py` 2 e 0, `test-numeri-doppi.py` 1 e 0); 66 resti a giro; in `/tmp` 416 cartelle, 46 MB.
Rimedio: dopo ogni `mkdtemp` di quelle 8: `atexit.register(shutil.rmtree, cartella, True)`.
valore 2 · costo 1 · rischio 1.

**02-6 · difetto · Una prova saltata conta come verde.**
PROVA: `prove-uscita.txt` riga 1: `test-allineamenti.py rc=0 0,1 s «SALTATA: niente browser» (Playwright non c'è)`. La regola «la grafica si MISURA» qui non è provata da niente.
Rimedio: la prova esce con un codice suo (es. 3) quando salta, e il giro delle prove stampa «SALTATE: n» nel totale, mai tra le verdi.
valore 3 · costo 1 · rischio 1.

**02-7 · difetto minore · Due hook bloccanti senza tempo limite.**
PROVA: `mappa.py`: `handoff-check.py stop` (fine turno) e `foto-check.py` (a ogni Read e SendUserFile) non hanno `timeout` né `|| true`. Resta il tempo predefinito di Claude Code (ipotesi: non l'ho verificato). Durate vere: 38–52 ms, mai un guasto nel registro.
Rimedio: `"timeout": 10` sui due comandi in `settings.json`.
valore 2 · costo 1 · rischio 1.

**02-8 · idea · Le prove in parallelo.**
PROVA: 192 s in fila, 4 prove fanno metà del tempo, nessuna tocca il repo. Stima (non misurata): 4 insieme, circa 60–70 s. Ipotesi da provare prima: che non si pestino sul lucchetto di `regole-prove.py` e sulle porte.
valore 2 · costo 2 · rischio 2.

**Guardato, niente da fare.** File di stato: `turno-breve-*.json` e `file-snelli-*.json`, uno per sessione (12 + 12 in `/tmp`), piccoli, muoiono col contenitore; il registro della scorta ha il tetto (`scorta.py:41`, 40 voci). Avvio: 2,3 + 1,6 s solo ad avvio e ripresa. Tempi interni di `kit-check` (20 s) e `avvio-check` (80 s) stanno sotto quelli degli hook (30 e 90 s). Nessun `except:` nudo negli hook.

## 3. Ordine consigliato

1. 02-1 guardia che non si spegne in silenzio (una riga in `settings.json` + una prova).
2. 02-2 aiutanti che scrivono nello scratchpad (una frase nel copione e nella skill).
3. 02-6 prova saltata che non conta come verde.
4. 02-7 tempo limite ai due hook; 02-5 pulizia delle cartelle temporanee.
5. 02-8 prove in parallelo, solo se il giro pesa. 02-4 centralino: no.

`settings.json`, `test-hook-vivi.py` e le prove sono file del kit: le correzioni vanno portate anche alla fonte del kit.

Non guardato: il giro intero delle 51 prove sul repo di adesso (solo `test-guardia`); gli hook di avvio, `PreCompact` e `PostModelSwitch` sul banco (solo le durate del registro); l'hook git dell'ambiente (non ho trovato dove è scritto); `scarica-kit.py` oltre un `grep`; il tempo predefinito degli hook in Claude Code.
