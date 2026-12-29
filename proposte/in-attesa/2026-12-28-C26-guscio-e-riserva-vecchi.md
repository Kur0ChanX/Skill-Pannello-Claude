# Nel kit unico la copia di partenza salvata nel progetto resta vecchia (C26)

**29/12: la prima parte è uscita col Kit 144** (`aggiorna` copia anche il guscio, `tools/passa-al-kit-unico.py:93`). Resta solo la seconda: un avviso quando la riserva è indietro di almeno un kit.

Detto da RVC Main il 28/12 alle 13:07 (session_01WTjqUugijeHTF361XcZ6rG). Non urgente: dopo il Kit 143.

## Cosa succede
1. `python3 -I tools/passa-al-kit-unico.py aggiorna` rinfresca la riserva e il segnale, non `.claude/kit/guscio.py`. Prova di RVC: passaggio col 141, poi 142 da solo; dopo `aggiorna` la riserva è uguale al pacco in uso, il guscio no («differ: line 210», manca `mi_usa`).
2. La riserva era ferma al 141 e nessun avviso lo diceva.

## Controllato qui, leggendo il codice (28/12)
La funzione `scorte` (riga 89) copia solo `pacco.tgz`. `casa/guscio/attiva.py` riga 150 dice che la copia nel progetto «può restare quella del primo giorno», perché quello che lavora sta nel contenitore e si aggiorna da solo: è una scelta, non un guasto. Il danno possibile è solo per una chat senza rete o senza script d'avvio, che parte dalla copia vecchia. Non ancora rifatto con un progetto finto.

## Correzione da provare
`scorte` copia anche il guscio del kit in uso. Per la riserva vecchia: una riga d'avviso quando è indietro di almeno un kit, solo a turno già aperto (mai un lavoro in più per Mario).
Prova: progetto finto col guscio di un kit fa + `aggiorna` → uguale a quello in uso (oggi rossa).

Rossa (codice del kit): vuole il sì di Mario col kit dopo il 143.
