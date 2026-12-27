# C31 · Le regole del kit sempre confrontate con le guide aggiornate di Claude

**Mario 27/12 19:49 (parole intere):** «Cerca sempre le regole aggionate per migliorare il modo di lavorare su Claude»

**Mario 27/12 19:53 (parole intere):** «se le sessioni fanno qualche compito di claude ecc fagli cercare in moto accurato le nuove funzioni o aggiornamenti o metodi di claude appena usciti»

**Mario 27/12 20:23 (parole intere; la prima frase è la mia, che lui riporta):** «Ogni sessione, prima di un lavoro su Claude, cerca novità e guide ufficiali di quel giorno con un comando solo. È la tua richiesta di stasera. Cosa ne pensi di questa regola? Valutala. Lo si può migliorare, ottimizzare, modificare.»

## Come l'ho capito
Le regole del kit nascono dai nostri errori e da quello che ricordo. Lui vuole che siano sempre confrontate con ciò che dicono oggi le guide di Claude: prima di cambiare una regola, e a scadenza fissa.

Col messaggio delle 19:53: vale per TUTTE le sessioni di tutti i progetti, quindi va nel kit. Quando una chat fa un lavoro che riguarda Claude (hook, skill, regole, impostazioni, pagine, plugin, API), prima cerca con cura cosa è uscito di nuovo: funzioni, aggiornamenti, metodi.

## Cosa c'era già (cerca-regola, 27/12 19:50)
- `REGOLE.md` riga 86 e skill `ricerca-aggiornata`: manuali, versioni e prezzi mai a memoria. Parla di prodotti e servizi, non delle regole del kit.
- Skill `nuova-regola`: controllo dei conflitti fra le NOSTRE regole, niente sulle guide ufficiali. È un buco vero.
- C25-f: ogni lunedì la pagella dei consumi. È il posto giusto anche per questo, senza una riga in più.

## Piano
1. Leggere OGGI le guide ufficiali (code.claude.com/docs: best practices, memoria, skill, hook, contesto; registro delle novità di Claude Code; guida ai comandi per i modelli nuovi), con la data. Context7 ha finito il limite: si usa `web_fetch` di Parallel Search e WebSearch.
2. Tabella: cosa dice la guida · cosa fa il kit · uguale, diverso, manca · cosa conviene.
3. Regola: un passo in `nuova-regola` (prima di scrivere una regola si guarda la guida di oggi; se dice altro lo dico a Mario) e una riga nella pagella del lunedì (novità di Claude Code dall'ultima volta). È un cambio di skill: serve il sì di Mario, nella B513 o nella domanda dopo.

## Confronto del 27/12/2026 (guide ufficiali lette oggi ↔ kit misurato oggi)
| # | La guida di oggi | Il kit | Cosa conviene |
|---|---|---|---|
| 1 | Una regola senza eccezioni va in un programma, non a parole più forti | già così: guardia e controlli | niente |
| 2 | «Se hai hook per cose che sono solo preferenze, toglili e lascia decidere Claude» | 59 hook accesi, 15 a ogni fine turno | è la C25-b, ferma dal 25/12 finché Mario scrive «riprendi»: la guida le dà ragione, riproporla |
| 3 | Skill corte e cose importanti in cima: dopo un riassunto tornano solo i primi 5.000 token | `domande` 42.752 caratteri, le altre sotto 18.000 | dividerla: la parte di ogni giorno corta, i casi rari in un file letto solo se serve (dentro C25-b) |
| 4 | Parole gridate (maiuscole, IMPORTANTE) fanno esagerare i modelli di oggi | 4 in REGOLE, 20 in `domande` | toglierle quando si divide `domande` |
| 5 | CLAUDE.md sotto 200 righe | 105 righe con REGOLE | niente |
| 6 | Il riassunto automatico di serie ora scatta verso 367.000 token | il nostro a circa 300.000 | resta il nostro: scatta prima, costa meno |
| 7 | Una chat nuova per ogni lavoro diverso costa meno | la chat resta sempre la stessa (🔒 Mario) | resta; detto a Mario che la guida dice il contrario |
| 8 | Il modello di oggi si ferma per prudenza più del necessario; le frasi pronte valgono solo per chi usa l'API | è successo qui il 27/12 | la C30 toglie una causa; frasi pronte non copiate |
| 9 | Sulla grafica fa il minimo, se non si chiede di più | nessuna riga nel kit | una riga in `nuova-funzione` al prossimo lavoro grafico, con la prova prima e dopo |
| 10 | Progetti di Claude: dal 22/12 si scrivono fra loro | scartati il 15/12 perché lì gli hook del progetto non girano | riletto oggi: non girano ancora, restano scartati |
| 11 | `with-network-secrets` negli script d'avvio (2.1.353) | kit privato fermo al passo 9 (C17-e) | può scaricare il kit privato senza chiavi in chat: da provare lì |
| 12 | Dal 16/02/2027 la modalità automatica vuole Claude Code 2.1.345 e Claude Desktop 19.9903.1 o più nuovi | cloud 2.1.358, niente nel kit la spegne | il PC di casa di Mario va aggiornato prima |

Fonti: code.claude.com/docs/en/ best-practices, memory, hooks, skills, context-window, model-config, claude-projects, cloud-environments, changelog; platform.claude.com «Prompting Claude Opus 5.6»; claude.com/changelog.

## Diario
- 27/12 19:53 · LETTE OGGI, scaricate con curl in <scratchpad>/guide-27-12 (code.claude.com/docs/en/<pagina>.md e platform.claude.com si scaricano senza limiti: niente Context7): best-practices intera, prompting-claude-opus-5-6 intera, pezzi di memory, hooks, skills, context-window, model-config; registro delle novità dalla 2.1.347 alla 2.1.358 (24/12/2026; la volta prima ero arrivata alla 2.1.346, 14/12). Primi confronti: onFailure=block sulla guardia c'è già; REGOLE+CLAUDE 105 righe (la guida dice sotto 200); la skill domande è lunga 42.752 caratteri e dopo un riassunto se ne riattaccano solo i primi 5.000 token; 59 hook accesi, 15 a ogni fine turno (la guida: «se hai hook per cose che sono solo preferenze, toglili»: è la C25-b, ferma finché Mario scrive «riprendi»); le frasi pronte della pagina per il modello NON vanno copiate nel kit (lo dice la pagina stessa: valgono per chi usa l'API).
- 27/12 19:56 · FATTO in w-due (non ancora nel kit, serve il sì di Mario): tools/novita-claude.py con la sua prova (26 controlli; prima rossa, poi verde; la prova dal vero ha trovato due difetti che quella finta non vedeva: testo delle guide vuoto, «stop» che prendeva «stopped»). Tre fonti ufficiali gratis e senza chiave, tutte fra gli indirizzi permessi in partenza nel cloud: claude.com/changelog/rss.xml (tutte le novità, con data), changelog di Claude Code, ricerca nelle guide (code.claude.com/docs/.well-known/search). Meno di un secondo, meno di 5.000 caratteri. Regola in tre posti: ricerca-aggiornata «Lavori su Claude» (4 passi), nuova-regola §0 punto 4, REGOLE ultima riga. NIENTE hook nuovo: la guida dice di togliere quelli sulle preferenze, si parte dal gradino più basso.
- 27/12 19:59 · DECISIONI (20:01). (1) Pacchetto unico C30+C31: archivio/C31/2-guide-e-fermate.patch, 18 file, si applica al ramo di oggi (prende il posto di archivio/C30/1-fermate.patch; giro completo 118 su 118 fatto sulla sola C30 alle 19:52, per la parte C31 provate le 15 prove toccate). (2) Le 13 prove verdi più copia-pubblico (rossa finché claude.com e code.claude.com non erano in casa/host-permessi.txt) e kit-pulito; pagina-kit è rossa solo in w-due: all'uscita docs/pagina-kit.json › regole_viste = 98332272da, poi tools/pagina-kit.py. (3) Niente hook nuovo: la guida ufficiale dice di togliere quelli sulle preferenze. (4) A Mario nel finale: i punti 2, 3, 7, 10, 12 della tabella; il PC di casa da aggiornare prima del 16/02/2027 (Claude Desktop 19.9903.1 o più nuovo); la guida dà ragione al kit leggero (C25-b): se vuole, scrive «riprendi». (5) Lunedì 28/12 con la pagella: python3 -I tools/novita-claude.py senza parole (da scrivere nella C25-f). (6) with-network-secrets: nota per la C17-e.
- 27/12 20:11 · FATTO dalle 20:01 alle 20:13: scheda B513 nella pagina col testo nuovo (versione 3); pagina «Il kit» aggiornata (1798398061-d416, voce «Cerca le novità di Claude»); scadenza del 16/02/2027 riletta sulla pagina ufficiale (claude.com/changelog/auto-mode-changes-february-16) e messa in Da fare come C31-b; K29 scritta coi numeri; SPA letta (aspetta Mario, B70); B506 corretta: era un doppione della B487 di RVC. LEZIONE: grep con «.{300}» su file di una riga sola è lentissimo, si cerca con Python (scratchpad/trova.py).

PUNTO ESATTO (27/12 20:11): PROSSIMO PASSO: messaggio finale a Mario (bozza in <scratchpad>/bozza.md), poi si aspetta la B513. Con «513 1»: 1 · git apply archivio/C31/2-guide-e-fermate.patch; 2 · docs/pagina-kit.json › regole_viste = 98332272da; 3 · file del sì proposte/approvate/2026-12-27-C31-guide-e-fermate-si.md (riga 1 con l'ora dal titolo in .git/scorta-archivio.md, poi i 18 percorsi della patch); 4 · le prove toccate, 4 alla volta, poi il giro completo una volta; 5 · uscita-kit.py aggiungi, esci --urgente, commit, unione della mia scorta, pronto, push, esito --aspetta = Kit 141. Con «513 2»: resta tutto in proposte/in-attesa fino alla prossima uscita. Poi la domanda K29.
