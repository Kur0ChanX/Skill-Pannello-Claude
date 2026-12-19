# C19 T4 · S2 · `tools/lavoro.py`: riga del diario, punto esatto, firma del commit, «salvato»

Base: `b3df3c1`. La patch `s2-lavoro.patch` crea **2 file nuovi** (`tools/lavoro.py`, 250 righe non vuote; `tools/test-lavoro.py`) e non tocca nient'altro. Controllata: `git apply --check` e `git apply` su un clone pulito a `b3df3c1`, file uguali byte per byte. I due file non ci sono nemmeno in `9612fff` (l'HEAD di adesso del repo vero), quindi la patch si applica anche lì.

## 1. Cosa ho trovato (corto)
- **I file veri non hanno una forma unica.**
  - C19: `## Diario` a metà file (in ordine di tempo, «- 19/12 00:33 · …»), poi `## PROSSIMO PASSO`. Lì da stamattina le voci «T1 · 19/12 11:54 · …» vanno in cima (la più nuova prima), mentre la coda del file è roba delle 02:05.
  - C13 e C14: Diario in fondo, chiuso da «- PUNTO ESATTO …» e «- PROSSIMO PASSO …» scritti a mano.
  - C17, C10 e C9: piano di Fable con `### Diario dell'esecuzione`. Il file finisce con `### Collaudo di Fable`. Il «PUNTO ESATTO» è scritto a mano in TESTA al file (riga 5 di C17, riga 6 di C10).
  - C1, C6, C8, C11, C12, C4, C5: nessuna sezione «diario» (sezioni a ore o «## Quando»).
  - Righe fino a 6.267 caratteri; C17 è di 337 KB.
- **`ponte-riassunto.py`** (righe 782-791): mostra gli ultimi `1800 // n` caratteri (900 se i file del lavoro sono due) dei file di `docs/lavori-in-corso/` scritti nel tratto. Il punto esatto quindi deve stare in coda ed essere corto.
- **`ora-futura.py`**: guarda solo le righe aggiunte dal commit. Un'ora con la data di oggi davanti fa scattare l'avviso solo se è più di 5 minuti avanti. L'ora messa dal programma non può esserlo.
- **`file-snelli.py`**: misura solo `ELENCO` (DA-FARE, CHI-FA-COSA, PASSAGGIO-CONSEGNE, ERRORI, CLAUDE.md). `.claude/file-snelli.txt` non c'è. Quindi i file del lavoro non vengono misurati, e la forma «- gg/mm HH:MM · …» non è mai una «voce» (`VOCE` vuole «| C123 |» o «- **E12**»).
- **`piano.py`**:
  - Il sigillo guarda l'ultimo blocco `## Piano`, senza le sottosezioni Diario, Per Fable e Collaudo.
  - Una riga scritta in fondo a un piano che finisce in una parte NON aperta romperebbe il sigillo.
  - Il suo avviso `scritto` guarda solo Edit e Write, non Bash.
- **`guardia.py`**:
  - Cerca «[skip ci]» nel TESTO del comando `git commit`. Con `-F file` non lo vede più.
  - `SCRIPT` riconosce anche `$(python3 …`: con un merge a metà, «script e commit nello stesso comando» viene negato.
- **`file-nuovi.py`**: lascia libera `docs/lavori-in-corso/`.
- **`kit-push.py`, `numeri-doppi.py`, `consegne-push.py`**: guardano il comando `git push` della chat. Restano tutti validi perché lo strumento non fa push.
- **`REGOLE.md`**: «Un posto solo per il lavoro»; «scritto» o «salvato» solo con `git rev-parse HEAD` = `origin/<ramo>`. Ramo: `.claude/ramo-di-lavoro.txt` = `claude/kit-ramo-definitivo`.

## 2. Regole scelte
- **File**: si cerca `<C>` come prefisso in `docs/lavori-in-corso/`. Se `<C>` finisce con una cifra, dopo non può venire un'altra cifra: «C1» trova `C1-…` e non `C10-…`. Nessun file o più di uno → errore che dice quali file ha trovato. Va bene anche un percorso `.md` intero.
- **Dove va la riga** «`- gg/mm HH:MM · testo`»:
  - va in fondo all'**ultima** sezione il cui titolo contiene «diario»;
  - la sezione finisce al titolo dopo dello stesso livello o più alto; i blocchi ``` sono esclusi;
  - va dopo l'ultima riga piena e sopra le righe finali «PUNTO ESATTO …» o «PROSSIMO PASSO …» (anche nella forma «- …» scritta a mano);
  - se non c'è una sezione «diario», nasce `## Diario` in coda (prima del punto).
  - Esempi: in C19 va sotto `## Diario` (riga 144). In C17, C10 e C9 va nel `### Diario dell'esecuzione` del piano, che è una parte aperta: il sigillo non cambia (provato).
- **Punto**:
  - «`PUNTO ESATTO (gg/mm HH:MM): …`» è sempre l'**ultima riga**, con una riga vuota prima (senza la riga vuota, in Markdown il punto si attaccherebbe all'ultima voce della lista);
  - si tolgono TUTTE le righe di quella forma esatta, ovunque siano (mai due, anche dopo un merge);
  - le righe scritte a mano in altre forme restano. La prima volta lo strumento lo dice in una nota, con i numeri delle righe;
  - se il file finisce dentro un piano sigillato, in una parte non aperta, il punto si rifiuta (uscita 1, file uguale);
  - se il punto è più lungo di 850 caratteri, una nota avvisa che il ponte ne mostra circa 900.
- **Testo**: gli a capo (anche `\r` e `\u2028`) diventano « · ». Virgolette, «$», backtick ed emoji restano uguali. Un testo vuoto dà errore.
- **Rilancio**: se il testo è uguale all'ultima voce del diario, lo strumento esce con 0 e scrive «riga già c'è uguale», senza riscriverla. Il punto rilanciato si sostituisce.
- **Scrittura**:
  - atomica: un file temporaneo nella stessa cartella, `fsync`, poi `os.replace`; i permessi restano quelli di prima;
  - si scrive il file vero anche se il percorso è un collegamento;
  - il file si legge e si scrive una volta sola; a ogni riga si guarda solo l'inizio (`startswith`), con una sola espressione regolare corta e legata all'inizio, e solo sulle righe che cominciano con «PUNTO ESATTO (»;
  - `flock` su `.git/lavoro.lock`: due comandi insieme si aspettano a vicenda;
  - gli a capo `\r\n` restano `\r\n`.
- **Firma**:
  - scrive `<titolo>\n\n<righe finali>\n` in `.git/lavoro-firma-<id>.txt` (percorso da `git rev-parse --git-path`) e stampa il percorso assoluto su stdout;
  - le righe finali (`Co-Authored-By:` e `Claude-Session:`) le copia dall'ultimo commit (fra i 50 trovati con `git log -F --grep=<id>`) che ha una riga `Claude-Session:` che FINISCE con l'id. L'id viene da `CLAUDE_CODE_REMOTE_SESSION_ID`, senza la parte fino al primo «_»;
  - se non trova quel commit: uscita 1, l'errore va su stderr e chiede `--coda`; stdout resta vuoto, quindi `git commit -F ""` fallisce e non nasce nessun commit;
  - «[skip ci]» e simili sono rifiutati con la stessa espressione di `guardia.py` (la prova controlla che restino uguali);
  - nel codice non c'è nessun nome di modello (la prova lo controlla).
- **Salvato**: usa solo comandi che leggono:
  - `rev-parse`, `--no-optional-locks status --porcelain --untracked-files=all` (non riscrive nemmeno l'indice: provato), `ls-remote origin refs/heads/<ramo di lavoro>` (40 s al massimo), `merge-base --is-ancestor`, `rev-list --count`, `cat-file -e`;
  - stampa UNA riga ed esce con 0 o 1.
- **VINCOLO**:
  - c'è un solo `subprocess.run`, dentro `git()`, che accetta solo `LETTURA = (rev-parse, status, ls-remote, log, merge-base, rev-list, cat-file)`; un altro comando dà `SystemExit` (provato con `commit`);
  - lo strumento non lancia `add`, `commit`, `push`, `fetch` o `merge`.

## 3. Come si usa: il comando che la chat scrive dopo ogni pezzo
Un solo comando. Il heredoc con `'FINE'` lascia passare backtick, «$» e apostrofi senza problemi di virgolette:
```
python3 -I tools/lavoro.py riga C19 - <<'FINE' && git add docs/lavori-in-corso/C19-*.md && git commit -q -F "$(python3 -I tools/lavoro.py firma 'C19 T4: secondo pezzo, comando unico')" && git push -q origin claude/kit-ramo-definitivo && python3 -I tools/lavoro.py salvato
secondo pezzo: comando unico con heredoc
PUNTO: dopo il secondo pezzo; prossimo: rapporto
FINE
```
Uscita vera (prova in un clone della copia, con remoto finto locale `demo-remoto.git`):
```
19/12 12:44 · docs/lavori-in-corso/C19-revisione-kit-completo.md · riga 145 · punto = ultima riga (tolte 1 di prima)
SALVATO 206eb90 = GitHub
uscita 0
```
Il primo pezzo, a comandi separati, con le uscite vere:
```
$ python3 -I tools/lavoro.py salvato
SALVATO 113a97f = GitHub                                     (uscita 0)
$ python3 -I tools/lavoro.py riga C19 - <<'FINE' … (testo con `tools/lavoro.py`, l'apostrofo, $soldi, 🧩; riga «PUNTO: …»)
19/12 12:44 · docs/lavori-in-corso/C19-revisione-kit-completo.md · riga 144 · punto = ultima riga · nota: 4 righe con «PUNTO ESATTO» scritte a mano restano (righe 147, 148, 149)
$ python3 -I tools/lavoro.py salvato
NON SALVATO: 1 file non salvati (primo: docs/lavori-in-corso/C19-revisione-kit-completo.md): manca il commit   (uscita 1)
$ git add … && git commit -q -F "$(python3 -I tools/lavoro.py firma 'C19 T4: prova dal vivo dello strumento')" && git push … && python3 -I tools/lavoro.py salvato
SALVATO e78d704 = GitHub                                     (uscita 0)
$ git log -1 --format=%B
C19 T4: prova dal vivo dello strumento

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01WTjqUtM4X1RoX7BBfMgPnG
```
Altre forme:
- `riga C19 '<testo>' --punto '<punto>'` (solo testi senza apostrofi);
- `punto C19 '<testo>'` (anche `-`);
- `firma '<titolo>' --coda '<righe>'`.

Hook provati sul comando unico:
- `guardia.py` con quel comando: uscita 0, niente stampato (passa);
- `ora-futura.py` sul commit dello strumento: silenzio;
- controprova: con l'ora finta 10 minuti prima, `ora-futura.py` avvisa «12:44 … (+10 min)». Quindi guarda davvero quelle righe, e il silenzio vale.

## 4. Casi di prova (`tools/test-lavoro.py`, 49 controlli)
- **Prova rossa prima** (`rossa-prima.txt`, senza lo strumento): 39 controlli rossi e 6 verdi.
  - I 6 verdi controllano cose che NON devono succedere: niente file temporanei, permessi, `ora-futura` e `file-snelli` su righe scritte a mano nel test, la durata su C19, l'indice di git non toccato. Senza lo strumento sono verdi da soli.
  - Sono 45 righe e non 49 per due motivi. Senza lo strumento, i 4 controlli sul codice diventano UN solo rosso («lo strumento si importa»). E il controllo «`git commit -F` usa il testo uguale» non parte, perché non c'è un file della firma.
- **Con lo strumento**: 49 su 49, «TUTTO OK».
- **Righe**: Diario a metà file · Diario del piano chiuso dal titolo dopo, dello stesso livello · `## Diario` che nasce in coda · «# diario» dentro ``` ignorato · riga sopra «- PUNTO ESATTO» e «- PROSSIMO PASSO» a mano · file senza a capo finale · `\r\n` · virgolette, «$», backtick, `\n` scritto come testo, emoji, a capo veri · testo vuoto · rilancio identico · stdin con «PUNTO:» · `--punto`.
- **Punto**: ultima riga, il secondo sostituisce il primo, quello a mano resta, nota solo la prima volta · permessi 0640 tenuti · due righe dello strumento dopo un merge → ne resta una · punto lungo → nota sul ponte · piano sigillato → errore e file uguale.
- **Prefisso**: C1 contro C10 · due file uguali → errore · nessun file → errore.
- **Ora**: con l'ora vera, la riga = ora italiana entro 2 minuti · `ora-futura.sospette` = [] · `file-snelli.VOCE` non riconosce le righe.
- **File veri**:
  - copia di C19: la riga va al posto calcolato a parte, il punto va ultimo, il resto resta identico; 0,04 s; la coda di 900 caratteri contiene il punto;
  - copia di C17 (337 KB): `piano.impronta(piano.blocco(…))` è uguale prima e dopo; la riga sta nella `sezione('diario')` del piano; 0,04 s.
- **Firma**: righe copiate dalla sessione giusta (non da un'altra sessione, non da un testo che cita l'id) · il file sta in `.git/` · `git commit -F` dà lo stesso testo · sessione senza commit → uscita 1, stdout vuoto, dice `--coda` · `--coda` · «[skip ci]» rifiutato.
- **Salvato**: pulito e allineato · indice non toccato · file cambiato · 1 commit non mandato · dopo il push · GitHub con un commit che qui non c'è («fetch») · ramo diverso.
- **Vincoli**: solo LETTURA · `git('commit')` rifiutato · un solo `subprocess.run`, niente `os.system` né `Popen` · `SALTA_CI` uguale a quello di `guardia.py` · nessun nome di modello nel codice.
- **Tutte le prove, nella copia con la patch**: `timeout 280 python3 -I tools/tutte-le-prove.py`. Ultima riga, parola per parola: **«69 prove · 69 verdi · 0 rosse · 85 s (4 alla volta)»**. Anche `test-quotepath.py` è verde (19 ok): la chiamata a git ha `errors='replace'`.

## 5. Occhio critico, caso per caso
- **Due chat sullo stesso file**:
  - le righe di tutte e due finiscono nello stesso posto, in fondo al diario, e git va in conflitto all'unione;
  - il punto invece si ripara da solo: se un merge ne lascia due, il `punto` dopo li toglie tutti e ne mette uno (provato);
  - la difesa vera resta la regola che c'è già: un file del lavoro per chat (`CHI-FA-COSA`). Vedi il dubbio 2.
- **File grande**: C17, 337 KB, in 0,04 s. Lettura e scrittura in un solo passaggio, quasi tutto `startswith`, nessuna espressione regolare su tutto il testo. Scrittura atomica e `flock`.
- **Testo strano**: provato. In una riga di comando con `"…"` la shell sostituisce backtick e «$» PRIMA dello strumento: per questo c'è il modo `-` col heredoc `<<'FINE'`, quello consigliato.
- **File senza a capo finale**: provato (niente righe incollate). `\r\n` resta.
- **Rilancio**: niente riga doppia (confronto con l'ultima voce del diario); il punto si sostituisce.
- **`ora-futura.py`**: non scatta (provato sulla funzione e dal vivo sull'hook, con la controprova).
- **File snelli**: i file del lavoro non sono misurati, e la forma della riga non è una «voce» (provato).
- **Sigillo del piano**: la riga va nel Diario del piano, cioè nella parte aperta; il punto va in coda, che nei file veri è il Collaudo, anche quello aperto. Il caso «coda dentro una parte chiusa» è rifiutato.

## 6. Riga proposta (NON scritta nei file)
Per `docs/kit-progetto/REGOLE.md`, in fondo al punto «**Un posto solo per il lavoro**»:
> Riga del diario, punto esatto e firma del commit con `tools/lavoro.py` (l'ora la mette il programma, mai a mano; il comando intero in testa al file), poi «salvato» con `python3 -I tools/lavoro.py salvato`.

## 7. DUBBI
1. **Righe finali dopo un cambio di modello.** La firma copia `Co-Authored-By` dall'ultimo commit della sessione. Dal vivo ha copiato «Claude Fable 5.2», ma le istruzioni di questo aiutante dicono un altro modello. Dopo un cambio di motore nella stessa sessione la riga copiata è quella vecchia. Lo strumento non può saperlo senza scrivere nomi di modelli. Rimedio di oggi: dopo un cambio, il primo commit con `--coda`; i commit dopo copiano da quello. Va scritto nella regola o in un hook? Decide chi coordina.
2. **Conflitti fra due chat** (e fra la scorta e il ramo). Una strada sarebbe `.gitattributes` con `docs/lavori-in-corso/*.md merge=union`: niente conflitti, perché git tiene le righe di tutte e due. Il punto doppio si ripara al `punto` dopo. Il rischio: le modifiche a mano a metà file potrebbero uscire doppie o mescolate. NON l'ho fatto: è un file in più e cambia il comportamento delle unioni (`scorta.py`, E36). Serve il sì.
3. **Punto esatto scritto a mano.** C17 (riga 5) e C10 (riga 6) lo hanno in TESTA. C19 ha 4 righe con «PUNTO ESATTO» e la sezione `## PROSSIMO PASSO` con le voci più nuove in cima. Lo strumento non le sposta né le toglie: dice solo la prima volta che restano. Va fatta una pulizia a mano, una volta per file? Senza pulizia, dopo un riassunto il ponte mostra il punto nuovo in coda, ma chi legge il file dall'alto trova prima quello vecchio.
4. **C19 scrive le voci nuove in cima a `## PROSSIMO PASSO`.** Lo strumento le mette invece in fondo a `## Diario`, in ordine di tempo. Ho scelto il Diario perché vale per tutti i file (una regola sola) e perché il punto in coda già dice «dove sono». Se la chat vuole tenere le voci in cima, serve un altro modo.
5. **Dove finisce il punto nei piani.** In C17 e C10 il punto finisce sotto il titolo `### Collaudo di Fable` (fuori dal sigillo: provato). Ma il Collaudo è per il verdetto di Fable parola per parola. Sarebbe più pulito un `## Punto esatto` in coda (anche lui fuori dal sigillo). Non l'ho fatto per non cambiare la forma dei piani (skill `fable-opus`).
6. **`guardia.py` non vede più il messaggio del commit.** Con `-F file` il messaggio non sta nel comando. Lo strumento ripete il controllo «[skip ci]», e la prova lo tiene uguale. Un controllo NUOVO che la guardia mettesse in futuro sul messaggio del commit non vedrebbe i messaggi scritti con `firma`. Inoltre, con un merge a metà la guardia nega `git commit -F "$(python3 …)"` («script e commit»): in quel caso si usa `-m`.
7. **`piano.py scritto` non vede lo strumento** (guarda solo Edit e Write). Va bene: lo strumento scrive solo in parti aperte del piano, o rifiuta. Il controllo del push (`piano.py prima`) resta.
8. **Cosa conta come «non salvato».** `salvato` conta come «non salvato» anche un file nuovo qualunque, non solo quelli del lavoro. Per me è giusto: «salvato» = tutto su GitHub, come dice REGOLE. Ma può dire NON SALVATO per un file lasciato da un'altra chat nello stesso contenitore.
9. **GitHub irraggiungibile.** In quel caso esce con 1 («GitHub non risponde …»), come il «non salvato»: non c'è un terzo codice d'uscita, perché il compito diceva 0 o 1.
10. **Rilancio dopo altre voci.** Il controllo del doppione guarda solo l'ultima voce del diario. Lo stesso testo, scritto più tardi dopo altre voci, si riscrive: è voluto, ma è da sapere.
11. **«PUNTO:» nel testo.** Nel modo stdin, una riga del testo che comincia con «PUNTO:» viene presa come inizio del punto.
12. **`LAVORO_ADESSO`** (ora finta, solo per le prove). Se resta per sbaglio nell'ambiente, l'ora scritta è sbagliata. È lo stesso modello di `ORA_FUTURA_ADESSO`.
13. **Il lucchetto `flock`** protegge strumento contro strumento, non contro un Edit fatto nello stesso istante.
14. **Lunghezza.** `lavoro.py` ha 250 righe non vuote (282 con le vuote): una trentina sono la spiegazione in testa.
