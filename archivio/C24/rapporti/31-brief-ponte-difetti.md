# C24-f · Brief per l'esecutore: chiudere i difetti del ponte nuovo trovati dalla rilettura (prova rossa prima, poi il codice)

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f10-ponte3/`
Perché: il ponte del riassunto (`.claude/hooks/ponte-riassunto.py`) rimette in chat le parole esatte dell'utente dopo che la chat si è riassunta. La correzione «ponte-tutto-2» risolve il tetto dei 30 secondi (misurato: fasi a 0,1-0,4 s). Una rilettura avversaria ha però trovato un caso in cui il ponte dà un testo VECCHIO senza dirlo e quattro casi rari in cui resta muto o sbaglia numero. Finché non sono chiusi il kit non esce. Il disegno dei rimedi è mio (sotto): tu lo esegui, lo provi e mi dici dove non regge.

## Cosa leggere (in quest'ordine)
1. Il rapporto della rilettura: `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/29-rilettura-ponte-rapporto.md` (difetti 1-9, numeri di riga del file DOPO la patch) e i suoi banchi in `…/rapporti/f9-rilettura/` (`banco.py`, `e2.py`, `e5.py`: sono il punto di partenza delle prove rosse; gli originali coi loro dati sono in `/tmp/claude-0/s/221577547265/scratchpad/f9-rilettura/`).
2. Il codice: nella CARTELLA `git clone -q /home/user/Skill-Pannello-Claude copia`, `git -C copia checkout -q 555bf4d9`, `git -C copia apply /home/user/Skill-Pannello-Claude/archivio/C24/rapporti/f7-tetto/ponte-tutto-2.patch`, poi un commit locale «base». Da lì un commit locale per difetto. Il repo vero non si tocca.
3. Il rapporto di chi ha scritto la correzione: `…/rapporti/27-ponte-tetto-rapporto.md`.

## I rimedi (disegno mio; ogni numero: PRIMA la prova rossa vista rossa, poi il codice, poi verde)
**D1 🔴 Pronto vecchio preso per buono** (`pronto_per` e i due punti di `rifatto`: oggi basta che `da` sia uguale). Due difese insieme:
- a) Segnale «`prima` in corso»: un file vuoto nella cartella della chat, creato come PRIMA cosa da `prima` (prima di storia e `prepara`) e tolto solo dopo che `ponte-pronto.json` è stato scritto. Se non si riesce a crearlo si va avanti lo stesso. Un `prima` tagliato, fermato dal motore o caduto lo lascia lì.
- b) `superato(cc, percorso, p)`: vero se il segnale c'è, OPPURE se nel registro in memoria, dopo `p['a']` e prima del primo confine più nuovo di `p['a']`, c'è lavoro della chat (una riga `assistant` vera: non riassunto, non aiutante). I messaggi dell'utente arrivati durante il riassunto NON contano: sono normali e li mostra già «ARRIVATO DURANTE».
- Il pronto vale solo se `not superato`; sennò si ricalcola come quando il pronto manca. La riga `RIPIEGO` diventa «… `prima` non era partito o non aveva finito».
- Prove: il caso E2b della rilettura (deve nominare l'ultima richiesta vera, diario `pronto: false`); pronto vecchio SENZA un secondo `prima` (riassunto non concluso, la chat lavora, poi confine e `dopo`); giro normale con un messaggio arrivato durante il riassunto (il pronto deve valere ancora: `pronto: true`); lo stesso a mano.
- Misura sul vero (sola lettura, senza copiarlo): registro `/tmp/claude-0/s/221577547265/scratchpad/mio-ponte/reg/*.jsonl` e diario `~/.claude/registri-chat/<stesso nome>/riassunti.jsonl`. Per ogni confine che ha la sua riga `prima`: quante righe `assistant` vere ci sono fra l'ora di quella riga e il confine? Deve venire 0 su tutti. Se non è 0, FERMATI su b) e dimmelo coi casi: resta solo a).

**D2 🟠 Numero sbagliato quando la coda arriva all'inizio del registro** (`coda`, riga `BUCO = punto > 0 and …`): diventa «c'è un primo confine in memoria e il diario non lo conosce», senza `punto > 0`. Prove: i due casi E3 (mai un numero sbagliato: «?» finché il costruttore non ha finito, poi 13); chat pesante vista la prima volta col diario vuoto (dopo il costruttore il numero è giusto); chat senza nessun confine (niente «?» a vuoto).

**D3 🟠 Attese senza limite dopo aver spento la sveglia.** Niente aspetta senza limite, in nessun punto:
- a) in `main` la chiusura (voto e riga del diario) gira sotto una seconda sveglia, che scade 1 secondo prima del tetto dell'hook;
- b) la riga della fase nel diario c'è SEMPRE: se il lucchetto del diario non arriva in tempo, la riga si aggiunge in coda senza lucchetto (una sola scrittura in aggiunta, senza sincronia dei confini);
- c) il costruttore ha un tempo massimo suo (600 s; variabile solo per le prove): scaduto esce e lascia il lucchetto.
- Prove: E16 (lucchetto del diario preso per 40 s: ogni fase esce sotto il tetto e la sua riga è nel diario); costruttore col diario bloccato: esce al suo limite e uno nuovo può ripartire.

**D4 🟠 Un errore qualsiasi in `dopo` = nessun ponte in chat.**
- a) Ripiego generale: in `main`, per `dopo` e `dopo2`, anche `except Exception`: esce un testo come quello di `tagliato()` («GUASTO (<tipo>)», la riga MANCA col comando a mano, le sezioni già nel sacco) e l'ULTIMA RICHIESTA VERA; se il sacco non ce l'ha, letta dagli ultimi 200 kB del registro (c'è già `arrivati`). Il guasto va nella riga del diario (campo `guasto`) e in `.git/hook-guasti.log` come oggi.
- b) Le tre cause alla radice: registro vivo vuoto (`coda` non apre con `mmap` un file vuoto); riga con `"timestamp": null` (trova con la prova rossa dove nasce il `TypeError` e correggi dove le righe si leggono, non a ogni confronto); scritture che falliscono (disco pieno, simulato come ha fatto la rilettura): `prima` stampa lo stesso le istruzioni, `dopo` e `dopo2` stampano un ponte con l'ultima richiesta vera. Mai un'uscita vuota.

**D5 🟠 Chat leggera tagliata che nessuno ripara**: col `forza` il costruttore lavora anche sotto la soglia dei 60 MB. Prova (da `e5.py`): dopo un taglio su una chat leggera lo stato c'è, e la fase dopo lo usa ed è intera.

**D6 🟡** `chiusa_da` (e tutto il ramo `dopo`) dentro il `try`: la sveglia in qualunque punto dà il testo di `tagliato()`, mai un errore a vuoto.
**D7 🟡** `_salva_versioni` scrive in un colpo solo (file temporaneo + `os.replace`).
**D8 (mio)** Le righe del diario di `prima`, `dopo` e `dopo2` portano `coda: true` quando il ponte viene dalla sola coda (oggi `intero: true` lo nasconde).

**Prove che mordono.** La rilettura ha tolto tre difese e `test-ponte-riassunto.py` è rimasta verde: il processo staccato (`start_new_session`), la sveglia che si ripete, `forza=True` in `chiudi`. Per ognuna una prova che diventa rossa se la difesa manca: togli la difesa → vedi il rosso (copia la riga) → rimettila → verde.

## Consegna (nella CARTELLA)
- `ponte-tutto-3.patch` (tutto, da `555bf4d9`) e `difetti.patch` (solo questo giro, dal commit «base»).
- `test-ponte-riassunto.py`, `test-avvio-check.py`, `test-cerca-chat.py`: ERRORI: 0, coi secondi.
- Tempi delle tre fasi su un registro finto pesante, prima e dopo: non devono salire (sotto 1,5 s).
- Rapporto di al massimo 50 righe: tabella difetto → prova → riga rossa di prima → verde dopo; la misura di D1; dove un mio rimedio non reggeva e cosa hai fatto; cosa NON hai provato.
- `stato.md` aggiornato dopo ogni difetto (cosa è chiuso, cosa manca): se ti fermi, un altro riparte da lì.

## Vincoli duri
Leggili PER INTERO nella sezione «Vincoli duri» di `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/08-brief-ponte-memoria.md`: valgono tutti. In più:
- Sola lettura sul repo vero; niente rete, niente push, niente altri aiutanti.
- Cambi solo quello che è scritto qui. Se un rimedio mio alla prova non regge, FERMATI su quel punto: il perché con la prova, e la tua proposta. Mai un disegno diverso in silenzio.
- Disco: 4,4 GB liberi. Niente copie del registro grande, niente giro completo delle prove, registri finti di pochi MB. `TMPDIR` lascialo com'è.
- Sulla stessa macchina io lavoro a `tools/tutte-le-prove.py`: non toccarlo. I tempi massimi in `.claude/settings.json` non si cambiano.
- Niente nomi di persone né chiavi nel rapporto.
- Ordine se i token non bastano: D1, D4a, D2, D5, D3, D8, D6, D7, prove che mordono. Oltre 200 mila token fermati e consegna quello che c'è, con `stato.md`.
