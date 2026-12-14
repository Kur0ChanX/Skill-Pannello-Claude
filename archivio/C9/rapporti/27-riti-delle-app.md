# 27 · I riti delle app: cosa il piano «I riti li fa il codice» non vede (cercatore, 14/12/2026 21:36 ora italiana)

**Letto (a pezzi, con `grep -n` e `sed -n`)**: piano in `docs/lavori-in-corso/C9-ricerca-kit-intero.md` (righe 222-377: «Già deciso», P0-P16, D2-D6); skill `pr`, `unione-pr`, `minuti-github`, `foto`, `nuova-funzione` (intere); `domande` (righe con 👁, foto, lotti, Drive, scheda); `chat-parallela` e `consegne` (solo righe su attese, PR, versioni); `REGOLE.md` righe 34-74; testa di `foto-chieste.py`, `foto-check.py`, `cancello-fatto.py`, `giri-fermi.py`, `nastro-check.py`, `consegne-push.py`, `promesse.py`, `titolo-giallo.py`, `scorta.py`, `turno-breve.py`, `guardia.py` (righe 10-16, 374-390); `.claude/settings.json` (ordine degli hook); testa di `tools/scegli-giro.py`, `tools/allineamenti.mjs`, `tools/consegne.py`; rapporto 20 (righe 1-110), rapporto 24 (titoli e tabella); `pagina.json` e `qui.json` della scratchpad; `archivio/C9/misura/misura-progetto.py` (campi).
**Non letto**: il corpo del codice degli hook; skill di app che qui non ci sono (`i18n-sync`, `e2e-testing`, `design-system`); `tools/giro-partito.py` e `tools/prove-scelte.mjs` (non sono in questo repo); `docs/ERRORI-STORIA.md`; registri delle chat di RVC e Pronti in Tavola (stanno in un altro account).
**Legenda passi**: chiamate di Claude contate dai comandi scritti nelle skill = **stima**, non misura. «Scoperto» = nessun passo P0-P16 lo tocca.

## In una riga
Il piano copre bene la domanda (P5) e la promessa (P4), ma tutta la strada **foto → PR → giro → unione → nastro → sito vero → 👁 chiuso** è scoperta. Quattro hook di fine turno delle app (`cancello-fatto` n.2, `giri-fermi` n.6, `nastro-check` n.9, `foto-chieste` n.11) qui non hanno **mai** fermato un turno: in `qui.json` gli avvisi sono solo degli hook 5, 7, 8, 10, 16. Quindi i «64 blocchi» del rapporto 20 non dicono niente su di loro.

## 1. Inventario dei riti (dalla richiesta a «Mario la vede nell'app vera»)

| # | Rito | Scatta quando | Chi oggi (passi, stima) | Giudizio: dove sì / dove no | Quante volte (prova) | Errori citati | Passo del piano |
|---|---|---|---|---|---|---|---|
| 1 | Occhio critico | funzione nuova o cambiata (`nuova-funzione:10`) | Claude, 3-5 (grep «c'è già», righe nel file del lavoro, messaggio) | sì: 17 voci della tabella. No: il grep e la lista «file da toccare» (§2, righe 37-47) | non misurato | E207 E203-206 E184 E186 E214 | scoperto (`cancello-fatto.py commit` ricorda solo il «secondo sguardo») |
| 2 | Prove locali prima del push | ogni push di codice (`pr:22`, `REGOLE:71`) | Claude, 3-5 Bash (build, unità, regole, e2e della parte, `CI=true`) | sì: quale parte è toccata. No: lanciarle e leggerne l'esito | non misurato | E164 E185 E100 E103 E22 | scoperto (P15 = solo prove del kit) |
| 3 | Misura degli allineamenti | grafica nuova o cambiata, prima della foto (`nuova-funzione:55`) | Claude, 1-2; `foto-check.py` blocca la foto se la misura è più vecchia del CSS (B77) | sì: `data-allinea="libero"` col perché. No: la misura | non misurato | C531, B77 | scoperto |
| 4 | Foto e video per Mario | aspetto cambiato, domanda con foto (`foto:16`) | Claude o `fotografo`, 6-8: script Playwright, scritta PRIMA/DOPO, `taglia-foto`/`confronta-foto`, copia piccola + Read, commit in `archivio/`, SendUserFile | sì: cosa mostrare, «si vede in 2 secondi?» (`foto:32`), fotogrammi (E315 E317). No: misure, scritta, taglio, copia piccola, commit | RVC: 63 schede con foto su 147 in 4 settimane; Pronti in Tavola 8 su 257 (`pagina.json`) | E294 E313 E314 E433 E454 E284 E247 E435 E457 E498 E639 E664 | scoperto |
| 5 | Approvazione (domanda con foto) | ogni cosa che cambia l'aspetto prima della PR (`unione-pr:10`) | Claude, 7-9: numero, riga 📮, scheda, **foto caricata nella pagina** (`Artifact` publish `asset`, `domande:68`), titolo ❓, notifica, commit e push | sì: scelte e consiglio. No: tutto il resto | RVC: 27 decisive + 47 domande; risposta in 0,2 giorni (mediana), 18,2 al 90 % | E244 E632 E292 E140 E144 | **P5 in parte**: la foto caricata resta a mano |
| 6 | PR in bozza e ramo-copia | versione finita (`pr:24`, `unione-pr:11-14`) | Claude, 4-5: `git push X:versione-vNN`, `create_pull_request`, riga in `CHI-FA-COSA.md`, `git log -1` senza «[skip ci]» | sì: «la versione è finita?». No: il resto | una per versione; non misurato (indizi: v136 al 02/11, E257; PR #503, E256) | C148 E257 C413 E113 | scoperto (la guardia blocca solo `[skip ci]`) |
| 7 | Dove girano le prove e minuti | prima di segnare pronta (`minuti-github:18-20`) | già codice (`scegli-giro.py`, ~40 s) + Claude 2-3: etichetta, `giro-partito.py` dopo 3 min, minuti nelle consegne | no (decide il programma); sì solo la riga a Mario se «RIPIEGA» | una per versione | E516 E160 E163 E218 E473 E356 | scoperto |
| 8 | Pronta e controllo della partenza | PR segnata pronta (`pr:25`) | Claude, 2-3; `giri-fermi.py` ferma il turno se il giro non parte (E396) | no | una per versione e per giro rosso | E312 E83 E396 | scoperto |
| 9 | Attesa e lettura dell'esito | giro partito (`pr:26-27`) | Claude, 2-3 + sveglia; rosso → bozza, correzione, `worktree` + `cherry-pick` (5-8) | sì: perché è rosso. No: leggere, dire «fine giro alle HH:MM» | non misurato | E22 E328 | scoperto (P7/P8 parlano di attese in generale) |
| 10 | Unione | giro verde sull'ultimo commit (`unione-pr:22-26`) | Claude, 7-9: `merge_pull_request` con messaggio, controllo che la pubblicazione parta (`gh api`), rilancio, `fetch`+`merge origin/main`, `git diff` vuoto (E256), push, `send_message` all'altra chat | sì: le 2 righe del messaggio. No: tutto il resto | una per versione | E132 E31 E256 E19 E252 | scoperto (guardia: solo il messaggio) |
| 11 | Nastro + notifica 🚀 + titolo «vN in prova» | unione, PR aperta, versione passata (`pr:28`) | Claude, 3: Edit di 3 righe, PushNotification, titolo; `nastro-check.py` blocca | no (solo «3 parole») | una per unione | C371 | scoperto |
| 12 | Anteprima | ogni push che tocca l'app (`pr:14`) | la fa il flusso; Claude 1: indirizzo e cosa provare | sì: «cosa provare» | non misurato | — | scoperto (leggero) |
| 13 | Sito vero ed esiti su `main` | dopo l'unione (`pr:29`, `unione-pr:24`) | Claude, 3-5: attesa in sottofondo, sito, regole, Worker | sì: lettura dei dati veri. No: aspettare gli esiti | una per versione | E252 E328 | scoperto |
| 14 | Novità della versione | versione finita (`pr:23`, `nuova-funzione:44`) | Claude, 1-2 Edit in `versioni.js` (+ EN/RO) | sì: il testo. No: ≤130 caratteri (E164), niente permessi in «facile» (E136), ogni voce 👁 della versione dentro | una per versione | E164 E136 E210 | scoperto |
| 15 | Voce «👁 Lo vedi» alla promessa | frase al futuro (`REGOLE:44`) | `promesse.py` blocca; Claude 2-3 | sì: il percorso «A → B · Cosa devi vedere» | qui 18 blocchi in 3 giorni (rapporto 24:13) | C331 E206 C558 E574 | **P4** |
| 16 | Chiusura 👁 dopo la pubblicazione | versione online (`pr:29`) | Claude, 3-5 per voce: `promesse.py --aperte`, foto o lettura dal sito vero, spostamento in `DA-FARE-FATTE.md` | sì: la prova. No: spostare la voce | non misurato | — | scoperto (P4 registra, non chiude) |
| 17 | Lotti «👁» | ogni giorno, 10 o più (`domande:93`) | Claude + `fotografo`, ~5 per voce (lista, foto, scheda `controllo`, una per messaggio) | sì: la foto giusta. No: lista, scheda, riga | RVC: 48 schede «controllo»; Pronti in Tavola 54 (`pagina.json`) | E282 | P5 in parte (`--tipo controllo`), foto scoperte |
| 18 | File su Drive | file che Mario deve tenere (`domande:95-101`) | Claude, 5-10: `search_files`, cartelle, caricamento, `LEGGIMI.txt`, link | poco: nome della cartella | non misurato | — | scoperto |
| 19 | Consegne con PR e versione | fine sessione | già codice (`consegne.py fatti/controlla`, `foto-chieste.py --aperte`) | sì: stato e prossimo | ogni sessione | E131 | P3 in parte |
| 20 | Numeri doppi e altra chat | push, unione (`pr:22`, `chat-parallela:28`) | `numeri-doppi.py` (codice) + Claude 1-2 `send_message` | no | non misurato | kit 37.2, E503 | scoperto (leggero) |

## 2. Le attese

| Attesa | Quanto (prova) | Cosa fa la chat intanto (regola) | Dubbio |
|---|---|---|---|
| Giro completo | Blacksmith ~17 min, GitHub ~87, contenitore ~35 (`minuti-github:13-15`; `scegli-giro.py` `DURATA`) | il ramo comune resta libero, si lavora alla versione dopo (`pr:24`); esito letto UNA volta all'evento `check_suite` o dopo ≥15 min, oppure ciclo in sottofondo a zero token; mai sveglie sotto i 50 min (`pr:26`) | con 17 min di giro e sveglie da 50 min, se l'evento non arriva si perdono ~30 min: non so se `check_suite` arriva sempre come notifica (ipotesi da provare) |
| PC di casa occupato | lo dice il programma (`pr:18`, I22) | si aspetta, il giro in coda parte da solo, riga a Mario | — |
| Giro fermo in coda | oltre 5 min (E396) | un rilancio a mano, poi i fatti a Mario (`giri-fermi.py`) | — |
| Risposta di Mario (foto, decisive) | RVC: mediana 0,2 giorni, 18,2 al 90 %; 52 schede aperte, 19 oltre 7 giorni | solo ciò che non dipende dalla risposta (`domande:33`); titolo giallo solo se si ferma; la PR non si apre senza l'ok sulla foto (`unione-pr:10`); in stagione la versione verde aspetta il suo sì (`pr:35`) | il 10 % delle risposte arriva dopo 18 giorni: una versione può restare ferma su una foto |
| Altra chat | — | mai aspettarla (`chat-parallela:16`); niente push di codice sul suo ramo con PR pronta (`REGOLE:74`); unione di un altro ramo solo se non aspetta l'ok di Mario (`chat-parallela:59-62`) | RVC: 31 chat tengono schede, 55 le hanno scritte: più gare su `DA-FARE.md` |
| Minuti finiti | GitHub oltre 2000 → niente giri fino al 1° (`minuti-github:27`); fasce mattina/pomeriggio/sera vicino a 2000 (`pr:33`) | Blacksmith e contenitore; versione nella fascia dopo | — |
| Pubblicazione dopo l'unione | F02 ferma `main` fino al giro verde (E328) | mai promettere «ora» | — |

## 3. Riti scoperti più pesanti: strade per farli fare al codice (non decido)

| # | Rito | Strada (dentro un passo che c'è già) | Pro | Contro e rischio | Come si misura |
|---|---|---|---|---|---|
| A | Unione e dopo (10+11+13) | 1 · hook PostToolUse su `merge_pull_request` (passo che c'è già): scrive le 3 righe del nastro, salva `DA-FARE.md` (con P3), guarda se la pubblicazione è partita (`gh api`), stampa testo della notifica e titolo. 2 · `kit.py unita <PR>`: anche `fetch`+`merge origin/main` e `git diff` vuoto (E256) | da ~12 chiamate a ~3 (stima); `nastro-check` non blocca più | merge automatico con conflitti: la regola dice «mi fermo e spiego» (`unione-pr:26`) → in conflitto il codice si ferma e lo dice; la notifica resta a Claude (un hook non chiama strumenti) | chiamate fra `merge_pull_request` e fine turno; blocchi dell'hook 9 |
| B | Foto per Mario (3+4+5) | 1 · `tools/foto-per-mario.py <png…>` nello stesso Bash che fa la foto: controlla l'età della misura, taglia, mette la scritta, fa la copia piccola, commit in `archivio/`, scrive il percorso nella riga 📮. 2 · allargare `confronta-foto.py` (già lanciato) a questi passi | da 6-8 a 2-3 (stima); spariscono i blocchi di `foto-check` e `foto-chieste` | caricare la foto nella pagina resta una chiamata `Artifact` | chiamate dalla prima foto a SendUserFile; negati di `foto-check`; blocchi dell'hook 11 |
| C | PR pronta e giro (6+7+8) | `kit.py versione vNN`: `scegli-giro.py`, push della copia, riga in `CHI-FA-COSA.md`, riga «🧪 In prova», controllo `[skip ci]`; stampa i campi esatti per `create_pull_request` e l'etichetta | una chiamata MCP invece di 5-7 passi | non deve scavalcare la guardia: la PR la apre ancora lo strumento MCP | chiamate da «versione finita» a «giro partito» |
| D | Attesa dell'esito (9) | `tools/aspetta-giro.py <sha>` in sottofondo (permesso da `pr:26`): finisce all'esito e sveglia la chat con una riga | zero letture ripetute, niente sveglie da 50 min | contenitore che muore = nessuna sveglia; serve la rete di `giri-fermi.py` | letture `get_check_runs` per PR; minuti fra fine giro e unione |
| E | Chiusura 👁 e lotti (16+17) | 1 · `kit.py promessa visto <voce> --prova <foto>`: sposta in `DA-FARE-FATTE.md`. 2 · `promesse.py --lotto` che prepara anche le schede `controllo` | voci 👁 meno vecchie | la prova dal sito vero resta giudizio | età delle voci 👁; schede `controllo` aperte |
| F | Prove locali (2) | script che sceglie le prove dal `git diff` (come `prove-scelte.mjs` fa per GitHub), lanciato nel push che c'è già | meno scelte a mano | prova saltata per errore = giro rosso fuori (~17-87 min) | giri rossi per mese (`github.giri_di_prove.rossi_per_mese`) |
| G | «File da toccare» (1, §2) | `cancello-fatto.py commit` (passo che c'è già) guarda il diff: `app/src/ui` cambiato senza `it.js`, `versioni.js`, prove o `DA-FARE.md` → una riga, una volta | difetti visti prima del giro | falsi allarmi su commit piccoli | avvisi detti / avvisi utili |
| H | Novità e voci 👁 della versione (14) | dentro C: confronto fra le voci 👁 dalla versione prima e `versioni.js`; lunghezza ≤130 | niente giro rosso per la lunghezza (E164) | il testo resta giudizio | giri rossi per le novità |

## 4. Cosa del piano, in un progetto con app, andrebbe storto o varrebbe poco

| Passo | Cosa succede con un'app | Perché |
|---|---|---|
| Base dei numeri | sottostima i blocchi delle app | gli hook 2, 6, 9, 11 qui non hanno mai bloccato (`qui.json`); i 64 blocchi e i 138 riti sono di una chat senza app |
| P3 | toglie meno blocchi | salva solo testo (`docs/`, `archivio/`): foto, video e codice no (casi D e H). Nelle app i turni hanno spesso codice a metà o foto nuove: la piattaforma blocca ancora (ipotesi: quota non misurata). Con 31 chat su `DA-FARE.md` i push rifiutati (caso G) saranno più frequenti |
| P4 | la voce 👁 nasce troppo tardi | con D3 = 1 la voce nasce a fine lavoro, alle consegne o dopo 24 ore; `pr:23` vuole OGNI voce 👁 della versione nelle novità quando la PR diventa pronta: una promessa solo «registrata» sfugge al controllo |
| P5 | il risparmio vale meno | nelle app la parte pesante della domanda è la foto: RVC 63 schede su 147 con foto. Il caricamento con `Artifact` resta fuori da `kit.py`; da 5,3 a 2 passi è misurato su domande senza foto |
| P13 | avvisi in mezzo alle prove | soglia a 12 min contro prove nel contenitore di ~35 min e Playwright: `turno-breve.py` avvisa ogni 5 min (`RIPETI`) anche mentre una prova gira (ipotesi: non controllato nel codice) |
| P11 | non copre l'aiutante più usato nelle app | `fotografo` (citato in `foto:8` e `domande:93`) qui non c'è: in `.claude/agents/` ci sono solo `analista` e `cercatore` |
| P15 | vale solo per il kit | le prove dell'app (unità, regole, e2e) non c'entrano |
| P1 | vale DI PIÙ | 31 chat che tengono schede in RVC = più gare sullo stato e su `DA-FARE.md` |
| P7, P8 | da adattare | il semaforo «⏸» deve dire «aspetto il giro, fine alle HH:MM» (`pr:27`); la riserva del 10 % deve lasciare il tempo per un'unione col giro verde |

## 5. Numeri da chiedere ai progetti veri (`misura-progetto.py`)

**Ci sono già** (da lanciare su RVC e Pronti in Tavola): `registro.fine_turno.avvisi_per_numero_di_hook` + `kit.hook_di_fine_turno_in_ordine` (blocchi degli hook 2, 6, 9, 11); `registro.strumenti` (`merge_pull_request`, `create_pull_request`, SendUserFile, Artifact, PushNotification, strumenti di Drive, `send_later`, Monitor); `registro.skill_richiamate` (`foto`, `pr`, `unione-pr`); `registro.turni` (oltre 10 e 20 minuti); `github.richieste_di_modifica` e `github.giri_di_prove` (per mese, rossi, minuti); `documenti.promesse_aperte` e `aspetta_mario`.

**Mancano** (utili, tutti solo numeri e nomi tecnici):
1. **Classi di rito come nel rapporto 20**, con le classi delle app (foto, pr, giro, unione, nastro, drive, lotto): chiamate e costo per classe. È il numero che conferma o smentisce la sezione 3.
2. **Negati prima dello strumento** (`guardia.py`, `foto-check.py`, `numeri-doppi.py`): oggi si contano solo i blocchi di fine turno. Come compaiono nel registro non l'ho controllato (dubbio).
3. **Comandi Bash per nome di programma del kit** (`scegli-giro`, `confronta-foto`, `taglia-foto`, `allineamenti`, `promesse --lotto`, `playwright`, `npm run`), senza argomenti.
4. **Giri per nome del flusso** (prove, anteprima, pubblicazione) e annullati; **giri per PR** (stesso `head_sha`).
5. **Ore da «pronta» a unione** e minuti fra fine del giro e unione (oggi c'è solo «da creata a unita»).
6. **Versioni pubblicate per settimana** (righe «🚀 Online» nella storia di `DA-FARE.md`).
7. **Foto e video per mese** in `archivio/` (oggi solo il totale).
8. **Aiutanti per tipo** (`subagent_type` dello strumento Agent: quante volte `fotografo`).

## Dubbi che restano
- Il più grosso: i passi per rito sono **stime** dalle skill. Senza il registro di una chat di app (punto 1 sopra) non so se il rito più caro è l'unione (A) o le foto (B).
- Non so se l'evento `check_suite` arriva sempre alla chat (sezione 2).
- Ipotesi (non provata qui): un hook è un programma e non chiama gli strumenti MCP della chat; se è così, notifica, PR e caricamento delle foto restano a Claude in ogni strada.
