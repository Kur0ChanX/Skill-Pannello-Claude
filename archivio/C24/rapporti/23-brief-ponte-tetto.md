# C24 F4 · Brief per l'esecutore: il ponte è GIÀ al tetto dei 30 secondi (misure vere), e il primo giro senza stato

CARTELLA: `/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/`
Da leggere prima, per intero: `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/21-ponte-a-pezzi-rapporto.md` (il lavoro di chi ti ha preceduto: il ponte che riparte dal suo stato) e `17-registro-che-cresce-rapporto.md` nella stessa cartella. Il suo banco è in `/tmp/claude-0/s/221577547265/scratchpad/f4-pezzi/` (`banco/`, `rigioca.py`, copia del registro): usalo in sola lettura, copiando quello che ti serve nella tua CARTELLA.
Patch di partenza: `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/f4-pezzi/ponte-tutto.patch` (da `0a4f308`). Copia di lavoro: `git clone -q /home/user/Skill-Pannello-Claude copia`, `git checkout -q 555bf4d9`, applica `ponte-tutto.patch` (se non entra dimmi dove), un commit; il tuo lavoro sopra, un commit per pezzo.

## Fatti nuovi (24/12, letti da me nei diari veri del ponte: `~/.claude/registri-chat/<id>/riassunti.jsonl`, campo `ms`)
- QUESTA chat (registro 218 MB), fase `prima` nell'hook vero: 21/12 da 6,7 a 12,0 s · 22/12 da 10,9 a 22,9 s · 23/12 da 19,2 a 26,6 s (ultime sei: 25,5 · 24,8 · 26,2 · 24,0 · 26,6 · 24,0). Il tetto dell'hook è 30 s (`.claude/settings.json`). `dopo`: 6,5-7,5 s; `dopo2`: 1,5-1,6 s.
- Il banco di chi ti ha preceduto dà per lo stesso registro `prima` 4,6-6,3 s a macchina quieta e 9,5 a macchina carica. **Fra il banco e l'hook vero mancano circa 15-20 secondi: non so dove vanno.** Sospetti da provare, non da credere: il `git fetch` vero (nel banco è locale), i registri degli aiutanti nella stessa cartella (qui 74 MB e più), la storia del registro copiata fuori da git, `registro.py porta`, la macchina occupata nel momento del riassunto.
- RVC Main (registro 366 MB, dati suoi): `prima` 23-25,6 s fino al 22/12; `dopo` 12,8-17,2 s; `dopo2` 2-3 s. **Dal 23/12 alle 01:05 UTC nel diario non c'è più NESSUNA riga di nessuna fase, per circa 40 riassunti**; i «confine» ci sono. Lanciato a mano (`dopo --a-mano`) stampa la parte A regolare e dice «`prima` non era partito». Il Kit 123 è entrato lì 12 minuti dopo l'ultima riga buona (in `ponte-riassunto.py` cambiava solo la riga «CAUSE»; `tools/registro.py` è cambiato nello stesso kit). Ipotesi mia: `prima` ha passato i 30 s e viene fermato; senza il pronto, `dopo` e `dopo2` devono leggere tutto e vengono fermati anche loro prima di scrivere la riga del diario. Non provata.

## Cosa ti chiedo
### 1 · Dove vanno i secondi del `prima` vero
Misura per sezioni (orologio attorno a ogni blocco: lettura del registro, registri degli aiutanti, storia, fetch, `porta`, scrittura), col codice di OGGI (`555bf4d9`, senza patch) e poi con `ponte-tutto`, sul registro copiato, nelle condizioni dell'hook vero: stessa riga di comando di `.claude/settings.json`, stesso ambiente, `git fetch` verso l'origine vera sostituito da una copia locale MA con la misura di quanto dura un fetch vero fatto a parte (un `git fetch` in sola lettura sulla tua copia verso l'origine vera è permesso: è l'unica eccezione al «niente rete»). MAI lanciare il ponte sul repo vero né scrivere in `~/.claude/registri-chat/` vero: tutto in copia, con `HOME` e cartella dei registri finte.
Voglio una tabella: sezione · secondi oggi · secondi con `ponte-tutto`. E la risposta alla domanda: con `ponte-tutto`, quanto dura `prima` nell'hook vero di questa chat? Se resta sopra i 5 secondi, dimmi quale sezione li tiene e perché non è coperta dalla ripresa.

### 2 · Rifai il guasto di RVC Main nel banco
Un registro gonfiato finché `prima` (codice di oggi) passa i 30 s; lancia le tre fasi come le lancia l'hook, con `timeout 30` davanti. Guarda: cosa resta nel diario, cosa arriva alla chat, cosa fanno `dopo` e `dopo2` quando il pronto non c'è. Torna col sintomo di RVC (nessuna riga di nessuna fase)? Se no, la mia ipotesi è sbagliata: dimmelo, e dimmi cosa vedi.

### 3 · La difesa che manca: niente in un hook può crescere col peso della chat
Chi ti ha preceduto l'ha scritto come rischio aperto: senza uno stato valido (primo giro dopo l'installazione, stato che non torna) `prima` rilegge tutto; se passa i 30 s viene fermato, lo stato non si scrive e il giro dopo è uguale: per sempre. RVC Main oggi è lì.
Decisione mia (perché: alzare il tetto sposta solo il muro; il principio è che un hook fa un lavoro proporzionale al pezzo nuovo, mai alla chat intera):
- (a) **Lo stato si costruisce FUORI dall'hook**, in un processo staccato senza tetto (`start_new_session`, uscite chiuse, un lucchetto perché non ne partano due, scrittura con file temporaneo e `os.replace`), che legge tutto una volta e scrive lo stato. Lo lancia chi si accorge che lo stato manca o non torna: `prima`, `dopo`, e l'avvio della sessione (guarda come è fatto `avvio-check.py` e scegli il punto giusto: così dopo l'arrivo del kit nuovo lo stato nasce PRIMA del primo riassunto).
- (b) **Mentre lo stato non c'è, l'hook non legge tutto**: lavora sul solo tratto nuovo, trovato leggendo dalla FINE del registro all'indietro fino al confine precedente (lavoro limitato dal tratto, non dalla chat), e nel ponte lo DICE con una riga chiara («stato in costruzione: indice del solo tratto, le somme dei tratti vecchi mancano»). Niente «MANCA» muti, niente uscita vuota.
- (c) Un tempo massimo interno più basso del tetto (legge il tetto vero da `settings.json`, margine di qualche secondo): se sta per scadere, l'hook chiude con quello che ha e scrive SEMPRE la sua riga nel diario con l'esito («tagliato a N s»), così il guasto di RVC non può più essere muto.
- Se una di queste tre cose non si può fare bene, fermati su quella e dimmi perché: NON ripiegare sull'alzare il tetto senza dirmelo.

### 4 · Prove
- Uguaglianza: con lo stato valido le uscite restano identiche a `ponte-tutto` (rigioca i 72 confini col banco che c'è).
- Senza stato, registro ×3: le tre fasi finiscono sotto i 5 s a macchina quieta, il costruttore parte una volta sola, finisce, e il giro dopo riparte dallo stato; l'uscita del giro senza stato dice la riga di (b).
- Il costruttore interrotto a metà (processo fermato con un segnale di fine dal TUO banco, solo sul processo tuo): niente stato rotto, al giro dopo riparte.
- Due sessioni insieme: un costruttore solo.
- Il caso del punto 2 col codice nuovo: riga nel diario sempre presente.
- Le prove in `tools/test-ponte-riassunto.py`, rosse prima e verdi dopo; poi le prove che nominano i file toccati; poi il giro completo `python3 -I tools/tutte-le-prove.py --insieme 2`.

## Consegna
Nella CARTELLA: `tetto.patch` (sopra `ponte-tutto`) e `ponte-tutto-2.patch` (da `555bf4d9`, tutto insieme; provala in un clone nuovo). Rapporto al massimo 45 righe: la tabella del punto 1, l'esito del punto 2, cosa hai fatto per (a) (b) (c) con file e righe, le prove rosse e verdi, i numeri (×1, ×3, quieta e carica; con e senza stato), cosa NON hai provato, dove ti sei fermato.

## Vincoli duri
Gli stessi di tutti gli esecutori di C24: leggili PER INTERO nella sezione «Vincoli duri» di `/home/user/Skill-Pannello-Claude/archivio/C24/rapporti/08-brief-ponte-memoria.md` (repo vero in sola lettura, niente push, niente altri aiutanti, comandi vietati, Python con `-I`, niente chiavi), con la sola eccezione scritta al punto 1 per un `git fetch` di misura. In più:
- Un altro esecutore sta facendo girare prove sulla stessa macchina: le tue al massimo 2 alla volta; nelle misure scrivi sempre il carico (`uptime`).
- Il disco ha circa 6 GB liberi: i registri gonfiati cancellali appena misurati (un file alla volta, col comando semplice), e non tenerne più di uno grande insieme.
- I testi con parole vietate non si scrivono dentro un comando Bash: usa Write o Edit.
- `VERSIONE`, `MANIFESTO.json`, `IMPRONTE.txt`, `casa/pulito-eccezioni.txt`, la guardia: non si toccano. `.claude/settings.json` solo se il punto 3 lo richiede davvero, e me lo scrivi in testa al rapporto.
- Oltre 200 mila token: fermati e consegna quello che c'è, con lo stato scritto.
