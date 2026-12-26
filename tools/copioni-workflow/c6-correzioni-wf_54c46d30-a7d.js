export const meta = {
  name: 'c6-correzioni',
  description: 'Correzioni piccole e provate (prova rossa prima, poi il cambio) in una copia del repo: esce una patch per gruppo',
  phases: [{ title: 'Correggi', detail: 'un esecutore per gruppo di trovate, in una copia del repo' }],
}
const REPO = '/home/user/Skill-Pannello-Claude'
const W = '/tmp/claude-0/s/232122482971/scratchpad/c6/f3'
const ESITO = {
  type: 'object',
  properties: {
    patch: { type: 'string', description: 'percorso della patch scritta' },
    note: { type: 'string', description: 'percorso delle note' },
    trovate: { type: 'array', items: { type: 'object', properties: {
      id: { type: 'string' },
      esito: { type: 'string', enum: ['fatta', 'non confermata', 'saltata'] },
      prova: { type: 'string', description: 'file e nome della prova aggiunta' },
      rosso: { type: 'string', description: 'riga dell esito prima del cambio, massimo 160 caratteri' },
      verde: { type: 'string', description: 'riga dell esito dopo il cambio, massimo 160 caratteri' },
      nota: { type: 'string', description: 'massimo 250 caratteri' },
    }, required: ['id', 'esito', 'nota'] } },
    prove_finali: { type: 'string', description: 'esito di tutte le prove indicate, massimo 400 caratteri' },
    dubbi: { type: 'string', description: 'rischi, cose da far vedere a Mario, massimo 500 caratteri' },
  },
  required: ['patch', 'note', 'trovate', 'prove_finali', 'dubbi'],
}
const testo = (g) => `Sei un «esecutore» nel lavoro C6 di Mario (repo ${REPO}). Devi fare correzioni PICCOLE e PROVATE su un gruppo di trovate già studiate da un pensatore.

GRUPPO «${g.id}»: ${g.titolo}
- Rapporto: ${g.rapporto} (ti servono solo le trovate ${g.trovate}).
- Materiali del pensatore (prove rosse, prototipi, dati): ${g.materiali}
- File che puoi cambiare: ${g.file}
- Prove da tenere verdi: ${g.prove}
${g.note}

COME LAVORI
1) NON toccare il repo vero: lì gli hook sono ACCESI e un errore bloccherebbe tutte le chat. Fai una copia (mkdir -p ${W}/${g.id} && cp -r ${REPO} ${W}/${g.id}/repo) e lavora SOLO lì dentro. Mai git push dalla copia.
2) Scrivi SUBITO le note in ${REPO}/archivio/C6/correzioni/${g.id}.md (crea la cartella) e aggiornale a ogni trovata chiusa: così, se un limite di token ti ferma, il lavoro resta. Nel repo vero scrivi solo quelle note e la patch finale.
3) Per OGNI trovata, in ordine: (a) aggiungi la prova «dato → atteso» nel file di prova giusto e lanciala: deve essere ROSSA (copia la riga dell'esito nelle note). Se è verde, la trovata non è confermata: non cambiare nulla e scrivilo. (b) Fai il cambio più piccolo che la rende verde. (c) Rilanciala: VERDE (copia l'esito).
4) Alla fine, nella copia, lancia tutte le prove indicate e python3 -I tools/test-hook-vivi.py: tutte verdi. Se una era già rossa prima dei tuoi cambi, dimostralo (git stash nella copia, prova, git stash pop) e dillo.
5) Scrivi la patch: cd ${W}/${g.id}/repo && git diff -- ${g.file} > ${REPO}/archivio/C6/correzioni/${g.id}.patch e controlla che si applichi pulita al repo vero (cd ${REPO} && git apply --check archivio/C6/correzioni/${g.id}.patch) SENZA applicarla.

REGOLE
- Niente commit, niente push. Vietati sempre: rm -rf, kill, pkill, killall, git reset --hard, git push -f, git clean. Mai eseguire un comando pericoloso per provarlo.
- Non ammorbidire nessun controllo: se un rimedio allenta una difesa, non farlo e segnalo nei dubbi come «serve il sì di Mario».
- Stile del file com'è; niente riscritture larghe; commenti corti in italiano col perché.
- Tetto: 35 chiamate di strumenti. Comandi raggruppati, uscite corte (tail, conti). Le prove si lanciano con python3 -I e timeout 120.
Rispondi con l'uscita strutturata.`

const gruppi = Array.isArray(args) ? args : []
log(`Gruppi: ${gruppi.map(g => g.id).join(', ')}`)
const esiti = await pipeline(gruppi, g =>
  agent(testo(g), { label: `correggi:${g.id}`, phase: 'Correggi', schema: ESITO, effort: 'high' })
    .then(r => r ? { gruppo: g.id, ...r } : { gruppo: g.id, errore: 'nessuna risposta' }, e => ({ gruppo: g.id, errore: e.message })))
return esiti.filter(Boolean)
