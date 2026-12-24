# C21 momento 20 «pannello Sessioni» · 24/12 13:29
**Conclusione:** il momento c'è, dura circa 11 secondi, non usa la rete. 8 casi verdi su 9. Il nono è il guasto del 24/12, ancora aperto: senza la patch 68 è rosso, con la patch 68 è verde (provati tutti e due).
Patch: `/tmp/claude-0/s/221577547265/scratchpad/w-pannello/pannello.patch` (4 file, +600 −1). `apply --check` sul repo vero: entra. `classe-cambio.py`: «niente del kit».

| Caso | Cosa prova | Esito |
|---|---|---|
| copia pubblicata | il puntatore di oggi regge le regole di `test-pubblicata.py` | verde |
| arriva e si aggiorna | robot → repo pubblico finto → hook coi comandi di `settings.json`: copia intera, uguale alla pubblicata; niente rete a ogni fine turno; versione non pubblicata non parte | verde |
| si carica | la copia arrivata passa `claude plugin validate` e si accende con 3 chat finte | verde |
| dati dei progetti | nome del progetto letto dal server, chiesto una volta sola; la chat senza progetto si vede lo stesso | verde |
| mai indietro di là | una versione vecchia sul negozio non copre la nuova nel repo pubblico | **guasto aperto** |
| mai indietro qui | se la fonte torna indietro, la copia della chat resta la nuova (hook e `aggiornaDaSolo`) | verde |
| avviso pannello vecchio | esce dopo oltre un'ora, coi due numeri, dall'avvio intero; muto in altri 7 momenti | verde |
| mod arrivate dopo | `pannelli_arrivati` e `mod_in_prova` copiano e avvisano una volta sola | verde |
| rete guasta | senza rete + 5 guasti della fonte: copia mai a metà, poi arriva; il pannello acceso tiene l'elenco | verde |

**Difetto vero (non corretto), quello già noto.** Caso «mai indietro di là» lanciato da solo:
- senza patch: `versione più vecchia mandata: il repo pubblico passa da 0.13.0 a 0.11.1 e il robot esce 0`
- con la patch 68: nessun guasto.
- **Quando entra la patch 68**, in `tools/test-giro-pannello.py` va messo `APERTI = ()`, sennò la prova diventa rossa («guasto vero: mai indietro di là: []»). Con `APERTI = ()` e la patch: 38 controlli verdi.

**Prove, una alla volta (senza patch 68):** `test-giro-pannello.py` «OK: 38 controlli verdi», 20 s · `test-giro-notte.py` «OK: 30 controlli verdi» · `test-kit-pulito.py` «20 casi verdi» · `test-pubblicata.py` «tutto torna» · `test-file-snelli.py` «OK: 49 controlli verdi».

**Rotti apposta:** 14 guasti finti nel codice vero delle copie, tutti visti; restano dentro la prova. Tre esempi: hook che accetta una versione vecchia → «la chat torna dalla…»; `pannello_vecchio()` tolto dagli avvisi → «l'avvio non lo dice»; hook staccato da `settings.json` → «nessuno porta il pannello».

**Scelte da sapere**
- Nei casi con la rete l'hook è quello vero, ma la riga `FONTE` punta a un server su 127.0.0.1. Nel caso senza rete l'hook è identico.
- Le versioni «vecchie» sono i file di oggi col numero cambiato, non i veri file della 0.11.1.
- Quattro casi vogliono il programma `claude` (si carica, dati dei progetti, mai indietro qui, rete guasta). Se manca, il momento lo segna come guasto; la prova scrive una NOTA e li salta. Nei file di `.github/workflows` non trovo chi lo installa: lì, credo, verrebbero saltati.

**Dubbio:** pannello acceso senza rete, poi la rete torna. Nella prova si riprende solo riaprendolo; dopo 60 minuti finti senza riaprirlo resta «Non riesco a leggere le sessioni». Non so se è un difetto: il timer per riprovare c'è (`sessioni/hooks/register.tsx:2526`) e forse il mio banco non lo fa partire. Il momento prova solo la riapertura.

**Non provato:** il repo pubblico vero e GitHub; lo scaricamento del pannello con la sua rete vera (`$.http`, qui finta); `test-manda-pannello.py` (toccato dalla patch 68); `tutte-le-prove.py`; il consumo di token di questo lavoro (non misurato).
Nella copia di lavoro l'ultimo commit è la patch 68 messa per prova: non è dentro `pannello.patch`.
