# Fatti di codice per il piano

## 1. foto-chieste.py (hook Stop; settings.json:173)

Prova: `python3 -I tools/test-foto-chieste.py`. Uscita 2 = ferma; ogni errore = uscita 0 (foto-chieste.py:371-374).

| Motivo che ferma (uscita 2) | Condizione esatta | Riga |
|---|---|---|
| Foto aperte | `aperte()` non vuoto: foto/video (MEDIA riga 40) aggiunti o rifatti da MIEI commit del reflog dopo l'inizio della trascrizione, non `non_per_mario`, non citati in sezione 0, non nella memoria, non `mandata` | 227-252, 366-370 |
| Riga di oggi senza «📮 B<n>» | `senza_scheda()`: righe `- gg/mm · ...` di «## 0. Aspetta Mario» con data = oggi (Roma) e senza `📮\s*B\d+\b`; non scatta se `.claude/progetto.json` ha `"pagina_da_fare"` diverso da true | 323-335, 312-320, 48-49 |
| Solo riga senza foto | `return 2 if riga_pagina` | 364-365 |
| Altro | non trovato. Silenzio (0): `stop_hook_active` (350), niente `archivio/` o niente sezione 0 (231), errore qualunque (374) | |

Come capisce «per Mario / di lavoro» (`non_per_mario`, 155-158): un pezzo del percorso contiene «mario», o una cartella (non il file) e` `lavoro`/`rapporti`/`collaudo` (DI_LAVORO riga 46), o il nome inizia con `lavoro-`. Sono «di questa sessione» (`foto_mie`, 118-141): reflog `-n 500`, voci `commit:`/`commit (amend|initial):` (riga 42) con indice reflog >= inizio; `git show --diff-filter=AM` su `archivio/`; stato M = «rifatta».

Come capisce «mandata» (`mandata`, 187-203; trascrizione letta in `leggi_trascrizione` 71-109): chiamata `SendUserFile` con `input.files` (esclusi gli esiti `is_error`). A posto se: stesso percorso (non se rifatta); oppure invio dopo la nascita del file (tolleranza 5 s, riga 51) con stessa cartella, o nome inviato uguale o `<nome>-...` (nome >= 4 caratteri).

Come capisce «citata» (a posto): `citata` 171-184: percorsi `archivio/...` (PERCORSO riga 41) nella sezione `^## 0\. Aspetta Mario` (riga 44) di `docs/DA-FARE.md`; vale file, cartella (solo se `p.count('/')>=2` per le sottocartelle) o prefisso. Memoria in `.git/foto-chieste.json` come `percorso@blob` (`memoria` 206, `impronte` 144).

Funzioni riusabili: `aperte(progetto, trascrizione)` 227 -> {cartella: n}; `senza_scheda(progetto)` 323 -> str|None; `sezione_zero(progetto)` 161; `non_per_mario(foto)` 155; `mandata(foto, mandati, progetto, rifatta)` 187; `citata(foto, citati, progetto)` 171; `foto_mie(progetto, inizio)` 118.

Modi (main 338-374): nessuno = hook Stop (JSON su stdin); `--aperte [--trascrizione FILE]` stampa `<cartella>/ (<n> file)` una per riga, uscita 1 se ce ne sono (343-350); `--arretrati [GIORNI]` (default 14) stima, uscita 0 (341-342).

## 2. foto-check.py (PreToolUse, matcher `SendUserFile|Read`, settings.json:346-351)

Prova: `python3 -I tools/test-foto-check.py`. Nega con uscita 2 e «FOTO BLOCCATA» su stderr (209-211).

| Strumento | Condizione che nega | Riga |
|---|---|---|
| Read di immagine (.png .jpg .jpeg .webp .gif) | token = ceil(w/28)*ceil(h/28) (max 4784) > TETTO_TOKEN 1600 | 153-164, 75-77, 34 |
| Read, misure illeggibili | peso > 40000 byte | 165-172, 33 |
| SendUserFile, PNG | larghezza < 700 (LARGHEZZA_MIN 31) | 181-182 |
| SendUserFile, PNG | altezza > 2,2 x larghezza (RAPPORTO_MAX 32) | 183-184 |
| SendUserFile | nomi con `prima|before` E `dopo|after` (regex 33-34) senza `confronto|compare` | 185-190 |
| SendUserFile, B77 | `foto_non_misurate` 125-144: foto non «nonapp» nel nome, nuova (non in git o modificata, `foto_nuova` 113), con mtime >= ultimo cambio grafica, e `ultima_misura` < ultimo cambio | 191-199 |

Misura vs CSS: `ultimo_cambio_grafica` (92-102) = max mtime su disco dei file di `git ls-files -com` su GRAFICA = `app/src/*.css`, `app/src/**/*.css`, `app/src/ui`, `app/src/ospite` (riga 89). `ultima_misura` (105-110) = `.git/allineamenti.json` campo `ultima` (millisecondi /1000). Se nessun cambio o misura >= cambio: nessun blocco (139). Solo se esiste `.git` (192). Nome con `non-?app` (riga 90) salta.

Funzioni riusabili: `misura(percorso)` 71, `misura_png` 36, `misura_jpeg` 47, `token_immagine(w,h)` 75, `ultimo_cambio_grafica(radice)` 92, `ultima_misura(radice)` 105, `foto_nuova(radice, percorso)` 113, `foto_non_misurate(file, radice)` 125.

## 3. nastro-check.py e giri-fermi.py (hook Stop: settings.json:163 e :148)

Prova: `python3 -I tools/test-nastro-check.py`; `python3 -I tools/test-giri-fermi.py`.

nastro-check.py: scatta solo se nel turno c'e` un tool che combacia `(?:^|__)merge_pull_request$` (riga 21, controllo 97). Ferma (uscita 2, una volta, 97-114) se manca UNA di due cose:
- nastro: `riga_online()` (73-86) non None e la data `gg/mm` di oggi (`oggi()` 62, ora Roma, finta con env `NASTRO_OGGI`) non e` nella riga (102). Riga cercata: la prima che, dopo l'intestazione esatta `## Nastro delle versioni` (riga 24) e fino al prossimo `## `, inizia (lstrip) con `🚀 Online:`. Formato atteso dal messaggio (108): `🚀 Online: v<N> · <segno e catena> · gg/mm <ora> · <3 parole>`, piu` righe `🧪 In prova` e `⏳ Dopo` (solo nel testo del messaggio, il codice non le legge). Se la sezione o la riga mancano: `''` quindi manca_nastro vero.
- notifica: nessun tool `(?:^|__)PushNotification$` (riga 22) con «🚀» nei suoi input (103).
Senza `docs/DA-FARE.md` (None) si controlla solo la notifica. Silenzio: `stop_hook_active` (94), errore (121).
FATTO: in `docs/DA-FARE.md` di questo repo la sezione `## Nastro delle versioni` NON c'e` (sezioni: `## 0.` riga 13, `## 1.` 19, `## 2.` 21, `## 3.` 23; grep «Nastro» e «🚀 Online» senza risultati). Citata solo in `.claude/skills/domande/SKILL.md:85` e `consegne/SKILL.md:28`.
Funzioni: `riga_online(progetto)` 73, `oggi()` 62, `strumenti_del_turno(percorso)` 39, `inizio_turno(voce)` 27.

giri-fermi.py (hook): non legge `docs/DA-FARE.md` (non trovato). Ferma (uscita 2, 94) se `gf.locale()` da` giri attesi (push recente su file d'innesco di un flusso; senza attesi: 0, riga 68) e dopo la rilettura (fino a `GIRI_FERMI_ATTESA` default 40 s, passo 8 s, 74-79): (a) lettura di GitHub fallita (`SystemExit`, 80-83); (b) stato nuovo non ancora detto (`nuove_soltanto`, memoria `.git/giri-fermi-detti.txt`, 85-87). Soglie in `tools/giri-fermi.py`: SOGLIA 300 s in coda/non nato (31), VECCHIO 3600 (32), MACCHINA 180 (33); esiti ATTESA 10, FERMO/NON NATO/FERMO A MANO/MACCHINA/MORTI 20 (36). Se esito 10 aggiunge «Non chiudere il turno cosi`» (89-92). Silenzio: `stop_hook_active` (56), strumento assente (60), secondo giro.

## 4. promesse.py (hook Stop settings.json:168)

Prova: `python3 -I tools/test-promesse.py`.

Modi da riga di comando (main 264-308):
| Modo | Effetto | Riga |
|---|---|---|
| (nessuno) | hook Stop: legge JSON da stdin, `stop()`; uscita 2 se il messaggio finale ha una promessa al futuro senza voce 👁 con >= 2 parole in comune; una volta per frase (`.git/promesse-viste.json`) | 246-261, 304-308 |
| `--aperte` | una riga per voce: `N · titolo · lo vedi: ... · prova: ... · chi` | 283-301 |
| `--aperte --breve` | una riga: numero + 5 piu` vecchie + 5 piu` nuove (solo se ci sono voci) | 284-297 |
| `--lotto [N]` | le N (default 10) piu` vecchie per `numero_voce`, formato `i. N · titolo · lo vedi: · prova: · chi` | 273-282 |
| `--controlla` | difetti, uscita 1 se ce ne sono, altrimenti `PROMESSE: in ordine (n voci...)` | 266-272, 124-156 |

Voce 👁 riconosciuta (`aperte` 105-115): riga di tabella markdown (`righe_tabelle` 84: righe che iniziano con `|`, salta separatori e intestazione con prima cella `N`/`N.`); colonna 1 = numero (es. `C9`), colonna 2 contiene `👁\s*Lo vedi` (SEGNO 28); titolo = primo `**...**` (76); chi = colonna 3. «Lo vedi» valido con `LO_VEDI` (74): `👁 Lo vedi: <dove> · prova: <prova>` (dove e prova senza `|`). Dalla voce C558 in su `dove` deve avere almeno 2 `→` o `›` (72, 133-136); dalla C591 le voci che iniziano con 🔴 o 🟠 devono essere in `atlante/atlante.json` › `lavoriFacili` se il file esiste (73, 138-153).
Voce chiusa: nel codice la chiusura e` solo CONTROLLATA, non eseguita. In `docs/DA-FARE-FATTE.md` una riga con `👁\s*(?:Lo vedi|Visto)` (29) deve avere `VISTO` (75): `👁 Visto da Mario:` + (`archivio/<percorso>` | `lettura` | hash esadecimale 8-40) (155-157). Nessuna funzione di promesse.py sposta le righe: «non trovato» (spostamento a mano; `file-snelli.py:150` dice che il finito va in `docs/DA-FARE-FATTE.md`). Nel repo le voci 👁 oggi sono in `docs/DA-FARE.md` (es. righe 6, 7, 9).
Funzioni riusabili: `aperte(progetto)` 105, `controlla(progetto)` 124, `numero_voce(v)` 118, `righe_tabelle(testo)` 84, `leggi(progetto, rel)` 97, `frasi_promesse(testo)` 159.

## 5. unione-pr e pr: cosa fare dopo `merge_pull_request`

Prove: nastro `python3 -I tools/test-nastro-check.py`; guardie dell'unione non trovate in un test dedicato (non cercato oltre).
Ordine in `.claude/skills/unione-pr/SKILL.md` (sezione «## Passi», righe 22-26) e `pr/SKILL.md:28-29`:
| # | Comando/strumento | Riga |
|---|---|---|
| 1 | `merge_pull_request` metodo `squash`, `commit_title` = titolo PR + « (#N)», `commit_message` corto scritto dalla chat, mai «[skip ci]» (la guardia blocca) | unione-pr:23 |
| 2 | `gh api "repos/{owner}/{repo}/actions/runs?head_sha=<sha di main>" --jq .total_count` > 0 dopo ~20 s; se 0 `gh workflow run pubblica-app.yml --ref main` (+ `firebase-regole.yml` / `cloudflare-worker.yml` se toccati); aspetta in sottofondo, guarda il sito vero | unione-pr:24 |
| 3 | SUBITO, prima di ogni altra modifica: `git fetch origin main && git merge origin/main`, poi push del ramo di lavoro | unione-pr:25, pr:29 |
| 4 | Conflitti: fermarsi e spiegare a Mario | unione-pr:26 |
| 5 | Nastro: 3 righe in cima a `docs/DA-FARE.md` (`🚀 Online:`, `🧪 In prova:`, `⏳ Dopo:`) nello stesso turno, commit e push | pr:28 |
| 6 | Notifica sul telefono (PushNotification) `🚀 v<N> online · <segno> <Nome> <numero> · <3 parole>` | pr:28 |
| 7 | Una riga a Mario; promesse: `python3 -I .claude/hooks/promesse.py --aperte`, chiuse solo con prova dal sito vero | pr:28-29 |
- `git diff <punta prima del merge> HEAD` = vuoto dopo `git merge origin/main` (E256): in `pr/SKILL.md:51`, nota di lezione, non nei passi.
- Titolo: cambio del titolo della chat dopo l'unione NON trovato in unione-pr/pr (solo nella forma «· v<N> in prova» del titolo di catena, pr:28). «unrelated histories»: `git fetch --unshallow origin` poi merge normale (unione-pr:29).
- Condizioni prima dell'unione: giro verde sull'ULTIMO commit, `head_sha` = `head.sha` (unione-pr:17-18).

## 6. Skill foto (`.claude/skills/foto/SKILL.md`, 47 righe)

Passi meccanici:
- Browser: Playwright con `executablePath: '/opt/pw-browsers/chromium'`, `deviceScaleFactor: 2`, una schermata per foto 390x844 -> 780x1688; PC in fasce altezza <= ~1100 px, confronti fino a 2400 px (righe 7-11).
- Taglio: `python3 -I tools/taglia-foto.py <foto.png> <cartella>`, pezzi <= ~1100 px, larghezza piena (riga 13); max 4 pezzi per messaggio, «1 di 4», una sola chiamata dello strumento dei file (14).
- Copia piccola per guardarla io: <= 1600 token, es. `convert -resize 1000x1000` (15); il blocco e` `foto-check.py`.
- Scritta in alto su ogni immagine che apro (righe 20-26): fondo pieno, `PRIMA · VECCHIA` grigio, `DOPO · NUOVA` verde, `DI LAVORO · non è da guardare` giallo; fatta nello script che crea l'immagine; foto per altri: senza striscia (E664, riga 26).
- Confronto: `python3 -I tools/confronta-foto.py <prima> <dopo> [uscita] --testo "..."`, `--zona x,y,l,a`; esce 1 se foto uguali (28-34).
- Video: `tests/e2e/video.js` `registra(page)`, `v.passo(...)`, `v.ferma(\`${process.env.FOTO}/<nome>.mp4\`, { lento: 0.5 })` (37-39); tetto 1 MB, oltre ~900 KB `ffmpeg -c:v libx264 -crf 30 -preset slow -pix_fmt yuv420p -an` (40).
- Cartelle (riga 17): da tenere in `archivio/` con commit (per Mario); ricevute da Mario: nome o cartella con «mario» (`foto-mario/`, `mario-….jpg`); di lavoro: sottocartella `lavoro/`; non da tenere: scratchpad. Schema di nome osservato (non scritto nella skill): `archivio/C1/mario-2026-12-12-0915-telefono-riga-ok.jpg` (`docs/DA-FARE-FATTE.md:3`). Regola dei nomi/cartelle `archivio/C<n>/` nella skill: non trovato.
Programmi di `tools/` nominati: `taglia-foto.py` ESISTE, `confronta-foto.py` ESISTE. `tests/e2e/video.js`, `tests/e2e/`: NON esistono (`tests/` assente); `tools/allineamenti.mjs` esiste (nominata da foto-check, non dalla skill). Prove: `python3 -I tools/test-confronta-foto.py`, `tools/test-foto-check.py`, `tools/test-foto-chieste.py`.

## 7. kit

## 8. .gitattributes e driver

## 9. ponte-riassunto e turno-breve
