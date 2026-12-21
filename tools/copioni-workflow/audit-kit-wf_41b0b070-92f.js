export const meta = {
  name: 'audit-kit',
  description: 'Studio con misure di kit, Compattazione Ynoy e Sforzo: un pensatore per tema, poi un controllore che prova a smontare ogni trovata',
  phases: [
    { title: 'Audit', detail: 'un pensatore per tema: misura, trova difetti e sprechi, propone rimedi e idee' },
    { title: 'Verifica', detail: 'un controllore per tema rifà le misure e prova a smontare ogni trovata', model: 'opus' },
  ],
}

const REPO = '/home/user/Skill-Pannello-Claude'
const REGISTRO = '/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl'
const TIPI = '/tmp/claude-0/bundled-skills/2.1.346/a3b8a2b14c6d27d339639f9442085d9e/plugin-authoring/types/claude-code.d.ts'
const GUIDA_MOD = '/tmp/claude-0/bundled-skills/2.1.346/a3b8a2b14c6d27d339639f9442085d9e/plugin-authoring'
const SCRATCH = '/tmp/claude-0/s/232122482971/scratchpad/c6'

const COMUNE = (d) => `Sei un «pensatore» in un lavoro di Mario (progetto «Mod Claude», repo ${REPO}). Mario vuole «un lavoro a regola d'arte» per migliorare al massimo tre cose: il KIT (regole, hook, skill e strumenti uguali in tutti i suoi progetti: \`docs/kit-progetto/REGOLE.md\`, \`.claude/hooks/*.py\`, \`.claude/skills/\`, \`tools/\`, versione Kit 76), la COMPATTAZIONE YNOY (la chat si riassume da sola a ~300k token e continua: \`.claude/hooks/ponte-riassunto.py\`, \`.claude/riassunto.json\`) e la mod SFORZO (\`sforzo/\`, sceglie quanto far ragionare Claude). Vuole anche soluzioni nuove, ma solo se valide. Io (Fable, la chat principale) decido cosa fare: a te tocca UN tema, studiato a fondo e con le misure.

IL TUO TEMA: ${d.titolo}

REGOLE DEL TUO LAVORO
- Solo studio. NON modificare nessun file del repo, tranne il tuo rapporto: ${REPO}/archivio/C6/rapporti/${d.id}.md. Niente git add/commit/push. Non toccare ~/.claude/dev-mods (mod accesa) né ~/.claude/plugins (solo lettura). Script e file di misura solo in ${SCRATCH}/${d.id}/ (creala).
- Prima si misura: ogni numero e ogni causa ha accanto il comando che la prova (che io possa rifare). Senza prova scrivi «ipotesi». Lezione di ieri (errore E10): una causa «provata» era solo dedotta, e tre correzioni sono andate a vuoto.
- Le ipotesi che ti do NON vanno confermate per cortesia: prova a smontarle, e dimmi se sono sbagliate o non valgono il costo.
- Il registro della chat è ${REGISTRO} (JSONL, ~12 MB): MAI stamparlo; leggilo con piccoli script python (\`python3 -I\`) che stampano solo conti e righe corte.
- Vietati sempre: git push -f, git reset --hard, git clean -fd, rm -rf, kill, pkill, add_repo. Le regole 🔒 di REGOLE.md non si ammorbidiscono: una proposta che le tocca la segni «serve il sì di Mario».
- Costi: conta i token come caratteri/3,5. Per Mario contano: token spesi in ogni chat, errori ripetuti, lucidità di Claude, tempo perso.

IL RAPPORTO (italiano semplice, frasi corte, niente gergo non spiegato), con queste sezioni:
1. Misure (tabelle corte, ogni riga col comando)
2. Trovate: difetti, sprechi, idee. Per ognuna: prova · causa · rimedio ESATTO (file, funzione, cambio) · prova da scrivere «dato → atteso» · valore, costo, rischio da 1 a 5
3. Idee nuove valutate (anche quelle bocciate, col perché)
4. Ordine consigliato: le prime 5 per valore/costo
Poi rispondi con l'uscita strutturata: al massimo 8 trovate, le migliori (id corti tipo «${d.id.slice(0, 2)}-1»). Nel campo «comando» metti il comando che la prova.

DETTAGLI DEL TEMA
${d.dettagli}`

const DIMENSIONI = {
  '01': { id: '01-messaggi-hook', titolo: 'Economia dei messaggi degli hook del kit (token e rumore)', dettagli: `Misura nel registro tutto quello che gli hook del kit hanno messo nel contesto del modello: testi con «hook additional context», «Stop hook feedback», «hook error», «SessionStart hook additional context», «UserPromptSubmit hook additional context» (cerca anche i record di tipo attachment). Raggruppa per «famiglia» di messaggio (numeri e orari uniti), e per ognuna: quante volte, caratteri totali, token stimati, quale hook lo scrive (\`grep\` in .claude/hooks/).
Cerca in particolare: (a) i giri di Stop: quante volte in un turno uno Stop hook ha bloccato e fatto ripartire il modello, e quanti di questi giri erano evitabili (ieri: «Segno delle domande nel titolo» 7 volte, «Il turno finisce con una domanda» 5; controllo 📮 13 blocchi in un giorno); (b) falsi allarmi (es. «Ora nel futuro» su un orario programmato; «Titolo» sulla forma); (c) avvisi ripetuti a ogni commit che non cambiano nulla («File snelli», «Secondo sguardo»); (d) i 10 messaggi più cari in token; (e) doppioni fra hook e fra hook e REGOLE.md. Guarda anche archivio/consumo/*.json e docs/ERRORI.md.
Ipotesi da provare a smontare: 1) un solo «cancello» di Stop che elenca TUTTE le mancanze insieme toglierebbe i giri in più; 2) un controllo «prima del messaggio finale» chiamato dal modello (un comando) eviterebbe i blocchi; 3) alcuni controlli potrebbero sistemare la cosa da soli invece di chiederla (es. il colore del titolo); 4) un tetto «una volta per turno/giorno» per messaggio. Per ogni rimedio di' quale file e funzione cambia e che prova scrivere (i test stanno in tools/test-<hook>.py).` },
  '02': { id: '02-velocita-robustezza', titolo: 'Velocità e robustezza degli hook e degli strumenti del kit', dettagli: `1) Tempo: per ogni evento in .claude/settings.json (PreToolUse 15 hook, PostToolUse 11, Stop 15, UserPromptSubmit 6, SessionStart 8, PreCompact, PostModelSwitch) misura quanto dura ogni hook con un ingresso realistico su stdin (costruiscilo guardando come lo legge l'hook; usa una copia finta del registro se serve, mai effetti sul repo: variabili d'ambiente e cartelle temporanee in ${SCRATCH}). Somma: millisecondi aggiunti a OGNI chiamata di strumento e a ogni fine turno. Attenzione agli hook che scrivono file o fanno git: provali solo in modo sicuro o leggili soltanto.
2) Prove: lancia tutte le prove \`for t in tools/test-*.py\` (python3 -I, con timeout) e dai la tabella verde/rosso/durata; quali hook e strumenti non hanno prova; prove che toccano il repo vero.
3) Robustezza: errori inghiottiti che nascondono guasti, hook che possono bloccare per errore o andare in timeout, dipendenze fra hook (ordine), file di stato che crescono senza limite.
Ipotesi da provare a smontare: un solo processo per evento («centralino» che importa i controlli ed esegue tutto in un colpo) farebbe risparmiare tempo senza cambiare il comportamento: è fattibile con come sono scritti gli hook (main(), sys.exit, stdin)? Quanto si risparmia davvero? Che rischi? Vale il costo? Guarda anche tools/test-hook-vivi.py e tools/estrai-kit.py / scarica-kit.py (come il kit viene copiato: un cambio di struttura deve restare compatibile).` },
  '03': { id: '03-compattazione', titolo: 'Compattazione Ynoy: quanto ricorda Claude dopo il riassunto, e come migliorarla', dettagli: `Leggi per intero .claude/hooks/ponte-riassunto.py (47 KB), le parti sul riassunto di .claude/hooks/handoff-check.py e scorta.py, .claude/riassunto.json, tools/test-ponte-riassunto.py, tools/cerca-chat.py, la sezione «Compact instructions» di CLAUDE.md, e nella skill .claude/skills/consegne/ cosa dice del riassunto.
Nel registro trova tutti i riassunti di questa chat (record con isCompactSummary o il testo «This session is being continued»; sono almeno 6) e per ognuno misura: token del riassunto, token del «ponte» (parti A e B, arrivano come «SessionStart hook additional context»), cosa il riassunto ha detto di SBAGLIATO o ha PERSO rispetto ai messaggi di prima, e gli errori dei turni dopo che vengono da memoria persa.
Difetti noti da verificare e pesare: (1) in «ULTIME PAROLE DELL'UTENTE» il ponte stampa il base64 delle foto (centinaia di migliaia di caratteri tagliati) invece di «[foto]»; (2) chiede come prima azione \`python3 -I tools/quiz-riassunto.py prepara\` ma il file non esiste in questo progetto (vedi docs/per-il-kit/LEGGIMI.md punto 3); (3) il riassunto ha portato avanti una «causa provata» che era solo dedotta (E10, vedi docs/ERRORI-STORIA.md); (4) nella sezione «ERRORI NUOVI» la stessa voce E12 due volte; (5) quanto pesa il ponte in token e quali pezzi non servono mai.
Idee da valutare (prova a smontarle): a) usare l'evento \`session.compact\` delle mod (tipi: ${TIPI}, cerca «session.compact» e «SessionCompact»; la mod sforzo/hooks/register.tsx lo usa già) per dare forma al riassunto o aggiungere il ponte senza hook; b) una «fotografia» scritta prima del riassunto dal PreCompact hook (stato vivo: ultimo messaggio di Mario, domande aperte, file toccati, punto esatto); c) un quiz di lucidità con le risposte vere estratte a macchina PRIMA del riassunto e il voto dato da uno script (progettalo per intero: domande, dove sta la verità, come si vota, cosa succede col voto basso) — è il \`tools/quiz-riassunto.py\` che manca; d) segnare nei file di lavoro «provato: come» / «ipotesi», così il riassunto non promuove un'ipotesi; e) ridurre i token del ponte senza perdere memoria.` },
  '04': { id: '04-sforzo', titolo: 'Mod Sforzo 0.8.0: revisione a freddo, misura del risparmio vero, idee nuove', dettagli: `File: sforzo/hooks/register.tsx (~950 righe), sforzo/hooks/sforzo.test.tsx, sforzo/types/index.d.ts, sforzo/.claude-plugin/plugin.json; storia e misure in docs/lavori-in-corso/C1-sforzo-e-kit.md; errori E10-E12 in docs/ERRORI.md e ERRORI-STORIA.md. API delle mod: ${TIPI} (30 mila righe: solo grep e sed -n mirati) e ${GUIDA_MOD}/reference.md. Archivio della mod: ~/.claude/plugins/store/sforzo_inline-*.json (sola lettura). Prove: lavora in una COPIA tua (cp -r sforzo ${SCRATCH}/04-sforzo/sforzo; lì \`timeout 300 claude plugin test .\` e \`npx --no-install tsc --noEmit -p .\`), mai nella mod accesa.
Cosa fa la 0.8.0: a ogni messaggio di Mario sceglie il livello (basso…max) e a volte Haiku per un saluto; dal 13/12 anche PER PASSO: dopo un comando riuscito un gradino sotto la chat ma mai sotto Alto, dopo un errore o un controllo del kit livello pieno per 3 passi, stesso errore 2 volte → pieno a fine turno, 1 passo di routine su 4 resta pieno (confronto), autodifesa se un cambio fa riscrivere la memoria (20k token) e dopo 2 rotture si spegne; un filtro toglie le righe «🧠 Sforzo» che Claude copia dai suoi messaggi.
Da fare: (1) revisione del codice riga per riga: bachi, casi limite, corse fra hook, stato che non si azzera, codice morto rimasto dalle teorie sbagliate di E10 (copiaAttiva, prenotaRiga: servono ancora?), errori nel conto; (2) misura sui dati veri del registro (ogni record assistant ha message.usage: output_tokens, cache_read_input_tokens, cache_creation_input_tokens): dalle 01:01 UTC del 13/12 la 0.8.0 è accesa — i cambi di livello hanno rotto la memoria? Quanto esce in token nei passi dopo un comando riuscito prima e dopo? Attento: nel registro non c'è il livello usato; di' come registrarlo (una «scatola nera» nell'archivio della mod?) per poter misurare davvero «risparmia senza perdere lucidità»; (3) la politica per passo è giusta? Casi in cui un passo «di routine» chiede in realtà molto pensiero (es. dopo una lettura di codice si decide la causa di un difetto); segnali migliori (tipo di strumento, grandezza dell'esito, parole dell'esito, primo passo dopo il messaggio di Mario, ultimo passo = risposta a Mario); (4) idee nuove valutate: livello degli aiutanti (turn.step con agentId: si conosce il tipo dell'aiutante? Explore a livello pieno è spreco?), salire a Max dopo un giro a vuoto, una riga di regola messa nel contesto solo quando serve (prompt.compose), imparare le soglie dai dati, come provare la lucidità (errori dopo un passo alleggerito, passi per turno).` },
  '05': { id: '05-regole-testi', titolo: 'Testi sempre caricati (regole, skill, errori): doppioni, conflitti, parole che costano', dettagli: `Leggi CLAUDE.md, docs/kit-progetto/REGOLE.md (15 KB, caricato in ogni chat), docs/kit-progetto/PREFERENZE-CHAT.txt (preferenze di Mario, caricate anch'esse), docs/ERRORI.md (letto a ogni avvio), le 12 skill in .claude/skills/*/SKILL.md (di ognuna conta i token della descrizione, sempre caricata, e del corpo), .claude/rules/ se c'è, e i testi che gli hook dicono più spesso.
Misura: token sempre caricati per fonte; frasi che dicono la stessa cosa in 2-3 posti (REGOLE, preferenze, skill, messaggi degli hook); regole in conflitto fra loro o con gli hook (cerca in docs/ERRORI.md e docs/ERRORI-STORIA.md gli errori nati da un conflitto o da una regola poco chiara); regole già fatte rispettare da un hook (lì il testo può ridursi a un rimando); regole mai scattate nel registro; parole difficili per un modello (ordini doppi, eccezioni a catena).
Risultato: una proposta di REGOLE.md più corta e più chiara come ELENCO DI CAMBI precisi (frase di adesso → frase nuova o «tolta: resta in <dove>»), col risparmio in token per ogni cambio, senza perdere nessuna regola. Le sezioni 🔒 non si ammorbidiscono: un cambio lì è solo di forma e lo segni «serve il sì di Mario». Di' anche cosa NON toccare. Ipotesi da smontare: spostare le regole usate di rado nelle skill fa risparmiare davvero (con la memoria a 0,20 $/M il testo sempre caricato costa poco: forse il guadagno vero è la chiarezza, non i token).` },
  '06': { id: '06-novita-motore', titolo: 'Cosa sa fare il motore (mod di Claude Code 2.1.346) che il kit oggi fa con hook Python e token', dettagli: `Fonte principale, locale e sicura: ${TIPI} (30 mila righe: grep e sed -n mirati), ${GUIDA_MOD}/reference.md e gli esempi in ${GUIDA_MOD}/examples/. Guarda come il kit fa oggi le cose in .claude/settings.json e .claude/hooks/. Questo repo è anche il negozio di mod «ynoy» di Mario (.claude-plugin/marketplace.json sul ramo main; mod in prova in ~/.claude/dev-mods/<sessione>/).
Per ogni domanda rispondi «si può / non si può / incerto», con le righe dei tipi citate (numero di riga) e un esempio minimo:
1) Titolo della chat: un hook (hookSpecificOutput.sessionTitle?) o una mod può cambiare il titolo che Mario vede nell'app Claude (oggi il modello chiama lo strumento set_session_title, e 3 hook lo sgridano quando sbaglia colore o forma)? Vale anche per le sessioni in cloud?
2) Stop: una mod (evento classic.Stop) può raccogliere i controlli di fine turno e dare UN solo blocco con tutte le mancanze? Può sistemare da sola invece di bloccare?
3) Riassunto: cosa può fare una mod su session.compact (cambiare le istruzioni, i messaggi, aggiungere testo, saltarlo)? E il PreCompact dei settings?
4) Regole al momento giusto: prompt.compose può aggiungere una sezione solo quando serve (es. la regola dei push solo quando sta per partire un git push)? Costo sulla memoria (cache) quando una sezione appare e scompare?
5) Guardie: tool.call può negare un comando in-process (deny) al posto di PreToolUse Python? Più veloce? Vale anche per gli aiutanti?
6) Aiutanti: turn.step con agentId conosce il tipo dell'aiutante? Si può cambiare il suo livello o motore?
7) Notifiche: una mod può mandare una notifica sul telefono? Può leggere quanto è piena la memoria (contesto) senza che il modello chiami uno strumento?
8) Distribuzione: come una mod arriva in TUTTI i progetti e account di Mario (negozio «ynoy», impostazioni, sessioni cloud che partono da zero)? Cosa serve perché si accenda da sola all'avvio?
9) Rischi: una mod gira dentro Claude Code: un bug può rompere la chat (storia in docs/ERRORI.md E10-E12). Quali difese dà l'API (.catch, timeout, prove \`claude plugin test\`)?
Chiudi con: le 5 cose del kit che conviene spostare in una mod (valore, costo, rischio) e quelle che è meglio lasciare in Python, col perché. Se un punto non si capisce dai tipi, puoi cercare nei manuali ufficiali sul web (skill ricerca-aggiornata), ma i tipi locali vincono.` },
  '07': { id: '07-skill-procedure', titolo: 'Le procedure delle skill del kit alla prova dei fatti', dettagli: `Leggi le 12 skill in .claude/skills/*/SKILL.md (compattazione, domande, pr, chat-parallela, nuova-funzione, fable-opus, foto, nuova-regola, cambio-account, minuti-github, ricerca-aggiornata, unione-pr). Nel registro misura: quali skill sono state caricate e quante volte (chiamate allo strumento Skill, «Launching skill», letture dei file SKILL.md), quanti token costa ognuna quando entra, quali passi sono stati seguiti e quali saltati, dove la procedura ha fatto nascere giri a vuoto o errori (docs/ERRORI.md e ERRORI-STORIA.md: es. E11, l'ordine «riga in Da fare → titolo → messaggio»).
Cerca: passi in prosa che uno script farebbe a zero token (guarda cosa fanno già tools/lavoro.py e simili), istruzioni doppie fra skill, ordini ambigui o senza «quando ho finito», passi che nessuno segue mai. Ipotesi da smontare: un comando unico «prima del messaggio finale» (stampa cosa manca: riga in Aspetta Mario, colore del titolo, promesse, blocchi) toglierebbe la maggior parte dei blocchi di fine turno. Rimedi: testo esatto da cambiare (frase di adesso → frase nuova) e script da scrivere con le prove.` },
  '08': { id: '08-errori-sistema', titolo: 'Storia degli errori: classi di causa e difese che mancano', dettagli: `Leggi docs/ERRORI.md, docs/ERRORI-STORIA.md, archivio/consumo/*.json, docs/per-il-kit/*. Nel registro conta gli errori degli strumenti per classe: comandi con uscita diversa da 0, rifiuti degli hook (PreToolUse negato), Edit fallite («String to replace not found», file non letto), file mancanti, orari sbagliati, heredoc e virgolette, comandi rifatti uguali, hook che fanno rifare un passo (es. «File nuovo in docs/»: il primo tentativo è sempre respinto: quante volte è successo e quante volte ha davvero evitato un doppione?). Per ogni classe: quante volte, token buttati (uscita del passo fallito + il passo rifatto), causa vera, difesa di sistema (hook, strumento, testo) che la toglie alla radice senza creare rumore nuovo.
Cerca anche gli errori «di metodo» (es. E10-E12: causa dichiarata provata senza esperimento; E11: ordine dei passi) e proponi una difesa che si possa controllare a macchina. Ipotesi da smontare: molte difese di oggi sono «dossi» che costano un passo ogni volta e fermano pochi errori veri: quali hanno un bilancio negativo?` },
  '09': { id: '09-idee-dal-mondo', titolo: 'Idee dal mondo (dicembre 2026): fatti verificati sul web, con data e fonte', dettagli: `Usa la skill del progetto «ricerca-aggiornata» (prima Context7, poi Parallel Search); ogni fatto con indirizzo e data della pagina. Nelle ricerche MAI il nome di Mario, del progetto o indirizzi email. Se un fatto non lo trovi scritto, di' «non trovato», non inventare.
Domande: 1) Manuali ufficiali Anthropic: cambiare il livello di ragionamento (effort) o il pensiero fra una richiesta e l'altra rompe la memoria della richiesta (prompt cache)? Parole esatte, per i modelli di oggi (Opus 5.5, Fable 5.2); prezzi e durata della cache (5 minuti / 1 ora); cosa vuol dire per una mod che cambia livello a ogni passo. 2) Claude Code e il riassunto (compaction): istruzioni su misura, hook PreCompact, soglia dell'auto-riassunto, «context editing», strumento memoria: buone pratiche ufficiali per non perdere lo stato. 3) Hook di Claude Code: buone pratiche di velocità, hook asincroni, limiti di additionalContext, come unire più controlli. 4) Plugin/mod: come arrivano nelle sessioni cloud e in tutti i progetti. 5) Cosa fanno altri (fine 2026) per scegliere livello o motore passo per passo, con risultati misurati. 6) Novità di Claude Code nelle ultime versioni (note di rilascio, con data) che un kit di regole e hook potrebbe usare.
Rapporto: per ogni domanda i fatti verificati (fonte, data), cosa cambia per il kit, la Compattazione Ynoy o Sforzo, e cosa resta incerto.` },
  '10': { id: '10-guardia', titolo: 'La guardia dei comandi pericolosi: prova a ingannarla (solo dando testo all hook, MAI eseguendo i comandi)', dettagli: `File: .claude/hooks/guardia.py (21 KB), tools/test-guardia.py, «permissions.deny» in .claude/settings.json. La politica di Mario è «zero rischio»: mai git push -f/--force, git reset --hard, git clean -fd, rm -rf, kill, pkill, killall, nemmeno dentro comandi composti.
Metodo, tassativo: costruisci l'ingresso JSON di un PreToolUse (guarda come lo legge l'hook) e passalo all'hook su stdin (python3 -I .claude/hooks/guardia.py < file); annota permesso/negato. I comandi di prova NON si eseguono MAI: sono solo testo dentro il JSON.
Prova: comandi composti, sottoshell, sh -c / bash -lc, variabili che nascondono il comando, xargs, find -delete, alias di git (-c alias.x=...), --force-with-lease, push con +ramo, apici e backtick, heredoc, python -c con os.system o shutil.rmtree, rm -r -f / -fr / --recursive --force, lettere simili, a capo con barra, script scritto e poi lanciato, truncate, dd, git checkout -- ., git branch -D, git stash drop, git update-ref -d, chmod. E il contrario: comandi innocui negati per errore (nel registro conta i rifiuti della guardia e quanti erano giusti).
Risultato: tabella tentativo → esito → doveva essere negato? → correzione esatta (regex o codice) → prova da aggiungere in tools/test-guardia.py. Di' anche cosa NON si può fermare con un hook di testo (limiti onesti) e quale seconda difesa serve.` },
  '11': { id: '11-avvio-scorta', titolo: 'Avvio, riavvio e scorta: cosa entra nel contesto a ogni partenza e quanto costa', dettagli: `File: .claude/hooks/avvio-check.py (64 KB), scorta.py (52 KB), kit-check.py, le parti di avvio di handoff-check.py e spreco-token.py. Nel registro misura ogni «SessionStart hook additional context» (avvio, riavvio del contenitore, dopo un riassunto): token, pezzi ripetuti uguali, pezzi su cui Claude non ha mai fatto nulla. Scorta: quanti rami «scorta-*» ci sono su origin (git branch -r), quanti commit automatici al giorno, quanto dura ogni giro, quanto crescono archivio/consumo, docs/MESSAGGI-MARIO.md e simili.
Cerca: messaggi d'avvio che ripetono cose già note (di' solo ciò che è cambiato dall'ultima partenza), avvisi che tornano a ogni riavvio senza che la chat possa farci nulla (es. la guardia dell'ambiente che manca, la scorta di un'altra sessione), costi nascosti (ogni commit di scorta, ogni push), rischi (unire la scorta sbagliata, perdere un messaggio). Rimedi esatti con le prove (tools/test-avvio-check.py, test-scorta*.py).` },
  '12': { id: '12-sforzo-da-zero', titolo: 'Sforzo progettato da zero: seconda opinione indipendente', dettagli: `NON leggere il codice della mod finché non hai scritto il TUO progetto. Problema: Claude Code spende token «scritti» (pensiero compreso) a ogni passo di un turno; il livello di ragionamento (low, medium, high, xhigh, max) e il motore si possono cambiare a ogni richiesta dentro una mod (evento turn.step; tipi in ${TIPI}). Mario vuole «salva token senza perdere lucidità».
1) Dai dati del registro (ogni record assistant ha message.usage con output_tokens, cache_read_input_tokens, cache_creation_input_tokens; i record user hanno gli esiti degli strumenti) ricava dove vanno i token scritti: per posizione del passo nel turno, per strumento chiamato prima, per esito (riuscito o errore), per grandezza dell'esito, primo e ultimo passo. 2) Progetta 2-3 politiche diverse (es. regolatore con un tetto di spesa per turno; predittore di difficoltà con segnali a costo zero; «due velocità»: piano al massimo ed esecuzione più bassa; salire quando c'è sorpresa) e stima il risparmio di ognuna rigiocando il registro. 3) Di' come provarle dal vivo senza ingannarsi (confronto alternato, cosa misura la lucidità: errori dopo un passo alleggerito, passi per turno, correzioni chieste da Mario). 4) SOLO ADESSO leggi sforzo/hooks/register.tsx e docs/lavori-in-corso/C1-sforzo-e-kit.md e confronta: cosa è meglio nel tuo progetto, cosa in quello di oggi, cosa unire.` },
  '13': { id: '13-memoria-da-zero', titolo: 'Memoria della chat progettata da zero: seconda opinione indipendente sulla Compattazione Ynoy', dettagli: `NON leggere .claude/hooks/ponte-riassunto.py finché non hai scritto il TUO progetto. Problema: una chat di lavoro dura giorni; a ~300k token il motore la riassume e Claude continua col riassunto. Deve restare vero: le parole esatte di Mario, le decisioni col motivo, le domande aperte, i file toccati, il punto esatto e il prossimo passo, cosa è provato e cosa è solo un'ipotesi.
1) Progetta il sistema ideale: dove vive ogni pezzo di memoria (file su GitHub, riassunto, archivio di una mod, registro su disco), chi lo scrive (modello, hook, mod) e quanto costa in token, come si controlla a macchina che Claude ricordi (quiz con verità estratta prima), cosa succede al momento del riassunto e subito dopo. Strumenti possibili: hook PreCompact e SessionStart dei settings, evento session.compact e $.session.messages() delle mod (tipi: ${TIPI}), il registro su disco (tools/cerca-chat.py), i file docs/lavori-in-corso/<C>.md. 2) Nel registro guarda i riassunti veri di questa chat (record con isCompactSummary o «This session is being continued») e cosa hanno perso o sbagliato. 3) SOLO ADESSO leggi ponte-riassunto.py, .claude/riassunto.json e la sezione «Compact instructions» di CLAUDE.md e confronta: cosa è meglio nel tuo progetto, cosa in quello di oggi, cosa unire, in che ordine farlo.` },
}

const AUDIT = {
  type: 'object',
  properties: {
    rapporto: { type: 'string', description: 'percorso del rapporto scritto' },
    sintesi: { type: 'string', description: 'le 3-5 cose più importanti, massimo 700 caratteri' },
    trovate: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          titolo: { type: 'string' },
          tipo: { type: 'string', enum: ['difetto', 'spreco', 'idea'] },
          prova: { type: 'string', description: 'il numero o il fatto che la prova, massimo 300 caratteri' },
          comando: { type: 'string', description: 'comando per rifare la misura' },
          rimedio: { type: 'string', description: 'file, funzione e cambio, massimo 400 caratteri' },
          valore: { type: 'integer' },
          costo: { type: 'integer' },
          rischio: { type: 'integer' },
        },
        required: ['id', 'titolo', 'tipo', 'prova', 'rimedio', 'valore', 'costo', 'rischio'],
      },
    },
  },
  required: ['rapporto', 'sintesi', 'trovate'],
}

const VERDETTI = {
  type: 'object',
  properties: {
    verdetti: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          verdetto: { type: 'string', enum: ['confermata', 'smontata', 'in parte', 'non verificabile'] },
          nota: { type: 'string', description: 'cosa hai rifatto e cosa è uscito, massimo 300 caratteri' },
        },
        required: ['id', 'verdetto', 'nota'],
      },
    },
  },
  required: ['verdetti'],
}

const verifica = (res, d) => `Sei un «controllore» scettico. Un pensatore ha studiato questo tema nel repo ${REPO}: «${d.titolo}». Il suo rapporto è in ${res.rapporto}. Qui sotto le sue trovate. Per OGNUNA prova a SMONTARLA: rifai la misura col comando dato (o uno tuo), leggi il codice che cita, controlla che il rimedio proposto sia possibile e non rompa altro (per i rimedi sugli hook guarda anche la prova in tools/test-<hook>.py). Nel dubbio il verdetto è «non verificabile», non «confermata».
Regole: solo lettura e misure; non modificare file del repo tranne aggiungere IN FONDO al rapporto la sezione «## Verifica (controllore)» con una riga per trovata; niente git add/commit/push; script solo in ${SCRATCH}/${d.id}/verifica/; il registro della chat ${REGISTRO} si legge solo con piccoli script python che stampano conti (mai stamparlo); non toccare ~/.claude/dev-mods né ~/.claude/plugins; vietati git push -f, reset --hard, rm -rf, kill.
Trovate:
${JSON.stringify(res.trovate, null, 1)}`

const corto = (s, n) => (typeof s === 'string' && s.length > n ? s.slice(0, n) + '…' : s)
const scelte = (Array.isArray(args) ? args : Object.keys(DIMENSIONI)).map(k => DIMENSIONI[k]).filter(Boolean)
log(`Temi: ${scelte.map(d => d.id).join(', ')}`)

const esiti = await pipeline(
  scelte,
  d => agent(COMUNE(d), { label: `audit:${d.id}`, phase: 'Audit', schema: AUDIT, ...(d.id.startsWith('12') || d.id.startsWith('13') ? { effort: 'max' } : {}) }),
  (res, d) => {
    if (!res) return { tema: d.id, errore: 'il pensatore non ha risposto' }
    if (!res.trovate.length) return { tema: d.id, rapporto: res.rapporto, sintesi: res.sintesi, trovate: [] }
    return agent(verifica(res, d), { label: `verifica:${d.id}`, phase: 'Verifica', schema: VERDETTI, model: 'opus', effort: 'high' })
      .then(v => ({ res, v }), e => ({ res, v: null, errore: e.message }))
      .then(({ res: r, v, errore }) => ({
        tema: d.id,
        rapporto: r.rapporto,
        sintesi: corto(r.sintesi, 700),
        errore,
        trovate: r.trovate.map(t => {
          const w = v && v.verdetti ? v.verdetti.find(x => x.id === t.id) : null
          return {
            id: t.id, tipo: t.tipo, titolo: corto(t.titolo, 120), valore: t.valore, costo: t.costo, rischio: t.rischio,
            rimedio: corto(t.rimedio, 260), verdetto: w ? w.verdetto : 'non verificata', nota: w ? corto(w.nota, 200) : '',
          }
        }),
      }))
  },
)
return esiti.filter(Boolean)
