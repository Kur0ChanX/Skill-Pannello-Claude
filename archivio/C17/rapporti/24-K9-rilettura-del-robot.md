# 24 · K9 · Rilettura avversaria del robot «pubblica» (20/12/2026)

In una riga: da riempire

## Difetti

| Riga | Scenario | Provato? | Gravità | Correzione |
|---|---|---|---|---|

## Cosa ho controllato e regge
Prove fatte in `/tmp/claude-0/s/221577547265/scratchpad/robot-rilettura/sim/` (repo finto delle prove vere con casa aperta al Kit 81 + un cambio verde, «origin» nudo, il passo righe 102-134 copiato in `passo.sh` e lanciato con `bash -e` come fa GitHub; prove sostituite da un comando finto).
- S1 giro normale: «Kit 82» + «Kit 82 · puntatore» in un push; il commit «Kit 82» tocca solo i 4 file; il giro in attesa dopo trova «niente da pubblicare» ed esce 0.
- S2 una chat spinge tra il commit e il push: push rifiutato, il giro 2 riprende la punta nuova, RIFÀ le prove (`PUNTA != PROVATO`), esce un solo «Kit 82» sopra il commit della chat; `manifesto-kit.py --controlla` = 0.
- S3 push rifiutato 6 volte (hook `pre-receive` che dice no): uscita 1, «origin» identico a prima, nessun numero consumato (il numero nasce dal puntatore sulla punta, non da un contatore).
- S3b prove rosse nel giro 2 (dentro `( cd … && false )`): uscita 1, niente push, la riga dopo non gira. `bash -e` ferma anche dentro il `for`.
- Shell: senza `shell:` GitHub usa `bash -e {0}`, senza `pipefail` (docs.github.com «Workflow syntax», `jobs.<job_id>.steps[*].shell`, letta il 20/12/2026). Nel file non c'è nessun `|` nei passi che decidono: il `pipefail` non serve.
- `needs` + `if:` senza `always()`: «If a job fails or is skipped, all jobs that need it are skipped unless the jobs use a conditional expression that causes the job to continue» (stessa pagina, `jobs.<job_id>.needs`). Prove rosse → «pubblica» saltato.
- `tutte-le-prove.py` esce 1 con una prova rossa (provato: 77 verdi, 2 rosse → `uscita prove 1`; le 2 rosse sono della mia copia, dove ho cambiato l'indirizzo di «origin»).

## Cosa non ho potuto provare
