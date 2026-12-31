# Due scritte attaccate non viste da `tools/allineamenti.mjs` · da RVC Main · 30/12/2026

Colore: **rossa** (cambia uno strumento). PRESA col Kit 149 (sì di Mario 31/12 02:20).
- **Cosa succede**: dentro un tasto normale (non flessibile) due scritte di seguito a 0 px passano come «a posto». In RVC si leggeva «Nomein turno fino alle 16».
- **Prova rossa, rifatta qui il 30/12**: `<button style="display:block"><b>Nome</b><span>in turno fino alle 16</span></button>` → «Allineamenti a posto (390, 1366 px)», uscita 0. Verde = uscita 1 con quel tasto.
- **Correzione**: nel controllo «staccato» anche due scritte di elementi diversi, consecutive, sulla stessa riga, a meno di 3 px (`spazioTesti` c'è già, ma vale solo nelle righe flessibili). Esclusi `mark`, `data-allinea="libero"` e le scritte volutamente unite: uno spazio scritto in mezzo basta.
- **Rischio**: falsi allarmi su parole colorate a metà («pre**fisso**»). RVC dice zero falsi sulle sue linguette; qui da misurare sulle pagine del kit.
- **Fonte**: la loro misura è `scritteAttaccate` in `tools/buchi.mjs`, ramo `claude/rvc-ramo-definitivo`, E921. Il repo di RVC da qui non si apre: si riscrive. RVC è già coperta da sola.
