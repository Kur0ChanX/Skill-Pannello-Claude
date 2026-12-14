# Errori · storia lunga

## E2 (12/12, C1)
Il «grazie» di Mario delle 08:55 è arrivato mentre lavoravo: il registro lo segna come messaggio in coda (`queued_command`), la mod Sforzo non lo vede come messaggio nuovo, quindi niente riga. In più avevo consigliato «pensaci bene», che con la chat già su Extra non cambia il livello (la mod non va mai a Max da sola). Causa: passi di prova scritti senza confrontarli col codice (`scegli`/`decidi`).

## E5 · 12/12/2026 · mod in prova persa all'handoff
Cosa: le consegne di Principale r2 davano la mod viva in `~/.claude/dev-mods/2421403c-…/sforzo/`; la sessione r3 nasce in un contenitore nuovo (id locale 65300bd8-…) e la cartella non c'era (`ls ~/.claude/dev-mods` → non esiste). Causa: la cartella delle mod è per sessione e per contenitore, non sta su GitHub. Effetto evitato: Sforzo spenta per tutto il giorno di prova (C1). Rimedio: copiata da `sforzo/` del repo, skill `plugin-authoring` caricata. Difesa: riga E5 (letta a ogni avvio) e passo nelle consegne.

- **E10** (12/12, intera) Sforzo: fino a 3 righe in una risposta (foto di Mario 23:50), una con «Medio» con la chat su Extra. Causa provata dal registro: 3 righe nello stesso blocco di testo, e una copia della mod ne scrive al massimo una → girano più copie insieme (perché il motore le tiene: ipotesi). Anche le «due righe» di E9 venivano da qui. Difesa: una copia non scrive se trova già la riga di un'altra (prova rossa con la mod vecchia: 2 righe); sceglie solo l'ultima copia caricata (segno nell'archivio della mod; globalThis non basta, provato); `/sforzo conto` conta le doppie; prove in `sforzo.test.tsx`.

## E10 quater (13/12)
La causa «copie rimaste indietro» era dedotta, mai vista scrivere. Misura: contenitore ripartito 00:31, ultima ricarica 00:38:54, la copia attiva 1 riga per turno, eppure 3 → 4 → 5 righe. Righe «Medio» in chat Extra del 12/12: stesso fenomeno (copiate). Rimedio 0.7.4: filtro nella copia attiva.

## E17 (13/12, C8) riassunto da fermo
**E17** (13/12) C8: «riassunto da fermo» dato per acceso in cloud (`da_fermo: true`), ma il manuale lo fa girare solo sul proprio PC: 4 pause pagate intere. Difesa: di ogni impostazione leggo nel manuale DOVE funziona; misura nel registro. 13/12 23:50: il registro mostra che dal riavvio delle 15:05 gira anche in cloud (2 su 2; prima 0 su 6): il manuale non basta, conta il registro (`compacted_while_away`); Sforzo 0.10.1 lo riconosce.

- **E20** (14/12) C6/C9: ore dei diari scritte a memoria, un'ora avanti (10:3x invece di 09:0x). Tornato nel pomeriggio (C9 giro 2: «16:0x», «16:2x» scritti alle 15:0x-15:2x; trovato dall'hook alle 15:21 su un altro file). Causa: difesa solo a parole, e l'hook non leggeva le ore con la «x». Rimedio: `ORA` di `ora-futura.py` accetta «HH:Mx» (nota kit 32).
- **E4** 12/12 (C1): riga «🧠 Sforzo» scritta da Claude copiando la precedente, e diceva il falso (Basso; il registro della mod: Extra); difesa v0.4.2 della mod (prova fissa). 14/12: tornato 3 volte dopo il riassunto 13 (15:20, 15:47, 15:55 UTC nel registro). IPOTESI: imito la riga che vedo in fondo ai miei messaggi di prima. Difesa che tiene: il filtro della mod (E10).
- **E22** (14/12) C9: `da-solo.py` ha letto come domanda un ordine lungo di Mario che iniziava con «si può» (18:35: modo spento, Mario lo ha riscritto alle 18:58) e non vedeva «LAVORO FINITO» sopra il blocco «Aspettano te». Causa provata sui messaggi veri: la regola «inizia con cosa / si può = domanda» valeva anche per le frasi lunghe, e l'ultima riga si leggeva grezza. Difesa: 13 casi nuovi in `tools/test-da-solo.py` (131 verdi) e la misura sui messaggi veri (`archivio/C9/prototipi/p0-misura.py`): una regola che legge le parole di Mario si prova sulle sue frasi vere, non su frasi inventate.
