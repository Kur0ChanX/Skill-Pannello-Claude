# C19 T4 · S3 pre-volo e S4 domanda · rapporto (19/12/2026 12:55 ora italiana)

Lavoro in una copia (`scratchpad/copia-t4a`, commit b3df3c1). Nel repo vero solo questa cartella. Nessun commit, nessun push.

| File | Cosa |
|---|---|
| `s3-prevolo.patch` | `tools/prevolo.py` + `tools/test-prevolo.py`. Si applica da sola su b3df3c1. |
| `s4-domanda.patch` | `tools/domanda.py` + `tools/test-domanda.py`. Si applica da sola, ma **usa la s3**: senza `tools/prevolo.py` la prova esce 1 (`FileNotFoundError … tools/prevolo.py`). Si applicano prima la s3, poi la s4. |
| `rossa-prima.txt` | Le due prove nuove con gli strumenti assenti e poi vuoti: tutte e due rosse. |

Verifiche fatte:
- Copia pulita su b3df3c1: `git apply` della s3, poi della s4. I file sono uguali (`cmp`) a quelli provati. Le due prove sono verdi.
- `git apply --check` di s3+s4 sul commit di adesso del progetto (e51d3d4, con `tools/lavoro.py` di S2): si applicano. Nessun file in comune.
- Copia con le patch: `timeout 280 python3 -I tools/tutte-le-prove.py` → **«70 prove · 70 verdi · 0 rosse · 88 s (4 alla volta)»**.

## 1. Gli hook dello Stop (`.claude/settings.json`, 16, in ordine)

| # | Hook | Dove | Perché |
|---|---|---|---|
| 1 | scorta | fuori | Copia di sicurezza su git. Non ferma mai (`|| true`). |
| 2 | cancello-fatto | fuori | Guarda i file del codice cambiati e le prove della sessione (git e registro). Del testo legge solo la parola «fatto». Per girare dovrebbe leggere lo stato git del progetto vero, e `git status` può riscrivere `.git/index`: sarebbe un effetto. |
| 3 | consegne-push | fuori | Documenti non ancora su GitHub (git). |
| 4 | lingua-check | **dentro** | Messaggio in inglese. |
| 5 | notifiche-lette | fuori | Notifiche in coda non lette (registro). |
| 6 | giri-fermi | fuori | Giri di GitHub dopo un push (rete). |
| 7 | domande-chiare | **dentro** | Controlla nella domanda: 📌, scelte «1 · … · 2 · …», sigle, «A cosa serve» del 👉, link, scelte al posto di Mario, domanda ripetuta, foto e video della domanda. |
| 8 | titolo-giallo | **dentro** | Parte dal testo (❓, 👉, 🔎, 🛑). Controlla: titolo dato nel turno, riga di oggi in «0. Aspetta Mario», 🛑 nella riga, « ❓N». Il titolo lo legge dalla coda del registro. |
| 9 | nastro-check | fuori | Unione di una PR nel turno: nastro e notifica. |
| 10 | promesse | **dentro** | Promesse al futuro senza voce 👁 in Da fare. |
| 11 | foto-chieste | fuori | Foto nei commit della sessione (git). Controlla anche le righe di oggi senza «📮», ma quelle sono in Da fare, non nel messaggio. `domanda.py` scrive il «📮» sempre. |
| 12 | turno-breve | fuori | Azzera il tempo del turno. Non ferma mai. |
| 13 | spreco-token | fuori | Conti dei token. `fine` esce sempre 0. |
| 14 | riquadro-sessioni | fuori | Aggiorna il riquadro. Non stampa mai. |
| 15 | handoff-check | fuori | Contesto pieno e consegne (registro, contatori). |
| 16 | da-solo | fuori | Modo «da solo»: la sveglia prima del messaggio (registro, memoria della sessione). |

`python3 -I tools/prevolo.py --elenco` stampa le due liste. Se nello Stop arriva un hook nuovo che non sta in nessuna delle due, il pre-volo scrive «non classificato» ed esce 1. Anche la prova controlla le impostazioni vere.

Il prototipo di R2 c'era ancora (`scratchpad/R2/script/prevolo.py`). Faceva partire gli hook sul progetto e scriveva la memoria vera (per esempio `.git/domande-ultime.json`). Copriva anche nastro-check e foto-chieste, che non guardano il testo. Ho rifatto lo strumento da capo.

## 2. Come si usano

### `tools/prevolo.py` (S3)
`python3 -I tools/prevolo.py [<file della bozza>] [--registro FILE] [--progetto CARTELLA] [--elenco]`. Senza file, legge la bozza da stdin.
- Fa partire gli hook dello Stop che stanno «dentro» con i **moduli veri**. Carica `.claude/hooks/<nome>.py` del progetto e chiama il suo `main()` con lo stesso ingresso dello Stop. Il controllo è quello dell'hook, non una copia delle regole.
- **Niente effetti.** Gli hook girano in una cartella temporanea con le copie di: `docs/DA-FARE.md`, `docs/CHI-FA-COSA.md`, `.claude/progetto.json`, `.claude/riassunti/`, `.git/{domande-ultime.json, scorta-msg.md (con la sua ora), promesse-viste.json}`. Il git è suo (`git init`). `archivio/` è un collegamento, solo per vedere se un file esiste.
- **Trascrizione finta**: gli ultimi 2 MB del registro della chat, più la bozza come ultimo messaggio dell'assistente. Lo strumento disattiva i `__pycache__` e mette un tetto di tempo: 4 s per hook, 9 s in tutto.
- Un hook che non si importa, che si rompe dentro `main` o che supera il tempo: «non controllato: …» ed esce 1. Lo Stop vero invece ingoierebbe l'errore in silenzio.

Esempio vero: il messaggio B350 di stamattina, preso dal registro della chat, col registro vero. Ho preso l'impronta di `.git` (con le copie della memoria vera), `docs`, `archivio` e `.claude` prima e dopo:
```
$ python3 -I tools/prevolo.py b350-vera.md --registro <registro della chat>
domande-chiare: Domanda a Mario poco chiara («❓ **DOMANDE** **DOMANDA B350** 📌 Di cosa parliamo: il testo », C233, E145): mancano le scelte numerate «1 · … · 2 · …».
titolo-giallo: Il turno finisce con una domanda o un passo a mano per Mario (titolo adesso «📗 🧩 Casa del Kit r9 ❓2 · difetti e testi»): rinomina la sessione (set_session_title): col giallo della tua catena se dopo questo messaggio ti fermi ad aspettare Mario («<🟡|🟨|💛|✴️|📒> …
pre-volo: 2 fermano, 0 non controllati · 4 controlli girati in 0,1 s
uscita 1
impronta prima a98fca2558de0990 (562 file) · dopo a98fca2558de0990 (562 file)
```
La stessa bozza con le scelte «1 · …»: resta solo la riga di titolo-giallo. È giusto: nel turno di adesso il titolo non è stato dato.

### `tools/domanda.py` (S4)
`python3 -I tools/domanda.py [<file del blocco>] [--decisiva] [--lavoro C19] [--guarda] [--cosa "<3 parole>"] [--titolo T] [--registro R] [--progetto P]`

1. **Forma.** Usa `prevolo.controlla(…, solo=('domande-chiare','lingua-check'))` sul blocco. In più controlla che ci siano il consiglio (serve alla riga) e la domanda in una riga. Se la forma è sbagliata: dice cosa correggere, esce 1 e non scrive niente.
2. **Prima del numero.** Controlla il titolo di adesso, letto come in `titolo.py`: dal verde passa al giallo della stessa catena, e usa `versione_mia` per «rN». Controlla anche che esista la sezione 0. Se manca una delle due cose, esce 1 senza prendere il numero.
3. **Numero e riga.** Prende il numero con `numero-scheda.py`. Scrive la riga in cima a «## 0. Aspetta Mario»: `- <oggi> · [🛑 · ]<giallo> <Nome> <numero> · 📮 B<n> · ❓ [<lavoro>, ]<domanda>: 1 · … (consiglio) · 2 · …`. La data la dà `oggi()` di titolo-giallo.
4. **Titolo e blocco.** Il titolo lo calcola `tools/titolo.py <giallo> "domanda B<n>" --titolo … --ho-chiesto`. Poi stampa il blocco con «DOMANDA B<n>» (e la 🛑 se è decisiva).
5. **Rilancio.** Riconosce la stessa riga (stesso testo dopo «📮 B<n> ·») o un «DOMANDA B<n>» già nel blocco. Non prende un numero nuovo e non aggiunge righe. Se la riga è di un altro giorno, rimette la data di oggi. Una 🛑 già scritta non la toglie mai.
6. Non fa commit né push e non scrive la scheda della pagina. Lo ricorda nella riga «A mano».

Esempio vero, su una copia del progetto. È la domanda B350 di oggi, senza numero:
```
$ python3 -I tools/domanda.py fermata.md --lavoro C17 --titolo "📗 🧩 Casa del Kit r9 · difetti e testi"
domande-chiare: Domanda a Mario poco chiara («❓ DOMANDE **DOMANDA** 📌 Di cosa parliamo: il testo delle reg», C233, E145): mancano le scelte numerate «1 · … · 2 · …».
domanda.py: forma da correggere · nessun numero preso, niente scritto
uscita 1
$ python3 -I tools/domanda.py giusta.md --lavoro C17 --titolo "📗 🧩 Casa del Kit r9 · difetti e testi"
B351 preso · riga scritta in docs/DA-FARE.md «## 0. Aspetta Mario»
Riga: - 19/12 · 📒 Casa del Kit r9 · 📮 B351 · ❓ C17, il testo delle regole del kit, unito fra le nostre e quelle di RVC: 1 · Sì: metti il testo unito com'è, col blocco di RVC (consiglio) · 2 · Sì al resto, ma il blocco 🔒 resta il nostro · 3 · Aspetta: voglio cambiare una frase (scrivimi quale)
Titolo: 📒 🧩 Casa del Kit r9 ❓3 · domanda B351
A mano: scheda B351 nella pagina «Da fare per Mario» (skill domande «Scheda della pagina»), set_session_title col titolo e notifica sul telefono, commit e push di docs/DA-FARE.md e docs/misure/numeri-scheda/; poi il messaggio col blocco.
--- blocco da incollare ---
❓ DOMANDE
**DOMANDA B351**
📌 Di cosa parliamo: … (com'era)
1 · Sì: metti il testo unito com'è, col blocco di RVC.
…
uscita 0
$ (stesso comando, di nuovo)
B351 già preso · riga già scritta, niente di nuovo in docs/DA-FARE.md «## 0. Aspetta Mario»
```
`git diff --stat` dopo i due lanci: `docs/DA-FARE.md | 1 +` e `docs/misure/numeri-scheda/01WTjqUtM4X1.txt | 2 +-`.

Ho cambiato una cosa rispetto all'uso pensato. Il blocco si controlla **senza numero** («DOMANDA»): il numero non cambia nessun controllo, e così non compare un numero non ancora preso. In più ci sono le opzioni `--cosa`, `--titolo`, `--registro` e `--progetto`, come in `titolo.py`.

## 3. Cambi agli hook
Nessuno. Gli hook si caricano e si chiamano così come sono, compreso `main()`. Non ho toccato nemmeno `titolo.py` e `numero-scheda.py`.

## 4. Casi di prova
`tools/test-prevolo.py` (20 controlli, circa 5 s, di cui 4 s per l'hook che non finisce):
- domanda B350 con «1. …» → ferma domande-chiare; ≤ 15 righe; < 10 s;
- la stessa corretta → «tutto bene»;
- senza «📌» → ferma;
- stdin in inglese → lingua-check;
- promessa → promesse, due volte di fila (la memoria è una copia);
- domanda senza titolo nel turno → titolo-giallo;
- impronta di tutto il progetto finto (anche `.git` con la memoria) identica; HOME finta vuota;
- registro assente → «non controllato» ed esce 1;
- hook che si rompe dentro, che non si importa, che manca, che non finisce → «non controllato»;
- hook dello Stop sconosciuto → «non classificato»;
- impostazioni vere tutte classificate;
- progetto da `CLAUDE_PROJECT_DIR`.

`tools/test-domanda.py` (23 controlli, < 1 s):
- B350 con «1. …» → ferma, nessun numero, niente scritto;
- senza «📌» e senza consiglio → ferma;
- `--guarda` → passa e non scrive niente;
- forma giusta: B347 preso, riga di oggi (data, giallo e catena, 📮, lavoro), scelte in una riga col consiglio, titolo «❓1», blocco con «DOMANDA B347», promemoria scheda e commit, HEAD uguale;
- rilancio e blocco già numerato → stesso numero, niente scritto;
- `--decisiva` → «🛑» nella riga e nel blocco, titolo «❓2»; il rilancio senza flag tiene la 🛑;
- messaggio col blocco pronto e il titolo dato → pre-volo verde (titolo-giallo compreso);
- senza titolo → errore prima del numero.

## 5. Righe proposte per la skill `domande` (NON scritte)
- «Come la scrivo» › «Prima di scrivere», al posto di «riga di oggi … col suo «📮 B<n>» (🛑 se decisiva)»: «la domanda la preparo con `python3 -I tools/domanda.py <file del blocco> [--decisiva] [--lavoro C<n>]`: controlla la forma con gli hook dello Stop, prende il `B<n>`, scrive la riga di oggi in «## 0. Aspetta Mario» e mi dà titolo giallo e blocco con «DOMANDA B<n>»; poi scheda della pagina, titolo, notifica, commit e push (lo strumento non li fa). Solo il controllo: `--guarda`.»
- Riga nuova sotto: «**Pre-volo** (C19 T4): prima di un messaggio finale con ❓, 👉 o 🔎, scrivo la bozza in un file e lancio `python3 -I tools/prevolo.py <file>`. Ogni riga che stampa è una fermata che lo Stop darebbe. Correggo finché esce 0. Lo Stop resta la rete.»
- «Numero e riga», in fondo: «Per le domande ❓ numero e riga li fa `tools/domanda.py`. A mano restano solo 👉 e 🔎.»

## 6. DUBBI
1. **«A cosa serve» nella ❓**: domande-chiare lo vuole solo nel blocco «👉 DA FARE TU». Per la ❓ la skill lo mette dentro il «📌». Non l'ho reso obbligatorio, perché sarebbe una regola nuova copiata nello strumento. Se Mario lo vuole, va nell'hook.
2. **Consiglio**: è l'unico controllo che non viene da un hook. Viene dalla skill «Forma» e serve alla riga. Forse va spostato in domande-chiare, così vale anche allo Stop.
3. **titolo-giallo senza registro**: dà «non controllato» ed esce 1. In cloud il registro si trova da solo: provato col registro vero di 22 MB, copiati gli ultimi 2 MB, 0,1 s.
4. **Finestra di 2 MB**: `chiesto()` della copia non vede una domanda più vecchia di 2 MB. Nel caso «messaggio senza domande» il controllo del « ❓N» potrebbe dare una fermata falsa. Mai un «tutto bene» falso.
5. **`titolo_auto.verde` acceso qui**: il verde messo dall'hook a inizio turno sta in un file di stato del TMPDIR vero, che io non copio. Solo nel caso «nessuna domanda e nessun titolo nel turno» il pre-volo guarda l'ultimo titolo del registro, mentre lo Stop guarda quel verde.
6. **cancello-fatto fuori**: vedi la tabella. Si potrebbe portare dentro passandogli una copia dello stato git, ma è un lavoro più grande.
7. **Solo ❓**: `domanda.py` non fa 👉 né 🔎, che hanno una riga diversa (🔎 dopo la data). Si può aggiungere con `--passo` / `--controllo`.
8. **Chiave del rilancio = testo della riga.** Se cambia anche una sola parola delle scelte, è una domanda nuova con un numero nuovo. Un «DOMANDA B<n>» scritto a mano viene preso per buono.
9. **Hook nello stesso processo**: l'ambiente si cambia e poi si rimette a posto, e ogni modulo si carica da capo. Un hook futuro che cambia `sys.path` o lo stato globale potrebbe influire su quelli dopo. Oggi nessuno dei 4 lo fa.
10. **« ❓3» nell'esempio**: conta anche la B346 (Casa del Kit r8), perché la conta di titolo-giallo va da r1 a rN. È la stessa conta dello Stop: non è un mio errore, ma Mario potrebbe chiedersi perché è 3.
11. **Copia vecchia**: l'hook E319 avvisa che la copia è a b3df3c1 e il progetto a e51d3d4. Era voluto (base chiesta). Le patch si applicano anche su e51d3d4.
