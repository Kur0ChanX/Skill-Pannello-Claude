# C24 · Fable: il lavoro difficile, dalla radice

## Piano «Fable: il difficile, dalla radice» (Fable, Casa del Kit r69, 23/12 16:25) · Stato: §1 in corso · Primo passo aperto: F1
Sigillo: (resta a Fable: niente sigillo)
🧠 Questo lavoro resta a Fable: i passi sono difetti senza causa provata e giudizi che nessuna prova scritta dà (skill `fable-opus`, 💎 d e b). Il lavoro da manovale va agli aiutanti Opus.

### Parole di Mario (intere, 23/12)
- 16:11 «Fai adesso il lavoro impegnativo con fable e ragionamenti difficili o correzzioni o rilevamento problematiche/conflitti e soluzioni intelligenti o migliorie che può fare solo fable»
- 16:12 «usa un agente in tuo aiuto non dare per scontato nulla e lavora Correzioni e migloorie dalla radice non pezze»
- 16:13 «vai avanti da solo»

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

### Difetti trovati (provato / ipotesi)
1. PROVATO dal vivo 16:13 · `scorta.py`: due invii della scorta partiti insieme → GitHub rifiuta il secondo («cannot lock ref») → allarme subito («da 0 minuti»), col consiglio sbagliato (file grande o chiave) e il nome del ramo coperto da «[segreto tolto dalla scorta]». L'invio dopo è riuscito e l'allarme è sparito da solo. Radice: l'allarme nasce dall'errore di UN invio, non dal fatto «la scorta non è su GitHub»; tutto ciò che non è «non in avanti» è trattato come rifiuto definitivo; il testo di git passa dal filtro dei messaggi di chat, che copre ogni parola lunga con lettere e cifre (nomi di rami, impronte dei commit).
2. IPOTESI (letto, da provare) · `scorta.py` `file_pericolosi`: conta come «chiave» il valore di ogni variabile col nome che contiene KEY o TOKEN, lunga 20 o più. Qui ne esistono di non segrete (`GIT_CONFIG_KEY_0..2`: nomi di opzioni di git; `CLAUDE_SESSION_INGRESS_TOKEN_FILE`: un percorso). Un file che le nomina verrebbe fermato al commit e lasciato fuori dalla scorta.
3. IPOTESI (letto) · `avvio-check.py` `manca_ramo`: comincia con «ATTENZIONE», che per regola vuol dire «mi fermo e avviso Mario», ma poi dice alla chat di scegliere lei il ramo.

### Diario dell'esecuzione
- 23/12 16:25 · Giro completo sul commit delle quattordici: 113 prove, 113 verdi (611 s). Kit trattenuto. Aperto questo lavoro.

PUNTO ESATTO (23/12 16:25): PROSSIMO PASSO: F1. Lanciare i 2 aiutanti (F1c, F1d), poi F1a (prova rossa sul falso allarme, correzione dalla radice) e finire F1b (restano da leggere: da-solo, titolo-giallo, ponte-riassunto, promesse, fermo-fable, piano, foto-check, aperte, soglia-riassunto, nota-turno, cancello-fatto, domande-chiare, titolo-forma, numero-scheda, richieste). Il kit esce solo a F1 chiuso: `python3 -I tools/uscita-kit.py esci --urgente "RVC fermo al Kit 123: il 124 lì si annullava"`, giro completo, merge della scorta principale, `pronto` = ESCE, push.
