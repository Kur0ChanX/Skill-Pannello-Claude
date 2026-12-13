export const meta = {
  name: 'audit-kit-2',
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
  '14': { id: '14-sforzo-banco', titolo: 'Sforzo: banco di prova sui messaggi veri di Mario (insieme d oro + matrice degli sbagli)', dettagli: `Scopo: dare a Sforzo un metro. Oggi nessuno sa quante volte la funzione \`scegli(testo, conFoto, mie)\` (sforzo/hooks/register.tsx riga ~97, esportata) sceglie il livello giusto.
1) Raccogli TUTTI i messaggi veri di Mario: dal registro (record type user scritti da lui, non esiti di strumenti né testi di hook), da docs/MESSAGGI-MARIO.md e da archivio/messaggi-mario/. Togli i doppioni. Di' quanti sono.
2) In una COPIA (cp -r sforzo ${SCRATCH}/14-sforzo-banco/sforzo) fai girare \`scegli\` su ognuno (guarda sforzo/hooks/sforzo.test.tsx per come si importa e si prova: \`timeout 300 claude plugin test .\`; oppure un piccolo file di prova tuo nella copia) e salva livello scelto e motivo.
3) Etichetta ogni messaggio «alla cieca» (PRIMA di guardare cosa ha scelto la mod), con una regola scritta: guarda nel registro cosa è servito DAVVERO nel turno che è seguito (quanti strumenti, errori, quante righe di codice cambiate, se Mario dopo ha corretto o si è lamentato) e dai il livello giusto fra low, medium, high, xhigh, max. Scrivi la regola di etichettatura nel rapporto.
4) Matrice: scelto contro giusto. Elenca gli sbagli gravi (2 o più gradini) col testo corto del messaggio, e per ognuno quale regola di \`scegli\` ha sbagliato e che cambio lo sistema SENZA rompere gli altri (rifai girare tutto l'insieme col cambio provato nella copia: quanti giusti prima e dopo).
5) Lascia l'insieme d'oro in ${SCRATCH}/14-sforzo-banco/oro.json (testo, conFoto, livello giusto, perché) e di' come farne una prova stabile in sforzo/hooks/ (soglia minima di accordo).
Attento: i messaggi di Mario sono privati, non mandarli a nessun servizio esterno.` },
  '15': { id: '15-prove-mutazioni', titolo: 'Le prove del kit sono vere prove? Mutazioni sugli hook più importanti', dettagli: `Le prove stanno in tools/test-<hook>.py (una sessantina). Un altro aiutante misura già verde/rosso/durata di tutta la batteria: tu NON rifarlo. Tu misuri se le prove SI ACCORGONO dei guasti.
Lavora SOLO in una copia: cp -r ${REPO} ${SCRATCH}/15-prove-mutazioni/repo (senza toccare l'originale; se le prove usano git, la copia ha il suo .git: mai push da lì, togli il remote con git remote remove origin nella copia).
Per ognuno di questi hook: guardia.py, scorta.py, handoff-check.py, ponte-riassunto.py, promesse.py, spreco-token.py, titolo-forma.py, cancello-fatto.py: 1) leggi l'hook e la sua prova; 2) scrivi 8-12 mutazioni piccole e sensate (una condizione rovesciata, una soglia cambiata, un ramo tolto, un return anticipato, un'eccezione inghiottita, una regex allargata); 3) per ogni mutazione applica nella copia, lancia la prova di quell'hook (python3 -I, timeout 120), segna «uccisa» (prova rossa) o «viva» (prova verde = buco), poi rimetti il file com'era (git checkout -- file nella copia).
Tabella per hook: mutazioni, uccise, vive, punteggio. Per ogni mutazione VIVA che conta (un guasto vero che passerebbe in silenzio): la prova «dato → atteso» da aggiungere, scritta per intero. Ordina per gravità: guardia e scorta prima (sicurezza e lavoro perso).
Trovate = i buchi più gravi + un giudizio: ci si può fidare della batteria per cambiare gli hook oggi?` },
  '16': { id: '16-aggiornamento-fusibili', titolo: 'Aggiornamento del kit e fusibili: kit a metà, fonte guasta, hook impazzito', dettagli: `File: tools/scarica-kit.py, tools/estrai-kit.py, tools/pulizia-kit.py, tools/unisci-json.py, .claude/hooks/kit-check.py, kit-push.py, docs/kit-progetto/ (VERSIONE, elenchi), .claude/settings.json, ambiente/avvio.sh, tools/test-scarica-kit.py, test-estrai-kit.py, test-kit-check.py, test-kit-push.py, test-unisci-json.py, test-hook-vivi.py.
Domande, ognuna con una prova fatta in una cartella finta in ${SCRATCH} (mai sul repo vero, mai rete vera: finta la fonte con file locali o leggendo il codice):
1) Aggiornamento a metà: se lo scarico si interrompe (rete, disco pieno, 404, pagina HTML al posto del file, chiave scaduta) cosa resta su disco? Hook vecchi e nuovi mischiati? settings.json che punta a un hook che non c'è? C'è scrittura atomica (file temporaneo + rename), controllo di integrità (impronta), ritorno alla versione di prima?
2) Fiducia: il kit scaricato viene ESEGUITO a ogni evento con tutti i permessi. Che controlli ci sono su cosa arriva (solo quell'indirizzo? impronta? elenco dei file ammessi? percorsi che escono dalla cartella «../»)?
3) Fusibili: uno Stop hook difettoso che blocca sempre farebbe girare la chat all'infinito bruciando token; un PreToolUse difettoso bloccherebbe ogni comando (anche quello che lo ripara). Cosa succede oggi? (leggi come ogni hook esce in caso di eccezione: exit 0? exit 2?). Esiste un tetto «dopo N blocchi uguali lascia passare e avvisa Mario»? Esiste un modo documentato per spegnere UN hook guasto senza spegnere la guardia? Progetta il fusibile più semplice e sicuro (dove vive, cosa conta, come si prova) senza indebolire la guardia dei comandi pericolosi né le regole 🔒.
4) Unione di settings.json (unisci-json.py): casi in cui si perdono voci del progetto o restano voci del kit vecchie (hook tolto dal kit ma ancora in settings).
5) Kit vecchio: come si accorge una chat che il kit è vecchio e quanto costa quel controllo a ogni avvio.
Per ogni difetto: rimedio esatto e prova «dato → atteso».` },
  '17': { id: '17-correzioni-mario', titolo: 'La voce di Mario: ogni volta che ha dovuto ripetersi, correggere o lamentarsi', dettagli: `Fonti: docs/MESSAGGI-MARIO.md, archivio/messaggi-mario/ (tutti i file), il registro (messaggi di tipo user scritti da Mario), docs/ERRORI.md, docs/ERRORI-STORIA.md, docs/STORIA-REGOLE.md, docs/PREFERENZE-CLAUDE.md, docs/DA-FARE.md.
1) Trova ogni messaggio in cui Mario corregge, ripete una cosa già chiesta, si lamenta o chiede di rifare (parole tipo «ancora», «ti avevo detto», «non», «di nuovo», «risolvi», «perché», punti esclamativi, lettere ripetute, foto di un difetto). Conta e raggruppa per CLASSE (esempi: messaggi lunghi o poco chiari; cosa detta fatta ma non vera; cose ripetute; domande inutili; lavoro fermo ad aspettare; token sprecati; difetti visti da lui prima che da Claude; promesse dimenticate).
2) Per ogni classe: quante volte, prima e ultima data, la regola o l'hook nato per difenderla (cercalo: python3 -I tools/cerca-regola.py, grep in REGOLE.md e .claude/hooks/), e se DOPO la difesa è ricapitata (la difesa funziona?).
3) Le classi ancora scoperte o con difesa che non tiene: il rimedio meccanico più semplice (un controllo, non una regola in più), con la prova «dato → atteso». Di' anche quali difese si possono togliere perché la classe non si è più vista (meno hook, meno token).
4) Cosa chiede Mario più spesso con le stesse parole (es. «vai avanti da solo», «al massimo»): c'è qualcosa che il kit potrebbe capire da solo senza farglielo ripetere?
I messaggi di Mario sono privati: niente servizi esterni, e nel rapporto cita solo pezzi corti.` },
  '18': { id: '18-bilancio-contesto', titolo: 'Dove va il contesto: bilancio per categoria fra un riassunto e l altro', dettagli: `Il registro contiene 4 riassunti automatici (record con isCompactSummary o testo «This session is being continued»). Per ogni tratto fra due riassunti misura con script python di cosa è fatto il contesto che si è riempito (caratteri/3,5 = token stimati; confronta con message.usage dei record assistant: input_tokens + cache_read_input_tokens + cache_creation_input_tokens, per tarare la stima):
(a) esiti degli strumenti, divisi per strumento (Bash, Read, Edit, Grep, Agent, Workflow, MCP…) e, per Bash, per famiglia di comando (git, prove, grep, python…); (b) testi messi dagli hook e dal sistema (system-reminder, hook additional context, Stop hook feedback); (c) testo scritto dal modello per Mario; (d) ragionamento (thinking) se resta nel contesto; (e) ingressi delle chiamate (comandi, file scritti interi con Write, Edit lunghi); (f) messaggi di Mario e foto (una foto in base64 quanto pesa?); (g) parte fissa a ogni turno: prompt di sistema, elenco degli strumenti, CLAUDE.md + REGOLE.md, skill elencate.
Poi: i 20 singoli pezzi più grossi entrati nel contesto (cosa erano, erano evitabili?); letture ripetute dello stesso file; uscite lunghe che l'hook .claude/hooks/uscite-corte.py doveva accorciare e non ha accorciato (leggi le sue soglie); file scritti interi con Write quando bastava Edit; quanta parte del contesto è «morta» (mai più usata dopo).
Trovate = dove si risparmia di più col minimo cambio (soglie di uscite-corte, abitudini da mettere in un hook, cose da spostare in file). Ogni cifra col comando.` },
  '19': { id: '19-economia-contesto', titolo: 'Economia del contesto: quanto costa ogni turno, quando conviene riassumere o passare le consegne', dettagli: `Oggi: riassunto automatico a ~300k token, consegne a 350k (soglie in .claude/hooks/handoff-check.py, .claude/riassunto.json, docs/misure/, cerca «C469» e «C474»). Nessuno ha un modello dei costi.
1) Dal registro, per ogni record assistant leggi message.usage (input_tokens, cache_read_input_tokens, cache_creation_input_tokens, output_tokens) e il modello: costruisci la curva «costo di un passo in funzione della grandezza del contesto». Trova le ROTTURE della memoria (cache): passi in cui cache_creation è grande e cache_read crolla: quante, quando (dopo quanti minuti di silenzio? dopo un cambio di modello o di livello? dopo un riassunto? dopo un riavvio del contenitore?), quanto costano.
2) Prezzi e regole: usa la skill del progetto «ricerca-aggiornata» (Context7 poi Parallel Search) per i prezzi di oggi di lettura e scrittura della memoria (cache) per i modelli usati, la durata della memoria (5 minuti? 1 ora?) e come i limiti dell'abbonamento contano lettura di cache, scrittura e uscita (se non si trova scritto, dillo: «non risulta»). Data e fonte accanto a ogni cifra. Nelle ricerche MAI nomi, progetto o email di Mario.
3) Modello: costo totale di un lavoro lungo N passi con soglia di riassunto S (costo del riassunto + riscrittura della memoria + passi dopo più leggeri) per S = 100k, 150k, 200k, 250k, 300k; lo stesso per «consegne a una chat nuova». Qual è la soglia che costa meno? Quanto pesa il rischio di perdere lucidità (un riassunto in più = più cose perse)? Di' con che ipotesi.
4) Trucchi misurabili: sveglie e attese più lunghe della durata della memoria (ogni risveglio riscrive tutto?), turni corti contro turni lunghi, aiutanti (contesto loro, piccolo) contro lavoro in chat, riassunto fatto prima di una pausa lunga.
Trovate = soglie e abitudini da cambiare, con la cifra del risparmio stimato e l'ipotesi. Se i dati non bastano per decidere, dillo e di' che misura serve.` },
  '20': { id: '20-sessioni-pannello', titolo: 'Mod Sessioni (pannello delle chat): revisione a freddo', dettagli: `File: sessioni/hooks/register.tsx (~3100 righe), sessioni/hooks/hooks.json, sessioni/types/, sessioni/pubblicata.json, sessioni/.claude-plugin/ (se c'è), .claude-plugin/marketplace.json; API delle mod: ${TIPI} (30 mila righe: solo grep e sed -n mirati) e ${GUIDA_MOD}/reference.md. È la mod già pubblicata che Mario usa ogni giorno: divide le chat per progetto, zero token, si aggiorna da sola da main con pubblicata.json.
Lavora in una COPIA (cp -r sessioni ${SCRATCH}/20-sessioni-pannello/sessioni): lì \`claude plugin validate .\`, \`timeout 300 claude plugin test .\` e tsc se c'è un tsconfig.
Cerca: bachi veri (stato che non si azzera, corse fra aggiornamenti, errori inghiottiti, chiamate di rete senza tempo massimo o senza rete, memoria che cresce), l'aggiornamento automatico (cosa succede se pubblicata.json è rotto, se la versione nuova è guasta: c'è ritorno indietro? controllo di integrità?), costi (davvero zero token? niente che entra nel contesto del modello?), casi limite (100+ chat, titoli strani, due finestre insieme, chat archiviate), codice morto e doppioni, prove che mancano. Occhio critico da utente: cosa manca a chi lo usa dal telefono (annulla, senza rete, errori chiari).
Solo studio: è pubblicata, ogni cambio va su main col sì di Mario. Per ogni difetto: riga, prova, rimedio esatto, prova «dato → atteso».` },
  '21': { id: '21-rispetto-regole', titolo: 'Rispetto delle regole misurato: quali regole Claude segue davvero e quali no', dettagli: `Leggi docs/kit-progetto/REGOLE.md e CLAUDE.md. Fai l'elenco delle regole CONTROLLABILI a macchina sul registro (esempi: prima riga «Ho capito:» a ogni richiesta nuova; blocchi fissi nell'ordine giusto; risposta nell'ultimo messaggio del turno; nessun turno oltre ~20 minuti; un commit e push dopo ogni pezzo; termine tecnico in grassetto con spiegazione la prima volta; niente sigle; orari italiani; «A cosa serve» prima di una richiesta a Mario; link cliccabili; mai «fatto» senza prova nel turno; comandi lunghi in sottofondo; niente diff o file interi; mai due messaggi uguali di fila).
Per ognuna scrivi un piccolo controllo python sul registro e misura: quante occasioni, quante volte rispettata, esempi corti di violazione (con l'ora). Poi per ognuna: c'è già un hook che la difende (grep in .claude/hooks/ e settings.json)? L'hook la prende? Quante violazioni passano lo stesso?
Tabella finale: regola · rispetto % · difesa oggi · proposta (niente / prova / hook / togliere la regola perché inutile o mai applicabile in questo progetto). Cerca anche le regole che NON si possono rispettare insieme (conflitti provati con un esempio vero dal registro) e quelle che costano più token di quanto valgono.
Trovate = le regole più violate senza difesa, i conflitti veri, le regole da togliere o accorciare (quelle col lucchetto 🔒 non si toccano: segna «serve il sì di Mario»).` },
  '22': { id: '22-kit-da-zero', effort: 'max', titolo: 'Il kit progettato da zero: seconda opinione indipendente sull architettura dei controlli', dettagli: `NON leggere .claude/hooks/ né .claude/settings.json finché non hai scritto il tuo progetto (sezione 1 del rapporto). Puoi leggere subito docs/kit-progetto/REGOLE.md e CLAUDE.md (sono gli obiettivi) e i tipi delle mod ${TIPI} (solo grep e sed -n mirati) con la guida ${GUIDA_MOD}/reference.md.
Obiettivi di Mario: codice che funziona, zero regressioni, sicurezza (mai comandi distruttivi), pochi token, «prova o non è successo», lavoro mai perso (tutto su GitHub), chat che non perdono il filo (consegne e riassunti), Mario principiante al telefono.
1) Progetta da zero come faresti rispettare quelle regole in Claude Code oggi: cosa va in testo sempre caricato, cosa in skill caricate al bisogno, cosa in hook dei settings (processo esterno, stdin/stdout, può bloccare e mettere testo nel contesto), cosa in una mod (in-process, zero token, eventi come turn.step, tool.call, prompt.compose, session.compact; può cambiare l'interfaccia e gli esiti), cosa in azioni su GitHub, cosa in permessi (permissions.deny). Principi: un controllo che può sistemare da solo non chiede; un messaggio al modello costa a ogni volta; un blocco costa un giro intero; ogni controllo ha un fusibile; ogni regola ha un padrone e una prova. Quanti controlli, in quanti processi, con che stato condiviso, con che ordine.
2) SOLO ADESSO leggi .claude/settings.json e gli hook (37 file, ~520 KB: prima le teste dei file e le funzioni main, poi a fondo i 6 più grossi) e confronta: cosa è meglio nel tuo progetto, cosa in quello di oggi, dove quello di oggi paga di più (token, giri, tempo, fragilità).
3) Strada per passare dall'uno all'altro a piccoli passi sicuri (ognuno con la sua prova e senza mai restare senza guardia), con il guadagno stimato di ogni passo. Il kit vive in un altro repo e si copia in tutti i progetti con tools/scarica-kit.py: i passi devono restare compatibili.
Trovate = i passi di quella strada, dal più conveniente.` },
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
  d => agent(COMUNE(d), { label: `audit:${d.id}`, phase: 'Audit', schema: AUDIT, ...(d.effort ? { effort: d.effort } : {}) }),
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
