# 22-K9 Fonti del robot (letto il 20/12/2026)

## In una riga
(da riempire)

## (a) Minuti
(da riempire)

## (b) Punta del ramo
(da riempire)

## (c) Uno alla volta e valori fra lavori
(da riempire)

## Cosa non ho trovato
(da riempire)

## Giro già nel repo (.github/workflows/pulisci-scorte.yml)
- checkout: `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` (riga 41 circa), con `fetch-depth: 0` e `sparse-checkout`.
- firma: `git config user.name "github-actions[bot]"` e `user.email "41898282+github-actions[bot]@users.noreply.github.com"`.
- macchina: `runs-on: ${{ vars.PROVE_RUNNER || 'ubuntu-slim' }}`, `timeout-minutes: 5`; `permissions: contents: write`; `concurrency: group: pulisci-scorte`, `cancel-in-progress: false`.
