# C24 F4 · Brief per l'esecutore: la chiusura del turno (5 pezzi)

Sei l'esecutore di un gruppo di correzioni nella «Casa del Kit» (repo `/home/user/Skill-Pannello-Claude`). Scrivi in italiano. Il pensiero è già fatto qui sotto: tu realizzi, provi e mi riporti le patch. Non dare niente per scontato: ogni «funziona» col comando che lo prova. Se un fatto del codice dà torto a questo brief, fermati su quel pezzo, scrivimi il fatto (file:riga) e vai avanti con gli altri: non adattare di testa tua una scelta che cambia cosa vede Mario.

## Da leggere prima (ti fanno risparmiare metà del lavoro)
- `archivio/C24/rapporti/05-messaggi-a-turno-aperto.md`: i difetti M3, M5, M6, provati da un analista (i suoi esperimenti: `/tmp/claude-0/s/221577547265/scratchpad/f4/`).
- `/tmp/claude-0/s/221577547265/scratchpad/f4/fatti-fine-turno.md`: i fatti del codice con file:riga (pezzi di `fine-turno.py`, confine del turno, riproposta, modo «da solo», `richieste.py`).

## Le parole di Mario (da rispettare alla lettera)
- 23/12 20:19: «verifica anche tutto quello rimasto indietro o a metà tipo non sò un esempio tra tanti se dopo che scrivo mentre lavora nelle chat si interrompe e mi risponde o non dimentica quello che stava facendo e va in coda».
- 23/12 20:20: «quando la regola in continua da solo, non lasciare domande indietro e tu continui da solo […] quando si ferma solo quando mi deve fare una domanda importante, allora si ferma e mi lascia la domanda in fondo, o le domande, ecco. Però non può farmi una domanda e continuare, perché sennò così me le perdo.»
- 23/12 20:43, in un altro progetto (riferito da quella chat): alla domanda sui numeri delle scelte ha scelto «Sempre 1, 2, 3 in ogni domanda»: si risponde col nome della domanda e il numero, per esempio «B421 1». Nello stesso messaggio ha ancora scritto «420 31» (forma vecchia).

## I 5 pezzi, in quest'ordine, un commit per pezzo

### A · «ultracode» a turno aperto (M5)
`.claude/hooks/workflow-mario.py:61`: `testo = str(a.get('prompt') or '')` → con un `prompt` fatto a lista di blocchi diventa la stampa della lista. Usa `testo_di(...)`, che è già nel file (righe 43-50). Prova in `tools/test-workflow-mario.py`: messaggio a turno aperto (`attachment` › `queued_command`, origine umana) col `prompt` a lista di blocchi e la parola su una riga a parte → riconosciuto (oggi no); lo stesso con `prompt` stringa resta riconosciuto.

### B · Lo stesso messaggio con due ore (M6)
`tools/richieste.py` › `scrivi` (circa 388-430; ricerca alle 391-395): l'ora si confronta come stringa, senza scarto; l'archivio prende l'ora dell'hook, il registro della chat quella di spedizione: capita un minuto di differenza e `riga` rifiuta.
Correzione: se con l'ora data non c'è nessun messaggio, cerca a un minuto prima e un minuto dopo. Esattamente UNO → è lui (la riga si scrive con l'ora dell'archivio, e l'uscita lo dice: «… (archiviato alle HH:MM)»). Più di uno → errore di adesso, più l'elenco delle ore candidate. Con l'ora esatta trovata niente cambia. Vale anche per il secondo argomento di `unita` se passa dalla stessa ricerca (guarda). Prove in `tools/test-richieste.py`: un minuto dopo, un minuto prima, due candidati, a cavallo di mezzanotte e del mese.

### C · «Da solo»: nessuna domanda in fondo finché c'è lavoro libero
Oggi `tools/fine-turno.py:274` mette «🔁 ANCORA APERTA» nel FONDO senza guardare il modo «da solo», e `.claude/hooks/nota-turno.py:194-199` rimprovera se manca. Così col modo acceso e una voce libera nel piano la chat lascia una domanda in fondo e continua: è quello che Mario vieta.
Correzione: col modo «da solo» acceso E una voce libera nel piano (la stessa condizione che `fine-turno.py:224-225` usa per i blocchi: `dc.da_solo(dati)` e `voce_del_piano(dati) != ''`, quindi anche «non si sa») il pezzo `ancora` non esce e la nota «domanda-in-fondo» non scatta. Il blocco «⚠️ Aspettano te» resta com'è (è il conto, senza scelte). Quando la voce libera non c'è più (il modo si ferma) tutto torna come adesso: riproposte e «ANCORA APERTA». Una condizione sola, scritta in un posto e usata dai due file (se oggi è scritta due volte, non farne una terza).
Skill `.claude/skills/domande/SKILL.md` riga 33: dopo «(«🔁 ANCORA APERTA»: … la dà `fine-turno.py`)» aggiungi in poche parole che col modo «da solo» acceso e lavoro libero non esce: le domande tornano tutte insieme quando la chat si ferma (Mario 23/12: «non può farmi una domanda e continuare»). Niente altro in quella riga.
Prove: `tools/test-fine-turno.py` e `tools/test-nota-turno.py` (modo acceso + voce libera → niente «ANCORA APERTA», niente nota; modo acceso + nessuna voce → c'è; modo spento → c'è, come oggi), e guarda se `tools/test-da-solo.py` o `tools/test-giro-da-solo.py` hanno un caso che si aspetta il comportamento vecchio.

### D · La riproposta: numeri 1, 2, 3 e le foto
`tools/riproponi.py`.
1. Numeri: `corta()` (riga 115) scrive `{posto}{numero}` (21, 22, 31, 32). Diventano i numeri veri della domanda (1, 2, 3…) per ogni domanda; la voce in più «non serve più (la tolgo)» (117-118) prende il numero dopo l'ultima scelta. La riga d'esempio in fondo (295-297, oggi «1, 21») diventa: un numero da solo risponde alla prima domanda, per le altre il nome e il numero, es. «B421 2». Aggiorna docstring (13-14) e la skill `domande` dove descrive quei numeri (`grep -n "21\|31\|posto" .claude/skills/domande/SKILL.md`).
2. Chi LEGGE le risposte: cerca ogni programma che interpreta una risposta di Mario a numeri (`grep -rn` in `.claude/hooks` e `tools`: `domanda_codice.py`, `domande-chiare.py`, `scorta.py`, `richieste.py`…). Devono capire «B421 1» e «421 1»; e per compatibilità ancora «21»/«31» (seconda e terza domanda riproposta nell'ultimo messaggio) dove già li capivano. Se nessun programma li interpreta (li legge solo la chat), scrivimelo e basta: non inventare un lettore.
3. Foto: la domanda riproposta INTERA non dice quali foto rimandare. `domanda_codice.py` (righe 94-95 e 129-130) sa già raccogliere le foto di una domanda e dire «Prima del testo rimanda queste foto». Usa la stessa funzione (non una copia): quando `riproponi.py` ripropone una domanda intera che ha foto, lo scrive nel canale che `fine-turno.py` mostra come «CONTROLLA (per te, mai a Mario)» (lo stderr): «B<n> ha foto: rimandale prima del messaggio: <percorsi>». Le domande in forma corta (seconda e terza) niente foto. Se una domanda non ha foto registrate, niente riga.
Prove in `tools/test-riproponi.py` (numeri di tre domande riproposte; voce «non serve più»; riga delle foto presente/assente) e nelle prove dei lettori che tocchi.

### E · La ricevuta dei messaggi di Mario (M3)
Problema: Mario scrive mentre la chat lavora e nel messaggio finale non trova niente che dica «arrivato»: il «Piano di lavoro» mostra 5 voci su 29 ordinate per urgenza, e la riga «📌 Ricevuto» (skill `domande`, riga 104) è scritta fra due strumenti, dove l'app nasconde il testo.
Scelta fatta: un blocco a parte, fatto dai DATI, che la chat copia in testa al messaggio finale, subito dopo la riga «Ho capito: …».
- **Quali messaggi**: quelli di Mario arrivati dopo il mio ultimo messaggio finale, cioè il gruppo più recente di messaggi di Mario senza un mio messaggio finale in mezzo. Il confine si legge dal registro della chat nella STESSA passata che fa già `nota-turno.py` › `finali()` (righe 81-125; riconosce già i messaggi di Mario veri, anche quelli a turno aperto, e i miei finali): una funzione sorella lì accanto, che rende quel gruppo (ora del registro e testo intero). Niente file di stato nuovi.
- **Quando esce**: il gruppo ha 2 o più messaggi E dopo l'ultimo di Mario non c'è ancora un mio finale (in `fine-turno.py`: `detti` vuoto). Con un messaggio solo non esce: lì la ricevuta è la riga «Ho capito».
- **L'esito di ognuno**: dal registro delle richieste (`tools/richieste.py`, `tutti()` e `righe()`). Il legame col messaggio si fa per TESTO (uguale dopo aver tolto spazi doppi e a capo; fra più voci uguali la più recente della mia sessione), MAI per ora (pezzo B: le ore differiscono). Più esiti per un messaggio (pezzi 1/3, 2/3…): si elencano una volta ciascuno, nell'ordine «a metà, in coda, aspetta te, fatto, c'era già». Nessun esito: «registrato» (già oggi `fine-turno.py` ferma la chiusura finché manca).
- **Le parole dell'esito** (semplici, per Mario; guarda i nomi veri in `richieste.py`, `NOMI`/`APERTI`, e fai una tabella in un posto solo): fatta → «Fatto» · metà → «Lo sto facendo» · coda → «In coda» · aspetta → «Aspetta te» · dopo → «Dopo un'altra cosa» · c'era → «C'era già» · unita → «È la stessa delle HH:MM» (l'ora della voce a cui è unita) · ogni altro esito: il suo nome com'è.
- **La forma** (esatta):
```
📥 I tuoi 3 messaggi

| Ora | Cosa hai scritto | Esito |
|---|---|---|
| 20:19 | «verifica anche tutto quello rimasto indietro…» | Lo sto facendo |
```
  Ora = quella del registro della chat (quando Mario ha spedito), ora italiana. Parole = le prime del messaggio, al massimo 60 caratteri, tagliate a parola intera con «…»; un `|` nel testo diventa `/`; a capo → spazio. Al massimo 8 righe, poi una riga «… e altri N» fuori dalla tabella.
- **Dove lo stampa** `tools/fine-turno.py`: un pezzo nuovo `RICEVUTA (copiala così in testa al messaggio, dopo «Ho capito»):`, prima di «FONDO». Se rilanciato nello stesso turno dà lo stesso blocco (guarda come fa già con `.git/fine-turno.json`).
- **Se la chat non la copia**: in `nota-turno.py` allo Stop, una nota di forma come «domanda-in-fondo» (nota per il turno dopo, non un fermo): il gruppo aveva 2 o più messaggi e nel messaggio finale manca «📥». Mai un secondo messaggio.
- **Skill** `domande` riga 104: via la riga «📌 Ricevuto» fra gli strumenti. Al suo posto: arrivato un messaggio mentre lavoro, segno subito ogni cosa che contiene (`tools/richieste.py riga`); la ricevuta che Mario vede è il blocco «📥» che `fine-turno.py` dà per il messaggio finale. Le righe 105-109 non si toccano. `nota-turno.py` › `righe_piene` toglie le righe che iniziano con 📌: guarda se «📥» e le righe della tabella vanno trattate uguale (non devono finire in «GIÀ DETTO» né essere prese per una frase ripetuta).
- Prove: `tools/test-fine-turno.py` (il caso dell'analista: piano di 7 voci e un messaggio a turno aperto → le sue parole nella RICEVUTA; un messaggio solo → niente blocco; già un mio finale dopo → niente blocco; ore diverse fra registro e archivio → esito trovato lo stesso; messaggio con `|` e a capo), `tools/test-nota-turno.py` (la funzione sorella: gruppi, messaggi di macchina ignorati, finale in mezzo; la nota se manca), `tools/test-richieste.py` (esiti per testo).
- Limite da dichiarare, non da correggere: `finali()` legge gli ultimi 3 MB del registro; in un turno più lungo il gruppo può perdere i messaggi più vecchi. Misuralo sul registro vero di questa chat (SOLO lettura, mai `cat`: `/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl`): quanti messaggi di Mario vede la funzione per gli ultimi 10 turni con 2 o più messaggi, e quanti ce n'erano.

## Cosa NON si tocca (già deciso)
- M4 (`domande-chiare.py:523-540`, lo Stop «Cose rimaste indietro»): resta com'è. È la rete che garantisce le domande in fondo quando la chat si ferma; è scattata una volta sola; farne una nota la farebbe slittare proprio quando la chat si ferma ad aspettare Mario.
- `tools/cerca-chat.py`, `.claude/hooks/ponte-riassunto.py`: li sta cambiando un altro esecutore (M1, M2).
- `.claude/hooks/guardia.py`, `.claude/hooks/scorta.py`, `.claude/hooks/da-solo.py` (solo leggerlo), `.claude/settings.json`, `CLAUDE.md`, `docs/kit-progetto/` (VERSIONE, MANIFESTO, IMPRONTE, REGOLE.md), `casa/elenco.txt` (non nascono file nuovi del kit: se te ne serve uno, fermati e dimmelo).
- Niente riscritture di stile, niente nomi nuovi dove non servono. Commenti corti in italiano col motivo («C24 M3» ecc.), come quelli che trovi. Niente `# TODO`.

## Dove lavorare (vincoli duri)
- NON toccare il repo vero né il suo `.git/`. Copia: `git clone -q /home/user/Skill-Pannello-Claude /tmp/claude-0/s/221577547265/scratchpad/f4-turno/copia`, poi `git checkout -q <commit che ti dico nel messaggio>`; `CLAUDE_PROJECT_DIR` sempre sulla copia; se un programma cerca registri sotto `~/.claude`, HOME finta con COPIE.
- Commit normali nella copia (`git -c user.name=x -c user.email=x@x.invalid commit`), uno per pezzo (A…E). Alla fine: una patch per pezzo `A.patch`…`E.patch` e una intera `tutto.patch` in `/tmp/claude-0/s/221577547265/scratchpad/f4-turno/`.
- Vietati: `git push`, `rm -rf`, `kill`/`pkill`/`killall`, `git reset --hard`, `git clean`, rete, add_repo. Niente chiavi o password nei file. Python sempre con `-I`. Comandi raggruppati, uscite corte.
- Prove: per ogni pezzo la prova ROSSA sul codice di prima e VERDE dopo (mostrami le due uscite, una riga). Alla fine rilancia TUTTE le `tools/test-*.py` che nominano un file che hai toccato (`grep -l "<nome>" tools/test-*.py`), 4 alla volta: quante verdi, quali rosse; una rossa che era rossa anche prima: dimmelo con la prova.

## Cosa mi riporti (al massimo 60 righe)
1. Per ogni pezzo: file e righe cambiate, la prova rossa-poi-verde, e ogni punto dove il codice ti ha fatto scegliere diverso dal brief (col fatto).
2. Pezzo D punto 2: chi legge le risposte a numeri, o «nessun programma».
3. Pezzo E: la RICEVUTA stampata da un caso vero (incollala), la misura sui 10 turni, i tempi di `fine-turno.py` prima e dopo.
4. Tutte le prove rilanciate: N verdi su M, le rosse per nome.
5. Cosa NON hai provato e i rischi che vedi.
