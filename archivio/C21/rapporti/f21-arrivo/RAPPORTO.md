# Momento 18 «arrivo nei progetti» · rapporto dell'esecutore (24/12/2026)

Consegna: `arrivo.patch` (parte dal pacchetto `fc0c03c8`), `prova.py '<nome scena>'` rifà una scena sola. NON ancora rifatto da me: ogni difetto va rivisto prima di correggerlo.

18 scene: 13 verdi, 5 rosse = 4 difetti veri del kit, lasciati aperti in `APERTI` di `test-giro-arrivo.py`. 23 guasti finti, tutti visti. Durata 26-38 s.

- **A · si perde lavoro della chat** (il più grave): l'hook lavora in sottofondo fino a 9 minuti; se intanto la chat scrive in `docs/ERRORI.md` (kit che cambia le lezioni) o in un file del kit, e il kit viene tolto (prova rossa, computer lento), `rimetti()` (`tools/installa-kit.py:435-448`) ci ricopia sopra la versione vecchia; anche se la riga era già in un commit.
- **B · mezzo kit che resta**: l'hook muore mentre scrive e la chat fa commit di tutto; `interrotto()` (`kit-aggiorna.py:465`) vede pulito e non rimette. Kit verde: si aggiusta al controllo dopo 3 ore; kit rosso: resta a metà, col messaggio «rimesso il kit di prima».
- **C · il kit rosso resta nell'ultimo commit**: la chat salva durante le prove, poi una è rossa; l'hook rimette i file ma mette in commit solo `ESITO-KIT.txt` (`kit-aggiorna.py:491`).
- **D · un file del progetto cancellato** (raro): `--annulla` muore mentre butta le copie e c'era già un `ESITO-KIT.txt`: «copia che manca» letta come «file nuovo, da togliere» (`installa-kit.py:442`). Il file resta in git.
- Minori: hook morto dopo il commit = la chat non sa del kit nuovo; una riga non salvata in `docs/ERRORI.md` finisce nel commit del kit.
- Non provato: fonte vera su internet, hook staccato con la sua attesa di 30 secondi, le prove vere tutte insieme, due hook nello stesso istante, file installato + ritoccato + tolto dal kit, contenitore perso con `.git`.
