# Giudizio sui 46 guasti sfuggiti (24/12/2026)

Conti: visti da un'altra prova 11 · senza danno 12 · buchi veri 🔴 1 · buchi veri 🟡 22 · dubbi 0 · totale 46.

«come» = da dove viene il giudizio: prova rossa, esperimento (programma buono e guasto con la stessa scena) o sola lettura.

| # | programma | riga | tipo | giudizio | perché / cosa succede | come |
|---|---|---|---|---|---|---|
| 1 | `.claude/hooks/domanda_codice.py` | 121 | e/o scambiati | buco vero 🟡 | Mario chiede una domanda chiusa senza «✅» e legge «✅ Hai già risposto:» col vuoto dopo, invece di «Questa è già chiusa» | esperimento |
| 2 | `tools/registro.py` | 393 | condizione rovesciata | buco vero 🟡 | nella misura dei riti «letture» e «altro» si scambiano: conti sbagliati su dove vanno i token | esperimento |
| 3 | `tools/prevolo.py` | 132 | passo saltato | buco vero 🟡 | torna il difetto C17: il pre-volo dice «tutto bene», poi lo Stop ferma per la scheda mancante e il turno si rifà | esperimento |
| 4 | `tools/prevolo.py` | 316 | confronto rovesciato | senza danno | elenco stampato a mano (`--elenco`); i controlli e l'uscita del pre-volo non cambiano | lettura |
| 5 | `.claude/hooks/foto-chieste.py` | 237 | risposta vuota | buco vero 🟡 | solo con `--aperte` lanciato a mano (lieve): senza foto scrive un guasto finto, poi alla chat arriva «CONTROLLO ROTTO … dillo a Mario» a torto; allo Stop niente cambia | esperimento |
| 6 | `.claude/hooks/foto-chieste.py` | 114 | condizione rovesciata | buco vero 🟡 | solo con `--aperte` lanciato a mano senza `--trascrizione` (lieve): non trova il registro e dà per «mai mandate» le foto già mandate | esperimento |
| 7 | `.claude/hooks/foto-chieste.py` | 94 | e/o scambiati | senza danno | le righe arrivano già filtrate sul nome «SendUserFile»: altri strumenti non passano | esperimento |
| 8 | `.claude/hooks/titolo-forma.py` | 136 | e/o scambiati | buco vero 🟡 | passano i titoli col numero in fondo («Scorte 12 · foto #12», «· foto P3») e con un secondo «·» | esperimento |
| 9 | `tools/numero-scheda.py` | 61 | condizione rovesciata | buco vero 🟡 | nei progetti con la vecchia `bacheca.json` il numero riparte da troppo in basso (B13 invece di B249): due domande con lo stesso codice | esperimento |
| 10 | `tools/confronta-foto.py` | 224 | passo saltato | buco vero 🟡 | nei confronti «una sopra l'altra» manca la foto PRIMA: a Mario arriva uno spazio bianco al posto del prima | esperimento |
| 11 | `tools/confronta-foto.py` | 237 | confronto rovesciato | buco vero 🟡 | l'avviso «cambiamenti in più punti lontani» non esce con due zone ed esce con una zona sola | esperimento |
| 12 | `tools/confronta-foto.py` | 178 | e/o scambiati | buco vero 🟡 | con --zona accanto al cambiamento il programma si rompe (ValueError) e il confronto non nasce | esperimento |
| 13 | `tools/confronta-foto.py` | 51 | condizione rovesciata | buco vero 🟡 | due foto di altezza diversa, cambiate solo in fondo: dice «UGUALI, non mandarle» e la foto giusta non parte | esperimento |
| 14 | `.claude/hooks/riquadro-sessioni.py` | 197 | confronto rovesciato | visto da test-giro-pannello | FALLITA: pannello, com'è: arriva e si aggiorna: ["arriva e si aggiorna: chat nuova: la chat ha la copia che manca, doveva la 0.13.0; file diversi: ['.claude-plugin/plugin.json', 'hooks/corsie.ts', 'hooks/disegno.tsx', 'hooks/hooks | prova rossa |
| 15 | `.claude/hooks/file-vecchi.py` | 62 | risposta vuota | visto da test-giro-lavoro | FALLITA: lavoro, com'è: file di un'altra chat: ["file di un'altra chat: scrivere su un file che un'altra chat ha appena cambiato non è fermato"] | prova rossa |
| 16 | `.claude/hooks/file-vecchi.py` | 67 | e/o scambiati | senza danno | conta solo con una riga lasciata a metà a mano in `gemelli.txt` | esperimento |
| 17 | `.claude/hooks/file-nuovi.py` | 37 | condizione rovesciata | senza danno | Write dà sempre il percorso intero e `os.path.join` lo lascia com'è: stesso esito | esperimento |
| 18 | `.claude/hooks/file-nuovi.py` | 104 | passo saltato | visto da test-controlli-rotti | FALLITA: 1 controlli su 39 si rompono in silenzio · file-nuovi.py: uscita 0, scritto «» | prova rossa |
| 19 | `.claude/hooks/file-nuovi.py` | 47 | risposta vuota | senza danno | solo se git fallisce: si rompe, ma la coda esce 0 e zitta come prima | esperimento |
| 20 | `.claude/hooks/giri-fermi.py` | 105 | passo saltato | visto da test-controlli-rotti | FALLITA: 1 controlli su 39 si rompono in silenzio · giri-fermi.py: uscita 0, scritto «» | prova rossa |
| 21 | `.claude/hooks/soglia-riassunto.py` | 140 | risposta vuota | senza danno | si rompe al primo messaggio dopo il riassunto, dove taceva; `\|\| true` copre l'uscita | esperimento |
| 22 | `.claude/hooks/turno-breve.py` | 29 | e/o scambiati | buco vero 🟡 | dal vivo (senza TURNO_TMP) l'hook si rompe sempre: l'avviso «turno lungo» non esce mai (resta il segno in `hook-guasti.log`); la prova mette sempre TURNO_TMP e non lo vede | esperimento |
| 23 | `tools/giri-fermi.py` | 260 | confronto rovesciato | buco vero 🟡 | con un giro morto accanto sparisce il giro davvero fermo e resta un «non nato» finto da rilanciare | esperimento |
| 24 | `.claude/hooks/controlla-nuova-sessione.py` | 113 | e/o scambiati | buco vero 🟡 | la «postina» (chat che porta una proposta alla casa del kit) parte senza impegno, o con «high» se c'è il segno: niente blocco, più token | esperimento |
| 25 | `.claude/hooks/controlla-nuova-sessione.py` | 100 | e/o scambiati | senza danno | il blocco resta e dice il ramo giusto; sbaglia solo il «non «…»» finale | esperimento |
| 26 | `.claude/hooks/nastro-check.py` | 111 | e/o scambiati | buco vero 🟡 | con due chat nella stessa cartella la nota «aggiorna il nastro» va alla chat sbagliata e quella giusta non la vede (una chat sola: niente cambia) | esperimento |
| 27 | `.claude/hooks/regole-prove.py` | 144 | passo saltato | visto da test-controlli-rotti | FALLITA: 1 controlli su 39 si rompono in silenzio · regole-prove.py: uscita 0, scritto «» | prova rossa |
| 28 | `tools/titolo.py` | 40 | risposta vuota | buco vero 🟡 | `titolo.py` senza `--registro` (come si usa di solito) dice «nessun titolo nel registro»; anche il pre-volo dice «non controllato» a ogni bozza | esperimento |
| 29 | `tools/unisci-json.py` | 88 | passo saltato | senza danno | l'uscita 1 resta e git scrive comunque «CONFLICT … f.json» | esperimento |
| 30 | `.claude/hooks/numeri-doppi.py` | 28 | passo saltato | buco vero 🔴 | resta la regola di riserva: il cancello dei numeri doppi non vede il push scritto su una riga sua, né `bash -c`, `timeout 60`, `A=b`, `nohup`: due voci con lo stesso C finiscono su GitHub | esperimento |
| 31 | `.claude/hooks/numeri-doppi.py` | 64 | e/o scambiati | senza danno | il blocco e i numeri restano; cambia solo il nome del file nel testo | esperimento |
| 32 | `tools/scegli-giro.py` | 265 | condizione rovesciata | buco vero 🟡 | a minuti finiti manca il «Come» (giro qui, etichetta «giro-locale»); con Blacksmith pieno esce a torto e fa saltare il giro fuori | esperimento |
| 33 | `.claude/hooks/fermo-fable.py` | 50 | passo saltato | senza danno | legge tutto il registro invece della coda: stessa risposta, 0,1 s su 60 MB | esperimento |
| 34 | `.claude/hooks/fermo-fable.py` | 93 | risposta vuota | buco vero 🟡 | cambio a Fable ma risponde Opus, turno oltre 300 kB: il kit crede Fable e applica le regole del motore sbagliato | esperimento |
| 35 | `tools/cerca-regola.py` | 23 | condizione rovesciata | visto da test-nuova-regola | FALLITA: trova la riga con file e numero · Nessuna regola con domand: la regola è nuova (controlla anche un sinonimo). | prova rossa |
| 36 | `tools/cerca-regola.py` | 62 | passo saltato | visto da test-nuova-regola | FALLITA: nessuna riga: dice che la regola è nuova · | prova rossa |
| 37 | `tools/cerca-regola.py` | 55 | condizione rovesciata | visto da test-nuova-regola | AttributeError: 'NoneType' object has no attribute 'start' | prova rossa |
| 38 | `tools/cerca-regola.py` | 61 | condizione rovesciata | visto da test-nuova-regola | FALLITA: trova la riga con file e numero · Nessuna regola con domand: la regola è nuova (controlla anche un sinonimo). | prova rossa |
| 39 | `tools/gemello-token.py` | 945 | passo saltato | senza danno | riga di chiusura della tabella, lanciata a mano; i numeri restano tutti | lettura |
| 40 | `tools/gemello-token.py` | 887 | passo saltato | senza danno | rapporto lanciato a mano; il dato resta in `--json` e in `registro.py blocchi` | esperimento |
| 41 | `tools/gemello-token.py` | 560 | risposta vuota | buco vero 🟡 | il rapporto del gemello dice «per hook None»: non si sa più quale controllo fa rifare i turni | esperimento |
| 42 | `tools/gemello-token.py` | 639 | confronto rovesciato | buco vero 🟡 | lo scenario S5 (livello più basso sui passi di routine) conta i passi sbagliati: 0 passi e 0 $ invece di 11 passi: decisione sui costi su un numero falso | esperimento |
| 43 | `tools/gemello-token.py` | 838 | passo saltato | buco vero 🟡 | la tabella degli aiutanti dice «0 aiutanti» accanto a risposte e dollari veri | esperimento |
| 44 | `.claude/hooks/avvio-check.py` | 166 (oggi 175) | risposta vuota | visto da test-avvio-check | Traceback (most recent call last): | prova rossa |
| 45 | `.claude/hooks/avvio-check.py` | 702 (oggi 807) | condizione rovesciata | visto da test-scorta | FALLITA: avvio-check segnala la scorta | prova rossa |
| 46 | `.claude/hooks/avvio-check.py` | 724 (oggi 829) | confronto rovesciato | buco vero 🟡 | all'avvio, con 1-3 scorte di altre sessioni: «e altre -2 (elenco intero…)»; con più di 3 non dice quante ne mancano né dov'è l'elenco | esperimento |

## Il caso di prova che manca, per ogni buco vero

- 🔴 n. 30, `.claude/hooks/numeri-doppi.py` 28: test-push-nei-cicli (o test-numeri-doppi): CASI con «git fetch⏎git push», «bash -c "git push"», «timeout 60 git push», «A=b git push» → tutti True
- 🟡 n. 1, `.claude/hooks/domanda_codice.py` 121: test-domanda-codice, riga in DA-FARE-FATTE.md con «📮 B9» senza «✅»: nella nota «✅ Questa è già chiusa.» e mai «Hai già risposto»
- 🟡 n. 2, `tools/registro.py` 393: test-registro: `categoria("Bash", {"command": "grep -n x y"})` = letture e `… "npm install"` = altro
- 🟡 n. 3, `tools/prevolo.py` 132: test-prevolo: progetto con `docs/misure/numeri-scheda/<sessione>.txt` = 350 e la domanda B350 senza scheda nel registro: esce 1 con «Scheda della pagina mancante»
- 🟡 n. 5, `.claude/hooks/foto-chieste.py` 237: test-foto-chieste, progetto senza foto nuove, `--aperte --trascrizione …`: uscita 0 e `.git/hook-guasti.log` assente
- 🟡 n. 6, `.claude/hooks/foto-chieste.py` 114: test-foto-chieste, HOME finta col registro in ~/.claude/projects/<progetto>/ che ha l'invio: `--aperte` da solo deve uscire 0 e zitto
- 🟡 n. 8, `.claude/hooks/titolo-forma.py` 136: test-titolo-forma: «🎯 🟢 Scorte 12 · foto #12», «… · foto P3», «… · foto · sala» → tutti e tre fermati
- 🟡 n. 9, `tools/numero-scheda.py` 61: test-numero-scheda: `_ultimo` 248 e scheda più alta B12 → B249 (oggi la scena ha anche B248 e non se ne accorge); file che è una lista → B1
- 🟡 n. 10, `tools/confronta-foto.py` 224: test-confronta-foto, scena PC (zona larga): nell'uscita ci deve essere la fascia grigia «PRIMA» (110,110,110) sopra quella verde
- 🟡 n. 11, `tools/confronta-foto.py` 237: test-confronta-foto, due rettangoli in angoli opposti: «ATTENZIONE» con le due zone in stdout; un rettangolo solo grande (42%): niente «ATTENZIONE»
- 🟡 n. 12, `tools/confronta-foto.py` 178: test-confronta-foto, `--zona` che non tocca il rettangolo cambiato: esce 0, scrive il file, nessun riquadro rosso
- 🟡 n. 13, `tools/confronta-foto.py` 51: test-confronta-foto, prima 2000×1000 e dopo 2000×1300 col rettangolo solo sotto i 1000: esce 0 e scrive il confronto (col guasto esce 1)
- 🟡 n. 22, `.claude/hooks/turno-breve.py` 29: test-turno-breve: una scena senza TURNO_TMP e con TMPDIR finta, strumenti per 60 minuti: l'avviso «Turno lungo» deve uscire
- 🟡 n. 23, `tools/giri-fermi.py` 260: test-giri-fermi, 8b: un giro MORTO + uno FERMO + uno non nato → stati [«FERMO», «MORTI»]
- 🟡 n. 24, `.claude/hooks/controlla-nuova-sessione.py` 113: test-controlla-nuova-sessione, K14: postina senza `effort` → fermata; postina con `effort: high` e «impegno rifiutato (C474)» nel testo → fermata
- 🟡 n. 26, `.claude/hooks/nastro-check.py` 111: test-nastro-check (o test-nota-turno), senza FORMA_FERMA, `session_id` «A»: in `.git/note-turno.json` la nota deve avere `sessione` «A»
- 🟡 n. 28, `tools/titolo.py` 40: test-titolo, HOME finta col registro in ~/.claude/projects/<progetto>/, senza `--registro` né `--titolo`: esce 0 col titolo giusto
- 🟡 n. 32, `tools/scegli-giro.py` 265: test-scegli-giro, da programma con `--minuti` finto: minuti finiti → «Come: bash tools/giro-come-github.sh»; Blacksmith pieno → quella riga non c'è
- 🟡 n. 34, `.claude/hooks/fermo-fable.py` 93: test-fermo-fable, gruppo C21: registro oltre 300 kB tutto dopo il cambio, risposte di Opus: `motore_ora` deve dire Opus
- 🟡 n. 41, `tools/gemello-token.py` 560: test-gemello-token, stesso registro finto: `ricostruzione(G)["blocchi"]["per_hook"]` deve essere {"command hook 16": 1}
- 🟡 n. 42, `tools/gemello-token.py` 639: test-gemello-token, registro con 12 passi strumento→strumento a «high» e 12 a «medium», contesto che cresce: S5 deve dare passi 11 e risparmio > 0
- 🟡 n. 43, `tools/gemello-token.py` 838: test-gemello-token, registro finto di oggi: `ricostruzione(G)["aiutanti"][0]["aiutanti"]` deve essere 1
- 🟡 n. 46, `.claude/hooks/avvio-check.py` 829: test-scorta: una scorta di un'altra sessione → niente «e altre»; 5 scorte → «e altre 2 (elenco intero:»

## Note

- `soglia-riassunto` 140: se si aggiusta il difetto di `__file__` (sotto), questo guasto darebbe un falso «CONTROLLO ROTTO» dopo ogni riassunto.

## Difetti veri trovati per strada (non sono guasti messi apposta)

1. **Un avvio rotto non lascia traccia.** `avvio-check.py` (righe 82-91 e 1466) e `soglia-riassunto.py` (34-43) scrivono il guasto in `hook-guasti.log` con una funzione che usa `__file__`. Con Python 3.13.18, il `python3` di questo contenitore, in quel momento `__file__` non esiste più: la scrittura fallisce zitta e il registro resta a 0 byte. Provato con un programma di 10 righe: 3.11.18 e 3.12.3 scrivono, 3.13.18 no. `test-controlli-rotti` per questi hook guarda solo che nel testo ci sia «hook-guasti.log», quindi non se ne accorge.
2. **Una prova muta conta verde.** Col guasto di `riquadro-sessioni.py` 197 `test-riquadro-sessioni.py` esce 0 con 0 righe stampate (sana: «OK: 74 controlli»), perché importando l'hook parte `os._exit(0)`. `tools/tutte-le-prove.py` guarda solo l'uscita diversa da 0 e il tempo scaduto. Quel guasto lo ferma solo `test-giro-pannello`.
3. **`out=$(git push 2>&1)` non è visto da `numeri-doppi.py` anche senza guasti** (provato). `kit-push.py` e `piano.py` usano la stessa riga di riconoscimento: solo letto, non provato. Per `guardia.py` non provato: il mio comando di prova è stato bloccato e non l'ho aggirato.

## Come ho misurato, e cosa vale

- Le prove `test-giro-*` provano l'ULTIMO COMMIT della cartella, non i file cambiati (`tools/giro-notte.py`, `fai_copie`). Chi mette un guasto nei file e lancia un giro lo vede sempre verde. I miei primi giri erano così: buttati. Li ho rifatti col guasto in un commit staccato delle copie (mai nel repo vero), tutti i guasti rimasti insieme; se un giro esce rosso, si rimette il guasto da solo con la prova sana accanto.
- Limite: coi guasti messi insieme uno può nasconderne un altro. Un giro verde così è un indizio forte, non una prova per ogni guasto preso da solo.
- Fra le 18:59 e le 19:05 il disco era pieno: le prove girate in quei minuti non contano. Le 4 rosse (giro-domande, giro-uscita, giro-lavoro, giro-parallele) non parlano dei guasti: due dicono «No space left on device», due «Clone succeeded, but checkout failed». Rifatte.
- Giri rifatti, verdi coi guasti dentro: giro-domande, giro-momenti, giro-motore, giro-parallele, giro-pr, giro-titoli, giro-uscita. Rossi: `giro-lavoro` e `giro-pannello`, che hanno dato i due «visto da» nuovi (`file-vecchi.py` 62 e `riquadro-sessioni.py` 197), confermati col guasto da solo e la prova sana verde.
- `avvio-check.py` 724, `registro.py` 393 e `giri-fermi.py` 260 provati anche da soli con le altre prove che li nominano: robot-kit verde · archivio-messaggi verde · kit-aggiorna verde · installa-kit verde · ponte-riassunto verde · giro-arrivi verde · giro-nascita verde · giro-account verde · giro-promesse verde · giro-pannello verde · giro-salvataggio verde.
- Non provato: test non girati o non finiti in tempo: giro-foto.
- Il rapporto 81 ha lo stesso limite se ha usato i giri mettendo il guasto nei file: ipotesi, non controllata.
- `test-giro-foto` è rossa anche da sana dentro il chiuso (il browser Chromium si ferma, SIGABRT): per i 7 guasti di `foto-chieste.py` e `confronta-foto.py` quel giro è «non provato».
