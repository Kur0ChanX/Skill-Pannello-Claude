export const meta = {
  name: 'esperimento-riassunto-prep',
  description: 'Prepara l esperimento sulla Compattazione Ynoy: rende i tratti veri fra un riassunto e l altro, con riassunto vero e ponte vero',
  phases: [
    { title: 'Prepara', detail: 'rende i tratti del registro in testo leggibile' },
    { title: 'Controlla', detail: 'un controllore verifica confini e assenza di fughe', model: 'opus' },
  ],
}
const REPO = '/home/user/Skill-Pannello-Claude'
const REGISTRO = '/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl'
const EXP = '/tmp/claude-0/s/232122482971/scratchpad/c6/esperimento-riassunto'

const PREP = {
  type: 'object',
  properties: {
    tratti: { type: 'array', items: { type: 'object', properties: {
      k: { type: 'integer', description: 'numero del riassunto che chiude il tratto' },
      tratto: { type: 'string' }, reale: { type: 'string' }, ponte: { type: 'string', description: 'percorso, o stringa vuota se il ponte non c era' },
      caratteri_tratto: { type: 'integer' }, caratteri_reale: { type: 'integer' }, caratteri_ponte: { type: 'integer' },
      taglio_esiti: { type: 'integer' }, da: { type: 'string' }, a: { type: 'string' },
    }, required: ['k', 'tratto', 'reale', 'ponte', 'caratteri_tratto', 'caratteri_reale', 'caratteri_ponte', 'taglio_esiti', 'da', 'a'] } },
    istruzioniA: { type: 'string', description: 'percorso del file con le istruzioni di oggi per il riassunto' },
    istruzioniA_certe: { type: 'boolean', description: 'vero se sei sicuro che sia il testo esatto che arriva a chi riassume' },
    note: { type: 'string' },
  },
  required: ['tratti', 'istruzioniA', 'istruzioniA_certe', 'note'],
}
const CONTROLLO = {
  type: 'object',
  properties: {
    tratti: { type: 'array', items: { type: 'object', properties: {
      k: { type: 'integer' }, valido: { type: 'boolean' }, problemi: { type: 'string' },
    }, required: ['k', 'valido', 'problemi'] } },
    corretti: { type: 'boolean', description: 'vero se hai dovuto correggere e rigenerare dei file' },
    note: { type: 'string' },
  },
  required: ['tratti', 'corretti', 'note'],
}

phase('Prepara')
const prep = await agent(`Prepari i dati di un ESPERIMENTO per Mario (repo ${REPO}). La chat principale si riassume da sola quando il contesto è pieno («Compattazione Ynoy»: hook .claude/hooks/ponte-riassunto.py, .claude/riassunto.json, sezione «Compact instructions» di CLAUDE.md). Vogliamo MISURARE quale modo di riassumere fa ricordare di più. Tu prepari solo i dati; altri faranno riassunti e quiz.

Registro della chat: ${REGISTRO} (JSONL, oltre 12 MB): MAI stamparlo; leggilo con piccoli script python (python3 -I) che stampano solo conti e righe corte. Lavora SOLO in ${EXP}/ (creala). Non modificare nulla nel repo, niente git. Vietati rm -rf, kill, git push -f, reset --hard.

PASSI
1) Trova nel registro tutti i riassunti automatici: record con isCompactSummary vero, o messaggi utente che iniziano con «This session is being continued from a previous conversation». Elencali in ordine con ora (italiana) e posizione. Numerali 1..N.
2) Per gli ULTIMI 3 riassunti (k = N-2, N-1, N; se N<3 quelli che ci sono) costruisci tre file:
   a) ${EXP}/tratto-k.txt = tutto ciò che il modello aveva davanti PRIMA del riassunto k: comincia con il testo intero del riassunto k-1 (sotto la riga «=== CONTESTO DI PARTENZA (riassunto di prima) ===»; per il primo tratto della chat non c'è) e poi tutti i record dal riassunto k-1 (escluso) fino all'ultimo record PRIMA del riassunto k. Reso leggibile, in ordine, ogni voce con l'ora italiana:
      - messaggi dell'utente (Mario): testo INTERO; le immagini diventano «[foto]» (mai base64);
      - testo dell'assistente: INTERO;
      - ragionamento (thinking): saltalo;
      - chiamate di strumenti: nome + ingresso (comandi Bash fino a 600 caratteri, il resto fino a 300);
      - esiti degli strumenti: i primi T caratteri + «…(tagliati N caratteri)», con T = 700;
      - testi di hook e di sistema (system-reminder, hook additional context, Stop hook feedback): i primi 400 caratteri.
      Se il file supera 330.000 caratteri, rifallo con T = 300, poi 150, poi taglia anche i testi di hook a 150: deve stare sotto 330.000. Scrivi quale T hai usato.
   b) ${EXP}/reale-k.txt = il testo INTERO del riassunto vero k (quello scritto dal motore), senza nient'altro.
   c) ${EXP}/ponte-k.txt = il testo INTERO del «PONTE DEL RIASSUNTO» (parti A e B, cercale nei record subito DOPO il riassunto k: testi di hook SessionStart che contengono «PONTE DEL RIASSUNTO»), togliendo solo eventuali blocchi base64 (sostituiti da «[foto]»). Se dopo un riassunto il ponte non c'è, lascia vuoto il percorso e dillo.
3) ${EXP}/istruzioni-A.txt = le istruzioni che OGGI arrivano a chi fa il riassunto: la sezione «## Compact instructions» di ${REPO}/CLAUDE.md, più ciò che l'hook PreCompact aggiunge (guarda in ${REPO}/.claude/settings.json le voci PreCompact, ${REPO}/.claude/riassunto.json e in ponte-riassunto.py la parte «prima»: cosa stampa e dove va a finire). Scrivi il testo esatto; in fondo, dopo una riga «--- NOTE ---», di' quanto sei sicuro e perché (confronta con la forma dei riassunti veri: se hanno sezioni fisse tipo «ULTIMA RICHIESTA / PROSSIMO PASSO / 1. Richieste dell'utente…», da dove viene quella forma?).
4) Controlla da solo: in tratto-k.txt non deve comparire NIENTE di successivo al riassunto k (né il riassunto k stesso, né il ponte k). Stampa per ogni tratto: ora del primo e dell'ultimo record, numero di record, caratteri.
Rispondi con l'uscita strutturata (percorsi interi).`, { label: 'prepara-tratti', phase: 'Prepara', schema: PREP, effort: 'high' })

if (!prep) return { errore: 'la preparazione non ha risposto' }

phase('Controlla')
const controllo = await agent(`Sei un controllore scettico. Un aiutante ha preparato i dati di un esperimento sui riassunti automatici della chat (registro: ${REGISTRO}, JSONL grande: MAI stamparlo, solo piccoli script python3 -I che stampano conti e righe corte). I suoi file sono in ${EXP}/. Ecco cosa dichiara:
${JSON.stringify(prep, null, 1)}

Verifica per OGNI tratto k, rifacendo i conti con script tuoi (in ${EXP}/controllo/):
1) CONFINI: tratto-k.txt copre davvero dal riassunto k-1 (il suo testo in testa) fino all'ultimo record prima del riassunto k? Confronta ora del primo e dell'ultimo record col registro.
2) FUGHE (la cosa più importante): nel tratto NON deve esserci nulla di successivo al riassunto k. Prendi 5 frasi distintive da reale-k.txt e 5 dal ponte-k.txt e cercale nel tratto: non devono esserci (attenzione: frasi che il riassunto copia dalla conversazione possono esserci legittimamente: distingui).
3) COMPLETEZZA: prendi 10 messaggi dell'utente e 10 testi dell'assistente a caso da quel pezzo di registro: ci sono interi nel tratto? Niente base64 rimasto (cerca stringhe lunghe senza spazi oltre 2000 caratteri)?
4) reale-k.txt è proprio il riassunto k intero (confronta la lunghezza col record)? ponte-k.txt è il ponte giusto (quello subito dopo il riassunto k, non di un altro)?
5) istruzioni-A.txt: rileggi ${REPO}/CLAUDE.md («Compact instructions»), ${REPO}/.claude/settings.json (PreCompact), ${REPO}/.claude/riassunto.json e ${REPO}/.claude/hooks/ponte-riassunto.py: il testo è giusto e completo?
Se trovi un errore che sai correggere con certezza, correggi i file in ${EXP}/ (rigenerandoli con uno script) e segna corretti=true spiegando cosa; altrimenti segna il tratto non valido. Non toccare il repo, niente git, vietati rm -rf e kill.`, { label: 'controlla-tratti', phase: 'Controlla', schema: CONTROLLO, model: 'opus', effort: 'high' })

return { prep, controllo }
