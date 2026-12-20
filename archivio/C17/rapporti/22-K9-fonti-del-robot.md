# 22-K9 Fonti del robot (tutte le pagine lette il 20/12/2026; 20 chiamate di strumenti)
Base: https://docs.github.com/en/actions/ (D) e https://github.com/actions/checkout (C).

## In una riga
(a) gratis e senza tetto sulle standard in repo pubblici; (b) checkout senza `ref` = commit del giro, non la punta; ultima maggiore v7 (v7.0.1); (c) 1 in corso + 1 in attesa, il vecchio in attesa viene annullato.

## (a) Minuti
- "Use of the standard GitHub-hosted runners is free and unlimited on public repositories." (gratis e senza limite sulle standard nei repo pubblici)
  Pagina «GitHub-hosted runners», D reference/runners/github-hosted-runners
- "GitHub Actions usage is free for standard GitHub-hosted runners in public repositories, and for self-hosted runners."
  Pagina «Billing and usage», D concepts/billing-and-usage
- ubuntu-slim: "These runners—specified using the workflow label `ubuntu-slim`—offer a lower-cost option for running lightweight operations." / "Single-CPU GitHub-hosted runners are available in both public and private repositories." / "The job timeout for single-CPU runners is 15 minutes." / "`ubuntu-slim` runners execute Actions workflows in Ubuntu Linux, inside a container rather than a full VM instance." (container, non VM)
  Stessa pagina «GitHub-hosted runners».
- La frase «gratis e senza limite» non nomina `ubuntu-slim` (la pagina Billing non lo cita): `ubuntu-slim` è dichiarato disponibile in repo pubblici e privati, ma «gratis» per esso non è scritto in una frase esplicita.

## (b) Punta del ramo
- C README: "Only a single commit is fetched by default, for the ref/SHA that triggered the workflow." Input `ref`: "The branch, tag or SHA to checkout."; "When checking out the repository that triggered a workflow, this defaults to the reference or SHA for that event."
- Evento push: `GITHUB_SHA` = "Tip commit pushed to the ref." (D reference/workflows-and-actions/events-that-trigger-workflows, sezione push). Quindi senza `ref` si prende il commit di quel push (se nel frattempo il ramo è avanzato, NON la punta di adesso). Con `ref: <nome del ramo>`: la pagina dice solo che `ref` è «branch, tag or SHA»; che prenda la punta attuale è deduzione, non frase scritta.
- Ultima maggiore: README usa `actions/checkout@v7`; Releases (github.com/actions/checkout/releases): v7.0.1 «Latest» (20 Jul; la pagina non dà l'anno), v7.0.0 18 Jun. Il giro nel repo usa già v7.0.1 (SHA 3d3c42e5…).
- `fetch-depth`: "Number of commits to fetch. 0 indicates all history for all branches and tags." Default 1.
- `persist-credentials`: "Whether to configure the token or SSH key with the local git config." Default true. Nota v6: "`persist-credentials` now stores credentials in a separate file under `$RUNNER_TEMP` instead of directly in `.git/config`."
- Novità v7: "checkout now refuses to check out fork pull request code by default." (opt-in `allow-unsafe-pr-checkout: true`; non tocca il push)
- Permesso: tabella permessi (D reference/workflows-and-actions/workflow-syntax, `permissions`): "Work with the contents of the repository. For example, `contents: read` permits an action to list the commits, `contents: write` allows the action to create a release." `contents` = read/write/none, write include read. README checkout raccomanda solo `contents: read`.
```yaml
# C README, esempio push (senza blocco permissions):
on: push
steps:
  - uses: actions/checkout@v7
# D: permissions
permissions:
  contents: write
```
- Sul fatto che i push col token del giro non fanno partire altri giri: D events-that-trigger-workflows (sezione pull_request) dice "other `GITHUB_TOKEN`-triggered events do not create workflow runs at all" (eccezioni workflow_dispatch e repository_dispatch).

## (c) Uno alla volta e valori fra lavori
- D concepts/workflows-and-actions/concurrency: "by default only one run can be pending in a concurrency group"; "any additional pending runs cancel the previous one." Opt-in: "you can opt in to queuing, which allows multiple runs to wait in line and execute in order."
- D how-tos/.../control-workflow-concurrency: "there can be at most one running job or workflow in a concurrency group at any time."; il nuovo giro "will be `pending`"; con `queue: max` fino a 100 in attesa (oltre, annullati).
- D workflow-syntax: "By default, any existing `pending` job or workflow in the same concurrency group will be canceled"; "To also cancel any currently running job or workflow in the same concurrency group, specify `cancel-in-progress: true`."
- Quindi con `cancel-in-progress: false`: il 1° continua; il 2° resta in attesa; quando arriva il 3°, il 2° viene annullato e il 3° resta in attesa (1 in corso + 1 in attesa). Questa sequenza 1-2-3 è la lettura delle frasi sopra, non un esempio scritto sulla pagina.
```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: false   # (la pagina mostra true; false è il predefinito)
```
- Valori fra lavori (D how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs): "Use the `jobs.<job_id>.outputs` syntax to define the outputs for the job." / "To access the outputs in the dependent job, use the `needs.<job_id>.outputs.<output_name>` syntax."
```yaml
jobs:
  job1:
    runs-on: ubuntu-latest
    outputs:
      output1: ${{ steps.step1.outputs.test }}
    steps:
      - id: step1
        run: echo "test=hello" >> "$GITHUB_OUTPUT"
  job2:
    runs-on: ubuntu-latest
    needs: job1
    steps:
      - env:
          OUTPUT1: ${{needs.job1.outputs.output1}}
        run: echo "$OUTPUT1"
```
- `$GITHUB_OUTPUT` (D reference/workflows-and-actions/workflow-commands): `echo "{name}={value}" >> "$GITHUB_OUTPUT"`; il passo che scrive "needs an `id`".
- `if:` sul lavoro (D workflow-syntax): "You can use the `jobs.<job_id>.if` conditional to prevent a job from running unless a condition is met."
- Riassunto: `echo "{markdown content}" >> $GITHUB_STEP_SUMMARY`; esempio `echo "### Hello world! :rocket:" >> $GITHUB_STEP_SUMMARY`. Max 1MiB per passo (oltre: upload fallisce), max 20 riassunti di passi mostrati per lavoro.

## Cosa non ho trovato
- Nessuna frase che dica «`git push` richiede `contents: write`»: la tabella dice solo «create a release».
- Nessuna frase che dica cosa prende `ref: <ramo>` (punta attuale) né cosa prende checkout in un evento push in modo esplicito: solo "ref/SHA that triggered" + `GITHUB_SHA` = tip del push.
- Nessuna frase esplicita «gratis» per `ubuntu-slim` (né su Billing né su runners).
- Nessun esempio di `if:` su lavoro con `needs.<job>.outputs` sulla pagina outputs; sezione `if` di workflow-syntax letta solo come frase (lo YAML non estratto).
- Anno delle release di checkout non indicato sulla pagina.

## Giro già nel repo (.github/workflows/pulisci-scorte.yml)
- checkout: `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`, `fetch-depth: 0`, `sparse-checkout`.
- firma: `git config user.name "github-actions[bot]"`, `user.email "41898282+github-actions[bot]@users.noreply.github.com"`.
- macchina: `runs-on: ${{ vars.PROVE_RUNNER || 'ubuntu-slim' }}`, `timeout-minutes: 5`; `permissions: contents: write`; `concurrency: group: pulisci-scorte`, `cancel-in-progress: false`.
