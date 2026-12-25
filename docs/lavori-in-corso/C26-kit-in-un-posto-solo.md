# C26 · Il kit in un posto solo, letto da tutti (niente installazioni nei progetti)

📋 Mario 25/12/2026 23:16, parole intere: «Poi metti in coda che ti chiedo una cosa difficile da fare. Ho il problema che ogni volta che esce un aggiornamento poi lo devo installare in tutti i progetti. Non c'è un contenitore dove tutti leggono da quel contenitore e non c'è bisogno che installano nulla. Se si installa il kit tutti lo prendono in automatico senza bisogno di installare, perché consuma doppiamente token, perché creare il kit e poi tutti lo devono installare, che quindi se escono più kit tutti devono installare i nuovi aggiornamenti prima di lavorare, e poi il tempo che si perde anche.»

## Cosa vuole vedere
Esce un kit → tutte le chat di tutti i progetti e dei due account lo usano da subito, senza un commit nel progetto, senza domande e senza token.

## Cosa si sa già (da ricontrollare: è del 18/12, le guide cambiano)
- Oggi: una copia del kit dentro ogni progetto, aggiornata da `kit-aggiorna.py` (al massimo ogni 2 ore, prove del kit lanciate in ogni progetto, un commit, a volte `DA-UNIRE.txt` col sì di Mario).
- `archivio/C17/rapporti/10-come-fanno-i-professionisti.md`: plugin dichiarato nel repo non aggiunto nelle sessioni cloud; plugin dell'account sì; script d'avvio con una memoria fino a circa 2 giorni; hook e skill in `~/.claude` scritti dallo script: «non risulta», mai provato.
- C10 (`docs/lavori-in-corso/C10-fusione-a-tappe.md`): kit a forma di plugin, sentinella e canarini già progettati; C17 scelse la copia in ogni progetto. Questa richiesta riapre quella scelta.

## Guide ufficiali lette il 25/12/2026 (punto 1, a metà)
- **Plugin dell'account** (`code.claude.com/docs/en/plugins/loading.md`, «Synced plugins»): un plugin acceso su claude.ai/customize/plugins si carica come `<nome>@synced` nelle sessioni cloud e «downloads when you start a session or Claude starts a thread in your project». Un negozio nostro si aggiunge con un indirizzo GitHub (`claude.com/docs/plugins/overview.md`, «Add marketplace»). Vale per ogni progetto dell'account; i due account vanno accesi tutti e due.
- **Script d'avvio** (`cloud-environments.md`): gira prima della chat, può scrivere `~/.claude/CLAUDE.md`, ma si salta quando c'è la foto dell'ambiente, che scade «after roughly two days»: da solo terrebbe un kit vecchio.
- **Hook del progetto**: non partono nei fili dei Projects né con più repo nella stessa chat. Il plugin dell'account sì, per i fili (sopra).
- **Impostazioni gestite dal server**: solo piani Team ed Enterprise.
- NON RISULTA, da provare: i controlli (hook) di un plugin sincronizzato partono in una chat cloud? Si aggiorna da solo quando cambia il negozio, o serve un tocco su «Update»? Regole sempre attive: un `CLAUDE.md` nel plugin non si carica, servono dal controllo d'avvio.

## Strade da provare (ipotesi, nessuna provata)
1. **Guscio sottile**: nel progetto resta un solo programmino, uguale per sempre. All'avvio scarica il kit dal progetto pubblico in una cartella del contenitore e da lì partono controlli, guide e regole. Nel progetto restano solo le regole sue.
2. **Script d'avvio dell'ambiente**: mette il kit in `~/.claude` prima della chat. Niente nei progetti, ma la memoria dell'ambiente può tenere un kit vecchio.
3. **Plugin dell'account**: lo carica Claude in ogni chat.
4. **Le due insieme (la mia preferita, ipotesi)**: plugin dell'account che è solo il guscio e non cambia mai; all'avvio prende il kit del giorno dal progetto pubblico. Un tocco di Mario per account, una volta sola.

## Rischi da chiudere prima di scegliere
- Un kit rotto rompe tutti i progetti insieme: canale «prova» (qui) e canale «stabile», ritorno alla copia di prima da solo.
- Senza rete all'avvio: serve l'ultima copia buona dentro il progetto o l'ambiente.
- La guardia dei comandi pericolosi deve essere accesa dal primo secondo, anche se lo scarico fallisce.
- `permissions.deny` e regole con `@` si leggono all'avvio: forse non accettano una cartella scaricata dopo.
- Le chat già aperte: quando passano al kit nuovo.
- Differenze per progetto (`progetto.json`, `zone-codice.txt`): restano nel progetto.

## Coda
- [x] 1 · Guide ufficiali di oggi (hook, plugin nel cloud, script d'avvio, impostazioni utente) con la data.
- [x] 2 (224-237 s a progetto; token non misurati) · Misura di quanto costa oggi un aggiornamento in un progetto: minuti, token, commit, domande.
- [x] 3 (in locale, kit finti) · Prova di ogni strada in una copia, con un progetto finto: kit nuovo, kit rotto, senza rete, due chat insieme.
- [x] 4 · Confronto a Mario: B498 = 1. Parole intere, 25/12 23:29: «sì, metti il kit nello script d'avvio se è la miglior cosa possibile».
- **DECISO**: guscio nello script d'avvio dell'ambiente, in `~/.claude`; «se è la miglior cosa possibile» = se la prova dal vivo (tappa 2) lo smentisce, non si va avanti e si torna a Mario con le altre strade.
- [ ] 5 · Tappa 1, in casa (in una copia): guscio vero con le sue prove (kit rotto, senza rete, fonte muta con pausa, guardia minima, guscio rotto), pubblicazione con un file unico e canali «prova» e «stabile», testo da incollare. Entra solo col file del sì.
- [ ] 6 · Tappa 2: Mario crea un ambiente «Prova kit» e incolla il testo (passi a mano, skill `domande`); la chat nuova controlla da sola.
- [ ] 7 · Tappa 3: un progetto canarino per qualche giorno, copie vecchie zitte ma presenti.
- [ ] 8 · Tappa 4: ultimo kit normale a tutti e testo negli altri ambienti dei due account. Tappa 5: via le copie, più avanti.

## Diario
- 25/12 23:19 · AIUTANTE Opus partito il 25/12 (Mario 23:19 «Aggiungi agente opus 5.6 per aiutarti in quello che vuoi»): punti 1, 2 e 3 della coda in una copia, rapporto scratchpad/c26-rapporto.md. PROSSIMO PASSO: leggere il rapporto, controllare le prove, poi il confronto a Mario (punto 4).
- 25/12 23:28 · RAPPORTO DELL'AIUTANTE: `archivio/C26/rapporti/01-kit-in-un-posto-solo.md` (letto da me; ricontrollato: in ~/.claude/settings.json di questa chat c'è dal 18/12 un controllo messo fuori dal progetto). Strada consigliata: guscio nello script d'avvio dell'ambiente, col guscio nel progetto come rete; il plugin dell'account resta per i fili dei Projects. Da non dimenticare quando si costruisce: guscio rotto = Bash fermo ovunque; puntatore vecchio fino a 5 minuti; regole in due pezzi (tetto 10.000 caratteri); 24 `tools/…` citati nelle guide; canali prova e stabile; mai codeload. Niente file del kit cambiato. PROSSIMO PASSO: la scelta di Mario sulla B498; intanto niente codice.
- 25/12 23:30 · SCELTA DI MARIO: B498 = 1, script d'avvio dell'ambiente (parole intere in «Coda» punto 4). PROSSIMO PASSO: finito il Kit 134 (C24), il punto 5 della coda: guscio vero in una copia, partendo dalle prove in archivio/C26/guscio-di-prova/ e dal rapporto archivio/C26/rapporti/01-kit-in-un-posto-solo.md.
- 25/12 23:33 · MARIO 25/12 23:32, parole intere: «continua da solo e costruisci il programmino del kit» (modo «da solo» fino alle 11:32). DISEGNO MIO, più semplice di quello dell'aiutante: il guscio NON fa da centralino per i ~60 controlli. All'avvio e a ogni messaggio guarda il puntatore, scarica il kit in `~/.kit-ynoy/<impronta>/`, lo prova, sposta il collegamento `~/.kit-ynoy/corrente` e, solo se la tabella è cambiata, riscrive `~/.claude/settings.json` coi controlli VERI del kit (percorsi `$CLAUDE_PROJECT_DIR/.claude/hooks/` cambiati in `~/.kit-ynoy/corrente/.claude/hooks/`). PERCHÉ: nessun tempo in più a ogni evento; `async`, tempi, `onFailure`, matcher restano quelli veri; niente unione delle uscite (il tetto è 10.000 caratteri per controllo); guscio rotto = restano i controlli dell'ultimo kit, Bash non si ferma. DA PROVARE: impostazioni utente rilette a chat aperta anche per gli hook (per i divieti: provato dall'aiutante). Le guide copiate in `~/.claude/skills` con `tools/x` cambiato nel percorso del kit, se il file sta nel kit. REGOLE in `~/.claude/CLAUDE.md` (si legge all'avvio; a chat aperta vale dal riassunto o dalla chat dopo). PROSSIMO PASSO: prova della rilettura, poi `casa/guscio/guscio.py` + `tools/test-guscio.py` in una copia (scratchpad/guscio-vero).
- 25/12 23:34 · DISEGNO FINALE (25/12 sera), tre pezzi: (1) `guscio.py`, l'unico incollato nell'ambiente, piccolo e stabile: puntatore, impronta, spacchetta, prova lampo, scambio del collegamento, pausa dopo un guasto, ritorno al kit di prima; (2) `attiva.py`, DENTRO il kit: scrive in `~/.claude` controlli, divieti, guide, aiutanti e regole (così la logica si aggiorna senza rincollare); (3) `impacchetta.py`, in casa: fa `kit.tgz` e puntatore con i percorsi già girati. NIENTE DOPPIONI: il controllo dell'utente si fa da parte se il progetto ha la sua copia e non ha il segnale `.claude/kit-unico`; la copia del progetto (ultimo kit normale) tace se c'è `~/.kit-ynoy/corrente`: così incollare il testo in un ambiente non cambia niente nei progetti non ancora pronti. Bash: `CLAUDE_ENV_FILE` per dare agli strumenti il progetto. Copia di lavoro: scratchpad/guscio-vero, salvata in archivio/C26/guscio/.
- 25/12 23:39 · SCRITTI E PROVATI A PEZZI (copia, 25/12 sera): `guscio.py`, `attiva.py`, `impacchetta.py` in `archivio/C26/guscio/`. SCELTA NUOVA: niente percorsi cambiati nelle guide: nel progetto «pronto» (segnale `.claude/kit-unico.json`) i 99 file del kit sono COLLEGAMENTI al kit unico, nascosti a git. PROVATO: chat aperta prende i controlli nuovi da sola (modello finto); installazione dal testo incollabile; progetto finto senza copie: git pulito, avvio 0,05 s. MANCA: chat intera col modello finto (guida, regole, guardia), kit rotto, senza rete, ritorno indietro, due avvii insieme, `tools/test-guscio.py`; `installa-kit.py` e `scarica-kit.py` devono fermarsi nei progetti pronti; i file usati dai lavori notturni su GitHub restano veri (`pulisci-scorte.py`, `archivio-messaggi.py`); PC di casa e Windows da pensare.
