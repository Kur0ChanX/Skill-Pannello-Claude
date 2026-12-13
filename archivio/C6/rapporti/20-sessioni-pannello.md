# 20 · Mod Sessioni (pannello delle chat): revisione a freddo

Prima stesura · 13/12. Solo studio: nessun file del repo toccato, tranne questo.

**Come rifare le prove.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/20-sessioni-pannello; cd $S/sessioni` (copia della mod). Lì: `claude plugin validate .` (uscita in `$S/validate.txt`) e `timeout 300 claude plugin test .` (uscita in `$S/test.txt`). `F=sessioni/hooks/register.tsx` nel repo.

**In una riga.** Il codice della mod è curato (aggiornamento «o tutto o niente», commit fisso, percorsi controllati). Il guasto vero è attorno: in questo progetto la copia che gira nel cloud è la 0.5.0 e l'hook che dovrebbe tenerla aggiornata guarda la fonte vecchia.

## 1. Trovate

(in stesura)
