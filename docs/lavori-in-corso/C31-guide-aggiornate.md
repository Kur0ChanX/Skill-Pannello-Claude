# C31 · Le regole del kit sempre confrontate con le guide aggiornate di Claude

**Mario 27/12 19:49 (parole intere):** «Cerca sempre le regole aggionate per migliorare il modo di lavorare su Claude»

**Mario 27/12 19:53 (parole intere):** «se le sessioni fanno qualche compito di claude ecc fagli cercare in moto accurato le nuove funzioni o aggiornamenti o metodi di claude appena usciti»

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

## Diario
- 27/12 19:53 · LETTE OGGI, scaricate con curl in <scratchpad>/guide-27-12 (code.claude.com/docs/en/<pagina>.md e platform.claude.com si scaricano senza limiti: niente Context7): best-practices intera, prompting-claude-opus-5-6 intera, pezzi di memory, hooks, skills, context-window, model-config; registro delle novità dalla 2.1.347 alla 2.1.358 (24/12/2026; la volta prima ero arrivata alla 2.1.346, 14/12). Primi confronti: onFailure=block sulla guardia c'è già; REGOLE+CLAUDE 105 righe (la guida dice sotto 200); la skill domande è lunga 42.752 caratteri e dopo un riassunto se ne riattaccano solo i primi 5.000 token; 59 hook accesi, 15 a ogni fine turno (la guida: «se hai hook per cose che sono solo preferenze, toglili»: è la C25-b, ferma finché Mario scrive «riprendi»); le frasi pronte della pagina per il modello NON vanno copiate nel kit (lo dice la pagina stessa: valgono per chi usa l'API).
- 27/12 19:56 · FATTO in w-due (non ancora nel kit, serve il sì di Mario): tools/novita-claude.py con la sua prova (26 controlli; prima rossa, poi verde; la prova dal vero ha trovato due difetti che quella finta non vedeva: testo delle guide vuoto, «stop» che prendeva «stopped»). Tre fonti ufficiali gratis e senza chiave, tutte fra gli indirizzi permessi in partenza nel cloud: claude.com/changelog/rss.xml (tutte le novità, con data), changelog di Claude Code, ricerca nelle guide (code.claude.com/docs/.well-known/search). Meno di un secondo, meno di 5.000 caratteri. Regola in tre posti: ricerca-aggiornata «Lavori su Claude» (4 passi), nuova-regola §0 punto 4, REGOLE ultima riga. NIENTE hook nuovo: la guida dice di togliere quelli sulle preferenze, si parte dal gradino più basso.
