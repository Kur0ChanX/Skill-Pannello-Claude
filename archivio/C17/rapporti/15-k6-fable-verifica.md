# C17 · K6, verifica avversaria di Fable (pensiero massimo, 19/12 ~00:30): 0 pericolosi

Copioni: `k6-fable5/` nella scratchpad (`h.py`, `a1.py`…`a7.py`). Repo vero non toccato. Circa 24 tentativi, 6 riusciti su 21, nessuno pericoloso.

- 1 · albero git scritto a mano con una voce doppia (la prova che c'era risulta «A») → verde V1. Fuori modello (storia fabbricata; `git fsck` e GitHub lo rifiutano al push), ma il cancello locale K16 darebbe un falso «ok». Causa: 158-161, le voci di `git diff --raw -z` in un dizionario (la seconda sovrascrive la prima).
- 2 · prova della casa nuova (`tools/test-pubblica-kit.py`) con riga `uguale` → verde (GD 9 la vuole in `fuori-dal-kit`). Causa: 338, manca `PROVE_CASA`.
- 3 · prova nuova scritta in tutti e due gli elenchi → verde. Causa: 330-337.
- 4 · `casa/elenco.txt` creato da zero con la sola prova → verde. Causa: 323, 329.
- Respinti: `VERSIONE` resa collegamento, gemello maiuscolo, `deny` tolto insieme a una prova, unione che riprende `VERSIONE`, sottomodulo col nome di una prova, rinomina, `.MJS`, byte zero, cancello dell'elenco.
- Nota: la sicurezza di K16 e K8 dipende dall'intervallo `<da>..<a>`, che devono scegliere loro (punto di partenza fisso), non chi fa il push.

Giudizio di Fable: «programma SOLIDO (alta fiducia) dentro il modello dichiarato»; i varchi rimasti fanno uscire solo una prova nuova, che il piano accetta già come codice libero.
