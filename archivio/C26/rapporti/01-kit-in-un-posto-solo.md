# C26 · Kit in un posto solo: rapporto dell'aiutante (25/12/2026 sera, CLI 2.1.358)

## Risposta in 3 righe
1. Si può fare: un «guscio» (un programmino che non cambia quasi mai) scarica il kit del giorno e ne lancia controlli, guide e regole. Un kit nuovo vale dal messaggio dopo, anche a chat aperta, senza commit. Provato in locale con un modello finto.
2. Il guscio conviene metterlo nello **script d'avvio dell'ambiente** (dentro `~/.claude`), non nel plugin dell'account: che gli hook messi lì partano nel cloud è PROVATO in questa chat vera; per gli hook di un plugin dell'account nel cloud la prova manca.
3. Non è gratis: un ultimo commit per progetto, un tocco per ogni ambiente, e nel kit vanno corretti i percorsi `tools/…` delle guide. Manca una prova dal vivo nel cloud con il guscio vero.

## Le strade
| Strada | Cosa vede il proprietario | Prova | Cosa si rompe | Passi suoi |
|---|---|---|---|---|
| 1. Guscio nel progetto | un ultimo commit per progetto, poi basta | meccanismo PROVATO in locale; gli hook del progetto nel cloud girano già oggi | spento con più repo nella chat e nei fili dei Projects (LETTO settings.md:355-357) | nessuno, o un sì |
| 2. Guscio nello script d'avvio | niente nei progetti | hook utente nel cloud PROVATI dal vivo; guscio in `~/.claude/settings.json` PROVATO in locale | la guida non lo promette (cloud-environments.md:677, settings.md:358); un ambiente senza script resta scoperto | uno per ambiente |
| 3. Kit intero come plugin dell'account | aggiornamento «da solo» | qui `sessioni@synced` è rimasto alla 0.7.1 (vedi sotto) | ritardo ignoto; chat aperte ferme al vecchio; niente divieti | per account: negozio, plugin, «Sync automatically» |
| 4. Guscio come plugin dell'account | due tocchi in tutto | guscio con `--plugin-dir` PROVATO in locale; `@synced` nel cloud NON provato | come 2, più il dubbio sugli hook | per account: negozio e plugin |

**La 4 non è caduta: è seconda.** Ha un vantaggio: la guida dice che i plugin dell'account arrivano nei fili dei Projects (LETTO claude-projects.md:471). Si tiene per lì, se la prova dal vivo riesce.

## Strada consigliata: 2, con la 1 come rete
- **Guscio** (nello script d'avvio, copiato in `~/.claude/guscio/`): scarico, controllo dell'impronta, prova lampo, scambio in un colpo, lancio degli hook del kit; guardia minima sua, sempre accesa; hook e `permissions.deny` in `~/.claude/settings.json`. Lo script scarica già una prima copia, così c'è una riserva anche senza rete.
- **Kit scaricato** (`~/.kit-ynoy/corrente/`): `.claude/hooks`, `tools`, skill (copiate in `~/.claude/skills`), agenti, REGOLE.md, tabella degli hook.
- **Nel progetto**: CLAUDE.md suo, `docs/` suoi, `.github/`, `.gitattributes`, `.mcp.json`, `riassunto.json`, `ramo-di-lavoro.txt`. All'inizio anche le copie vecchie, che tacciono se il kit unico c'è (PROVATO in locale).
- **Regole**: REGOLE.md è 15.832 byte, il tetto per un hook è 10.000 caratteri. Due hook da un pezzo ciascuno: arrivano interi (PROVATO con 2 × 9.000; uno da 15.800 viene tagliato). Se il CLAUDE.md del progetto importa ancora la copia vecchia, le regole arrivano doppie: va tolto l'import.

## Cosa si rompe, e la difesa
| Caso | Esito | Stato |
|---|---|---|
| Kit con errore di sintassi | resta il kit di prima, avviso in chat, non riprova | PROVATO |
| Kit che parte ma ragiona male | la prova lampo non lo vede: serve canale «prova» (casa) e «stabile» (gli altri) | IPOTESI |
| Fonte irraggiungibile | ultima copia buona; se non c'è mai stata, riserva del guscio con la sua guardia | PROVATO |
| Fonte muta | +5 s all'avvio e +2 s a messaggio: serve una pausa dopo un guasto | PROVATO (la pausa è da fare) |
| Guscio rotto | Bash si ferma tutto (`onFailure: block`): sicuro, ma blocca ogni progetto | PROVATO |
| Primi secondi | nel giro provato il guscio d'avvio finisce prima della prima richiesta al modello; la guardia minima è già nel guscio | PROVATO in locale |
| Chat aperta che ha già il guscio | kit nuovo dal messaggio dopo: hook, guardia, Stop, skill (0,11 s) | PROVATO |
| Chat nate prima del guscio | non lo ricevono finché la macchina non è rifatta (LETTO cloud-environments.md, «Environment caching»); può metterlo un hook del progetto, vale nella stessa chat | seconda parte PROVATA |
| Due avvii insieme, stessa HOME | nessun guasto (un giro solo) | PROVATO |
| Chi può scrivere nel repo pubblico comanda tutti i progetti | l'impronta sta nello stesso repo, non protegge: valutare una firma | IPOTESI |

**Attenzioni per chi lo costruisce**
- «Da subito» = entro circa 5 minuti: il puntatore su raw ha `Cache-Control: max-age=300` (misurato).
- Non usare `codeload.github.com`: qui ha risposto, ma la guida dice 403 se il repo non è collegato alla chat, anche se pubblico (cloud-environments.md:424). Usare `raw.githubusercontent.com` (riga 427).
- Costo per evento: hook da solo 25-31 ms; col guscio di prova 118 ms, 76 con gli import spostati. Da stringere: gli eventi sono tanti.
- Il guscio di prova unisce solo nega, blocca e testo aggiunto. Hook `async`, tetti di tempo e altri campi non sono coperti.
- Gli hook di oggi trovano i vicini da `__file__` e il progetto da `CLAUDE_PROJECT_DIR`. `guardia.py` del Kit 132 lanciata da fuori nega bene; `avvio-check` e `kit-check` partono. Gli altri 40 non li ho provati così.
- Skill e regole citano 24 programmi `tools/…` (36 volte) col percorso del progetto: tolte le copie, si rompono.
- A parità di nome la skill in `~/.claude/skills` vince su quella del progetto (PROVATO; skills.md, tabella «Same name in»).

## Quanto costa oggi un aggiornamento
Per progetto, dal diario C17: 224 s (riga 957, progetto finto) e 237 s con 72 file e un sì (riga 913). L'ultimo pubblicato è il 132; il 22/12 era il 111. Token per progetto: non misurati.

## Tappe, tutte tornabili indietro
1. **Casa**: guscio vero con le sue prove; la pubblicazione aggiunge un file unico `kit.tgz` e i due canali. Indietro: nessun progetto lo usa ancora.
2. **Prova dal vivo** in un ambiente nuovo, solo per la prova. Indietro: si toglie l'ambiente.
3. **Un progetto canarino**, qualche giorno: copie vecchie presenti ma zitte. Indietro: si tolgono le righe dallo script; nelle chat già nate serve anche togliere `~/.kit-ynoy/corrente`.
4. **Ultimo kit normale** a tutti: le copie tacciono se c'è il kit unico, i percorsi `tools/` puntano al kit unico quando c'è. Poi lo script negli altri ambienti dei due account. Indietro: come 3, le copie si risvegliano.
5. **Più avanti**: via le copie con un commit per progetto, quando le chat vecchie sono chiuse. Guardia e divieti del progetto restano (decisione 6 di C10). Indietro: `git revert`.

## Da provare dal vivo (un tocco del proprietario)
1. Lui crea un ambiente «Prova kit» e incolla lo script che gli prepara la chat (guscio, `settings.json`, prima copia).
2. Apre una chat nuova in quell'ambiente su un progetto e scrive «ciao».
3. La chat controlla: registro del guscio, un comando innocuo che la guardia di prova deve negare, una skill del kit in elenco.
4. Si pubblica un kit di prova; dopo 5 minuti lui scrive «ciao» nella stessa chat: deve comparire il numero nuovo.
5. Ripete il punto 2 in un filo di un Project e in una chat con due repo.
6. Solo se il filo del Project fallisce: guscio come plugin su claude.ai/customize/plugins (Add marketplace, Add) e di nuovo il punto 5.
7. Ripete il punto 2 nell'altro account.

## Prove fatte (file in /tmp/claude-0/s/221577547265/scratchpad/c26/)
- **Dal vivo**: `spia.py` guarda le aperture di file. Al comando Bash dopo, 22:24:15 UTC, si è aperto `~/.claude/guardia-sempre.sh`, chiamato dall'hook PreToolUse di `~/.claude/settings.json`. Entrambi sono del 18/12 12:40, nascita del contenitore; che li scriva lo script d'avvio lo dice `kit-check.py:220-223`, lo script di questo ambiente non l'ho visto.
- **Dal vivo**: `claude plugin list` dà `sessioni@synced` 0.7.1 «loaded». È una mod, non un hook a comando. In questo repo la 0.8.0 è del 3/12 e la 0.11.0 del 9/12; la copia è stata scaricata il 18/12. Dubbio: il suo negozio si chiama `strumenti-claude`, forse un altro repo, e non so se «Sync automatically» era acceso.
- **LETTO** (claude.com/docs/plugins/overview.md:145): gli aggiornamenti arrivano da soli dopo la sincronizzazione; «Sync automatically» si può accendere per un negozio di github.com. Dopo quanto: non scritto.
- **Locale**: `guscio/` (plugin), `finto/modello.py` (modello finto, zero token), `vai.sh`, `aperta.py` (chat aperta), kit finti 1, 2 e 3 (rotto). Richieste salvate in `richieste/`.
- **Rete**: puntatore 0,05-0,09 s; archivio da 1,04 MB 0,08-0,28 s (codeload); 181 file sciolti da raw 0,7-1,6 s; apertura 0,03 s. Il guscio ha usato solo kit finti da locale: il kit vero attraverso il guscio non l'ho provato.
- **Avvio** in locale: 0,36-0,40 s senza guscio, 0,72-1,20 s col guscio (3 giri; un hook Stop finto aggiunge una richiesta in più).
- **Divieti**: una riga `deny` scritta in `~/.claude/settings.json` da un hook d'avvio ha fermato il comando nella stessa chat.

## Non provato, o andato storto
- CLAUDE.md utente: Claude Code non carica i CLAUDE.md dentro una scratchpad (visto nel debug), quindi qui non si misura.
- Plugin copiato a mano in `plugins/synced` con HOME finta: non parte. La guida chiede l'accesso con l'account: non dice niente sul cloud.
- Fili dei Projects, chat con due repo, altro account: solo dal vivo. Quanti ambienti ci sono: non lo so.
- Un comando che elencava le variabili d'ambiente è stato negato dalla guardia: tolto, non serviva.
