# 28 · L7 · B «cerca fuori»: preferenze dell'account (lette il 20/12/2026)

Strumento: Parallel Search (Context7 non adatto: sono pagine di assistenza, non una libreria). Ricerche con parole generiche.
Nota: le pagine di Anthropic oggi chiamano il campo «Instructions» / «Instructions for Claude» (prima «profile preferences», poi «personal preferences»). È lo stesso campo.

## 1. Cosa sono e dove si mettono
- Impostazioni valide per tutto l'account, applicate a «all of your conversations with Claude». Passi: iniziali in basso a sinistra, «Settings», «Your Claude» (layout vecchio: «Account»), campo «Instructions».
  https://support.claude.com/en/articles/10185728-use-claude-s-personalization-features (letta 20/12/2026; la pagina dice «Updated this week»)
- Versione precedente della stessa pagina: «Profile Preferences», campo «What preferences should Claude consider in responses?».
  https://support.claude.com/en/articles/10185728-understanding-claude-s-personalization-features (20/12/2026)
- Le «Global instructions» di Cowork sono ora parte di «Instructions for Claude» (stessa pagina, 20/12/2026).

## 2. Limite di lunghezza
- Per le istruzioni personali: NON RISULTA nelle pagine ufficiali lette. Un sito non ufficiale dice 1.500 caratteri (trendsmask.com, senza data, non verificato): da non usare come fatto.
- Per le istruzioni dell'organizzazione (altra cosa, solo Team/Enterprise): massimo 3.000 caratteri.
  https://support.claude.com/en/articles/14546867-set-organization-instructions (20/12/2026)

## 3. In quali prodotti valgono
- Chat sul sito: sì (pagina del punto 1).
- App del telefono: NON RISULTA una frase ufficiale che lo dica per le istruzioni personali. (La pagina sulla memoria cita web, Desktop e mobile, ma per la memoria: https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects, 20/12/2026.)
- Claude Code nel terminale: NON RISULTA che le istruzioni dell'account claude.ai vengano lette. La documentazione di Claude Code indica come istruzioni fisse solo i file CLAUDE.md (e `--append-system-prompt`): https://code.claude.com/docs/en/settings (20/12/2026). Il file personale è `~/.claude/CLAUDE.md` (https://code.claude.com/docs/en/memory, 20/12/2026).
- Claude Code sul web (sessioni cloud): `~/.claude/CLAUDE.md` NON viene letto; vale solo il CLAUDE.md del repo. Si può scrivere un file personale con uno script di avvio dell'ambiente.
  https://code.claude.com/docs/en/cloud-environments (20/12/2026)
- Una richiesta aperta su GitHub (14/04/2026) chiedeva proprio istruzioni personali dell'account per le sessioni web di Claude Code: https://github.com/anthropics/claude-code/issues/47885 . Che sia stata accolta: NON RISULTA.
- Eccezione ufficiale: le «organization instructions» valgono in chat, Cowork e Claude Code (non in Excel/PowerPoint/Word/Outlook); sono del proprietario del piano, non dell'utente (pagina del punto 2).

## 4. Differenza e precedenza
- Istruzioni dell'account: tutte le chat. Istruzioni di progetto: solo le chat di quel progetto (pagina del punto 1).
- Stili: la pagina attuale non li cita più; ufficiale: «Styles are moving to skills» (https://support.claude.com/en/articles/10181068-styles-are-moving-to-skills, citata da un blog, non riletta direttamente: da verificare). La pagina attuale dice: usa le skill per come Claude formatta e consegna le risposte.
- Memoria di chat: sistema separato, riassunto aggiornato ogni 24 ore, ricorda anche «communication preferences and working style»; ogni progetto ha una memoria sua.
  https://support.claude.com/en/articles/11817273-use-claude-s-chat-search-and-memory-to-build-on-previous-context (data pagina 19/12/2026)
- Ordine preciso fra istruzioni dell'account e di progetto: NON RISULTA scritto. Un blog (non ufficiale) dice che «si caricano insieme, senza sovrascriversi».
- Organizzazione contro utente: se si contraddicono, vince l'organizzazione (pagina del punto 2). Anthropic avverte che è una regola «a livello di prompt» e in casi rari può variare.
- CLAUDE.md in Claude Code: sono contesto, non regole imposte; i file trovati si sommano (dal più ampio al più specifico); se utente e progetto si contraddicono «Claude may follow either one».
  https://code.claude.com/docs/en/glossary e https://code.claude.com/docs/en/claude-directory (20/12/2026)
- Memoria automatica di Claude Code (MEMORY.md): note scritte da Claude, si caricano le prime 200 righe o 25KB; non scrive cose già dette nei CLAUDE.md (https://code.claude.com/docs/en/memory, 20/12/2026).
- Rapporto fra istruzioni dell'account (chat) e CLAUDE.md: NON RISULTA.

## 5. Consigli ufficiali su come scriverle
- Per l'account: la pagina elenca solo cosa mettere (approcci preferiti, termini usati, scenari tipici, istruzioni generali di comunicazione). Consigli di scrittura specifici per questo campo: NON RISULTA.
- Per le istruzioni dell'organizzazione (pagina del punto 2): brevi e chiare; specifiche («Respond in formal English. Don't use contractions, slang, or emojis» invece di «be professional»); comportamenti costanti; niente istruzioni in contrasto; non si possono scavalcare le regole di sicurezza.
- Per CLAUDE.md (https://code.claude.com/docs/en/memory, «Write effective instructions», 20/12/2026): concrete e verificabili; meno di 200 righe per file; titoli e elenchi; nessuna contraddizione. Regole che non ammettono eccezioni: meglio un hook (https://code.claude.com/docs/en/best-practices). Dire cosa fare al posto del divieto e niente «IMPORTANT/YOU MUST» (https://academy.claude.com/courses/claude-code-in-action/a-claude-md-that-follows).
- Spiegare il perché aiuta (citato dalla guida ai prompt di Anthropic tramite un blog): «Keep answers short because I read on my phone» meglio di «Be brief».

## 6. Leggere o cambiare senza la mano dell'utente; sincronizzazione
- Chat normale: la pagina dice che le imposta l'utente in Impostazioni. Che Claude possa leggerle/cambiarle da solo con uno strumento: NON RISULTA. Nel registro di Cowork (https://claude.com/docs/cowork/changelog, 20/12/2026): «edits Claude makes to a session's CLAUDE.md no longer update your global instructions. To change them, use Settings».
- Claude Desktop: il testo è salvato in locale in `cowork_account_settings.json` (https://claude.com/docs/third-party/claude-desktop/data-storage).
- Sincronizzazione fra due account diversi: NON RISULTA; le impostazioni sono dell'account. Quindi per 2 account servono 2 incolla a mano (è una deduzione dall'assenza, non un fatto di pagina).
- Copia fra Claude Code locale e web: i file in `~/.claude/` non passano al cloud (pagina cloud-environments).

## 7. Esempi pubblici (solo l'idea)
- Anthropic, istruzioni dell'organizzazione: identità del team, standard di tono, formato («under 300 words, bullet per 3 o più voci»), contesto di dominio. https://support.claude.com/en/articles/14546867-set-organization-instructions
- Blog (09/12/2026, non ufficiale): 4 parti, chi sono / come voglio le risposte / cosa evitare / cosa fare se non sai; una riga con il motivo. https://www.davidmbitton.com/blog/claude-custom-instructions/
- Blog (12/12/2026, non ufficiale): chi sei, contesto, come vuoi le risposte, i tuoi termini; poche righe utili quasi sempre. https://ilearnt.app/en/blog/claude-custom-instructions

Chiamate di strumenti usate: 9 su 25.
