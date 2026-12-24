# B455 · Un difetto del progetto non ferma il kit nuovo (rossa: hook, strumenti, prove)

Patch: `2026-12-24-C24-prove-ospite.patch` (sopra le cinque della B452, C21-f e C24-n). Sì di Mario già dato: 24/12/2026 08:35 «b455 1». Rapporto dell'esecutore: `archivio/C24/rapporti/51-prove-ospite-rapporto.md`.

## Causa
Il kit nuovo fa le sue prove dentro il progetto, e una rossa lo annulla. Nove prove leggevano file veri del progetto: un difetto suo faceva buttare via il kit (lezione E399, violata in nove punti).

## Cura
- Prova del kit che usava un file vero per comodità (bacheca, file di lavoro, ESLint): ora lavora su file finti.
- Controllo vero sulla salute del progetto (promesse, registri dei messaggi, workflow, `prove.yml`, tetto del `CLAUDE.md`): nella casa resta rosso; in un progetto la prova passa e il difetto esce nel messaggio che c'è già, «KIT N installato … DA SISTEMARE in questo progetto».

## Prove rifatte da me, con un banco mio (`archivio/C24/rapporti/f18-ospite/banco-mio.py`)
| Difetto seminato | Progetto, senza cura | Progetto, con la cura | Casa |
|---|---|---|---|
| promessa scritta male | rossa | verde, 1 avviso | rossa |
| `CLAUDE.md` oltre il tetto | rossa | verde, 1 avviso | rossa |
| workflow che parte coi tag | rossa | verde, 1 avviso | rossa |
| `prove.yml` senza il lavoro «prove» | rossa | verde, 1 avviso | rossa |
| `pulisci-scorte.yml` senza il passo | rossa | verde, 1 avviso | rossa |
| hook del kit rotto apposta | rossa | **rossa** | rossa |

`test-kit-aggiorna` 60 verdi, `test-tutte-le-prove` 93 verdi.

## Limiti, detti prima
- Il primo kit con questa cura lo installa ancora il programma vecchio: quella volta il kit resta ma l'avviso non esce. Dal kit dopo sì.
- L'avviso esce una volta per kit, non a ogni avvio (scelta: niente rumore).

## Non provato
Un progetto vero. Tutti i difetti insieme in un solo arrivo. Il giro completo col pacchetto.
