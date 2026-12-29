# Guide giuste

Guide passo passo per Mario coi nomi esatti dei pulsanti, controllati sul sito (con la data); foto in `archivio/`. Guida sbagliata: si corregge qui, prima di rifarla si legge qui (skill `domande`).

## GitHub · regola che protegge i rami («ruleset») · controllata il 20/12/2026 (foto di Mario)
Fonte: guida ufficiale di GitHub (https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository e, stessa cartella, `available-rules-for-rulesets`). Da una chat non si può creare: la scrittura è rifiutata (403 del ponte verso GitHub); la crea il proprietario dal sito.
1. Pagina delle regole del repo: `https://github.com/<proprietario>/<repo>/settings/rules` (a mano: **Settings** → barra di sinistra, sotto «Code, planning, and automation», **Rulesets**).
2. **New ruleset** → **New branch ruleset**.
3. «Ruleset name»: il nome. Lo stato parte da **Disabled**: va messo **Active**.
4. «Bypass list»: vuota (la regola vale per tutti; nella foto «Bypass list is empty»: **Add bypass** non si tocca).
5. «Target branches» › «Branch targeting criteria» → **Add target** (a destra della scritta; la guida scrive «Add a target»). Si apre un menu con 4 voci (foto di Mario del 20/12, `archivio/C17/foto/mario-2026-12-20-2214-B355-regola-rami-add-target.jpg`): **Include default branch** (grigia se il ramo principale c'è già), **Include all branches**, poi sotto «Target by inclusion or exclusion pattern» **Include by pattern** e **Exclude by pattern**. Per un ramo col suo nome: **Include by pattern** → si apre una finestrella col campo «Branch naming pattern»: il nome intero del ramo → **Add Inclusion pattern** (nome dalla guida ufficiale del 20/12, non ancora visto in una foto) → il ramo compare come riga nuova sotto «Branch targeting criteria».
6. Sezione «Rules» (la guida la chiama «Branch protections»). Prima viene «Branch lifecycle» con «Restrict creations» e «Restrict updates»: da lasciare VUOTE («Restrict updates» fermerebbe ogni salvataggio sul ramo). Più sotto: **Restrict deletions** e **Block force pushes** sono già spuntate di serie.
7. **Create**: con lo stato «Active» vale subito.
Aggiungere un ramo a una regola che c'è (guida ufficiale «Managing rulesets for a repository», letta il 20/12/2026): pagina delle regole → il nome della regola → «Target branches» → **Add target** → **Include by pattern** e il resto del punto 5 (un percorso si scrive una volta sola: E55) → in fondo alla pagina **Save changes**. Quando cambia il ramo di lavoro va fatto subito: il 18/12 non è stato fatto e il ramo nuovo è rimasto senza protezione fino alla rilettura del 20/12.
Provata il 20/12/2026 da Mario dal telefono per il ramo `claude/kit-ramo-definitivo` (salvata alle 23:05, letta con `gh api`): il primo «Save changes» non era arrivato; col link diretto alla regola, `https://github.com/<proprietario>/<repo>/settings/rules/<id della regola>` (l'id lo dà `gh api repos/<proprietario>/<repo>/rulesets`), è andato. Nei passi dare sempre il link diretto e far controllare il nome del repo in alto.
**Solo PR su `main`** (guida ufficiale «Available rules for rulesets», letta il 24/12/2026, riletta uguale il 29/12; NON ancora provata da Mario, passi cominciati il 29/12): una regola NUOVA, mai dentro quella dei rami di lavoro (lì fermerebbe ogni salvataggio). Punti 1-4 qui sopra; al punto 5 **Add target** → **Include default branch**; in «Rules» spuntare **Require a pull request before merging**; sotto, le approvazioni («Required approvals») a **0**, sennò Mario da solo non può più unire niente; fra i modi di unione lasciare solo quello normale («Merge», via squash e rebase; il nome esatto della voce non è stato visto in una foto); **Create**.
Controllo da una chat (lettura, permessa): `gh api repos/<proprietario>/<repo>/rulesets` e `gh api repos/<proprietario>/<repo>/rules/branches/<ramo>`.
Provata il 13/12/2026: Mario l'ha creata dal telefono in 6 minuti con questi passi (foto in `archivio/C6/mario-2026-12-13-08*-github-regola*.jpg`); la lettura da una chat l'ha confermata.

## GitHub · dare all'app Claude un repo nuovo · dalla guida ufficiale letta il 22/12/2026, non ancora vista in una foto
Fonte: https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps
1. https://github.com/settings/installations → accanto a **Claude** → **Configure**.
2. «Repository access»: **All repositories** = già a posto. **Only select repositories** → menu **Select repositories** → il repo nuovo → **Save**.
   Tanti progetti (Mario 22/12/2026 «sono tantissimo i miei»): **All repositories** → **Save**. Vale anche per quelli creati dopo; in cambio non si può togliere l'app da uno solo.
3. **La lista deve tenere TUTTI i progetti, non solo quello nuovo**: chi non è in lista perde i salvataggi. Visto il 22/12/2026: ultimo push riuscito 08:41, Mario fa questi passi per `kit-ynoy` (08:44), dalle 08:49 push negato con 403 «Claude doesn't have GitHub access to …» su `Skill-Pannello-Claude` (la lettura va ancora: il repo è pubblico). Causa probabile, da confermare con la schermata. Prima e dopo il cambio: `git push --dry-run` da una chat.

## Claude Code · dove si legge lo script d'avvio di un ambiente · controllata il 15/12/2026
A cosa serve: leggere o cambiare lo script d'avvio (l'elenco di comandi che l'ambiente esegue quando si prepara).
- **Dal sito, nel browser** (guida ufficiale code.claude.com/docs/en/cloud-environments, copia del 14/12/2026; non provata da me, sta dietro l'accesso): apri la chat su claude.ai/code › menu **⋯** dopo il titolo › **Edit environment** › finestra «Edit cloud environment» › riga **Setup script**. Oppure, dalla schermata di una chat nuova, il selettore dell'ambiente sotto il riquadro del messaggio.
- **Dall'app del telefono quella voce non c'è** (foto di Mario del 15/12/2026 alle 23:07, Android: `archivio/C10/foto-mario/2026-12-15-menu-telefono-senza-edit-environment.jpg`): il menu **⋮** della chat ha solo «Dettagli sessione», «Attività in background», «Rimuovi dai fissati», «Rinomina», «Condividi», «Archivia», «Invia feedback».
- Sul telefono un link claude.ai/code si apre nell'app (guida code.claude.com/docs/en/mobile, copia del 14/12/2026): per il sito serve il browser, con l'indirizzo scritto a mano.
- Il 15/12 Mario ha poi trovato lo script e l'ha incollato in chat. Da dove l'ha aperto non lo so: chiederglielo prima di ridare questi passi a qualcuno al telefono.
- Lo script non riceve chiavi e gira solo quando l'ambiente rifà la sua fotografia (circa ogni 2 giorni, o quando cambia), non a ogni chat.

## Claude · caricare un plugin nell'account · controllata il 16/12/2026
- **Solo dal computer**: claude.ai/customize/plugins › **Add** › **Upload plugin** (nomi dalla guida ufficiale letta il 15/12/2026; pagina dietro l'accesso, non vista da me).
- **Dal telefono no** (foto di Mario del 16/12/2026 alle 07:27, non messa nel repo perché mostra il suo indirizzo di posta): l'app apre «Aggiungi connettore personalizzato», con il campo «URL del server» e il pulsante «Continua comunque». È la schermata dei connettori (servizi esterni), non dei plugin: lì non si incolla niente e si torna indietro. L'indirizzo di un file dà «codice HTTP 403».
