# Brief · Cosa porta davvero un plugin di Claude Code · fatti dalle guide ufficiali · 15/12/2026

Scopo: vogliamo spostare un insieme di regole automatiche (hook scritti in Python), skill, comandi e agenti da una cartella `.claude/` copiata in ogni repo a UN plugin, caricato in tutte le sessioni cloud (Claude Code sul web) di un account. Servono FATTI: la frase esatta della guida, l'indirizzo e la data di lettura. Niente giudizi e niente consigli.

Già noto, da non rifare. Leggi prima questi tre file: `archivio/C9/giro5/plugin-account.md`, `archivio/C9/giro5/fatti-piattaforma.md`, `archivio/C9/giro5/prova-kit-mod.md`. In breve: i plugin dell'account si caricano da claude.ai/customize/plugins (Add › Upload plugin, Add › Add marketplace) e arrivano nelle sessioni cloud; nei fili dei Projects gli hook di `.claude/settings.json` non girano; i segreti di rete partono dopo lo script di setup; un plugin messo in `<config>/skills/` fa scattare il suo hook SessionStart (provato qui).

## Domande
Per ognuna: risposta in 1-3 righe · frase esatta fra virgolette · URL · data di lettura. Se la guida non lo dice: «NON TROVATO». Mai dedurre.
1. Componenti. Cosa può contenere un plugin oggi (comandi, agenti, skill, hook, server MCP, impostazioni, stile d'uscita, riga di stato, altro)? Un plugin può portare regole `permissions.deny` o altre impostazioni? Quali chiavi?
2. Hook di un plugin. Si sommano a quelli del progetto e dell'utente? In che ordine girano? Un hook PreToolUse di un plugin può NEGARE un comando (uscita 2, `permissionDecision: deny`)? Girano anche dentro i sottoagenti? Quali variabili ha (`${CLAUDE_PLUGIN_ROOT}`; esiste una cartella dati del plugin che resta fra le sessioni)?
3. Doppioni. Lo stesso hook presente due volte (nel progetto e nel plugin): girano tutti e due? C'è una regola di unicità?
4. Istruzioni sempre caricate. Un plugin può aggiungere istruzioni equivalenti a CLAUDE.md? `additionalContext` di SessionStart: limiti di grandezza; dopo la compattazione SessionStart scatta di nuovo (`source: compact`)? CLAUDE.md può importare con `@percorso` un file fuori dal repo (es. sotto `~/.claude/`)? Serve un'approvazione?
5. Skill di un plugin. Il nome ha un prefisso (`plugin:skill`)? Dopo la compattazione le skill già caricate tornano intere o tagliate (c'è un tetto in token)?
6. Aggiornamento. Un negozio (marketplace) aggiunto all'account si aggiorna da solo («Sync automatically»)? Ogni quanto? Una sessione già aperta vede la versione nuova? Si può fissare una versione? Un negozio su un repo GitHub PRIVATO funziona nelle sessioni cloud, e con quale accesso?
7. Sessioni cloud. La guida dice se gli hook dei plugin dell'account girano nelle sessioni cloud? E quelli di un negozio dichiarato nel repo (`enabledPlugins`, `extraKnownMarketplaces` in `.claude/settings.json`)? Vale anche per le sessioni aperte da un'altra sessione o da un compito programmato?
8. Prove. `claude plugin validate`, `claude plugin test`, `claude plugin eval`: cosa controlla ognuno, in una riga, con la frase della guida.

## Fonti
Solo guide ufficiali: code.claude.com/docs, docs.claude.com, support.claude.com, claude.com. Prima Context7, se c'è la documentazione di Claude Code; poi le pagine. Indice utile: https://code.claude.com/docs/llms.txt. Nelle ricerche web non scrivere nomi di persone, aziende o progetti nostri.

## Tetto e uscita
- Tetto: 35 chiamate di strumenti. Alla trentesima scrivi il rapporto con quello che hai e segna «NON FINITO» sulle domande rimaste.
- Scrivi `archivio/C10/rapporti/01-plugin-cosa-porta.md`: titolo, data e ora (da `TZ=Europe/Rome date`), una sezione per domanda, in fondo «Dubbi» (cosa la guida non dice).
- Non toccare altri file. Niente git.
- A me rispondi in 3 righe: quante domande hanno una risposta certa, quali sono «NON TROVATO», il fatto più importante.
