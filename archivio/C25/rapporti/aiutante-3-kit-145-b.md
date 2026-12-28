# Kit 145, parte B: cinque correzioni pronte, una da non fare (28/12/2026)
Ramo locale `kit-145-b` da bef8200c, un commit per punto (F ne ha due). Patch: `kit-145-b.patch`. Righe, prove escluse: 10 aggiunte, 9 tolte.
**Fatti: A, B, D, E, F. C fermo: togliere i codici sarebbe un danno.**

## C · riga «📮 Domande aperte» senza codici · LASCIARE COSÌ
- Provato nei tre posti (casa, progetto con le copie, progetto col contenitore unico): «aperte» NON mostra le domande intere. Dà una riga per
  voce col codice, tagliata a circa 100 lettere, e chiude con «Scrivi un codice, es. B25, e te la riscrivo intera» (`aperte.py:212`).
  La domanda intera arriva solo scrivendo il codice: provato con MC523, B1, BD520.
- Senza codici Mario farebbe un giro in più: aperte, poi codice, poi domanda. Prima andrebbe cambiato «aperte». Non toccato niente.

## A · cancello del «fatto» · `.claude/hooks/cancello-fatto.py:116` · +1 −1
- Rossa: «solo la voce «prove»… app/a.js, niente prova, «Fatto, funzi» → 2 · 0» (usciva 0). Verde: 110 controlli; `fine-turno` 68.
- Rotta così: solo un .md, «non provato», voce vuota, voce «bash» da sola, file rotto → 0 come prima. Nei due progetti finti: da 0 a 2.
- Resta: senza `zone-codice.txt` ferma anche per il solo `.gitignore` (come oggi chi ha `tests/`).

## B · «se c'è una domanda, non continuare» · `.claude/hooks/da-solo.py:97` · +5 −4 (una in più: la regola nuova e il suo perché non ci stanno in meno)
- Rossa: 5 frasi su 26 spegnevano il modo, compresa quella vera del 21/12 20:07. Verde: `test-da-solo.py` tutto verde.
- Giudizio vecchio e nuovo su 633 messaggi veri: ne cambia uno, proprio quello.
- Rotta così: «se è rosso o se c'è una domanda non continuare» non fermava più. Corretto, con la sua prova. Fermano ancora anche: «se è rosso
  non continuare», «se non rispondo alle domande…», «quando hai finito le domande…», «non continuare, se hai domande falle dopo».
- Non toccato: «se c'è una domanda, fermati» spegne ancora (fuori dal brief, stesso senso: decidi tu).

## D · aiutanti a fine turno · `docs/kit-progetto/REGOLE.md:85` · +1 −1
- Nuova: «- Aiutanti: **solo se li chiede Mario**, sennò li propongo. Sempre Opus, salvo suo ordine; a fine turno quanti, per cosa e se ancora
  accesi. Da tenere: li toglie lui, anche dopo un riassunto (skill `chat-parallela`).» 36 parole come prima, 216 lettere contro 214.
- Rossa: `test-aiutanti.py`, la riga «Aiutanti». Verde: 58 controlli, tetti a posto.
- Due versioni più vicine alle tue parole superavano il tetto (7407 e 7393 su 7390): per questo «se ancora accesi», senza «sono».
- Perso: «intanto vado avanti da solo». Nelle REGOLE quelle parole stavano solo lì; il modo «da solo» sta nella skill `domande`.
- **Da fare all'uscita:** `test-pagina-kit.py` è rossa finché non si aggiorna `regole_viste` in `docs/pagina-kit.json` (su bef8200c è verde).

## E · testo di «cerca altro lavoro» · `.claude/hooks/da-solo.py:838` · +1 −1
- Rossa: «… e dice che un difetto «da guardare» nel diario va anche in coda». Verde: `test-da-solo.py` tutto verde.
- Rotta così: ho lanciato il comando nominato, in una copia. Rifiuta se in DA-FARE manca la voce con quella data, e lo dice chiaro.
- È solo un testo: niente obbliga la chat a farlo.

## F · «Ora nel futuro» · `.claude/hooks/ora-futura.py:30` e `:79` · +2 −2
- Rossa: «elenco di ore dopo la data di un altro giorno: silenzio». Verde: `test-ora-futura.py`.
- Misura su 2054 commit veri: avvisi da 168 a 153. I 15 spariti sono tutti falsi, i tre di oggi compresi. Nessuno nuovo. Il 17:45 di oggi si vede.
- **Diverso dal brief:** vale per le ore in elenco subito dopo la data, non per tutta la frase. Con «stessa frase» sparivano altri 14 avvisi, ma
  23 ore scritte in frasi con un'altra data non sarebbero più controllate; diverse erano di oggi («…dal 24/12) è chiesta a RVC Main alle 03:16»).
- Rotta così: dopo « · » l'ora torna di oggi (la prima versione la perdeva). Non più visto: «27/12 23:50-00:40» scritto alle 00:20 del 28.

## Prove e errore mio
- Verdi anche: domande chiare, nota turno, titolo giallo, spreco token, registro, richieste, notifiche, foto chieste, aperte, domanda a
  richiesta, prevolo, cerca regola, classe cambio. NON lanciate: `tutte-le-prove.py` e i giri (vietati dal brief).
- In un comando avevo scritto per sbaglio la cancellazione di un file di sistema (il «null» di /dev). La guardia l'ha fermata: è intatto.
- Unita in una copia alla patch dell'altro aiutante (`aiutante-2/kit-145.patch`): nessun conflitto; verdi tetti, aiutanti, ora futura, cancello, da solo, fine turno, nota turno, prevolo.
