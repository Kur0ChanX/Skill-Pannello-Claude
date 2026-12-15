# Fatti di codice per il piano

## 1. foto-chieste.py (Stop, settings.json:173)
Prova: `python3 -I tools/test-foto-chieste.py`. Uscita 2 = ferma; errore qualunque, `stop_hook_active` (350), niente `archivio/` o sezione 0 (231): 0.
| Ferma quando | Condizione | Riga |
|---|---|---|
| Foto aperte | `aperte()` non vuoto: foto/video (MEDIA 40) aggiunti o rifatti da MIEI commit del reflog (`commit:`, 42) dopo l'inizio trascrizione, non `non_per_mario`, non citati, non nella memoria, non `mandata` | 227-252, 366-370 |
| Riga di oggi senza «📮 B<n>» | `senza_scheda()`: righe `- gg/mm · ...` di «## 0. Aspetta Mario» con data = oggi e senza `📮\s*B\d+\b` (48-49); spenta se `.claude/progetto.json` `pagina_da_fare` != true | 323-335, 312-320, 357-360 |
| Altro | non trovato | |
- «Non per Mario» (`non_per_mario` 155): un pezzo del percorso contiene «mario», o una cartella (non il file) e` `lavoro`/`rapporti`/`collaudo` (46), o il nome inizia `lavoro-`.
- «Mandata» (`mandata` 187; `leggi_trascrizione` 71): chiamata `SendUserFile` `input.files` non in errore; a posto se stesso percorso (non se rifatta), o dopo la nascita (tolleranza 5 s, 51) stessa cartella o nome uguale/`<nome>-...`.
- «Citata» = a posto (`citata` 171): percorso `archivio/...` (41) nella sezione 0 (`SEZIONE_0` 44) di `docs/DA-FARE.md`; memoria `.git/foto-chieste.json` come `percorso@blob` (206, 144).
- Funzioni: `aperte(progetto, trascrizione)` 227; `senza_scheda(progetto)` 323; `sezione_zero(progetto)` 161; `non_per_mario(foto)` 155; `citata` 171; `mandata` 187.
- Modi (338-374): nessuno = hook; `--aperte [--trascrizione FILE]` stampa `<cartella>/ (<n> file)`, uscita 1 se ce ne sono; `--arretrati [GIORNI=14]` stima, uscita 0.

## 2. foto-check.py (PreToolUse, matcher `SendUserFile|Read`, settings.json:346-351)

Prova: `python3 -I tools/test-foto-check.py`. Nega con uscita 2 e «FOTO BLOCCATA» su stderr (209-211).

| Strumento | Condizione che nega | Riga |
|---|---|---|
| Read di immagine (.png .jpg .jpeg .webp .gif) | token = ceil(w/28)*ceil(h/28) (max 4784) > TETTO_TOKEN 1600 | 153-164, 75-77, 34 |
| Read, misure illeggibili | peso > 40000 byte | 165-172, 33 |
| SendUserFile, PNG | larghezza < 700 (LARGHEZZA_MIN 26) | 187 |
| SendUserFile, PNG | altezza > 2,2 x larghezza (RAPPORTO_MAX 27) | 189 |
| SendUserFile | nomi con `prima|before` E `dopo|after` (regex 28-30) senza `confronto|compare` | 194 |
| SendUserFile, B77 | `foto_non_misurate` 125-144: foto non «nonapp» nel nome, nuova (non in git o modificata, `foto_nuova` 113), con mtime >= ultimo cambio grafica, e `ultima_misura` < ultimo cambio | 191-199 |

Misura vs CSS: `ultimo_cambio_grafica` (92-102) = max mtime su disco dei file di `git ls-files -com` su GRAFICA = `app/src/*.css`, `app/src/**/*.css`, `app/src/ui`, `app/src/ospite` (riga 80). `ultima_misura` (105-110) = `.git/allineamenti.json` campo `ultima` (millisecondi /1000). Se nessun cambio o misura >= cambio: nessun blocco (139). Solo se esiste `.git` (198). Nome con `non-?app` (riga 81) salta.


## 3. nastro-check.py (Stop :163) e giri-fermi.py (Stop :148)
Prove: `python3 -I tools/test-nastro-check.py`; `python3 -I tools/test-giri-fermi.py`.
nastro-check: scatta se nel turno c'e` un tool `(?:^|__)merge_pull_request$` (21, 97). Ferma una volta (uscita 2, 103-114) se manca una di due cose: (a) `riga_online()` (73-86) non None e la data `gg/mm` di oggi (`oggi()` 62, Roma, env `NASTRO_OGGI`) non e` nella riga (102): la riga e` la prima che, sotto l'intestazione esatta `## Nastro delle versioni` (24) fino al prossimo `## `, inizia (lstrip) con `🚀 Online:`; formato dal messaggio (108): `🚀 Online: v<N> · <segno e catena> · gg/mm <ora> · <3 parole>` (`🧪 In prova`/`⏳ Dopo`: non lette dal codice; `pr/SKILL.md:28`); (b) nessun `PushNotification` (22) con «🚀» negli input (103). Senza `docs/DA-FARE.md` solo (b).
FATTO: `docs/DA-FARE.md` di questo repo NON ha la sezione `## Nastro delle versioni` (sezioni: `## 0.` riga 13, `## 1.` 19, `## 2.` 21, `## 3.` 23); `🚀 Online` non trovato. Con file presente e riga assente `riga_online` da` `''` e il hook ferma.
giri-fermi (hook): non legge `docs/DA-FARE.md` (non trovato). Ferma (uscita 2, riga 94) se c'e` un push recente su un file d'innesco (`gf.locale()`; senza attesi: 0, 68) e dopo rilettura fino a `GIRI_FERMI_ATTESA`=40 s (passo 8 s, 74-79): GitHub non letto (80-83) o stato nuovo non ancora detto (`nuove_soltanto`, memoria `.git/giri-fermi-detti.txt`, 85-87). Soglie in `tools/giri-fermi.py`: SOGLIA 300 s (31), VECCHIO 3600 (32), MACCHINA 180 (33); esiti 10 = attesa, 20 = fermo (36).

## 4. promesse.py (Stop :168)
Prova: `python3 -I tools/test-promesse.py`.
| Modo | Effetto | Riga |
|---|---|---|
| (nessuno) | hook: uscita 2 se il messaggio finale promette al futuro senza voce 👁 con >= 2 parole in comune; una volta per frase (`.git/promesse-viste.json`) | 246-261, 304-308 |
| `--aperte` | una riga per voce: `N · titolo · lo vedi: .. · prova: .. · chi` | 283-301 |
| `--aperte --breve` | una riga: numero + 5 piu` vecchie + 5 piu` nuove | 284-297 |
| `--lotto [N=10]` | le N piu` vecchie (`numero_voce`), `i. N · titolo · lo vedi · prova · chi` | 273-282 |
| `--controlla` | difetti, uscita 1; sennò «PROMESSE: in ordine (n voci...)» | 266-272, 124-156 |
- Voce 👁 riconosciuta (`aperte` 105): riga di tabella markdown (`righe_tabelle` 84; salta separatori e intestazione `N`), colonna 1 = numero (`C9`), colonna 2 contiene `👁\s*Lo vedi` (28), titolo = primo `**..**` (76), chi = colonna 3. «Lo vedi» valido (`LO_VEDI` 74): `👁 Lo vedi: <dove> · prova: <prova>`. Dalla C558 `dove` ha >= 2 `→`/`›` (133-136); dalla C591 le 🔴/🟠 in `atlante/atlante.json` › `lavoriFacili` (138-153).
- Chiusa: il codice la CONTROLLA soltanto. In `docs/DA-FARE-FATTE.md` una riga con `👁\s*(?:Lo vedi|Visto)` (29) deve avere `VISTO` (75): `👁 Visto da Mario:` + (`archivio/<percorso>` | `lettura` | hash 8-40 esadecimali) (155-157). Spostamento delle righe da DA-FARE a FATTE: non fatto da promesse.py (non trovato; `file-snelli.py:150` dice che il finito va in `docs/DA-FARE-FATTE.md`).
- Funzioni: `aperte(progetto)` 105, `controlla(progetto)` 124, `numero_voce(v)` 118, `righe_tabelle(testo)` 84.

## 5. Dopo `merge_pull_request` (unione-pr/SKILL.md righe 22-26; pr/SKILL.md:28-29)
| # | Comando/strumento | Riga |
|---|---|---|
| 1 | `merge_pull_request` squash, `commit_title` = titolo PR + « (#N)», `commit_message` corto della chat, mai «[skip ci]» | unione-pr:23 |
| 2 | `gh api "repos/{owner}/{repo}/actions/runs?head_sha=<sha di main>" --jq .total_count` > 0 dopo ~20 s; se 0 `gh workflow run pubblica-app.yml --ref main` (+ `firebase-regole.yml`/`cloudflare-worker.yml` se toccati) | unione-pr:24 |
| 3 | SUBITO: `git fetch origin main && git merge origin/main`, poi push del ramo di lavoro | unione-pr:25, pr:29 |
| 4 | Conflitti: fermarsi e spiegare a Mario | unione-pr:26 |
| 5 | Nastro: 3 righe in cima a `docs/DA-FARE.md` (`🚀 Online:`, `🧪 In prova:`, `⏳ Dopo:`), stesso turno, commit e push | pr:28 |
| 6 | PushNotification `🚀 v<N> online · <segno> <Nome> <numero> · <3 parole>` | pr:28 |
| 7 | Una riga a Mario; `python3 -I .claude/hooks/promesse.py --aperte`, chiuse solo con prova dal sito vero | pr:28-29 |
- `git diff <punta prima del merge> HEAD` = vuoto (E256): solo in `pr/SKILL.md:51`, lezione, non nei passi. Cambio del titolo chat dopo l'unione: non trovato (pr:28 cita solo «· v<N> in prova»).

## 6. Skill foto (`.claude/skills/foto/SKILL.md`, 47 righe)
- Browser: Playwright `executablePath: '/opt/pw-browsers/chromium'`, `deviceScaleFactor: 2`, una schermata per foto 390x844 -> 780x1688; PC in fasce <= ~1100 px, confronti <= 2400 px (7-11).
- Taglio: `python3 -I tools/taglia-foto.py <foto.png> <cartella>`, pezzi <= ~1100 px (13); max 4 pezzi per messaggio «1 di 4», una chiamata dello strumento dei file (14). Copia piccola per me: <= 1600 token, `convert -resize 1000x1000` (15).
- Scritta in alto (20-26): fondo pieno, `PRIMA · VECCHIA` grigio, `DOPO · NUOVA` verde, `DI LAVORO · non è da guardare` giallo, nello script che crea l'immagine; foto per altri senza striscia (E664, 26).
- Confronto: `python3 -I tools/confronta-foto.py <prima> <dopo> [uscita] --testo "..."` (`--zona x,y,l,a`; esce 1 se uguali) 28-34. Video: `tests/e2e/video.js` 37-39, tetto 1 MB, ffmpeg oltre ~900 KB (40).
- Cartelle (17): da tenere in `archivio/` con commit; ricevute da Mario: nome/cartella con «mario»; di lavoro: sottocartella `lavoro/`; non da tenere: scratchpad. Regola dei nomi `archivio/C<n>/`: non trovato nella skill (esempio reale `archivio/C1/mario-2026-12-12-0915-telefono-riga-ok.jpg`, `docs/DA-FARE-FATTE.md:3`).
- Programmi nominati: `tools/taglia-foto.py` ESISTE, `tools/confronta-foto.py` ESISTE; `tests/e2e/video.js` NON esiste (`tests/` assente). Prove: `python3 -I tools/test-confronta-foto.py`, `test-foto-check.py`, `test-foto-chieste.py`.

## 7. Kit
Prove: `python3 -I tools/test-per-il-kit.py`, `test-scarica-kit.py`, `test-estrai-kit.py`, `test-kit-check.py`.
| Programma | Argomenti e uscite | Scrive | Riga |
|---|---|---|---|
| per-il-kit.py | niente = scrive la patch; `--controlla` = non scrive. 0 a posto, 1 da rifare, 2 niente installazione | `docs/per-il-kit/TUTTO-dal-kit-<N>.patch` (N da «Kit N» in `docs/kit-progetto/VERSIONE`, «x» se manca) | 105-131, 58 |
| scarica-kit.py | `--versione`, `--cartella <dir> [--indipendente]`, `--leggi <percorso>`. 0, 2 chiave/404, 3 rete/pacchetto; con `--leggi` 1 e 4 | solo `<dir>`; stampa i percorsi e «Scaricato: <versione>, <n> parti» | 7-18, 97-150 |
| estrai-kit.py | `<cartella parti>` (prova), `--scrivi`, `--anche-claude`, `--unito <p>`, `--diff <p>`. 0, 1 con «DA UNIRE», 2 parti rotte/dentro il progetto | con `--scrivi` file fuori da `.claude/`, `<file>.prima-del-kit`, `.gitignore`, `VERSIONE` per ultima | 8-27, 355-383 |
- Patch (per-il-kit.py:101): `git diff --binary --full-index --no-renames <base> HEAD -- <file>`; base = ultimo commit che ha scritto `docs/kit-progetto/INSTALLATO.txt` (54); file = INSTALLATO.txt + nuovi in hooks/skills/agents + altri nuovi citati in `docs/per-il-kit/LEGGIMI.md` (`file_del_kit` 63). «Vecchia» = testo su disco != testo appena calcolato (121-123).
- Lanciato `python3 -I tools/per-il-kit.py --controlla` (sola lettura): 0,30 s, uscita 1, «TUTTO-dal-kit-76.patch da rifare ... (77 file del kit cambiati)».
- kit-check.py (settings.json:55): «KIT NUOVO nella fonte del kit» riga 95 in `controlla_rvc` (78): esegue `tools/scarica-kit.py --versione` (timeout 20 s, 83-84), avvisa se `numero(m) > qui` (92); uscita 2 dello script = «ATTENZIONE kit» (88). Non guarda patch ne` `docs/per-il-kit/` (grep «per-il-kit», «patch», «LEGGIMI»: nessun risultato).

## 8. .gitattributes e driver
`.gitattributes` (10 righe): `docs/ULTIMO-MESSAGGIO.md`, `docs/ULTIMO-MESSAGGIO-PARALLELA.md`, `docs/ULTIMA-RISPOSTA.md`, `docs/ULTIMA-RISPOSTA-PARALLELA.md` `merge=scorta`; `docs/MESSAGGI-MARIO.md`, `docs/MESSAGGI-MARIO-PARALLELA.md` `merge=registro`; `archivio/messaggi-mario/*.md` `merge=archivio`; `.claude/settings.json` `merge=impostazioni` (+2 righe di commento). Uguale a `ATTRIBUTI` avvio-check.py:473-477; `attributi_mancanti()` 480 avvisa se mancano (chiamata 1153).
Driver registrati da `driver_scorta()` (avvio-check.py:460-470, chiamata 1140):
| Driver | Comando | Effetto | Riga |
|---|---|---|---|
| scorta | `python3 -I .claude/hooks/scorta.py unisci-scorta %O %A %B` (ripiego `cp %B %A`) | vince la data piu` nuova della prima riga | 56-58, 464, scorta.py:1001 |
| registro | `scorta.py unisci-registro %O %A %B` | voce per voce | 466, scorta.py:997 |
| archivio | `scorta.py unisci-archivio %O %A %B` | come registro, senza tetto | 468, scorta.py:999 |
| impostazioni | `python3 -I tools/unisci-json.py %O %A %B` | tre vie chiave per chiave, JSON valido | 470 |
Driver per `docs/DA-FARE.md`: NON c'e`. Prove: `python3 -I tools/test-avvio-check.py`, `test-unisci-json.py`, `test-scorta.py`.

## 9. ponte-riassunto.py e turno-breve.py
ponte-riassunto (settings.json: `prima` PreCompact :99-104 timeout 30; `dopo` :85 e `dopo2` :90 SessionStart `compact`; main 929):
- `.claude/riassunti/<catena>.json` scritto da `_salva_versioni(rel, d)` (475, `open(..., 'w')` 480), chiamata da `versione_chat` (499), `riserva_prossima` (515), `versione_r` (540). NON dal PreCompact `prima`. Chiamanti: `ponte-riassunto.py:696` (`parte_a`, SessionStart `dopo`), `titolo-forma.py:153,160`, `tools/consegne.py:407`. Contenuto `{r, prossima, sessioni:{id:{base,r}}}` (449-452).
- PreCompact `prima` (945-956): `cc.salva_storia(...)` e `prepara(cc, ingresso)`, poi stampa ISTRUZIONI; `cc` = `tools/cerca-chat.py` caricato con importlib (167-175). Altri programmi lanciati in `prima`: nessuno. `lancia()` (69) esegue `avvio-check.py --aspettano`, `promesse.py --aperte` (755, 762) e `tools/consegne.py miei` (902), solo in SessionStart/`erede`.
- Prove: `python3 -I tools/test-ponte-riassunto.py` (anche `test-avvio-check.py`, `test-handoff-check.py` lo citano).
turno-breve (Stop `stop` :178; PostToolUse `tool` :376; prova `python3 -I tools/test-turno-breve.py`): SOGLIA 20 min (19; env `TURNO_MINUTI` 44; test 59); RIPETI 5 min (20, 59); testo intero ogni INTERO 30 min (21, 61), altrimenti riga corta; PAUSA 15 min senza strumenti = turno nuovo (22, 56). Tace per `agent_id` (35-36) e `toolu_plugin_` (37-38). Tace con comando in sottofondo o aiutante aperto: non trovato (il codice non legge processi).
