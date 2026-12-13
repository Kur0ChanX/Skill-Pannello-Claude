# 11 · Avvio, riavvio e scorta: cosa entra nel contesto a ogni partenza e quanto costa

Stesura 13/12. Solo studio: nessun file del repo toccato, tranne questo.

**Come rifare le misure.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/11-avvio-scorta; R=~/.claude/projects/*/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl` (registro vivo della chat Principale: 6.567 righe, 20,9 MB, dal 12/12 08:36 al 13/12 12:23 UTC, circa 27 ore e 45 minuti). Poi `python3 -I $S/m02.py $R` (durate), `m03.py $R -1` (caratteri e frasi), `m04.py $R` (cosa ha fatto Claude dopo ogni avvio). I comandi `git` sono scritti nelle prove. Token = caratteri diviso 3,3: è una stima.

**In una riga.** L'avvio costa poco (circa 27.500 token in 28 ore, 60% è il ponte del riassunto, già sistemato). Il difetto vero è un altro: la scorta mette nel proprio commit un file di servizio che poi l'avvio scambia per «lavoro non nel ramo». Da lì nascono avvisi ripetuti, unioni inutili e una storia del ramo fatta per due terzi di commit automatici.

## 1. Misure

| Cosa | Numero | Comando |
|---|---|---|
| Avvii nel registro | 23: 1 avvio, 16 riavvii del contenitore (uno ogni 1 h 44 min in media), 6 dopo un riassunto | `m03.py` |
| Contesto aggiunto in tutto | 90.894 caratteri (circa 27.500 token) | `m03.py` |
| Avvio vero | 3.643 caratteri (circa 1.100 token) | `m03.py` |
| Riavvio | media 2.050 caratteri (1.550–2.866); 16 riavvii = 32.812 (circa 9.900 token) | `m03.py` |
| Dopo un riassunto (ponte) | media 9.073 (5.156–14.105); 6 = 54.439 (circa 16.500 token) | `m03.py` |
| Copie ripetute nei 16 riavvii | 20.761 caratteri su 32.812 (63%) | `m03.py` |
| Ultimo riavvio (13:21, dopo la correzione di oggi `ea4f636`) | 2.465 caratteri: scorta mia 455, scorte altrui 577, guardia dell'ambiente 571, messaggi dopo l'handoff 254, Aspetta Mario 350, testa 229, promesse 28 | `m03.py $R -1` |
| Durata `avvio-check.py` | mediana 1,6 s, massimo 2,7 s (tetto 90 s) | `m02.py` |
| Durata `kit-check.py` | mediana 2,3 s, massimo 3,6 s (tetto 30 s) | `m02.py` |
| Rami su origin | 4: lavoro, `main`, 2 `scorta-*` | `git branch -r` |
| Commit dal 12/12 | 438, di cui 290 «Scorta automatica» (66%); 152 il 12/12, 139 il 13/12 fino alle 12:23 UTC | `git log --since=2026-12-12T00:00:00 --format=%s` |
| Ultimi 30 commit | 20 di scorta | `git log -30 --format=%s` |
| Sul solo primo genitore | 165 commit, 17 di scorta | `git log --first-parent …` |
| Ora più piena | 66 scorte fra le 08 e le 09 UTC del 13/12; 25 minuti con 3 o più scorte, 3 minuti con 5 | `git log --grep … --date=format:'%d %H:%M'` |
| File toccati da 201 scorte (dal 12/12 12:30) | 19 in tutto; 191 scorte hanno 2 genitori | `git log --name-only`, `%p` |
| Crescita dei file | `docs/MESSAGGI-MARIO.md` 4.478 byte (tetto 40 voci), `archivio/messaggi-mario` 20 KB, `archivio/consumo` 24 KB in 3 file, pacchetto git 3,11 MiB | `wc -c`, `du -sh`, `git count-objects -vH` |

Giudizio sulle misure: tempi e crescita dei file non sono un problema. Non propongo niente lì.

## 2. Trovate

### 11-1 · difetto · Un file di servizio della scorta passa per «lavoro non nel ramo»
- **PROVA.** `scorta.py:793-797` mette nel commit di ogni scorta `archivio/consumo/<giorno>-<sessione>.json` (i totali dei token). `lavoro_della_scorta` (`scorta.py:253-254`) toglie dal conto solo `FILE_SCORTA` e `archivio/messaggi-mario/`. Esperimento (funzione vera, importata con `python3 -I -B`): scorta `…01Rwcxc3w2Hs` → `nuovo`, `messaggi_nuovi` = `[]`, unico file diverso `archivio/consumo/2026-12-12-2421403c138f.json`. Tolta anche `archivio/consumo/` la lista è vuota: sarebbe `niente`.
- **Effetto misurato.** Il pezzo «SCORTE con lavoro non presente nel ramo (1…)» è in 16 riavvii su 16 (577 caratteri l'ultimo). Claude non ci ha mai fatto nulla, ed è giusto: la scorta è «non della tua». Il ramo ha 1 commit avanti e 348 indietro, fermo dal 12/12 08:36.
- **Blocca anche la pulizia.** `tools/pulisci-scorte.py:149` toglie una scorta chiusa solo se `lavoro_della_scorta(...) == "niente"`: con questo difetto nessuna scorta che ha un file di consumo va mai via. La sessione `3w2Hs` non è in `docs/CHI-FA-COSA.md` (chiusa), eppure il ramo è ancora lì.
- **Causa.** Provata dall'esperimento: manca `archivio/consumo/` nell'elenco dei file di servizio.
- **Rimedio.** In `scorta.py:253-254` aggiungere `and not f.startswith("archivio/consumo/")` (stessa cosa alla riga 248 per i conflitti), più un caso in `tools/test-scorta.py`. I totali non si perdono: li raccoglie `pulisci-scorte.py --consumo` (riga 197).
- **Valore 4 · costo 1 · rischio 2.**

### 11-2 · ipotesi · La scorta della propria sessione: «uniscila» a quasi ogni riavvio
- **PROVA.** «È della tua sessione (…: riavvio): uniscila» in 15 riavvii su 16 (455 caratteri l'ultimo). Nei primi 12 strumenti dopo il riavvio Claude ha fatto il merge in 6 casi su 15 (`m04.py`: 5 più 1 scritto con una variabile). Ogni merge porta nel ramo la catena delle scorte: da qui i 290 commit su 438.
- **Causa.** Ipotesi, non provata sui riavvii passati: spesso la differenza era solo `archivio/consumo/` e `docs/ULTIMA-RISPOSTA.md`, come in 11-1. Oggi alle 13:30 no: la scorta ha anche 2 rapporti veri non ancora salvati, e lì l'avviso è giusto.
- **Rimedio.** Prima 11-1, poi rimisurare su 5 riavvii quante volte l'avviso resta. Se resta spesso: quando la scorta è della stessa sessione e il merge simulato non ha conflitti, lo fa l'hook (già fa fetch e merge del ramo) e dice una riga sola.
- **Valore 3 · costo 2 · rischio 3** (un merge automatico all'avvio va provato bene).

### 11-3 · difetto · La storia del ramo è coperta dalle scorte
- **PROVA.** 290 commit su 438 in due giorni; 20 degli ultimi 30. Il primo comando della sessione è stato `git log --oneline -5` (registro, riga dopo la 5): con questa storia mostra quasi solo scorte.
- **Causa.** Ogni scorta ha due genitori (`scorta.py:812-814`) e l'unione la porta nel ramo con tutta la catena.
- **Rimedio.** Dove il kit dice di guardare gli ultimi commit (skill `consegne` «Avvio», hook) usare `git log --first-parent --oneline`: restano 17 scorte su 165. Una parola in più, niente altro.
- **Valore 3 · costo 1 · rischio 1.**

### 11-4 · difetto · L'allarme «guardia dell'ambiente» suona da 28 ore e nessuno lo chiude
- **PROVA.** `kit-check.py:171-189`. Uscita di 653 caratteri in 16 riavvii su 16 e 1.237 all'avvio; 571 caratteri nell'ultimo riavvio. `ls ~/.claude/guardia-sempre.sh` → non esiste, adesso. Nessuna chiamata con `guardia-sempre` o `update_environment` nei primi 12 strumenti dopo alcun avvio (`m04.py`, colonna `guard` = 0 su 23). `grep` in `docs/DA-FARE.md` e `docs/ERRORI.md`: nessuna riga.
- **Causa.** Ipotesi: l'avviso chiede «dillo a Mario», ma non diventa una voce da chiudere; si ripara solo da un'altra chat (quella degli ambienti). Non ho misurato se a Mario è stato detto in chat.
- **Rimedio.** `kit-check.py` guarda se `docs/DA-FARE.md` ha già la voce 🔴: se manca, testo intero più «scrivi la voce»; se c'è, una riga corta (circa 80 caratteri) col codice della voce. L'allarme resta, ma smette di essere rumore.
- **Valore 4 · costo 2 · rischio 2** (è un buco di sicurezza aperto, non un fastidio).

### 11-5 · idea · «Leggili TUTTI» detto anche quando i messaggi sono già in chat
- **PROVA.** «MESSAGGI DOPO L'HANDOFF… leggili TUTTI prima di lavorare» in 13 riavvii su 16 (254 caratteri; l'ultimo dice 32 messaggi). Claude ha aperto `docs/MESSAGGI-MARIO.md` nei primi 12 strumenti in 5 riavvii su 16. Il file pesa 4.478 byte (circa 1.350 token a lettura).
- **Causa.** `avvio-check.py:728` conta dal commit delle consegne, non da quando è nata la sessione: in un riavvio quei messaggi li ha ricevuti questa stessa chat.
- **Rimedio.** Nel riavvio (`riavvio` vero, riga 1110) contare solo i messaggi arrivati dopo l'ultimo avvio; se sono zero, niente pezzo. Un ordine che si può saltare 11 volte su 16 insegna a saltare gli ordini.
- **Valore 3 · costo 2 · rischio 2.**

### 11-6 · ipotesi · Troppe scorte quando lavorano gli aiutanti
- **PROVA.** Fra le 08 e le 09 UTC del 13/12: 66 scorte. Nello stesso tempo il registro ha 32 messaggi in arrivo (quasi tutti avvisi degli aiutanti), 32 fine-turno, 68 Bash/Edit/Write. La pausa di 120 secondi (`PAUSA_TOOL`, `scorta.py:932`) vale solo per «tool» (riga 987): «msg» e «stop» salvano sempre.
- **Causa.** Ipotesi: ogni avviso di un aiutante fa una scorta all'arrivo e una alla fine del turno. Non ho isolato le due parti.
- **Rimedio.** In `scorta.py`, per «msg», niente scorta se il testo è un avviso di sistema (l'elenco `AVVISI_DI_SISTEMA` c'è già, riga 256): la fa lo «stop» subito dopo. Dimezza le scorte in quelle ore senza allungare il tempo scoperto.
- **Valore 2 · costo 2 · rischio 3** (la scorta è la rete di sicurezza: si tocca per ultima).

### 11-7 · difetto · In questo repo la pulizia notturna su GitHub non può partire
- **PROVA.** `.github/workflows/pulisci-scorte.yml` (cron `17 4 * * *`) sta solo sul ramo di lavoro. `git ls-tree -r --name-only origin/main` → 8 file (`.claude-plugin`, `README.md`, `ambiente`, `sessioni`), nessun workflow, nessun `tools/`. `git remote show origin` → `HEAD branch: main`.
- **Causa.** I giri a orario di GitHub partono solo dal ramo predefinito: lo dico a memoria, va confermato sul manuale. Qui `main` è il negozio delle mod e non ha i file del kit. Non ho guardato l'elenco dei giri su GitHub.
- **Effetto.** La regola «la pulizia delle altre la fa la notte» qui non vale: resta solo il giro lanciato dall'hook d'avvio, che oggi è fermato da 11-1.
- **Rimedio.** Scelta di Mario (tocca `main`, cioè il negozio): o il solo file del workflow va anche su `main`, o nel `CLAUDE.md` del progetto una riga dice che qui la pulizia la fa l'avvio. Intanto `kit-check.py` può avvisare una volta se il workflow manca sul ramo predefinito.
- **Valore 3 · costo 2 · rischio 2.**

## 3. Ordine consigliato

1. 11-1 (una riga più una prova): toglie il pezzo più ripetuto, sblocca la pulizia e forse metà di 11-2.
2. 11-4: è l'unica voce di sicurezza.
3. 11-3 (una parola nei comandi d'avvio).
4. 11-7: chiedere a Mario quale delle due strade.
5. 11-5.
6. 11-2 solo dopo aver rimisurato; 11-6 per ultima, o mai.

`scorta.py`, `avvio-check.py` e `kit-check.py` sono file del kit: le correzioni vanno portate anche alla fonte del kit.

Non misurato: quanto dura un giro di `scorta.py` (il registro non segna gli hook senza uscita, e provarla avrebbe fatto un commit e un push); l'elenco vero dei giri su GitHub e se il giro di pulizia lanciato dall'avvio è partito; cosa c'era nelle scorte dei 15 riavvii passati; gli avvii delle altre catene e degli altri progetti (un solo registro, una sola chat).
