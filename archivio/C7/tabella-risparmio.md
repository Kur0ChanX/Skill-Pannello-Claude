# C7 · Quanto fa risparmiare la Compattazione Ynoy · 20/12/2026

Fonte: il registro della chat «Casa del Kit» (dal 18/12 13:41 al 20/12 12:26 ora italiana: 1.591 chiamate, 15 riassunti), letto da `archivio/C7/avvio-e-riassunti.py` e da `archivio/C8/soglia-riassunto.py` (solo numeri, mai testo).
Unità di costo: letti dalla memoria × 0,1 + scritti in memoria × 2 + entrata × 1 + uscita × 5. Tutta la chat: 61,0 milioni di unità; la piattaforma segna 455 $ a prezzo di listino (`get_session`, 20/12 11:50), quindi 1 milione di unità ≈ 7,5 $.

| Cosa | Unità | $ di listino | Misura o stima |
|---|---|---|---|
| Un riassunto (le prime 4 chiamate dopo: la memoria si riscrive) | 184 mila | 1,4 | misura, mediana su 15 |
| Un riassunto, tutto compreso (modello di `soglia-riassunto.py`: 10% della spesa) | circa 400 mila | circa 3 | stima dal modello |
| Avvio di una chat nuova dalle consegne (le prime 10-25 chiamate di questa chat) | 219-540 mila | 1,6-4,0 | misura, un caso solo |
| Le 8 fasi delle consegne nella chat che chiude (20-30 chiamate a contesto pieno, 41 mila l'una) | 0,8-1,2 milioni | 6-9 | STIMA: quelle chiamate stanno nel registro dell'altra chat, qui non c'è |
| Una consegna intera (fasi + avvio) | 1,0-1,7 milioni | 8-13 | stima |

Conto: 15 passaggi in 2 giorni. Con le consegne al posto dei riassunti: 15 × (da 8 − 3 a 13 − 1,4) = da 75 a 174 $ in più su 455 $, cioè fra il 16% e il 38% in più. Per giorno di lavoro: circa 40-90 $ di listino.

Limiti, detti chiari:
- In questo progetto non c'è un «prima»: i dati del consumo partono dal 12/12 e la Compattazione dall'11/12. Il confronto è fra un riassunto misurato e una consegna stimata.
- Le 8 fasi delle consegne non sono misurate. Alla prossima consegna vera (cambio account) lo stesso programma misura tutti e due i lati.
- I $ sono prezzi di listino: con l'abbonamento Mario non li paga così; contano come «quanta parte del limite».
