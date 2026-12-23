# C24 · Fable: il lavoro difficile, dalla radice

## Piano «Fable: il difficile, dalla radice» (Fable, Casa del Kit r69, 23/12 16:18) · Stato: §1 in corso · Primo passo aperto: F1
Sigillo: (resta a Fable: niente sigillo)
🧠 Questo lavoro resta a Fable: i passi sono difetti senza causa provata e giudizi che nessuna prova scritta dà (skill `fable-opus`, 💎 d e b). Il lavoro da manovale va agli aiutanti Opus.

### Parole di Mario (intere, 23/12)
- 16:11 «Fai adesso il lavoro impegnativo con fable e ragionamenti difficili o correzzioni o rilevamento problematiche/conflitti e soluzioni intelligenti o migliorie che può fare solo fable»
- 16:12 «usa un agente in tuo aiuto non dare per scontato nulla e lavora Correzioni e migloorie dalla radice non pezze»
- 16:13 «vai avanti da solo»
- 16:20 «verifica anche tutto quello rimasto indietro o a metà tipo non sò un esempio tra tanti se dopo che scrivo mentre lavora nelle chat si interrompe e mi risponde o non dimentica quello che stava facendo e va in coda»

### Già deciso (una riga di perché ciascuna)
- Il Kit 125 NON esce finché F1 non è chiuso: alle 16:13, con le quattordici appena applicate qui, il nuovo allarme «SCORTA NON ARRIVA SU GITHUB» è scattato a vuoto (la copia era arrivata). 113 prove verdi su 113 non l'avevano visto: le prove coprono solo i casi immaginati da chi ha scritto la correzione. Il sì di Mario (B446) resta valido: stessi file, stesso kit.
- Trattenuto senza togliere niente: le quattordici righe sono tornate in «Da parte» di `proposte/uscite.txt` (il robot manda solo dopo `esci`). Il codice è su GitHub nel ramo, i progetti non lo ricevono.
- Metodo «niente per scontato»: ogni correzione si prova contro i fatti veri, non contro le sue prove: (1) i messaggi e i comandi VERI di questa chat rifatti passare dai controlli vecchi e nuovi, e si guardano le differenze; (2) l'arrivo del kit rifatto per intero in un progetto finto fermo al 123 con file suoi; (3) lettura mia di ogni riga cambiata negli hook.
- Dalla radice: un difetto trovato non si copre con un caso in più. Si corregge il motivo per cui è nato e si cerca dove lo stesso motivo colpisce altrove.
- Aiutanti: 2 `analista` Opus (impegno alto) per il lavoro lungo di misura; i giudizi restano a Fable.

### Non toccare
- `.claude/settings.json`, VERSIONE, MANIFESTO, IMPRONTE, `casa/pubblicata.json`. La PR #1 (chat Skill). C21-pr resta in `proposte/in-attesa/` (B447).

### Pensieri difficili
- [ ] Le quattordici reggono i fatti veri? (F1)
- [ ] Perché le prove verdi non hanno visto il falso allarme: cosa manca al giro del kit perché non ricapiti (F2)
- [ ] La coda dei 💎: ordine per rischio (F3)

### Passi
- [ ] 💎 F1 · Cancello del Kit 125 · perché: (d) difetti senza causa provata · fatto quando: ogni difetto trovato è corretto dalla radice con la sua prova rossa-poi-verde, giro completo verde, poi `esci --urgente` e push.
  - [ ] F1a · falso allarme della scorta (`.claude/hooks/scorta.py` `spingi`, `segna_non_arriva`, `avviso_non_arriva`)
  - [ ] F1b · lettura mia dei 19 file di hook e strumenti cambiati (596 righe)
  - [ ] F1c · aiutante «dal vero»: rapporto `archivio/C24/rapporti/01-dal-vero.md`
  - [ ] F1d · aiutante «arrivo al 123»: rapporto `archivio/C24/rapporti/02-arrivo.md`
- [ ] 💎 F2 · Il giro del kit impara: ogni difetto di F1 diventa un caso del giro (C21) · dipende da: F1
- [ ] 💎 F3 · La coda dei passi delicati, dal più rischioso: C17 K26 (entro il 31/12), K20, K30, K32, K29, K28, L6, L9, L11 · C10 C6, C9 · dipende da: F1
- [ ] 💎 F4 · Tutto ciò che è rimasto indietro o a metà, verificato dal vero (Mario 16:20) · perché: (b) nessuna prova scritta dice se una cosa «fatta» funziona davvero in una chat vera · metodo: (1) `python3 -I tools/richieste.py piano` e `verifica`: ogni richiesta di Mario a metà o in coda, una per una, con lo stato vero; (2) il suo esempio, nel registro di questa chat: ogni messaggio arrivato a turno aperto → il pezzo in corso è stato finito? l'aggiunta è finita in coda e poi fatta, o persa? (misura a un `cercatore`, giudizio mio); (3) `docs/DA-FARE.md`: promesse «👁» aperte e voci vecchie, ancora vere?; (4) i «SOLO PENSATO» del diario C21 mai fatti · fatto quando: tabella a Mario «cosa · stato vero · prova», e ogni buco corretto dalla radice o messo in coda col suo perché · dipende da: F1 (il kit prima)
  - Primo fatto, dal vivo (23/12 15:47-16:2x): in questo turno Mario ha scritto 4 volte a lavoro aperto; il lavoro in corso (Kit 125) non è stato lasciato, e le 4 aggiunte sono qui sopra, parola per parola. Vale per questa chat; per le chat dei progetti serve la misura (2).

### Difetti trovati (provato / ipotesi)
1. PROVATO dal vivo 16:13 · `scorta.py`: due invii della scorta partiti insieme → GitHub rifiuta il secondo («cannot lock ref») → allarme subito («da 0 minuti»), col consiglio sbagliato (file grande o chiave) e il nome del ramo coperto da «[segreto tolto dalla scorta]». L'invio dopo è riuscito e l'allarme è sparito da solo. Radice: l'allarme nasce dall'errore di UN invio, non dal fatto «la scorta non è su GitHub»; tutto ciò che non è «non in avanti» è trattato come rifiuto definitivo; il testo di git passa dal filtro dei messaggi di chat, che copre ogni parola lunga con lettere e cifre (nomi di rami, impronte dei commit).
2. IPOTESI (letto, da provare) · `scorta.py` `file_pericolosi`: conta come «chiave» il valore di ogni variabile col nome che contiene KEY o TOKEN, lunga 20 o più. Qui ne esistono di non segrete (`GIT_CONFIG_KEY_0..2`: nomi di opzioni di git; `CLAUDE_SESSION_INGRESS_TOKEN_FILE`: un percorso). Un file che le nomina verrebbe fermato al commit e lasciato fuori dalla scorta.
3. IPOTESI (letto) · `avvio-check.py` `manca_ramo`: comincia con «ATTENZIONE», che per regola vuol dire «mi fermo e avviso Mario», ma poi dice alla chat di scegliere lei il ramo.

### Diario dell'esecuzione
- 23/12 16:18 · Giro completo sul commit delle quattordici: 113 prove, 113 verdi (611 s). Kit trattenuto. Aperto questo lavoro.
- 23/12 16:20 · Kit trattenuto e su GitHub (6bba1fc; `uscita-kit.py pronto` = «NON ESCE»). Lanciati 2 aiutanti `analista` Opus, impegno alto: «dal vero» (F1c) e «arrivo al 123» (F1d); lavorano solo in scratchpad/c24-vero e c24-arrivo, rapporti in archivio/C24/rapporti/ (li salvo io). Letti da me: scorta, guardia, kit-aggiorna, avvio-check (difetti 1-3 qui sopra).

PUNTO ESATTO (23/12 16:20): PROSSIMO PASSO: F1a, senza aspettare gli aiutanti: prova rossa sul falso allarme (due invii insieme → «cannot lock ref»; errore 5xx; nome del ramo coperto), poi correzione dalla radice in `.claude/hooks/scorta.py` (`spingi`: un invio per volta e un secondo tentativo; allarme solo se la scorta NON è su GitHub da 15 minuti o se il rifiuto è definitivo: file grande, chiave, permesso; testo di git pulito solo dalle credenziali negli indirizzi, non dal filtro dei messaggi). Poi F1b (restano da leggere: da-solo, titolo-giallo, ponte-riassunto, promesse, fermo-fable, piano, foto-check, aperte, soglia-riassunto, nota-turno, cancello-fatto, domande-chiare, titolo-forma, numero-scheda, richieste) e il difetto 2 (variabili non segrete). Quando tornano i rapporti (archivio/C24/rapporti/01 e 02): commit dei file, giudizio mio su ogni riga, correzioni. Il kit esce solo a F1 chiuso (comandi in «Già deciso» e nel diario C21). Poi F4, F2, F3.
