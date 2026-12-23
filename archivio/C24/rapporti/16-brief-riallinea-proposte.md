# C24 · Brief per l'esecutore: riallineare due proposte vecchie e provare il Kit 126 tutto insieme

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f5-riallinea/`

## Fatti (provati da me il 23/12 sera)
- In `/home/user/Skill-Pannello-Claude/proposte/in-attesa/` ci sono 9 patch del 23/12. Sulla base `0a4f308`, in quest'ordine, 7 si applicano una sopra l'altra: `C24-prove-pulite`, `C24-ponte-ordine`, `C24-dubbi`, `C24-fine-turno`, `C24-scorta-chiavi`, `C24-lettura-testo`, e poi `C19-spreco-foto`.
- 2 NON si applicano più, nemmeno sulla base da sola, perché sono state scritte prima degli ultimi cambi:
  - `2026-12-23-C21-pr.patch`: 6 file su 7 entrano; non entra `tools/test-guardia.py` (il pezzo in fondo, la riga `totale = …`, a cui la patch aggiunge `+ len(GH)`).
  - `2026-12-23-C24-chiavi-al-commit.patch`: errore a `tools/test-scorta-chiavi.py:79` (gli altri file non li ho guardati; attento: la patch può avere una forma diversa dalle altre nelle righe `+++`).

## Cosa ti chiedo
1. Copia nella CARTELLA: `git clone -q /home/user/Skill-Pannello-Claude copia`, `git checkout -q 0a4f308`. Applica le 6 che entrano, nell'ordine scritto sopra fino a `C24-lettura-testo`, un commit per patch.
2. **Riallinea** `C21-pr` e poi `C24-chiavi-al-commit` sopra quel punto, un commit ciascuna. Riallineare vuol dire SOLO spostare le righe dove sono finite: il contenuto aggiunto e tolto resta quello scritto nella patch, parola per parola. NON cambiare logica, non «migliorare», non aggiungere casi. `.claude/hooks/guardia.py`, `kit/hooks/guardia.py` e `tools/test-guardia.py` qui si toccano SOLO per rimettere quelle righe (questa è l'unica eccezione al vincolo «non si toccano»). Se un pezzo non si può rimettere senza cambiarne il senso (per esempio perché `C24-scorta-chiavi` o `C24-prove-pulite` hanno cambiato le stesse righe), fermati su quel pezzo e scrivimi file, riga, cosa dice la patch e cosa c'è adesso: decido io.
3. Poi applica `C19-spreco-foto` (un commit).
4. Prova d'uguaglianza per ognuna delle due riallineate: l'elenco delle righe aggiunte e tolte (senza il contesto) della patch vecchia e della nuova è lo stesso; ogni differenza la elenchi con il motivo.
5. Prove: per `C21-pr` e `C24-chiavi-al-commit` le prove dei file che toccano, rosse senza la parte di programma e verdi con (una riga ciascuna). Poi il giro completo sull'albero finale: `python3 -I tools/tutte-le-prove.py` (stampa solo le rosse); una rossa la rilanci da sola una volta prima di chiamarla rossa, e mi dici se era rossa anche sul commit prima della patch che la tocca.

## Cosa mi riporti (al massimo 30 righe)
I percorsi di `C21-pr.patch` e `chiavi-al-commit.patch` riallineate (ognuna = `git diff` fra il commit prima e il suo), le differenze della prova d'uguaglianza, l'esito del giro completo (quante verdi su quante, le rosse col motivo provato), i pezzi su cui ti sei fermato. Cosa NON hai provato.

## Vincoli duri
Gli stessi di tutti gli esecutori di C24: leggili PER INTERO nella sezione «Vincoli duri» di `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/08-brief-ponte-memoria.md` e rispettali alla lettera (repo vero in sola lettura, niente push, niente rete, niente altri aiutanti, comandi vietati, Python con `-I`, niente chiavi nei file né nel rapporto), con la sola eccezione scritta al punto 2. In più:
- Un altro esecutore sta misurando tempi sulla stessa macchina: le prove falle girare al massimo 2 alla volta (`tutte-le-prove.py` ne lancia 4: guarda se ha un'opzione per farne meno; se non c'è, lancialo com'è e dimmelo).
- I testi di comandi che contengono parole vietate non si scrivono nemmeno dentro un comando Bash (la guardia ferma il comando per il suo testo): per i file usa lo strumento Write o Edit.
