# 24 · K9 · Rilettura avversaria del robot «pubblica» (20/12/2026)

## In una riga
Si può aprire: **sì dopo 1 correzione**, e la correzione non è nel file: il ramo su GitHub non ha nessuna protezione contro i push forzati, e solo così può uscire due volte lo stesso numero. Nel robot non ho trovato nessun difetto che blocca l'apertura: (i) no, (ii) no, (iii) no, (iv) no (vedi sotto). 2 note.

## Difetti

| Riga | Scenario | Provato? | Gravità | Correzione |
|---|---|---|---|---|
| ramo su GitHub (non è una riga del file) | Storia riscritta da fuori (un push forzato dal PC o dal sito: la guardia blocca solo le chat) che toglie «Kit 82» → al push dopo, `stato` legge il puntatore 81 → esce un secondo «Kit 82» con contenuto diverso. I progetti che hanno già il primo vedono lo stesso numero con un altro contenuto | In parte. Ramo senza protezione: `gh api repos/…/rules/branches/claude/kit-ramo-definitivo` → `[]`, `…/branches/…` → `"protected":false`. Dallo stesso commit di partenza `d0b7357` il robot fa 82 (S1). Il push forzato non l'ho fatto: la guardia lo blocca anche nello scratchpad, e non l'ho aggirata | da correggere prima dell'apertura | Regola sul ramo: «blocca i push forzati» e «blocca la cancellazione», senza toccare i push normali (il robot non forza mai). Il nome esatto delle regole va letto su docs.github.com prima di accenderle |
| `classe-cambio.py:274,287` | Il robot si riconosce solo dal nome dell'autore (`%an`). Una chat con `user.name github-actions[bot]` che cambia solo `casa/pubblicata.json` o `VERSIONE` viene presa per il robot e non diventa rossa | Non provato, solo letto. Il file lo dice da sé (riga 37: «difesa contro gli errori, non contro chi vuole barare») | nota | Nessuna nel robot. Basta che nessuna chat usi quel nome |
| `pubblica-kit.yml:91-94` | Nel lavoro «pubblica» il checkout lascia il token di scrittura nella config di git (`persist-credentials` non è messo a `false`). Dal giro 2 in poi le prove del ramo girano con quel token: una prova che facesse `git push` nel repo vero, invece che in una cartella finta, spingerebbe davvero | Non provato. Il codice è nostro (viene dal ramo), niente di esterno. Le prove che fanno `git push` lo fanno in repo finti (`test-avvio-check.py:95`, `test-archivio-messaggi.py:133`) | nota | `persist-credentials: false`, e il token passato solo alla riga del push |

## Cosa ho controllato e regge
Prove fatte in `/tmp/claude-0/s/221577547265/scratchpad/robot-rilettura/sim/` (repo finto delle prove vere con casa aperta al Kit 81 + un cambio verde, «origin» nudo, il passo righe 102-134 copiato in `passo.sh` e lanciato con `bash -e` come fa GitHub; prove sostituite da un comando finto).
- S1 giro normale: «Kit 82» + «Kit 82 · puntatore» in un push; il commit «Kit 82» tocca solo i 4 file; il giro in attesa dopo trova «niente da pubblicare» ed esce 0.
- S2 una chat spinge tra il commit e il push: push rifiutato, il giro 2 riprende la punta nuova, RIFÀ le prove (`PUNTA != PROVATO`), esce un solo «Kit 82» sopra il commit della chat; `manifesto-kit.py --controlla` = 0.
- S3 push rifiutato 6 volte (hook `pre-receive` che dice no): uscita 1, «origin» identico a prima, nessun numero consumato (il numero nasce dal puntatore sulla punta, non da un contatore).
- S3b prove rosse nel giro 2 (dentro `( cd … && false )`): uscita 1, niente push, la riga dopo non gira. `bash -e` ferma anche dentro il `for`.
- Shell: senza `shell:` GitHub usa `bash -e {0}`, senza `pipefail` (docs.github.com «Workflow syntax», `jobs.<job_id>.steps[*].shell`, letta il 20/12/2026). Nel file non c'è nessun `|` nei passi che decidono: il `pipefail` non serve.
- `needs` + `if:` senza `always()`: «If a job fails or is skipped, all jobs that need it are skipped unless the jobs use a conditional expression that causes the job to continue» (stessa pagina, `jobs.<job_id>.needs`). Prove rosse → «pubblica» saltato.
- `tutte-le-prove.py` esce 1 con una prova rossa (provato: 77 verdi, 2 rosse → `uscita prove 1`; le 2 rosse sono della mia copia, dove ho cambiato l'indirizzo di «origin»).

- (a) Ingressi: niente `pull_request`, quindi i fork non entrano. `workflow_dispatch` è senza ingressi e chiede il permesso di scrittura sul repo (docs.github.com «Manually running a workflow», letta il 20/12/2026). Nessun `${{ }}` dentro i `run:`: il commit provato arriva da `env:` (riga 100). Il nome del ramo è scritto fisso (riga 31). I messaggi di commit non entrano mai in un comando.
- (a) Permessi: in alto `contents: read` (righe 21-22) vale anche per «prove». Solo «pubblica» ha `contents: write` (riga 88-89), e il push ne ha bisogno. L'unica azione è `actions/checkout`, fissata allo SHA `3d3c42e5…` (v7.0.1) nei 2 lavori. Niente `pip`/`npm`/download di programmi né nel file né nelle prove (`grep`; `test-scarica-kit.py` usa un server locale su 127.0.0.1).
- (b) `git add` prende solo i file di servizio. Dopo tutta la catena (prove, progetto finto, pulizia) nella mia copia, `git status --porcelain --ignored` mostra solo `__pycache__/` ignorati, e `git diff --cached` è vuoto. Il manifesto calcolato dal disco è quindi quello della punta. In S1 il commit «Kit 82» tocca solo 4 file.
- (b) Stato a metà: i 2 commit vanno in UN push su un solo ramo (S3: con il push rifiutato, «origin» non cambia). Ogni giro parte da una macchina nuova.
- (iv) Non resta bloccato: 6 tentativi al massimo, `timeout-minutes` 30 e 60, e un giro in attesa scartato non perde niente perché il giro dopo prende la punta.
- (c) L'unico `|| true` (riga 80) sta nel passo a casa chiusa e solo a mano, e non porta a «pubblica». `0:*|3:*` (riga 60 e 114) porta a «niente» e non pubblica.

## Cosa non ho potuto provare
- Un giro «da pubblicare» vero su GitHub: la casa è chiusa, quindi il push col token del robot non è mai partito davvero. S1-S3 sono in locale con `bash -e`.
- Il push forzato (lo blocca la guardia) e cosa vedono i progetti con 2 «Kit 82» diversi (`scarica-kit.py` non l'ho letto per questo).
- La coda di `concurrency` dal vivo: l'ho solo letta (rapporto 22).
- Se `vars.PROVE_RUNNER` un giorno punta a una macchina propria, la cartella non è più pulita a ogni giro: questo non l'ho guardato, e non so se la variabile oggi è vuota.
