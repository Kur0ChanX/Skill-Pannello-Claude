# C17 · K6, quinto `analista` (Opus, pensiero alto, 19/12 ~00:10): 2 riusciti deboli su 19, 9 dubbi

Programma: `tools/classe-cambio.py` dopo il quinto giro di Fable (verde solo V1 e «niente del kit»). Copioni: `k6-analista5/` nella scratchpad (`h.py`, `a1.py`…`a3.py`). Repo vero non toccato.

Riusciti (deboli):
- T12 · robot: `VERSIONE` + archivio nello stesso commit, poi il robot rimette `VERSIONE` com'era → «niente» (piano riga 228: commit del robot che tocca anche altro = rossi tutti i file). Causa: 258, `sporcati_dal_robot` guarda i commit solo se alla fine un file di servizio risulta cambiato. Danno nullo.
- T3 · repo senza `casa/`: tolta una riga in `tools/test-kit-check.py` → «niente» (riga 228: i file di `tools/` fuori dai due elenchi sono guardati). Causa: 215, `tipi is not None`; il caso 69 lo vuole. Senza elenco il programma non gira (K16).

Dubbi (partono quasi tutti da una riga o un file già messo, quindi già rosso una volta):
- T1 · riga dell'elenco con commento in coda: tutto dopo il tipo diventa il nome (66, 174).
- T8, T9, T19 · collegamenti e sottomoduli: il programma guarda solo le voci dell'albero di git; per i 7 file `solo-se-manca` (208) solo che il testo puro esista.
- T4, T27 · prova nuova della casa (`test-pubblica-kit.py`) con riga `uguale`: verde V1, ma GD 9 la vuole in `fuori-dal-kit` (338 contro 333).
- T5 · prova nuova sia nell'elenco sia in `fuori-dal-kit`: verde (330-335 non guarda l'elenco).
- T6, T7, T26 · nome uguale a una CARTELLA, maiuscole a parte: `gemelli()` (191-199) confronta solo file.
- T2 · repo senza `casa/` che crea `casa/elenco.txt` con la sola prova nuova: verde.

Respinti: 8 (`.gitattributes`, unione `-s ours`, gitlink in `kit/`, spazi Unicode nell'elenco, nomi con U+202E…).
