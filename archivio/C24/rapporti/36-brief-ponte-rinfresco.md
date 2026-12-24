# C24-f · Brief per l'esecutore Opus «Ponte: il rinfresco» (F12) · 24/12

Sei un esecutore. Il disegno è deciso qui sotto: tu lo realizzi con prove rosse prima e verdi dopo, e mi dici dove il disegno non regge. Scrivi in italiano semplice. Tetto: 200 mila token; a 150 mila scrivi `stato.md` e chiudi quello che hai.

## Dove lavori
- Parti dalla copia finale del lavoro F10: `/tmp/claude-0/s/221577547265/scratchpad/f10-ponte3/copia/` (clone git, ultimo commit `cebe92df`, base del kit `555bf4d9`). NON lavorare lì dentro: fai `git clone` di quella cartella in `/tmp/claude-0/s/221577547265/scratchpad/f12-rinfresco/copia/` e lavora solo in `f12-rinfresco/`.
- File: `.claude/hooks/ponte-riassunto.py`, `tools/cerca-chat.py`, `tools/test-ponte-riassunto.py` (e le altre copie degli stessi file che `ponte-tutto-3.patch` toccava, se ci sono).
- Il repo vero `/home/user/Skill-Pannello-Claude` NON si tocca. Il registro vero della chat si può solo LEGGERE (`/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl`, 226 MB); mai lanciare il ponte sul repo vero.
- Prove: `TMPDIR` dentro la tua cartella. Un commit per pezzo nella tua copia.
- Vietati, anche in comandi composti e anche dentro script: `git push`, `git reset --hard`, `git clean`, `rm -rf` e simili, `kill`, `pkill`, `killall`. Se la guardia ferma un comando non aggirarla: lascia le cartelle dove sono e scrivimele nel rapporto.

## Il fatto che cambia il disegno (misurato)
1. Nel registro vero, in 40 riassunti su 72 il confine porta `compactMetadata.precomputed: true`: il riassunto si prepara in sottofondo e la chat continua a lavorare fra `prima` (hook PreCompact) e il confine, fino a 22 minuti. Il riassunto copre fino a `prima`; i messaggi dopo restano interi nel contesto.
2. Oggi `dopo` stampa il pronto di `prima` così com'è. Quindi ultima richiesta, mio ultimo messaggio, «in sospeso» e indice sono fermi a `prima`, ma il ponte li presenta come veri («vale questa»).
3. Caso vero, riassunto n. 78 di questa chat: `prima` verso le 00:59-01:01 UTC, messaggio umano «b451 1» alle 01:02:53 (byte 223398047), `dopo` alle 01:04:33-39, confine al byte 223606989. Distanza 208.942 byte: la finestra di `arrivati` è 200.000. Il ponte ha stampato come ULTIMA RICHIESTA VERA una frase di 22 minuti prima e «b451 1» non era nemmeno in «ARRIVATO DURANTE». Con finestra 400.000 si trova (provato).

## La regola (invariante)
**Il ponte che `dopo` e `dopo2` stampano descrive il registro com'è quando girano loro, non com'era quando è girato `prima`.** Il pronto di `prima` si stampa così com'è solo se dopo di lui non c'è lavoro; se il ricalcolo si rompe, è la rete.

## Cosa fare
**R1 · Il pronto dice fin dove ha letto.** Campo nuovo `letto`: il byte del registro vivo dove la lettura di `prima` si è fermata (fine dell'ultima riga intera letta). Si misura sui byte, non sulle ore: le ore nel registro tornano indietro e `a = adesso()` è preso dopo la lettura.

**R2 · `lavoro_dopo(cc, percorso, p)`.** Vero se nel registro vivo, da `p['letto']` in poi, c'è almeno una riga `assistant`, una riga `user` (qualsiasi origine) o un allegato `queued_command`. Vero anche se `letto` manca, non è un intero o supera il peso del file («non so» = ricalcolo). Righe `system`, `queue-operation`, `pr-link`, `call-started`, `progress` da sole non contano.

**R3 · `pronto_per` (strada dell'hook).** Il pronto è «buono» se è di questo tratto (`p['da'] == da` e ha `utente`). Buono e senza lavoro dopo (e non nel caso «costruttore finito nel frattempo») → si stampa com'è, come oggi. Buono ma con lavoro dopo → si rifà il calcolo con LA STESSA strada del ripiego che c'è già (`dal_registro(cc, percorso, da, None, base, solo_coda)`, con i controlli «il tratto comincia prima dello stato»), e torna `(nuovo, False)`: non è un ripiego, la riga «`prima` non era partito» non si stampa. Il caso di riga 708 («il costruttore ha finito durante il riassunto») entra nella stessa strada. Numero `n`: quello ricalcolato; se è «?» e il pronto è buono, quello del pronto.
- Il ricalcolo cade con un errore (non `Tagliato`, che passa) → si stampa il pronto vecchio con una riga chiara in testa («FERMO ALLE hh:mm: il ricalcolo si è rotto (Tipo); dopo quell'ora guarda i messaggi interi») e il guasto va nel log come gli altri.

**R4 · Campi e testo.** Nel ponte rinfrescato: `a` resta quello del pronto (dove si ferma il riassunto: lo stato che scrive `parte A` e chi lo legge non cambiano), `fino` = ora dell'ultima riga letta adesso, `rinfrescato: true`.
- Testata e indice: tratto `da → fino`.
- Una riga sola negli avvisi della parte A, solo se rinfrescato: «RIASSUNTO PREPARATO PRIMA: il riassunto si ferma alle {a}; la chat ha lavorato fino alle {fino}. Per quel pezzo valgono questo ponte e i messaggi interi dopo il riassunto: un «prossimo passo» del riassunto che qui risulta già fatto non si rifà.» (ore italiane come nel resto del ponte).
- «ARRIVATO DURANTE IL RIASSUNTO (non è nel riassunto)»: resta, ma i messaggi dell'utente con ora > `a` si prendono da ciò che è in memoria (`utente_tratto` rinfrescato) uniti a quelli della coda del file (`arrivati`), senza doppioni. Mai più solo dagli ultimi 200 kB.

**R5 · `tagliato`.** L'ultima richiesta è la più nuova fra quella della coda del file e quella del sacco (oggi vince il sacco, che può essere vecchio).

**R6 · `rifatto` (`--a-mano`).** Stessa regola: pronto dell'ultimo tratto chiuso → com'è solo se fra `letto` e il confine non c'è lavoro; sennò ricalcolo del tratto fino al confine (con lo stato se torna, per non rileggere tutta la chat), senza prendere righe del tratto nuovo.

**R7 · Togli il segnale `.prima-in-corso`** (`PRIMA_IN_CORSO`, `prima_comincia`, `superato`): con R2-R3 non serve più. Un pronto è vecchio esattamente quando dopo di lui c'è lavoro; e se un secondo `prima` cade senza lavoro in mezzo, il pronto di prima è ancora giusto. Le prove D1a di F10 devono restare verdi sul contenuto (esce «richiesta NUOVA39»); i campi del diario cambiano come in R8. Se trovi un caso che il segnale copriva e R2-R3 no, FERMATI e scrivimelo invece di toglierlo.

**R8 · Diario.** Righe `dopo` e `dopo2`: `pronto` = non è un ripiego; `rinfrescato: true` se rifatto; `fermo: true` se è uscita la rete.

## Prove (in `tools/test-ponte-riassunto.py`, stile del file; ognuna PRIMA rossa sul codice F10, uscita in `t-rosso.txt`)
- T1 · Copia del n. 78: `prima`, poi un messaggio umano, poi più di 200 kB di righe (assistant e risultati), poi `dopo` e `dopo2` → ULTIMA RICHIESTA VERA = quel messaggio; è in «ARRIVATO DURANTE»; testata `da → fino`; riga «RIASSUNTO PREPARATO PRIMA»; diario `rinfrescato`.
- T2 · Aiutante lanciato prima di `prima`, il suo avviso arriva dopo → non è più in «IN SOSPESO»; un mio messaggio dopo `prima` → è «MIO ULTIMO MESSAGGIO»; l'indice conta le chiamate fatte dopo.
- T3 · Invariante: stesso registro, `prima` + lavoro + `dopo` dà gli stessi dati dal registro di un `dopo` senza nessun pronto (salvo `a`, `fino`, `rinfrescato`, `ripresa`).
- T4 · Niente lavoro dopo `prima` (solo righe `system`, `queue-operation`, `pr-link`) → pronto com'è, niente `rinfrescato`.
- T5 · Il ricalcolo cade → esce il pronto con la riga «FERMO ALLE», `fermo: true`, guasto nel log.
- T6 · Pronto senza `letto` (kit vecchio) o con `letto` oltre il peso del file → ricalcolo.
- T7 · `--a-mano` dopo il confine e 3 righe di lavoro nuovo: dentro il lavoro fino al confine, fuori il tratto nuovo.
- T8 · Chat pesante (soglia bassa, come nelle prove F7): con lo stato il rinfresco usa lo stato; con la sola coda resta «solo coda».
- Che mordono: tolto il rinfresco → rosse T1, T2, T3; tolto il filtro di R2 → rossa T4.
- Alla fine: `test-ponte-riassunto`, `test-cerca-chat`, `test-avvio-check` a ERRORI: 0, con i secondi.
- Tempi: registro finto pesante, `prima`, `dopo`, `dopo2` con e senza rinfresco (3 corse). Se il rinfresco costa più di 1 s in più su un tratto da 10 MB, dimmelo coi numeri.

## Anche, se ti restano token (in quest'ordine)
- Difetto 7 della rilettura: il costruttore finisce dopo il confine nuovo e `dopo` scrive a torto la riga del ripiego.
- `--a-mano` aspetta il lucchetto del diario senza limite: dagli un limite.
- Riga doppia possibile in `nel_diario` se la sveglia suona subito dopo la scrittura riuscita: evitala se costa due righe, sennò scrivimelo.

## Consegna (in `f12-rinfresco/`)
`ponte-tutto-4.patch` (dal commit `555bf4d9`, deve entrare con `git apply --check` anche su `/home/user/Skill-Pannello-Claude` HEAD, senza toccarlo), `rinfresco.patch` (da `cebe92df`), `t-rosso.txt`, `prove/` con le uscite finali, `stato.md`.
Rapporto finale: al massimo 60 righe. In testa cosa è chiuso e cosa no; tabella prova · rosso di prima · verde dopo; dove il disegno non ha retto; cosa NON hai provato. Distingui sempre «provato» da «letto» e da «ipotesi».
