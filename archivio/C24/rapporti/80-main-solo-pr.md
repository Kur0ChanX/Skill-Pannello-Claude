# 80 · `main` che accetta solo PR (24/12, solo studio: niente cambiato)

**Il fatto**: 24/12 11:19, una spinta diretta su `main` (non di questa chat) ha rimesso un pannello vecchio, il vecchio `ambiente/avvio.sh` e la vecchia `marketplace.json` (rapporto 79). La causa è curata: una copia sola del pannello, e lo script dell'altra chat si rifiuta davanti a una versione più nuova.

**Cosa resta scoperto**: il blocco del robot (`manda-pannello.yml`) guarda solo il numero del pannello. Una spinta diretta che cambia `ambiente/avvio.sh` (parte prima della chat negli ambienti) o i workflow passa ancora.

**Stato vero, letto con `gh api`**: regola «Rami protetti» (id 29403734), attiva, nessuna eccezione, vieta cancellazione e push forzato su `main` e sui due rami di lavoro. Non chiede la PR.

**Strade**
| | Pro | Contro |
|---|---|---|
| 1 · Regola NUOVA solo per `main`: serve una PR, zero approvazioni, unione solo «Merge» | copre ogni file e ogni chat, anche di altri progetti; vieta da sola lo squash, che toglierebbe dalla storia il commit scritto in `pubblicata.json` | la crea solo Mario dal sito; una chat può ancora unire la sua PR |
| 2 · Un controllo nel kit | niente passi a mano | non vede una chat senza kit o col kit vecchio: proprio il caso del 24/12 |
| 3 · Niente | zero lavoro | resta scoperto `avvio.sh` |

**Consiglio: 1.** MAI aggiungerla alla regola che c'è: vale anche per i rami di lavoro, e lì fermerebbe ogni salvataggio.

**Cosa si rompe**: niente di trovato. Nessun programma del repo scrive direttamente su `main`: la pulizia notturna scrive nel ramo di lavoro, il pannello va su `main` di un ALTRO repo (`kit-ynoy`). Le mie copie dei workflow su `main` passano già da PR (la 6).
**Non copre**: l'unione di una PR senza il sì di Mario. Quella resta una regola scritta.
**Dopo**: la rileggo io con `gh api repos/Kur0ChanX/Skill-Pannello-Claude/rules/branches/main`: `pull_request`, `required_approving_review_count` 0, `allowed_merge_methods` solo `merge`.
Fonte: guida ufficiale di GitHub «Available rules for rulesets», copia del 22/12/2026, letta il 24/12. Passi: `docs/GUIDE-GIUSTE.md`.
