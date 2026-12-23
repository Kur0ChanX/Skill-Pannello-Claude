# C24 · Ultimo ritocco prima del Kit 125: chiavi e indirizzi finti delle prove scritti a pezzi

**Cosa è successo**: il giro completo delle prove (23/12 sera, 113 prove) ha trovato rossa `test-copia-pubblico.py`. Due prove della scorta contengono chiavi e indirizzi FINTI (servono a provare che la scorta li riconosce); due mie correzioni del pomeriggio li avevano scritti in una forma che la pulizia del kit prende per dati veri. Il robot che pubblica fa lo stesso controllo: così il Kit 125 non può uscire.
**Correzione**: le stesse stringhe finte scritte a pezzi (`'gh' + 'p_…'`), che nessun modello della pulizia prende. Le prove provano le stesse cose: 61 e 132 controlli verdi. Nessun programma del kit cambia, `casa/pulito-eccezioni.txt` non si tocca.
**Prove**: con la patch `test-kit-pulito.py --giro` dà 0 punti fuori eccezione nei file del kit, `test-copia-pubblico.py` 23 controlli verdi, giro completo 113 verdi su 113.
**Perché aspetta**: il cancello al push chiede un sì di Mario nuovo per ogni cambio che tocca righe con chiavi o indirizzi, anche finti.
**Col sì**: applico la patch, file del sì, `uscita-kit.py esci --urgente`, push: il Kit 125 esce.

File: `tools/test-scorta-chiavi.py`, `tools/test-scorta.py`.
